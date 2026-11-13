"""Resumable training loop for ULTRA query models (UltraQuery, GNN-QE-style), ULTRA left unedited.

ULTRA's script/run_query.py saves `model_epoch_<e>.pth` after each validation block but cannot
resume, and a "run" lives in a new timestamped folder. On the shared server (D12) a job can be
killed at any time, so this loop keeps ULTRA's training protocol and adds:

* a fixed run directory; `ckpt/last.pt` every `ckpt_every` steps, after every validation, and when
  stopped by SIGTERM/SIGINT or by `max_minutes`; written atomically (temp file + os.replace);
* rerunning the same command resumes from `last.pt`: model, optimiser, step, validation history,
  RNG states, and the same batches (each epoch's permutation is rebuilt and its consumed prefix
  skipped); a config/seed fingerprint guards against resuming a different run;
* `ckpt/best.pt` (best validation score), final evaluation with it, `metrics_*.json`,
  `train_log.csv` (one row per optimisation step), and a `DONE` marker.

Two protocols:

ULTRA protocol (config without a `finhrm:` block), identical to run_query.py: loss (BCE with
self-adversarial negative weights), optimiser from cfg.optimizer, batches
`islice(DataLoader(DistributedSampler(seed 0), batch_size), batch_per_epoch)` with
`set_epoch(epoch)`, validation every ceil(num_epoch / 10) epochs and after the last, best epoch by
valid `mrr`, `fast_test` valid subset (generator seed 1024), final valid + test evaluation.

FinHRM protocol (config with a `finhrm:` block; D23-D25), same loss, optimiser and data order, plus:
  grad_accum: k      one optimisation step = batch_size * k consecutive indices of the epoch
                     permutation, split into k micro-batches of batch_size; each micro-batch loss is
                     weighted by its share of the step's queries (= 1/k when all are full), so the
                     gradient equals that of one batch of batch_size * k. batch_per_epoch and all
                     step counts are optimisation steps.
  val_every: N       validate every N optimisation steps (and at the last step), not by epoch;
  valid_split: FILE  split file (scripts/make_valid_split.py): validation uses the `select` queries,
                     checked against the dataset; `fast_test` is ignored;
  select_types: [..] model selection score = mean of the per-type valid MRR over these types;
  ckpt_every: N      default checkpoint interval (the CLI flag overrides);
  final_eval: [..]   splits to evaluate with the best checkpoint: valid_gate (per-query metrics
                     written for the paired bootstrap), valid_select, test. job03a uses only
                     valid_gate: test is not touched (D23).
  max_steps: S       stop after S optimisation steps (and validate there, as at the last step) while
                     keeping num_epoch x batch_per_epoch for the data order, so a capped run sees the
                     same batches as the first S steps of an uncapped one (D52: TRM and controls take
                     the step count at which FinHRM stopped);
  reference_at_start: yes   validate once at step 0 (before any update) and keep the score as a
                     reference only, never as a checkpoint candidate (D52 (c2): FinHRM at
                     initialisation equals UltraQuery bit for bit);
  futility_step: S   after the validation at step S, stop training (and go to the final
                     evaluation, as a finished run) unless the best checkpoint so far scores at least
                     reference + futility_margin (D52 (c2) as amended: margin 0.005 = 0.5 MRR point);
                     needs reference_at_start and S among the validation steps.
  Per-type MRR/Hits of every validation go to `valid_log.csv`.

Note: like ULTRA, the data order does not depend on the seed (DistributedSampler seed 0); the seed
changes initialisation and dropout. Batches are collated directly (default_collate) instead of
through a DataLoader iterator, so the random stream used by traversal dropout differs from
run_query.py by the one seed draw a DataLoader iterator makes per epoch; batches are identical. A resumed run sees the same batches and RNG streams as an
uninterrupted one, but GPU scatter operations are not deterministic, so results are equal only up
to floating-point noise.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import logging
import math
import os
import random
import signal
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
from torch import optim
from torch.nn import functional as F
from torch.utils import data as torch_data
from torch.utils.data import default_collate

ROOT = Path(__file__).resolve().parents[3]
ULTRA = ROOT / "third_party" / "ultra"
EXIT_STOPPED = 75   # stopped early with a checkpoint (signal, time limit, stop_after_steps); rerun to resume


# ---------------------------------------------------------------------------------------------
def ultra_query_loss(pred: torch.Tensor, target: torch.Tensor, adversarial_temperature: float) -> torch.Tensor:
    """The loss of run_query.train_and_validate, unchanged (it is inlined there, not a function)."""
    from ultra.variadic import variadic_softmax

    loss = F.binary_cross_entropy_with_logits(pred, target, reduction="none")
    is_positive = target > 0.5
    is_negative = target <= 0.5
    num_positive = is_positive.sum(dim=-1)
    num_negative = is_negative.sum(dim=-1)
    neg_weight = torch.zeros_like(pred)
    neg_weight[is_positive] = (1 / num_positive.float()).repeat_interleave(num_positive)
    if adversarial_temperature > 0:
        with torch.no_grad():
            logit = pred[is_negative] / adversarial_temperature
            neg_weight[is_negative] = variadic_softmax(logit, num_negative)
    else:
        neg_weight[is_negative] = (1 / num_negative.float()).repeat_interleave(num_negative)
    loss = (loss * neg_weight).sum(dim=-1) / neg_weight.sum(dim=-1)
    return loss.mean()


def load_run_query():
    """third_party/ultra/script/run_query.py as a module (its main block does not run)."""
    spec = importlib.util.spec_from_file_location("ultra_run_query", ULTRA / "script" / "run_query.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_RQ = None


def load_run_query_cached():
    global _RQ
    if _RQ is None:
        _RQ = load_run_query()
    return _RQ


def epoch_indices(n: int, epoch: int) -> list[int]:
    """Index order of ULTRA's DistributedSampler(train_data, 1, 0) after set_epoch(epoch)."""
    sampler = torch_data.DistributedSampler(range(n), num_replicas=1, rank=0)
    sampler.set_epoch(epoch)
    return list(sampler)


