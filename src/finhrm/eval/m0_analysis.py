"""Milestone M0a analysis (docs/decisions.md D34), pure NumPy.

Input per dataset: for every valid query of the M0a types, its fold (0/1, stratified by type), its
type, its reciprocal rank at every grid point (column 0 = UltraQuery, theta 0 hard) and its five
fuzzy-set features. Three levels, all chosen on one fold and measured on the other (two-fold
cross-fitting; every query measured once):
  * type:    best grid point per type on the learning fold (the gate's reference);
  * knn:     k nearest learning-fold queries of the same type (standardised features), grid point
             with the highest mean RR among them; k from {25, 50, 100, 200} by 5-fold CV nested in
             the learning fold;
  * oracle:  best grid point of each query by its own answers (upper bound only, not cross-fitted).
Ties go to the earliest grid point in the fixed grid order (np.argmax).

Gate per dataset: macro (unweighted over types) mean of rr_knn - rr_type >= 0.01 (1.0 MRR point) and
the lower end of the two-sided 97.5% paired bootstrap CI (queries resampled within types) > 0.
"""

from __future__ import annotations

import numpy as np

from finhrm.eval.gate import bootstrap_diffs

K_CANDIDATES = (25, 50, 100, 200)
INNER_FOLDS = 5
GATE_MIN_DIFF = 0.01          # 1.0 MRR point on the 0-100 scale
CI_LEVEL = 0.975              # two-sided, Bonferroni over the two datasets
B = 10_000
BOOT_SEED = 20261103
INNER_SEED = 20261103


