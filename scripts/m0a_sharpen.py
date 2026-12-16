"""Milestone M0a (docs/decisions.md D34): RR of every valid query at every sharpening grid point.

Runs in the finhrm container. Never evaluates test. Three modes:

  split  write the two-fold split (stratified by type, seed 20261103) of the M0a valid queries to
         --split (JSON with valid_order_sha256, as D24). Run once per dataset, commit, then run grid.
  check  grid point 0 (theta 0, hard) through the wrapper must give the same per-query RR as plain
         UltraQuery through finhrm.train.query_eval.evaluate (ULTRA's metric code).
  grid   per type, per batch: all 44 grid points; writes <out>/<type>.npz (resumable: finished types
         are skipped) and, when all types are done, <out>/m0a_grid.npz (+ meta.json).

Example (inside the container, from /workspace):
  python scripts/m0a_sharpen.py --mode grid --tag betae --split configs/eval/m0a_betae_folds.json \
      --out outputs/m0a/betae -c configs/exp/ultraquery_eval_transductive.yaml \
      --dataset FB15k237LogicalQuery --data_root /workspace/data/external/betae/kg_data \
      --bs 32 --epochs 0 --bpe 0 --gpus "[0]" --threshold 0.0 --ultra_ckpt null \
      --qe_ckpt /workspace/third_party/ultra/ckpts/ultraquery.pth
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "third_party" / "ultra"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from finhrm import ultra_compat  # noqa: E402
from finhrm.eval import m0_sharpen as M  # noqa: E402
from finhrm.train import query_eval as QE  # noqa: E402
from finhrm.train import ultra_query_trainer as T  # noqa: E402

TYPES = {  # ULTRA type names (up-DNF executes (a1 r1 OR a2 r2) r3: one intermediate set)
    "betae": ["2p", "3p", "ip", "pi", "up-DNF"],
    "plush": ["2p", "3p", "4p", "ip", "pi", "up-DNF"],
}
SPLIT_SEED = 20261103


def load(args, rest, out: Path):
    from ultra import query_utils, util

    tvars = util.detect_variables(args.config)
    vp = argparse.ArgumentParser()
    for v in tvars:
        vp.add_argument(f"--{v}", required=(v != "output_dir"), default=str(out) if v == "output_dir" else None)
    ns, unknown = vp.parse_known_args(rest)
    if unknown:
        sys.exit(f"unknown arguments: {unknown}")
    context = {k: util.literal_eval(v) for k, v in vars(ns).items()}
    cfg = util.load_config(args.config, context=context)
    if float(cfg.model.threshold) != 0.0:
        sys.exit("M0a needs --threshold 0.0 (the grid supplies the thresholds)")
    ultra_compat.register_datasets()
    if os.environ.get("FINHRM_GENERIC_MP", "0") == "1":
        ultra_compat.use_generic_message_passing(True)
    dataset = query_utils.build_query_dataset(cfg)
    return cfg, context, dataset, util.get_device(cfg)


def type_positions(dataset, types: list[str]) -> dict[str, list[int]]:
    off, n = QE.valid_offset(dataset)
    out = {}
    for t in types:
        tid = dataset.type2id[t]
        out[t] = [p for p in range(n) if dataset.types[off + p] == tid]
        if not out[t]:
            raise SystemExit(f"no valid queries of type {t}")
    return out


def main() -> int:
    import numpy as np
    import torch
    from torch.utils import data as torch_data
    from ultra import query_utils

    from finhrm.eval.m0_analysis import make_folds

    ap = argparse.ArgumentParser()
    ap.add_argument("-c", "--config", required=True)
    ap.add_argument("--mode", choices=["split", "check", "grid"], required=True)
    ap.add_argument("--tag", choices=sorted(TYPES), required=True)
    ap.add_argument("--split", required=True, help="fold file (written by --mode split)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=int, default=None, help="first N queries per type (code tests only)")
    args, rest = ap.parse_known_args()
    out = Path(args.out or f"outputs/m0a/{args.tag}")
    out.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(format="%(asctime)s %(message)s", datefmt="%H:%M:%S", level=logging.INFO)
    log = logging.getLogger("finhrm.m0a")
    torch.manual_seed(0)
    cfg, context, dataset, device = load(args, rest, out)
    types = TYPES[args.tag]
    pos = type_positions(dataset, types)
    off, n_valid = QE.valid_offset(dataset)
    sha = QE.valid_order_sha256(dataset, off, n_valid)

    if args.mode == "split":
        flat = [(t, p) for t in types for p in pos[t]]
        folds = make_folds(np.array([t for t, _ in flat]), SPLIT_SEED)
        info = {"purpose": "M0a two-fold cross-fitting (docs/decisions.md D34)", "tag": args.tag,
                "dataset": cfg.dataset["class"], "n_valid": n_valid, "valid_order_sha256": sha,
                "seed": SPLIT_SEED, "types": types,
                "fold0": {t: [p for (tt, p), f in zip(flat, folds) if tt == t and f == 0] for t in types},
                "fold1": {t: [p for (tt, p), f in zip(flat, folds) if tt == t and f == 1] for t in types}}
        Path(args.split).parent.mkdir(parents=True, exist_ok=True)
        Path(args.split).write_bytes((json.dumps(info, indent=0) + "\n").encode("utf-8"))
        log.warning("wrote %s: %s", args.split, {t: (len(info["fold0"][t]), len(info["fold1"][t])) for t in types})
        return 0

    split = json.loads(Path(args.split).read_text(encoding="utf-8"))
    if split["valid_order_sha256"] != sha or split["n_valid"] != n_valid or split["types"] != types:
        sys.exit(f"{args.split} does not match this dataset / tag")
    fold_of = {p: 0 for t in types for p in split["fold0"][t]}
    fold_of.update({p: 1 for t in types for p in split["fold1"][t]})
    if args.limit:
        pos = {t: ps[: args.limit] for t, ps in pos.items()}
        log.warning("--limit %d: code test only, numbers are not results", args.limit)

    model = T.build_model(cfg, log).to(device)
    model.eval()
    valid = dataset.split()[1]
    graph = dataset.valid_graph.to(device) if device.type == "cuda" else dataset.valid_graph
    restrict = getattr(graph, "restrict_nodes", None)
    bs = int(cfg.train.batch_size)

    def batches(ps):
        loader = torch_data.DataLoader(torch_data.Subset(valid, ps), bs, sampler=torch_data.SequentialSampler(ps))
        for b in loader:
            yield query_utils.cuda(b, device=device) if device.type == "cuda" else b

    if args.mode == "check":
        res = {}
        for t in types:
            m, pq = QE.evaluate(cfg, model, dataset.valid_graph, torch_data.Subset(valid, pos[t]),
                                dataset.id2type, device, positions=pos[t])
            ref = pq["rr"].double()
            got = torch.cat([M.batch_rr_grid(model, graph, b, M.grid()[:1], restrict)[0][:, 0] for b in batches(pos[t])])
            M.uninstall(model)
            diff = float((ref - got).abs().max())
            res[t] = {"n": len(pos[t]), "mrr_evaluate": float(ref.mean()), "mrr_wrapper": float(got.mean()),
                      "ultra_metric_mrr": m.get(f"[{t}] mrr"), "max_abs_rr_diff": diff}
            log.warning("%s: %s", t, res[t])
        ok = all(r["max_abs_rr_diff"] <= 1e-9 for r in res.values())
        res["_ok"] = ok
        res["_limit"] = args.limit
        (out / "check.json").write_bytes((json.dumps(res, indent=1) + "\n").encode("utf-8"))
        return 0 if ok else 1

    points = M.grid()
    for t in types:
        f = out / f"{t}.npz"
        if f.exists():
            log.warning("%s already done", t)
            continue
        t0 = time.time()
        rrs, feats, n_int = [], [], set()
        for i, b in enumerate(batches(pos[t])):
            rr, ft, k = M.batch_rr_grid(model, graph, b, points, restrict)
            rrs.append(rr)
            feats.append(ft)
            n_int.add(k)
            if i % 20 == 0:
                log.warning("%s batch %d/%d, %.0f s", t, i + 1, -(-len(pos[t]) // bs), time.time() - t0)
        rr = torch.cat(rrs).numpy()
        ft = torch.cat(feats).numpy()
        tmp = out / f"{t}.tmp.npz"
        np.savez_compressed(tmp, pos=np.array(pos[t]), rr=rr, feats=ft,
                            fold=np.array([fold_of[p] for p in pos[t]]), n_intermediate_calls=np.array(sorted(n_int)),
                            seconds=np.array(time.time() - t0))
        tmp.replace(f)
        log.warning("%s: %d queries, MRR at grid 0 = %.4f, best type-level grid MRR = %.4f, %.0f s",
                    t, len(rr), rr[:, 0].mean(), rr.mean(0).max(), time.time() - t0)

    parts = [np.load(out / f"{t}.npz") for t in types]
    np.savez_compressed(out / "m0a_grid.npz", pos=np.concatenate([p["pos"] for p in parts]),
                        type=np.concatenate([[t] * len(p["pos"]) for t, p in zip(types, parts)]),
                        rr=np.concatenate([p["rr"] for p in parts]), feats=np.concatenate([p["feats"] for p in parts]),
                        fold=np.concatenate([p["fold"] for p in parts]))
    meta = {"tag": args.tag, "types": types, "grid": M.grid_labels(), "features": M.FEATURE_NAMES,
            "split": args.split, "limit": args.limit, "config": args.config,
            "context": {k: str(v) for k, v in context.items()}, "code": T.code_version(),
            "seconds": {t: float(p["seconds"]) for t, p in zip(types, parts)},
            "n_intermediate_calls": {t: p["n_intermediate_calls"].tolist() for t, p in zip(types, parts)},
            "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu",
            "peak_vram_gib": torch.cuda.max_memory_allocated() / 2**30 if device.type == "cuda" else 0.0}
    (out / "meta.json").write_bytes((json.dumps(meta, indent=1) + "\n").encode("utf-8"))
    log.warning("wrote %s", out / "m0a_grid.npz")
    return 0


if __name__ == "__main__":
    sys.exit(main())
