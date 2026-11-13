"""Milestone M0b (docs/decisions.md D38): fixed backward refinement vs one forward pass.

Grid (D38 b), fixed order = tie-break order: point 0 is K = 0 (UltraQuery, one pass); then
K in {1, 2, 3} x alpha in {0.25, 0.5, 1} x eps in {1e-3, 0.1}, ordered by K, then alpha, then eps.
Column of (K, alpha, eps) = 1 + (K - 1) * 6 + alpha_index * 2 + eps_index, so running K = 3 rounds
once per (alpha, eps) fills the K = 1, 2, 3 columns.

Analysis (D38 c, e), pure NumPy: per type, the grid point with the highest mean RR on one fold is
measured on the other fold (two-fold cross-fitting, every query measured once); gap = macro mean over
the gate types of RR(cross-fitted) - RR(K = 0); pass if gap >= 0.01 and the lower end of the
two-sided 97.5% paired bootstrap CI (queries resampled within types, 10,000 draws) > 0.
"""

from __future__ import annotations

import numpy as np

from finhrm.eval.m0_analysis import B, CI_LEVEL, GATE_MIN_DIFF, compare

KS = (1, 2, 3)
ALPHAS = (0.25, 0.5, 1.0)
EPSS = (1e-3, 0.1)


def grid() -> list[tuple[int, float, float]]:
    """(K, alpha, eps) in the fixed order; point 0 = (0, 0, 0) = one forward pass."""
    return [(0, 0.0, 0.0)] + [(k, a, e) for k in KS for a in ALPHAS for e in EPSS]


def column(k: int, alpha_i: int, eps_i: int) -> int:
    return 1 + (k - 1) * len(ALPHAS) * len(EPSS) + alpha_i * len(EPSS) + eps_i


def grid_labels() -> list[str]:
    return ["K=0"] + [f"K={k},alpha={a:g},eps={e:g}" for k, a, e in grid()[1:]]


def cross_fit(types: np.ndarray, folds: np.ndarray, rr: np.ndarray) -> dict:
    """Per-query RR of the cross-fitted per-type choice; ties go to the earliest grid point."""
    n = len(rr)
    out = {"rr_one_pass": rr[:, 0].copy(), "rr_cross": np.full(n, np.nan), "pick": np.full(n, -1),
           "type_point": {}}
    for t in sorted(set(types.tolist())):
        for f in (0, 1):
            learn = (types == t) & (folds == f)
            ev = (types == t) & (folds == 1 - f)
            if not learn.any() or not ev.any():
                raise ValueError(f"type {t}: a fold is empty")
            g = int(rr[learn].mean(0).argmax())
            idx = np.flatnonzero(ev)
            out["rr_cross"][idx] = rr[idx, g]
            out["pick"][idx] = g
            out["type_point"][f"{t}/learn{f}"] = g
    return out


def analyse(types: np.ndarray, folds: np.ndarray, rr: np.ndarray, gate_types: list[str],
            diag_types: list[str], n_boot: int = B, labels: list[str] | None = None) -> dict:
    cf = cross_fit(types, folds, rr)
    labels = labels or grid_labels()
    all_types = gate_types + diag_types
    res = {
        "n_queries": {t: int((types == t).sum()) for t in all_types},
        "mrr_one_pass": {t: float(cf["rr_one_pass"][types == t].mean()) for t in all_types},
        "mrr_cross": {t: float(cf["rr_cross"][types == t].mean()) for t in all_types},
        "type_point": {k: labels[v] for k, v in cf["type_point"].items()},
        "mrr_per_point": {t: dict(zip(labels, rr[types == t].mean(0).astype(float).tolist())) for t in all_types},
        "_per_query": cf,
    }
    gate_mask = np.isin(types, gate_types)
    gate = compare(cf["rr_cross"][gate_mask], cf["rr_one_pass"][gate_mask], types[gate_mask], gate_types,
                   level=CI_LEVEL, n_boot=n_boot)
    gate["pass_effect"] = bool(gate["diff"] >= GATE_MIN_DIFF)
    gate["pass_ci"] = bool(gate["ci"][0] > 0)
    gate["pass"] = gate["pass_effect"] and gate["pass_ci"]
    res["gate_cross_minus_one_pass"] = gate
    if diag_types:
        dmask = np.isin(types, diag_types)
        res["diagnostic_cross_minus_one_pass"] = compare(cf["rr_cross"][dmask], cf["rr_one_pass"][dmask],
                                                         types[dmask], diag_types, level=CI_LEVEL, n_boot=n_boot)
    for key, ts in (("macro_gate", gate_types), ("macro_diag", diag_types)):
        if ts:
            res[key] = {"one_pass": float(np.mean([res["mrr_one_pass"][t] for t in ts])),
                        "cross": float(np.mean([res["mrr_cross"][t] for t in ts]))}
    return res
