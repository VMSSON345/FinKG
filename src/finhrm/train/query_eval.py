"""Evaluation helpers for ULTRA query models: valid split files (D24) and per-query metrics.

`evaluate()` computes exactly what ULTRA's run_query.test() computes (predict_and_target ->
batch_evaluate -> evaluate) and, in addition, the metrics of every query, which the paired
bootstrap of the learnability gate needs (D23). Two deliberate differences from test():
  * queries are read in order (SequentialSampler) instead of DistributedSampler's shuffled order,
    so per-query rows line up with dataset positions; aggregated metrics do not depend on order
    (UltraQuery scores each query independently, and DistributedSampler with one replica neither
    drops nor pads queries);
  * a single process only (no gather across GPUs).

Valid split file (scripts/make_valid_split.py): JSON with the positions, within ULTRA's valid split
(`dataset.split()[1]`), of the checkpoint-selection queries (`select`, N per type); every other valid
query is in the gate set. `valid_order_sha256` fingerprints the order and content of all valid
queries, so a split file can never be applied to different data silently.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import torch
from torch.utils import data as torch_data

# 14 BetaE types (ULTRA names, DNF unions); 4p/4i are RQ3 tests and stay out of selection (D24)
BETAE14 = ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2in", "3in", "inp", "pin", "pni", "2u-DNF", "up-DNF"]


def valid_order_sha256(dataset, offset: int, n: int) -> str:
    h = hashlib.sha256()
    for i in range(offset, offset + n):
        h.update(f"{dataset.id2type[dataset.types[i]]}\t{dataset.queries[i].tolist()}\n".encode())
    return h.hexdigest()


def valid_offset(dataset) -> tuple[int, int]:
    return dataset.num_samples[0], dataset.num_samples[1]


def load_split(path: str | Path, dataset) -> dict:
    """Read a split file and check it against the dataset; returns positions per role."""
    info = json.loads(Path(path).read_text(encoding="utf-8"))
    off, n = valid_offset(dataset)
    if info["n_valid"] != n:
        raise SystemExit(f"split file {path}: n_valid {info['n_valid']} != dataset {n}")
    got = valid_order_sha256(dataset, off, n)
    if got != info["valid_order_sha256"]:
        raise SystemExit(f"split file {path} does not match the valid queries of this dataset")
    select = sorted(p for ps in info["select"].values() for p in ps)
    sel = set(select)
    gate = [p for p in range(n) if p not in sel]
    return {"select": select, "gate": gate, "all": list(range(n)), "info": info}


def filter_types(dataset, positions: list[int], types: list[str] | None) -> list[int]:
    if not types:
        return positions
    off, _ = valid_offset(dataset)
    keep = {dataset.type2id[t] for t in types}
    return [p for p in positions if dataset.types[off + p] in keep]


@torch.no_grad()
def evaluate(cfg, model, graph, data, id2type, device, batch_size: int | None = None,
             positions: list[int] | None = None) -> tuple[dict, dict | None]:
    """ULTRA metrics (as run_query.test) and, if `positions` is given, per-query metrics.

    `data` is the dataset view to score (e.g. Subset(valid, positions)); `positions` are its
    labels in the per-query output (one per item of `data`, same order).
    """
    from ultra import query_utils
    from ultra.query_utils import evaluate as ultra_evaluate

    from finhrm.train.ultra_query_trainer import load_run_query_cached
    rq = load_run_query_cached()
    loader = torch_data.DataLoader(data, batch_size or cfg.train.batch_size,
                                   sampler=torch_data.SequentialSampler(data))
    model.eval()
    preds, targets = [], []
    for batch in loader:
        if device.type == "cuda":
            graph = graph.to(device)
            batch = query_utils.cuda(batch, device=device)
        p, t = rq.predict_and_target(model, graph, batch)
        preds.append(p)
        targets.append(t)
    pred = query_utils.cat(preds)
    target = query_utils.cat(targets)
    pred = tuple(x.cpu() for x in pred)
    target = tuple(x.cpu() for x in target)
    metrics = {k: float(v) for k, v in ultra_evaluate(pred, target, cfg.task.metric, id2type).items()}
    per_query = None
    if positions is not None:
        ranking = pred[0]
        types, _, _, num_hard = target
        if len(positions) != len(num_hard):
            raise ValueError("positions and evaluated queries differ in length")
        per_query = per_query_from_ranking(ranking, num_hard)
        per_query["pos"] = torch.as_tensor(positions)
        per_query["type"] = [id2type[int(t)] for t in types]
    return metrics, per_query


def per_query_from_ranking(ranking: torch.Tensor, num_hard: torch.Tensor, ks=(1, 3, 10)) -> dict:
    """Per-query mean over hard answers, as variadic_mean in ULTRA's evaluate()."""
    from torch_scatter import scatter_mean
    q = torch.repeat_interleave(torch.arange(len(num_hard)), num_hard)
    out = {"rr": scatter_mean(1.0 / ranking.double(), q, dim_size=len(num_hard))}
    for k in ks:
        out[f"h{k}"] = scatter_mean((ranking <= k).double(), q, dim_size=len(num_hard))
    out["num_hard"] = num_hard
    return out


def write_per_query(per_query: dict, path: Path) -> None:
    import gzip
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["pos", "type", "rr", "h1", "h3", "h10", "num_hard"]
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        f.write("\t".join(cols) + "\n")
        for i in range(len(per_query["pos"])):
            row = []
            for c in cols:
                v = per_query[c][i]
                v = v.item() if hasattr(v, "item") else v
                row.append(f"{v:.10g}" if isinstance(v, float) else str(v))
            f.write("\t".join(row) + "\n")


def macro_mrr(metrics: dict, types: list[str]) -> float:
    return sum(metrics[f"[{t}] mrr"] for t in types) / len(types)
