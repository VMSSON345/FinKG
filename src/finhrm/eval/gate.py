"""Learnability gate of FinReflectKG-sub (D23), pure NumPy.

Each condition compares a model with the popularity floor on the gate part of valid (D24), paired by
query. For a set of query types T the statistic is the mean over types of the per-type mean
difference of reciprocal rank (model - floor), i.e. the difference of ULTRA-style macro MRR.
  (a) T = {1p}
  (b) T = {2p, 3p, 2i, 3i, ip, pi, 2u, up}
A condition passes when
  point difference >= max(0.25 * floor macro MRR, 0.02)   AND
  lower end of the 95% paired bootstrap CI (percentile, 2.5%) > 0,
with the bootstrap resampling queries with replacement within each type (sizes kept), B = 10,000,
seed fixed. The gate passes only if (a) and (b) both pass.
"""

from __future__ import annotations

import numpy as np

GATE_TYPES = {
    "a_1p": ["1p"],
    "b_multihop": ["2p", "3p", "2i", "3i", "ip", "pi", "2u", "up"],
}
REL_MARGIN = 0.25
ABS_MARGIN = 0.02
B = 10_000
SEED = 20261105


def macro(values: dict[str, np.ndarray]) -> float:
    return float(np.mean([v.mean() for v in values.values()]))


def bootstrap_diffs(diff_by_type: dict[str, np.ndarray], b: int = B, seed: int = SEED, chunk: int = 500) -> np.ndarray:
    """Bootstrap distribution of the macro mean of paired differences, resampling within types."""
    rng = np.random.default_rng(seed)
    out = np.zeros(b)
    types = sorted(diff_by_type)
    for start in range(0, b, chunk):
        m = min(chunk, b - start)
        acc = np.zeros(m)
        for t in types:
            d = diff_by_type[t]
            idx = rng.integers(0, len(d), size=(m, len(d)))
            acc += d[idx].mean(axis=1)
        out[start:start + m] = acc / len(types)
    return out


def condition(model_rr: dict[str, np.ndarray], floor_rr: dict[str, np.ndarray], types: list[str],
              b: int = B, seed: int = SEED) -> dict:
    missing = [t for t in types if t not in model_rr or t not in floor_rr]
    if missing:
        raise ValueError(f"missing query types: {missing}")
    for t in types:
        if len(model_rr[t]) != len(floor_rr[t]):
            raise ValueError(f"{t}: model and floor have different numbers of queries")
    diffs = {t: model_rr[t] - floor_rr[t] for t in types}
    floor_mrr = macro({t: floor_rr[t] for t in types})
    model_mrr = macro({t: model_rr[t] for t in types})
    point = model_mrr - floor_mrr
    need = max(REL_MARGIN * floor_mrr, ABS_MARGIN)
    boot = bootstrap_diffs(diffs, b=b, seed=seed)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"types": types, "n_queries": {t: int(len(diffs[t])) for t in types},
            "model_mrr": model_mrr, "floor_mrr": floor_mrr, "diff": point, "required_diff": need,
            "ci95": [float(lo), float(hi)], "B": b, "seed": seed,
            "pass_effect": bool(point >= need), "pass_ci": bool(lo > 0), "pass": bool(point >= need and lo > 0)}


def gate(model_rr: dict[str, np.ndarray], floor_rr: dict[str, np.ndarray], b: int = B, seed: int = SEED) -> dict:
    res = {name: condition(model_rr, floor_rr, types, b=b, seed=seed) for name, types in GATE_TYPES.items()}
    res["pass"] = all(r["pass"] for r in res.values())
    return res
