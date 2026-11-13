"""Model-free baseline "lookup + popularity" (docs/decisions.md D50, D43 (c)), pure NumPy.

Entities are ranked lexicographically by
  1. the number of SATISFIED branches of the query's last intersection, each branch (a whole atom: anchor
     plus relation chain, e.g. the 2-hop branch of `pi`) executed exactly on the train graph the models
     see (inverse edges included); a positive branch is satisfied when the entity is in its result set,
     a negated branch when it is NOT in the result set of the negated chain;
  2. the D23 popularity floor "by the last operation" (finhrm.eval.floor);
  3. the fixed tie key of D23 (default_rng(0)).
Filtered ranks as in BetaE/ULTRA. When the last operation is a projection or a union (1p 2p 3p 4p ip up
2u inp), an entity already true on train is an easy answer and is filtered, so key 1 is 0 for every
entity and the baseline equals the floor; it differs from the floor only on 2i 3i 4i pi 2in 3in pin pni.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np

from finhrm.eval import floor as FL

NEG, UNION = FL.NEG, FL.UNION

# ULTRA LogicalQueryDataset.struct2type + 4p/4i (finhrm.ultra_compat), copied so torch is not needed
STRUCT2TYPE = {
    ("e", ("r",)): "1p",
    ("e", ("r", "r")): "2p",
    ("e", ("r", "r", "r")): "3p",
    (("e", ("r",)), ("e", ("r",))): "2i",
    (("e", ("r",)), ("e", ("r",)), ("e", ("r",))): "3i",
    ((("e", ("r",)), ("e", ("r",))), ("r",)): "ip",
    (("e", ("r", "r")), ("e", ("r",))): "pi",
    (("e", ("r",)), ("e", ("r", "n"))): "2in",
    (("e", ("r",)), ("e", ("r",)), ("e", ("r", "n"))): "3in",
    ((("e", ("r",)), ("e", ("r", "n"))), ("r",)): "inp",
    (("e", ("r", "r")), ("e", ("r", "n"))): "pin",
    (("e", ("r", "r", "n")), ("e", ("r",))): "pni",
    (("e", ("r",)), ("e", ("r",)), ("u",)): "2u-DNF",
    ((("e", ("r",)), ("e", ("r",)), ("u",)), ("r",)): "up-DNF",
    ((("e", ("r", "n")), ("e", ("r", "n"))), ("n",)): "2u-DM",
    ((("e", ("r", "n")), ("e", ("r", "n"))), ("n", "r")): "up-DM",
    ("e", ("r", "r", "r", "r")): "4p",
    (("e", ("r",)), ("e", ("r",)), ("e", ("r",)), ("e", ("r",))): "4i",
}


def split_order(raw: Path, split: str = "valid", union_type: str = "DNF"):
    """Queries and types of <raw>/<split>-queries.pkl in ULTRA's dataset order (as LogicalQueryDataset
    loads them: structures in file order, queries sorted), DNF unions only."""
    from finhrm import safe_pickle

    struct2queries = safe_pickle.load(Path(raw) / f"{split}-queries.pkl")
    queries, types = [], []
    for struct, qs in struct2queries.items():
        t = STRUCT2TYPE[struct]
        if "u" in t and not t.endswith(union_type):
            continue
        for q in sorted(qs):
            queries.append(q)
            types.append(t)
    return queries, types


def train_index(train: np.ndarray) -> dict:
    """(head, relation) -> set of tails, from an (m, 3) array of train triples (inverses included)."""
    hr2t: dict = defaultdict(set)
    for h, r, t in train:
        hr2t[(int(h), int(r))].add(int(t))
    return hr2t


def _is_atom(q) -> bool:
    return isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], (int, np.integer)) and FL._is_rel_tuple(q[1])


def _is_union(q) -> bool:
    return isinstance(q, tuple) and bool(q) and q[-1] == (UNION,)


def _is_projection_after(q) -> bool:
    return isinstance(q, tuple) and len(q) == 2 and isinstance(q[0], tuple) and FL._is_rel_tuple(q[1])


def chain_set(anchor: int, chain, hr2t: dict) -> set:
    """Entities reached from `anchor` along the relation chain using train edges only."""
    cur = {int(anchor)}
    for r in chain:
        nxt: set = set()
        for u in cur:
            nxt |= hr2t.get((u, int(r)), set())
        cur = nxt
        if not cur:
            break
    return cur


def satisfied_counts(q, hr2t: dict, num_entities: int) -> np.ndarray:
    """Key 1 of D50: number of satisfied branches of the last intersection, per entity (0 if the last
    operation is not an intersection)."""
    if _is_atom(q) or _is_union(q) or _is_projection_after(q):
        return np.zeros(num_entities, dtype=np.int64)
    counts = np.zeros(num_entities, dtype=np.int64)
    for b in q:
        if not _is_atom(b):
            raise NotImplementedError(f"intersection branch is not an atom: {b}")
        anchor, chain = b
        if chain[-1] == NEG:
            hit = np.ones(num_entities, dtype=bool)
            s = chain_set(anchor, chain[:-1], hr2t)
            if s:
                hit[list(s)] = False
        else:
            hit = np.zeros(num_entities, dtype=bool)
            s = chain_set(anchor, chain, hr2t)
            if s:
                hit[list(s)] = True
        counts += hit
    return counts


def lookup_positions(q, shares: np.ndarray, key: np.ndarray, hr2t: dict) -> np.ndarray:
    """0-based rank position of every entity under D50 (more satisfied branches, then floor, then key)."""
    n = shares.shape[1]
    sat = satisfied_counts(q, hr2t, n)
    fs = FL.floor_scores(q, shares)
    order = np.lexsort((-key, -fs, -sat))
    pos = np.empty_like(order)
    pos[order] = np.arange(n)
    return pos


def evaluate_lookup(queries: list, easy: list, hard: list, shares: np.ndarray, key: np.ndarray,
                    hr2t: dict) -> list[dict]:
    """Per-query metrics (rr, h1, h3, h10) of the D50 baseline, in the order of `queries`. Queries whose
    last operation is not an intersection share the floor's computation (identical ranking)."""
    rows: list = [None] * len(queries)
    plain = [i for i, q in enumerate(queries) if _is_atom(q) or _is_union(q) or _is_projection_after(q)]
    if plain:
        fl = FL.evaluate_floor([queries[i] for i in plain], [easy[i] for i in plain], [hard[i] for i in plain],
                               shares, key)
        for i, r in zip(plain, fl):
            rows[i] = r
    for i, q in enumerate(queries):
        if rows[i] is None:
            pos = lookup_positions(q, shares, key, hr2t)
            rows[i] = FL.per_query_metrics(FL.filtered_ranks(pos, list(hard[i]), list(easy[i])))
    return rows
