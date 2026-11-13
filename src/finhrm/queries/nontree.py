"""Non-tree (cyclic / multi-edge) EFO-1 queries of FIT (Yin et al., ICLR 2024) on BetaE-style graphs, numpy only.

Used by M0d (docs/decisions.md D54, D55). A formula is a small directed graph: anchor nodes `s*`,
existential variables `e*` and the free variable `f1`; each edge is one relation slot. Every edge goes
from an earlier node to a later node of a fixed order (anchors first, `f1` last), which is the order
used by the one-pass executor (D55 (c)).

* `answers(formula, anchors, rels, g)`: exact answer set of `f1` (existential variables enumerated,
  constraints checked on the graph; no distinctness between nodes, as FIT).
* `sample_queries(...)`: FIT-style sampling (D55 (b)): ground the whole pattern on the evaluation
  graph (pick `f1`, then every other node in reverse order among the entities linked to all of its
  already grounded successors, then a relation per edge; parallel edges between the same pair take
  distinct relations), keep a query when |full| <= 300 and 1 <= |hard| <= 100 (hard = full - easy,
  easy = answers on the previous graph), no duplicates.

A query is (type, anchors, rels): anchor entity ids in the order of `Formula.anchors`, relation ids in
the order of `Formula.edges` (BetaE ids: 2i forward, 2i+1 inverse).
"""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from finhrm.queries.sampler import Graph


@dataclass(frozen=True)
class Formula:
    name: str
    fit_id: str
    anchors: tuple[str, ...]
    variables: tuple[str, ...]          # existential variables then "f1", in executor order
    edges: tuple[tuple[str, str], ...]  # (head, tail) per relation slot, as in the FIT formula

    @property
    def order(self) -> tuple[str, ...]:
        return self.anchors + self.variables

    def check(self) -> None:
        pos = {v: i for i, v in enumerate(self.order)}
        assert self.variables[-1] == "f1"
        for h, t in self.edges:
            assert pos[h] < pos[t], (self.name, h, t)        # every edge goes forward in the order
        for v in self.variables:
            assert any(t == v for _, t in self.edges), (self.name, v)


# FIT, DNF_evaluate_EFO1.csv (data/external/fit/download): formula strings kept for reference.
FORMULAS: dict[str, Formula] = {f.name: f for f in (
    # (r1(s1,e1))&((r2(e1,f1))&(r3(e1,f1)))
    Formula("2m", "type0014", ("s1",), ("e1", "f1"), (("s1", "e1"), ("e1", "f1"), ("e1", "f1"))),
    # (r1(s1,e1))&((r2(s2,e1))&((r3(e1,f1))&(r4(e1,f1))))
    Formula("im", "type0016", ("s1", "s2"), ("e1", "f1"),
            (("s1", "e1"), ("s2", "e1"), ("e1", "f1"), ("e1", "f1"))),
    # (r1(s1,e1))&((r2(e1,e2))&((r3(e1,e2))&(r4(e2,f1))))
    Formula("3mp", "type0017", ("s1",), ("e1", "e2", "f1"),
            (("s1", "e1"), ("e1", "e2"), ("e1", "e2"), ("e2", "f1"))),
    # (r1(s1,e1))&((r2(e1,e2))&((r3(e2,f1))&(r4(e2,f1))))
    Formula("3pm", "type0018", ("s1",), ("e1", "e2", "f1"),
            (("s1", "e1"), ("e1", "e2"), ("e2", "f1"), ("e2", "f1"))),
    # (r1(s1,e1))&((r2(s2,e2))&((r3(e1,e2))&((r4(e1,f1))&(r5(e2,f1)))))
    Formula("3c", "type0021", ("s1", "s2"), ("e1", "e2", "f1"),
            (("s1", "e1"), ("s2", "e2"), ("e1", "e2"), ("e1", "f1"), ("e2", "f1"))),
    # (r1(s1,e1))&((r2(s2,e2))&((r3(e1,f1))&((r4(e1,f1))&((r5(e1,e2))&(r6(e2,f1))))))
    Formula("3cm", "type0022", ("s1", "s2"), ("e1", "e2", "f1"),
            (("s1", "e1"), ("s2", "e2"), ("e1", "f1"), ("e1", "f1"), ("e1", "e2"), ("e2", "f1"))),
)}
for _f in FORMULAS.values():
    _f.check()
M0D_TYPES = ["2m", "im", "3mp", "3pm", "3c", "3cm"]


class TooMany(Exception):
    """The answer set exceeds the cap (the query is rejected anyway)."""


