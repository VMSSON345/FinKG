"""Popularity floor "by the last operation" for BetaE-format queries (D23), pure NumPy.

The score of an entity for a query is the score of the query tree's LAST operation:
  projection with relation r  -> share of r's train edges that end in the entity (tail popularity);
  intersection                -> product of the branch scores;
  union                       -> max of the branch scores;
  negation (reported only)    -> 1 - branch score (product t-norm, as UltraQuery).
A projection hides everything below it, so `ip`, `inp`, `up` use only their final relation, while
`pi` (an intersection) multiplies its two branches' last relations, and `2u` takes the max. Anchor
entities are ignored: the floor measures what relation-level popularity alone can answer.

"Train" is the graph the models see (train.txt, inverse edges included), so a projection over an
inverse relation r^-1 uses how often an entity is the HEAD of r.

Ties (many entities share a score, e.g. 0) are broken by a fixed per-entity key
`numpy.random.default_rng(0).random(num_entities)`, larger key first, which is exactly the
tie-break of scripts/popularity_baseline.py; filtered ranks then follow BetaE/ULTRA (other easy
and hard answers removed), averaged per query over hard answers.

BetaE encoding: a query is nested tuples; an atom is (anchor, (r1, ..., rk)) with -2 for negation
at the end of the chain; (-1,) as the last element marks a union (DNF); ((branches...), (r,)) is a
projection applied after an intersection/union.
"""

from __future__ import annotations

import numpy as np

NEG, UNION = -2, -1


def tail_shares(train: np.ndarray, num_entities: int, num_relations: int) -> np.ndarray:
    """(num_relations, num_entities) float64: share of relation r's train edges whose tail is e.

    `train` is an (m, 3) array of (head, relation, tail) ids as in BetaE train.txt.
    """
    counts = np.zeros((num_relations, num_entities), dtype=np.float64)
    np.add.at(counts, (train[:, 1], train[:, 2]), 1.0)
    totals = counts.sum(axis=1, keepdims=True)
    return np.divide(counts, totals, out=np.zeros_like(counts), where=totals > 0)


def _is_rel_tuple(x) -> bool:
    return isinstance(x, tuple) and all(isinstance(v, (int, np.integer)) for v in x)


def query_skeleton(q):
    """The query with anchors replaced by None: the floor depends only on this (used as cache key)."""
    if isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], (int, np.integer)) and _is_rel_tuple(q[1]):
        return (None, q[1])
    if isinstance(q, tuple) and q and q[-1] == (UNION,):
        return tuple(query_skeleton(b) for b in q[:-1]) + ((UNION,),)
    if isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], tuple) and _is_rel_tuple(q[1]):
        return (query_skeleton(q[0]), q[1])
    return tuple(query_skeleton(b) for b in q)


def floor_scores(q, shares: np.ndarray) -> np.ndarray:
    """Floor score of every entity for query q (nested BetaE tuple), by the last operation."""
    # atom: (anchor, relation chain); the chain's last step decides, a trailing -2 negates it
    if isinstance(q, tuple) and len(q) == 2 and (q[0] is None or isinstance(q[0], (int, np.integer))) \
            and _is_rel_tuple(q[1]):
        chain = q[1]
        if chain[-1] == NEG:
            return 1.0 - shares[chain[-2]]
        return shares[chain[-1]]
    # union (DNF marker as last element): max over branches
    if isinstance(q, tuple) and q and q[-1] == (UNION,):
        return np.max([floor_scores(b, shares) for b in q[:-1]], axis=0)
    # projection after an intersection/union: ((branches...), (r, ...)) -> the final relation
    if isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], tuple) and _is_rel_tuple(q[1]):
        chain = q[1]
        if chain[-1] == NEG:
            return 1.0 - shares[chain[-2]]
        return shares[chain[-1]]
    # intersection: product over branches
    return np.prod([floor_scores(b, shares) for b in q], axis=0)


def tie_key(num_entities: int, seed: int = 0) -> np.ndarray:
    return np.random.default_rng(seed).random(num_entities)


def positions(score: np.ndarray, key: np.ndarray) -> np.ndarray:
    """0-based rank position of every entity: higher score first, then larger tie key first."""
    order = np.lexsort((-key, -score))
    pos = np.empty_like(order)
    pos[order] = np.arange(len(order))
    return pos


def filtered_ranks(pos: np.ndarray, hard: list[int], easy: list[int]) -> np.ndarray:
    """Filtered rank of each hard answer: 1 + number of non-answers placed before it (BetaE/ULTRA)."""
    answers = np.fromiter(set(hard) | set(easy), dtype=np.int64)
    ans_pos = np.sort(pos[answers])
    hp = pos[np.asarray(list(hard), dtype=np.int64)]
    return hp - np.searchsorted(ans_pos, hp) + 1


def per_query_metrics(ranks: np.ndarray, ks=(1, 3, 10)) -> dict[str, float]:
    out = {"rr": float((1.0 / ranks).mean())}
    for k in ks:
        out[f"h{k}"] = float((ranks <= k).mean())
    return out


def floor_signature(q):
    """What the floor of q depends on: ("P", r) / ("N", r) for a last projection (negated), ("I", ...)
    for a product and ("U", ...) for a max, branches sorted. Queries with equal signatures have equal
    floor scores (e.g. every 3p query ending in relation r), so scores are computed once per signature."""
    if isinstance(q, tuple) and len(q) == 2 and (q[0] is None or isinstance(q[0], (int, np.integer)))             and _is_rel_tuple(q[1]):
        chain = q[1]
        return ("N", int(chain[-2])) if chain[-1] == NEG else ("P", int(chain[-1]))
    if isinstance(q, tuple) and q and q[-1] == (UNION,):
        return ("U",) + tuple(sorted(floor_signature(b) for b in q[:-1]))
    if isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], tuple) and _is_rel_tuple(q[1]):
        chain = q[1]
        return ("N", int(chain[-2])) if chain[-1] == NEG else ("P", int(chain[-1]))
    return ("I",) + tuple(sorted(floor_signature(b) for b in q))


def signature_scores(sig, shares: np.ndarray) -> np.ndarray:
    op = sig[0]
    if op == "P":
        return shares[sig[1]]
    if op == "N":
        return 1.0 - shares[sig[1]]
    parts = [signature_scores(b, shares) for b in sig[1:]]
    return np.max(parts, axis=0) if op == "U" else np.prod(parts, axis=0)


def group_by_signature(queries: list) -> dict:
    groups: dict = {}
    for i, q in enumerate(queries):
        groups.setdefault(floor_signature(q), []).append(i)
    return groups


def evaluate_floor(queries: list, easy: list, hard: list, shares: np.ndarray, key: np.ndarray) -> list[dict]:
    """Per-query metrics of the floor (NumPy), in the order of `queries`."""
    rows: list = [None] * len(queries)
    for sig, members in group_by_signature(queries).items():
        pos = positions(signature_scores(sig, shares), key)
        for i in members:
            rows[i] = per_query_metrics(filtered_ranks(pos, list(hard[i]), list(easy[i])))
    return rows
