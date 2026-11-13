"""Length-2 path rules r(h, t) <= r1(h, m) & r2(m, t), mined AMIE-style on a graph (docs/decisions.md D42 (a)).

NumPy only. Counts are over entity pairs (h, t) with h != t:
  support(r <= r1.r2)    = #{(h, t): r(h, t) and some m with r1(h, m), r2(m, t)}
  body pairs              = #{(h, t): some m with r1(h, m), r2(m, t)}
  standard confidence     = support / body pairs
  head coverage           = support / #{(h, t): r(h, t)}
Inverse relations are ordinary relations here (the graph is expected to contain them as edges).
"""

from __future__ import annotations

import numpy as np


def _group(keys: np.ndarray, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(keys, kind="stable")
    return keys[order], values[order]


def _expand(lo: np.ndarray, hi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For ranges [lo_i, hi_i): (index i of each element, position of each element)."""
    n = hi - lo
    owner = np.repeat(np.arange(len(lo)), n)
    start = np.repeat(np.cumsum(n) - n, n)
    return owner, np.repeat(lo, n) + (np.arange(int(n.sum())) - start)


def mine_length2_rules(heads: np.ndarray, rels: np.ndarray, tails: np.ndarray, num_entities: int,
                       num_relations: int, min_support: int = 10, min_head_coverage: float = 0.01, top_k: int = 3,
                       max_paths: float = 2e7) -> dict:
    """Top-k bodies (by standard confidence) per head relation. Returns a JSON-ready dict."""
    trip = np.unique(np.stack([heads, rels, tails], 1).astype(np.int64), axis=0)
    h, r, t = trip[:, 0], trip[:, 1], trip[:, 2]
    ne = int(num_entities)
    # all edges keyed by (h, t) for support counting
    key_all, rel_all = _group(h * ne + t, r)
    head_size = np.bincount(r, minlength=num_relations)
    # per relation: edges sorted by head (to continue a path) ...
    by_rel = []
    for q in range(num_relations):
        m = r == q
        hh, tt = _group(h[m], t[m])
        by_rel.append((hh, tt))
    # path count estimate sum_m indeg_r1(m) * outdeg_r2(m)
    indeg = np.zeros((ne, num_relations))
    np.add.at(indeg, (t, r), 1.0)
    outdeg = np.zeros((ne, num_relations))
    np.add.at(outdeg, (h, r), 1.0)
    est = indeg.T @ outdeg                                       # (r1, r2)
    cands: list[tuple] = []
    skipped = evaluated = 0
    for r1, r2 in zip(*np.nonzero(est)):
        if est[r1, r2] > max_paths:
            skipped += 1
            continue
        evaluated += 1
        h1, m1 = by_rel[r1][0], by_rel[r1][1]                    # r1 edges (h, m)
        m2, t2 = by_rel[r2]                                      # r2 edges sorted by head m
        lo = np.searchsorted(m2, m1, "left")
        hi = np.searchsorted(m2, m1, "right")
        owner, pos = _expand(lo, hi)
        ph, pt = h1[owner], t2[pos]
        keep = ph != pt
        pairs = np.unique(ph[keep] * ne + pt[keep])
        if len(pairs) == 0:
            continue
        lo = np.searchsorted(key_all, pairs, "left")
        hi = np.searchsorted(key_all, pairs, "right")
        _, pos = _expand(lo, hi)
        support = np.bincount(rel_all[pos], minlength=num_relations)
        for q in np.flatnonzero(support >= min_support):
            hc = support[q] / head_size[q]
            if hc >= min_head_coverage:
                cands.append((int(q), int(r1), int(r2), int(support[q]), int(len(pairs)),
                              float(support[q] / len(pairs)), float(hc)))
    rules: dict[int, list[dict]] = {}
    # sort: head, confidence desc, support desc, r1, r2
    cands.sort(key=lambda c: (c[0], -c[5], -c[3], c[1], c[2]))
    for q, r1, r2, sup, body, conf, hc in cands:
        lst = rules.setdefault(q, [])
        if len(lst) < top_k:
            lst.append({"r1": r1, "r2": r2, "support": sup, "body_pairs": body, "conf": conf, "head_coverage": hc})
    return {"params": {"min_support": min_support, "min_head_coverage": min_head_coverage, "top_k": top_k,
                       "max_paths": max_paths},
            "num_relations": int(num_relations), "num_entities": ne, "num_edges": int(len(trip)),
            "bodies_evaluated": evaluated, "bodies_skipped_max_paths": skipped,
            "relations_with_rules": len(rules), "rules": {str(q): v for q, v in sorted(rules.items())}}


def rule_tensors(rules: dict, num_relations: int, top_k: int):
    """(num_relations, top_k, 2) body relation ids and (num_relations, top_k) confidences; missing bodies get
    confidence 0 and body (0, 0) (weight 0 makes them inert)."""
    bodies = np.zeros((num_relations, top_k, 2), dtype=np.int64)
    conf = np.zeros((num_relations, top_k), dtype=np.float64)
    for q, lst in rules["rules"].items():
        for k, b in enumerate(lst[:top_k]):
            bodies[int(q), k] = (b["r1"], b["r2"])
            conf[int(q), k] = b["conf"]
    return bodies, conf