def step_microbatches(perm: list[int], pos: int, bs: int, accum: int) -> list[list[int]]:
    """Indices of optimisation step `pos` of an epoch: bs*accum consecutive permutation entries
    split into micro-batches of bs (accum=1: exactly ULTRA's batch `pos`)."""
    eff = bs * accum
    idx = perm[pos * eff: (pos + 1) * eff]
    return [idx[i: i + bs] for i in range(0, len(idx), bs)]


def accumulate_gradients(rq, model, graph, batches: list[dict], adversarial_temperature: float,
                         parts_out: dict | None = None) -> float:
    """Backward over micro-batches; each loss weighted by its share of the step's queries.

    The summed gradient equals that of one batch made of all micro-batches whenever every query's
    loss depends on that query alone. UltraQuery's traversal dropout breaks this slightly: it drops
    edges traversed by any query of the (micro-)batch, so each query loses the edges of 15 other
    queries instead of 31. Returns the step loss (the loss of the combined batch).
    """
    n_step = sum(len(b["type"]) for b in batches)
    total = 0.0
    for batch in batches:
        pred, target = rq.predict_and_target(model, graph, batch)
        share = len(batch["type"]) / n_step
        if hasattr(model, "segment_loss"):          # FinHRM (D47, D48): deep supervision + ACT
            loss = model.segment_loss(target, adversarial_temperature)
            if parts_out is not None:
                for k, v in model.last.get("parts", {}).items():
                    parts_out[k] = parts_out.get(k, 0.0) + v * share
        else:
            loss = ultra_query_loss(pred, target, adversarial_temperature)
        loss = loss * share
        loss.backward()
        total += loss.item()
    return total


def validation_epochs(num_epoch: int) -> list[int]:
    """Epoch counts after which run_query.py validates: every ceil(num_epoch/10), and the last."""
    step = math.ceil(num_epoch / 10)
    return [min(num_epoch, i + step) for i in range(0, num_epoch, step)]


def validation_steps(total: int, every: int) -> list[int]:
    """FinHRM protocol: every `every` optimisation steps, and the last step."""
    return sorted(set(range(every, total + 1, every)) | ({total} if total > 0 else set()))