def standardise(f_learn: np.ndarray, f_eval: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mu = f_learn.mean(0)
    sd = f_learn.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    return (f_learn - mu) / sd, (f_eval - mu) / sd


def knn_choose(f_learn: np.ndarray, rr_learn: np.ndarray, f_eval: np.ndarray, k: int) -> np.ndarray:
    """Grid index per eval query: argmax of mean RR over its k nearest learning queries."""
    a, b = standardise(f_learn, f_eval)
    k = min(k, len(a))
    d = (b ** 2).sum(1)[:, None] + (a ** 2).sum(1)[None, :] - 2 * b @ a.T
    nn = np.argpartition(d, k - 1, axis=1)[:, :k]
    mean_rr = rr_learn[nn].mean(1)                              # (n_eval, G)
    return mean_rr.argmax(1)


def choose_k(f_learn: np.ndarray, rr_learn: np.ndarray, seed: int = INNER_SEED) -> int:
    """k by INNER_FOLDS-fold CV inside the learning fold; ties to the smaller k."""
    n = len(f_learn)
    rng = np.random.default_rng(seed)
    fold = rng.permutation(np.arange(n) % INNER_FOLDS)
    best_k, best = K_CANDIDATES[0], -np.inf
    for k in K_CANDIDATES:
        score = 0.0
        for j in range(INNER_FOLDS):
            tr, te = fold != j, fold == j
            pick = knn_choose(f_learn[tr], rr_learn[tr], f_learn[te], k)
            score += rr_learn[te][np.arange(te.sum()), pick].sum()
        score /= n
        if score > best + 1e-12:
            best_k, best = k, score
    return best_k


def cross_fit(types: np.ndarray, folds: np.ndarray, rr: np.ndarray, feats: np.ndarray) -> dict:
    """Per-query RR of every level and the chosen grid points."""
    n, _ = rr.shape
    out = {"rr_uq": rr[:, 0].copy(), "rr_type": np.full(n, np.nan), "rr_knn": np.full(n, np.nan),
           "rr_oracle": rr.max(1), "pick_type": np.full(n, -1), "pick_knn": np.full(n, -1),
           "pick_oracle": rr.argmax(1), "k": {}, "type_point": {}}
    for t in sorted(set(types.tolist())):
        for f in (0, 1):
            learn = (types == t) & (folds == f)
            ev = (types == t) & (folds == 1 - f)
            if not learn.any() or not ev.any():
                raise ValueError(f"type {t}: a fold is empty")
            if np.isnan(feats[learn]).any() or np.isnan(feats[ev]).any():
                raise ValueError(f"type {t}: missing features (no intermediate variable?)")
            g_type = int(rr[learn].mean(0).argmax())
            k = choose_k(feats[learn], rr[learn])
            pick = knn_choose(feats[learn], rr[learn], feats[ev], k)
            idx = np.flatnonzero(ev)
            out["rr_type"][idx] = rr[idx, g_type]
            out["pick_type"][idx] = g_type
            out["rr_knn"][idx] = rr[idx, pick]
            out["pick_knn"][idx] = pick
            out["k"][f"{t}/learn{f}"] = k
            out["type_point"][f"{t}/learn{f}"] = g_type
    return out


def _by_type(values: np.ndarray, types: np.ndarray, type_list: list[str]) -> dict[str, np.ndarray]:
    return {t: values[types == t] for t in type_list}


def compare(a: np.ndarray, b: np.ndarray, types: np.ndarray, type_list: list[str],
            level: float = CI_LEVEL, n_boot: int = B, seed: int = BOOT_SEED) -> dict:
    """Macro mean of a - b (paired by query) with a percentile bootstrap CI, plus per-type CIs."""
    diffs = _by_type(a - b, types, type_list)
    lo_q, hi_q = 100 * (1 - level) / 2, 100 * (1 + level) / 2
    boot = bootstrap_diffs(diffs, b=n_boot, seed=seed)
    res = {"diff": float(np.mean([d.mean() for d in diffs.values()])),
           "ci": [float(np.percentile(boot, lo_q)), float(np.percentile(boot, hi_q))], "per_type": {}}
    for t in type_list:
        bt = bootstrap_diffs({t: diffs[t]}, b=n_boot, seed=seed)
        res["per_type"][t] = {"diff": float(diffs[t].mean()),
                              "ci": [float(np.percentile(bt, lo_q)), float(np.percentile(bt, hi_q))]}
    return res


def analyse(types: np.ndarray, folds: np.ndarray, rr: np.ndarray, feats: np.ndarray, type_list: list[str],
            n_boot: int = B) -> dict:
    cf = cross_fit(types, folds, rr, feats)
    mrr = {lvl: {t: float(cf[f"rr_{lvl}"][types == t].mean()) for t in type_list}
           for lvl in ("uq", "type", "knn", "oracle")}
    for lvl in mrr:
        mrr[lvl]["macro"] = float(np.mean([mrr[lvl][t] for t in type_list]))
    gate = compare(cf["rr_knn"], cf["rr_type"], types, type_list, n_boot=n_boot)
    gate["pass_effect"] = bool(gate["diff"] >= GATE_MIN_DIFF)
    gate["pass_ci"] = bool(gate["ci"][0] > 0)
    gate["pass"] = gate["pass_effect"] and gate["pass_ci"]
    return {
        "n_queries": {t: int((types == t).sum()) for t in type_list},
        "mrr": mrr,
        "gate_knn_minus_type": gate,
        "type_minus_uq": compare(cf["rr_type"], cf["rr_uq"], types, type_list, n_boot=n_boot),
        "oracle_minus_type": compare(cf["rr_oracle"], cf["rr_type"], types, type_list, n_boot=n_boot),
        "k": cf["k"], "type_point": cf["type_point"],
        "pick_hist": {lvl: {t: np.bincount(cf[f"pick_{lvl}"][types == t], minlength=rr.shape[1]).tolist()
                            for t in type_list} for lvl in ("type", "knn", "oracle")},
        "_per_query": cf,
    }


def make_folds(types: np.ndarray, seed: int) -> np.ndarray:
    """Two folds stratified by type: within each type, a random half (floor) goes to fold 0."""
    rng = np.random.default_rng(seed)
    folds = np.ones(len(types), dtype=np.int64)
    for t in sorted(set(types.tolist())):
        idx = np.flatnonzero(types == t)
        perm = rng.permutation(idx)
        folds[perm[: len(idx) // 2]] = 0
    return folds