def answers(f: Formula, anchors: tuple[int, ...], rels: tuple[int, ...], g: Graph,
            cap: int | None = None) -> np.ndarray:
    """Exact answers of f1: union over consistent groundings of the existential variables.

    With `cap`, raise TooMany as soon as more than `cap` answers are found (exact rejection).
    """
    assign: dict[str, int] = dict(zip(f.anchors, anchors))
    ex = f.variables[:-1]
    found: set[int] = set()

    def domain(v: str) -> np.ndarray:
        dom = None
        for k, (h, t) in enumerate(f.edges):
            if t == v and h in assign:                         # all predecessors are assigned (order)
                nxt = g.project(np.array([assign[h]], dtype=np.int64), rels[k])
                dom = nxt if dom is None else np.intersect1d(dom, nxt, assume_unique=True)
                if dom.size == 0:
                    break
        return dom if dom is not None else np.empty(0, dtype=np.int64)

    def rec(i: int) -> None:
        if i == len(ex):
            new = domain("f1")
            if new.size:
                found.update(new.tolist())
                if cap is not None and len(found) > cap:
                    raise TooMany
            return
        for x in domain(ex[i]).tolist():
            assign[ex[i]] = x
            rec(i + 1)
        assign.pop(ex[i], None)

    rec(0)
    return np.array(sorted(found), dtype=np.int64)


class PairIndex:
    """Relations between ordered entity pairs, and the in-neighbour set of each entity."""

    def __init__(self, g: Graph):
        rel: dict[tuple[int, int], list[int]] = defaultdict(list)
        for h, r, t in g.edges:
            rel[(h, t)].append(r)
        self.rel = {k: sorted(v) for k, v in rel.items()}
        self.heads = [np.unique(g.in_h[g.in_ptr[t]:g.in_ptr[t + 1]]) for t in range(g.n)]


def ground(f: Formula, g: Graph, idx: PairIndex, rng: random.Random, targets: np.ndarray,
           tries: int = 20) -> tuple[tuple[int, ...], tuple[int, ...]] | None:
    """One grounding of the whole pattern on g (D55 (b)), or None."""
    ent: dict[str, int] = {"f1": int(targets[rng.randrange(targets.size)])}
    for v in reversed(f.order[:-1]):
        succ = sorted({t for h, t in f.edges if h == v})       # all later, so all grounded
        cand = idx.heads[ent[succ[0]]]
        for w in succ[1:]:
            cand = np.intersect1d(cand, idx.heads[ent[w]], assume_unique=True)
        if cand.size == 0:
            return None
        for _ in range(tries):
            x = int(cand[rng.randrange(cand.size)])
            need = defaultdict(int)
            for h, t in f.edges:
                if h == v:
                    need[t] += 1
            if all(len(idx.rel.get((x, ent[t]), ())) >= k for t, k in need.items()):
                ent[v] = x
                break
        else:
            return None
    rels: list[int] = []
    used: dict[tuple[str, str], set] = defaultdict(set)       # per formula node pair (parallel edges)
    for h, t in f.edges:                                       # parallel edges: distinct relations
        free = [r for r in idx.rel[(ent[h], ent[t])] if r not in used[(h, t)]]
        r = free[rng.randrange(len(free))]
        used[(h, t)].add(r)
        rels.append(r)
    return tuple(ent[a] for a in f.anchors), tuple(rels)


def sample_queries(qtypes: list[str], n_per_type: int, g_eval: Graph, g_prev: Graph, rng: random.Random,
                   max_full: int = 300, max_hard: int = 100, max_attempts_factor: int = 400,
                   log=print) -> dict[str, list[dict]]:
    """FIT-style queries with hard answers (D55 (b)); returns type -> list of query records."""
    idx = PairIndex(g_eval)
    targets = np.nonzero(np.diff(g_eval.in_ptr) > 0)[0]
    out: dict[str, list[dict]] = {}
    for qt in qtypes:
        f = FORMULAS[qt]
        got: list[dict] = []
        seen: set = set()
        stats = defaultdict(int)
        tries = 0
        while len(got) < n_per_type and tries < n_per_type * max_attempts_factor:
            tries += 1
            q = ground(f, g_eval, idx, rng, targets)
            if q is None:
                stats["no_grounding"] += 1
                continue
            if q in seen:
                stats["duplicate"] += 1
                continue
            seen.add(q)
            try:
                full = answers(f, q[0], q[1], g_eval, cap=max_full)
            except TooMany:
                stats["too_many_full"] += 1
                continue
            easy = answers(f, q[0], q[1], g_prev)
            hard = np.setdiff1d(full, easy, assume_unique=True)
            if hard.size == 0:
                stats["no_hard"] += 1
                continue
            if hard.size > max_hard:
                stats["too_many_hard"] += 1
                continue
            got.append({"type": qt, "anchors": list(q[0]), "rels": list(q[1]),
                        "easy": easy.tolist(), "hard": hard.tolist()})
        out[qt] = got
        log(f"  {qt}: {len(got):,} / {n_per_type:,} queries ({tries:,} attempts; rejected {dict(stats)})")
    return out