def rng_state() -> dict:
    return {"python": random.getstate(), "numpy": np.random.get_state(), "torch": torch.get_rng_state(),
            "cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None}


def set_rng_state(s: dict) -> None:
    random.setstate(s["python"])
    np.random.set_state(s["numpy"])
    torch.set_rng_state(s["torch"])
    if s.get("cuda") is not None and torch.cuda.is_available():
        torch.cuda.set_rng_state_all(s["cuda"])


def atomic_save(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def code_version() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:   # server bundle: no .git, the commit is in MANIFEST.txt
        m = ROOT / "MANIFEST.txt"
        if m.exists():
            for line in m.read_text(encoding="utf-8").splitlines():
                if line.startswith("finhrm commit:"):
                    return line.split(":", 1)[1].strip()
        return "unknown"


def _floats(d: dict) -> dict:
    return {k: (float(v) if hasattr(v, "__float__") and not isinstance(v, str) else v) for k, v in d.items()}


def build_model(cfg, log: logging.Logger, init_from_ckpts: bool = True):
    """UltraQuery as in run_query.py, optionally initialised from cfg.ultra_ckpt / cfg.ultraquery_ckpt;
    cfg.model.class FinHRM builds finhrm.models.finhrm.FinHRM (D45-D49) instead."""
    from ultra.models import Ultra
    from ultra.ultraquery import UltraQuery

    if cfg.model.get("class") == "FinHRM":
        from finhrm.models.finhrm import build_finhrm
        return build_finhrm(cfg, log, init_from_ckpts=init_from_ckpts)
    model = UltraQuery(
        model=Ultra(rel_model_cfg=cfg.model.model.relation_model, entity_model_cfg=cfg.model.model.entity_model),
        logic=cfg.model.logic, dropout_ratio=cfg.model.dropout_ratio, threshold=cfg.model.threshold,
        more_dropout=cfg.model.get("more_dropout", 0.0))
    if init_from_ckpts:
        if cfg.get("ultra_ckpt") is not None:
            model.model.model.load_state_dict(torch.load(cfg.ultra_ckpt, map_location="cpu")["model"])
            log.warning(f"init relation/entity model from {cfg.ultra_ckpt}")
        if cfg.get("ultraquery_ckpt") is not None:
            model.load_state_dict(torch.load(cfg.ultraquery_ckpt, map_location="cpu")["model"])
            log.warning(f"init UltraQuery from {cfg.ultraquery_ckpt}")
    return model


def finhrm_options(cfg) -> dict | None:
    fh = cfg.get("finhrm")
    if not fh:
        return None
    from finhrm.train.query_eval import BETAE14
    return {"grad_accum": int(fh.get("grad_accum", 1)), "val_every": int(fh["val_every"]),
            "valid_split": fh["valid_split"], "select_types": list(fh.get("select_types") or BETAE14),
            "ckpt_every": fh.get("ckpt_every"), "final_eval": list(fh.get("final_eval") or ["valid_gate"]),
            "reference_at_start": bool(fh.get("reference_at_start", False)),
            "futility_step": int(fh["futility_step"]) if fh.get("futility_step") else None,
            "futility_margin": float(fh.get("futility_margin") or 0.0),
            "max_steps": int(fh["max_steps"]) if fh.get("max_steps") else None}


def futility_stop(step: int, futility_step: int | None, validated_steps: set, best: float,
                  reference: float | None, margin: float = 0.0) -> bool:
    """D52 (c2): at `futility_step`, once it is validated, stop unless best >= reference + margin.

    margin 0 keeps the original rule (continue only if best > reference)."""
    if futility_step is None or step != futility_step or step not in validated_steps:
        return False
    if reference is None:
        raise ValueError("futility_step needs reference_at_start (no reference score)")
    if margin > 0:
        return not best >= reference + margin
    return not best > reference


# ---------------------------------------------------------------------------------------------
class _Stop:
    def __init__(self) -> None:
        self.reason: str | None = None

    def __call__(self, signum, _frame) -> None:
        self.reason = f"signal {signum}"


def run(cfg, *, seed: int, run_dir: Path, config_text: str, ckpt_every: int | None = 500,
        max_minutes: float | None = None, stop_after_steps: int | None = None,
        logger: logging.Logger | None = None) -> int:
    """Train (or resume) and evaluate. Returns 0 when finished, EXIT_STOPPED when stopped early."""
    from ultra import query_utils, util

    from finhrm.train import query_eval as QE

    run_dir = Path(run_dir)
    ckpt_dir = run_dir / "ckpt"
    run_dir.mkdir(parents=True, exist_ok=True)
    log = logger or logging.getLogger("finhrm.train")
    if (run_dir / "DONE").exists():
        log.warning(f"{run_dir}/DONE exists: run already finished, nothing to do")
        return 0
    fh = finhrm_options(cfg)
    if ckpt_every is None:
        ckpt_every = int(fh["ckpt_every"]) if fh and fh.get("ckpt_every") else 500

    fingerprint = hashlib.sha256(f"{config_text}\nseed={seed}".encode()).hexdigest()[:16]
    meta_path = run_dir / "meta.json"
    if meta_path.exists():
        old = json.loads(meta_path.read_text(encoding="utf-8"))
        if old["fingerprint"] != fingerprint:
            raise SystemExit(f"{run_dir} belongs to another config/seed (fingerprint {old['fingerprint']} "
                             f"!= {fingerprint}); use a new --run-dir")
    else:
        meta_path.write_text(json.dumps({"fingerprint": fingerprint, "seed": seed, "code": code_version(),
                                         "created": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1), encoding="utf-8")
    (run_dir / "config.yaml").write_text(config_text, encoding="utf-8")

    torch.manual_seed(seed)       # as run_query.py (seed + rank, single process)
    random.seed(seed)
    np.random.seed(seed)

    rq = load_run_query_cached()
    dataset = query_utils.build_query_dataset(cfg)
    device = util.get_device(cfg)
    train_data, valid_data, test_data = dataset.split()
    train_graph, valid_graph, test_graph = dataset.train_graph, dataset.valid_graph, dataset.test_graph

    last_path, best_path = ckpt_dir / "last.pt", ckpt_dir / "best.pt"
    resuming = last_path.exists()
    model = build_model(cfg, log, init_from_ckpts=not resuming)

    split = None
    if fh:
        split = QE.load_split(fh["valid_split"], dataset)
        select_data = torch_data.Subset(valid_data, split["select"])
        log.warning(f"valid split {fh['valid_split']}: {len(split['select'])} selection queries, "
                    f"{len(split['gate'])} gate queries (checked against the dataset)")
    elif "fast_test" in cfg.train and cfg.train.fast_test and len(valid_data) > cfg.train.fast_test:
        g = torch.Generator()
        g.manual_seed(1024)
        valid_data = torch_data.random_split(valid_data, [cfg.train.fast_test, len(valid_data) - cfg.train.fast_test],
                                             generator=g)[0]
        log.warning(f"valid: random subset of {cfg.train.fast_test} queries (fast_test, as ULTRA)")
    model = model.to(device)
    opt_cfg = {k: v for k, v in cfg.optimizer.items() if k != "class"}
    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = getattr(optim, cfg.optimizer["class"])(trainable, **opt_cfg)
    log.warning(f"parameters: {sum(p.numel() for p in model.parameters()):,} "
                f"(trainable {sum(p.numel() for p in trainable):,})")

    num_epoch = int(cfg.train.num_epoch)
    bs = int(cfg.train.batch_size)
    accum = fh["grad_accum"] if fh else 1
    eff = bs * accum
    loader_len = math.ceil(len(train_data) / eff)
    bpe = min(int(cfg.train.batch_per_epoch or loader_len), loader_len)
    total = num_epoch * bpe
    if fh and fh["max_steps"] is not None:
        total = min(total, fh["max_steps"])
    if fh:
        val_steps = set(validation_steps(total, fh["val_every"]))
        if fh["futility_step"] is not None:
            if not fh["reference_at_start"]:
                raise SystemExit("finhrm.futility_step needs finhrm.reference_at_start: yes")
            if fh["futility_step"] not in val_steps:
                raise SystemExit(f"finhrm.futility_step {fh['futility_step']} is not a validation step "
                                 f"(every {fh['val_every']} up to {total})")
        log.warning(f"FinHRM protocol: {total} optimisation steps ({num_epoch} epochs x {bpe}, cap "
                    f"{fh['max_steps']}), batch {bs} x "
                    f"accumulation {accum} = {eff}, validation every {fh['val_every']} steps, checkpoint every "
                    f"{ckpt_every} steps, selection = mean valid MRR over {fh['select_types']}")
    else:
        val_at = set(validation_epochs(num_epoch)) if num_epoch > 0 else set()
    st = {"step": 0, "best_mrr": float("-inf"), "best_epoch": -1, "best_step": -1, "history": [],
          "train_seconds": 0.0}

    if resuming:
        # CPU: RNG states must stay CPU tensors; load_state_dict copies onto the model's device
        ck = torch.load(last_path, map_location="cpu", weights_only=False)
        if ck["fingerprint"] != fingerprint:
            raise SystemExit("checkpoint fingerprint differs from this config/seed")
        model.load_state_dict(ck["model"])
        optimizer.load_state_dict(ck["optimizer"])
        st = ck["state"]
        st.setdefault("best_step", -1)
        set_rng_state(ck["rng"])
        log.warning(f"RESUME from {last_path}: step {st['step']}/{total}, best score {st['best_mrr']:.4f} "
                    f"(epoch {st['best_epoch']}, step {st['best_step']})")

    # per-step log; drop rows after the checkpoint (they are recomputed)
    def truncate_csv(path: Path, header: str, key_col: int) -> None:
        if path.exists():
            rows = list(csv.reader(path.open(encoding="utf-8")))
            rows = rows[:1] + [r for r in rows[1:] if int(r[key_col]) <= st["step"]]
            if fh and path.name == "valid_log.csv":   # validations recorded in the checkpoint only
                done = {h["step"] for h in st["history"]}
                rows = rows[:1] + [r for r in rows[1:] if int(r[key_col]) in done]
            with path.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(rows)
        else:
            path.write_text(header, encoding="utf-8")

    train_log = run_dir / "train_log.csv"
    truncate_csv(train_log, "step,epoch,loss,sec_per_step,peak_vram_gib\n", 0)
    if (run_dir / "loss_parts.csv").exists():       # FinHRM loss components; header written on first step
        truncate_csv(run_dir / "loss_parts.csv", "", 0)
    valid_log = run_dir / "valid_log.csv"
    if fh:
        truncate_csv(valid_log, "step,epoch,type,mrr,hits@1,hits@3,hits@10\n", 0)

    def save_last() -> None:
        atomic_save({"model": model.state_dict(), "optimizer": optimizer.state_dict(), "state": st,
                     "rng": rng_state(), "fingerprint": fingerprint}, last_path)

    def keep_if_best(score: float, epoch: int, m: dict) -> None:
        if score > st["best_mrr"]:
            st["best_mrr"], st["best_epoch"], st["best_step"] = score, epoch, st["step"]
            atomic_save({"model": model.state_dict(), "epoch": epoch, "step": st["step"], "valid": m,
                         "score": score, "fingerprint": fingerprint}, best_path)
            log.warning(f"new best validation score {score:.4f} at step {st['step']} (epoch {epoch})")

    def validate_ultra(epoch: int) -> None:
        log.warning(f"validate after epoch {epoch} (step {st['step']})")
        m = _floats(rq.test(cfg, model, valid_graph, valid_data, query_id2type=dataset.id2type, device=device,
                            logger=log))
        st["history"].append({"epoch": epoch, "step": st["step"], "valid": m})
        keep_if_best(m["mrr"], epoch, m)
        save_last()

    def validate_finhrm(epoch: float, reference: bool = False) -> None:
        t0 = time.time()
        rng = rng_state()                       # evaluation must not shift the training RNG streams
        if hasattr(model, "pop_halt_stats"):
            model.pop_halt_stats()
        m, _ = QE.evaluate(cfg, model, valid_graph, select_data, dataset.id2type, device)
        set_rng_state(rng)
        score = QE.macro_mrr(m, fh["select_types"])
        m["select_score"] = score
        if hasattr(model, "pop_halt_stats"):    # FinHRM ACT (D48): mean segments before halting
            m["mean_segments"], _ = model.pop_halt_stats()
        st["history"].append({"epoch": epoch, "step": st["step"], "valid_select": m,
                              "seconds": round(time.time() - t0, 1), "reference": reference})
        with valid_log.open("a", encoding="utf-8") as f:
            for t in dataset.id2type:
                f.write(f"{st['step']},{epoch},{t},{m[f'[{t}] mrr']:.6g},{m[f'[{t}] hits@1']:.6g},"
                        f"{m[f'[{t}] hits@3']:.6g},{m[f'[{t}] hits@10']:.6g}\n")
            label = "REFERENCE_SCORE" if reference else "SELECT_SCORE"
            f.write(f"{st['step']},{epoch},{label},{score:.6g},,,\n")
        if reference:                           # step 0: a reference, never a checkpoint candidate (D52)
            st["reference_score"] = score
            log.warning(f"reference validation at step {st['step']} (before any update): score {score:.4f} "
                        f"({time.time() - t0:.0f} s)")
        else:
            log.warning(f"validation at step {st['step']}: selection score {score:.4f} ({time.time() - t0:.0f} s)")
            keep_if_best(score, epoch, m)
        save_last()

    def done_steps() -> set:
        return {h["step"] for h in st["history"]}

    stop = _Stop()
    old_handlers = {s: signal.signal(s, stop) for s in (signal.SIGTERM, signal.SIGINT)}
    t_session = time.time()
    steps_this_session = 0
    perm_cache: list = [None, None]
    try:
        while True:
            epoch, pos = divmod(st["step"], bpe)
            if fh:
                if fh["reference_at_start"] and st["step"] == 0 and "reference_score" not in st:
                    validate_finhrm(0.0, reference=True)
                if st["step"] in val_steps and st["step"] not in done_steps():
                    validate_finhrm(round(st["step"] / bpe, 4))   # also re-done after a stop during validation
                if futility_stop(st["step"], fh["futility_step"], done_steps(), st["best_mrr"],
                                 st.get("reference_score"), fh["futility_margin"]):
                    st["futility_stop"] = st["step"]
                    save_last()
                    log.warning(f"FUTILITY STOP at step {st['step']}: best selection score {st['best_mrr']:.4f} "
                                f"< reference {st['reference_score']:.4f} + margin {fh['futility_margin']} (D52 (c2)); "
                                f"final evaluation follows")
                    break
            else:
                done_epochs = [h["epoch"] for h in st["history"]]
                if pos == 0 and epoch in val_at and epoch not in done_epochs:
                    validate_ultra(epoch)
            if stop.reason:
                save_last()
                log.warning(f"STOPPED ({stop.reason}) at step {st['step']}/{total}; checkpoint saved, rerun to resume")
                return EXIT_STOPPED
            if st["step"] >= total:
                break
            if pos == 0:
                log.warning(f"epoch {epoch} begin")
            if perm_cache[0] != epoch:
                perm_cache[:] = [epoch, epoch_indices(len(train_data), epoch)]
            perm = perm_cache[1]
            model.train()
            t_last = time.time()
            micro = step_microbatches(perm, pos, bs, accum)
            if device.type == "cuda":
                train_graph = train_graph.to(device)
            batches = []
            for idx in micro:
                # what DataLoader(batch_size=len(idx)) yields, without its per-iterator RNG draw
                batch = default_collate([train_data[i] for i in idx])
                batches.append(query_utils.cuda(batch, device=device) if device.type == "cuda" else batch)
            parts: dict = {}
            loss_total = accumulate_gradients(rq, model, train_graph, batches, cfg.task.adversarial_temperature,
                                              parts_out=parts)
            if parts:                               # FinHRM: loss components per step
                parts_log = run_dir / "loss_parts.csv"
                new_file = not parts_log.exists()
                with parts_log.open("a", encoding="utf-8") as f:
                    if new_file:
                        f.write("step," + ",".join(parts) + "\n")
                    f.write(f"{st['step'] + 1}," + ",".join(f"{v:.6g}" for v in parts.values()) + "\n")
            optimizer.step()
            optimizer.zero_grad()
            st["step"] += 1
            steps_this_session += 1
            now = time.time()
            st["train_seconds"] += now - t_last
            peak = torch.cuda.max_memory_allocated() / 2**30 if device.type == "cuda" else 0.0
            with train_log.open("a", encoding="utf-8") as f:
                f.write(f"{st['step']},{epoch},{loss_total:.6g},{now - t_last:.4f},{peak:.3f}\n")
            if st["step"] % cfg.train.log_interval == 0:
                log.warning(f"step {st['step']}/{total} epoch {epoch} loss {loss_total:.5g}")
            if st["step"] % bpe == 0:
                log.warning(f"epoch {epoch} end")
            reason = stop.reason
            if max_minutes is not None and (now - t_session) / 60 >= max_minutes:
                reason = reason or f"time limit {max_minutes} min"
            if stop_after_steps is not None and steps_this_session >= stop_after_steps:
                reason = reason or f"stop_after_steps={stop_after_steps}"
            if reason:
                save_last()
                log.warning(f"STOPPED ({reason}) at step {st['step']}/{total}; checkpoint saved, rerun to resume")
                return EXIT_STOPPED
            if st["step"] % ckpt_every == 0:
                save_last()
                log.warning(f"checkpoint at step {st['step']}")
    finally:
        for s, h in old_handlers.items():
            signal.signal(s, h)

    # ---- final evaluation with the best checkpoint ---------------------------------------------------
    if best_path.exists():
        model.load_state_dict(torch.load(best_path, map_location=device, weights_only=False)["model"])
        log.warning(f"loaded best checkpoint (step {st['best_step']}, epoch {st['best_epoch']}, "
                    f"score {st['best_mrr']:.4f})")
    out = {}
    if fh:
        views = {"valid_gate": (valid_graph, valid_data, split["gate"]),
                 "valid_select": (valid_graph, valid_data, split["select"]),
                 "test": (test_graph, test_data, None)}
        for name in fh["final_eval"]:
            graph, base, pos = views[name]
            data = torch_data.Subset(base, pos) if pos is not None else base
            t0 = time.time()
            log.warning(f"evaluate on {name} ({len(data)} queries)")
            if hasattr(model, "pop_halt_stats"):
                model.pop_halt_stats()
            m, pq = QE.evaluate(cfg, model, graph, data, dataset.id2type, device,
                                positions=pos if pos is not None else list(range(len(base))))
            if hasattr(model, "pop_halt_stats"):
                m["mean_segments"], _ = model.pop_halt_stats()
            m["eval_seconds"] = round(time.time() - t0, 1)
            m["num_queries"] = len(data)
            (run_dir / f"metrics_{name}.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
            QE.write_per_query(pq, run_dir / f"per_query_{name}.tsv.gz")
            out[name] = m
    else:
        for name, graph, data in (("valid", valid_graph, valid_data), ("test", test_graph, test_data)):
            t0 = time.time()
            log.warning(f"evaluate on {name} ({len(data)} queries)")
            m = _floats(rq.test(cfg, model, graph, data, query_id2type=dataset.id2type, device=device, logger=log))
            m["eval_seconds"] = round(time.time() - t0, 1)
            m["num_queries"] = len(data)
            (run_dir / f"metrics_{name}.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
            out[name] = m
    summary = {"steps": st["step"], "best_epoch": st["best_epoch"], "best_step": st["best_step"],
               "best_valid_score": st["best_mrr"], "train_seconds": round(st["train_seconds"], 1),
               "history": st["history"],
               "peak_vram_gib": torch.cuda.max_memory_allocated() / 2**30 if device.type == "cuda" else 0.0,
               "final": {k: v.get("mrr") for k, v in out.items()}, "code": code_version(),
               "fingerprint": fingerprint, "protocol": "finhrm" if fh else "ultra",
               "batch_size": bs, "grad_accum": accum,
               "reference_score": st.get("reference_score"), "futility_stop": st.get("futility_stop")}
    if "test" in out:
        summary["test_mrr"] = out["test"]["mrr"]
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    (run_dir / "DONE").write_text(time.strftime("%Y-%m-%d %H:%M:%S") + "\n", encoding="utf-8")
    log.warning("DONE: " + ", ".join(f"{k} mrr {v.get('mrr', float('nan')):.4f}" for k, v in out.items()))
    return 0
