"""BetaE-style complex query sampler for small KGs (FinReflectKG-sub, FinDKG), numpy only.

Follows the protocol of Ren & Leskovec (BetaE, NeurIPS 2020) and the files its loaders expect
(ULTRA `LogicalQueryDataset`): graphs G_train ⊂ G_valid = train+valid ⊂ G_test = train+valid+test,
both directions of every edge (relation 2i = "+r", 2i+1 = "-r"); a valid query's easy answers are
its answers on G_train and its hard answers the extra answers on G_valid (test: G_valid vs G_test).

Sampling: pick an answer node, ground the query structure backwards with random incoming edges,
execute it on the graphs, keep it if 1 <= |answers| <= max_answers on the evaluation graph, at least
one hard answer exists (valid/test), negation changes the answer set, and branches of an
intersection/union differ. Immediate back-tracking (x -r-> y -r^-1-> x) is not allowed in chains.

Query tuples use BetaE encoding: entity and relation ids, -2 for negation, -1 for union.
"""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

NEG, UNION = -2, -1

# BetaE structures (same keys as ULTRA LogicalQueryDataset.struct2type) + 4-hop for RQ3.
STRUCTURES: dict[str, tuple] = {
    "1p": ("e", ("r",)),
    "2p": ("e", ("r", "r")),
    "3p": ("e", ("r", "r", "r")),
    "2i": (("e", ("r",)), ("e", ("r",))),
    "3i": (("e", ("r",)), ("e", ("r",)), ("e", ("r",))),
    "ip": ((("e", ("r",)), ("e", ("r",))), ("r",)),
    "pi": (("e", ("r", "r")), ("e", ("r",))),
    "2in": (("e", ("r",)), ("e", ("r", "n"))),
    "3in": (("e", ("r",)), ("e", ("r",)), ("e", ("r", "n"))),
    "inp": ((("e", ("r",)), ("e", ("r", "n"))), ("r",)),
    "pin": (("e", ("r", "r")), ("e", ("r", "n"))),
    "pni": (("e", ("r", "r", "n")), ("e", ("r",))),
    "2u": (("e", ("r",)), ("e", ("r",)), ("u",)),
    "up": ((("e", ("r",)), ("e", ("r",)), ("u",)), ("r",)),
    "4p": ("e", ("r", "r", "r", "r")),
    "4i": (("e", ("r",)), ("e", ("r",)), ("e", ("r",)), ("e", ("r",))),
}
BETAE_14 = ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2in", "3in", "inp", "pin", "pni", "2u", "up"]
NEGATION_TYPES = {"2in", "3in", "inp", "pin", "pni"}


# ----------------------------------------------------------------------------------------------
class Graph:
    """Directed multi-relational graph with CSR adjacency (out and in), numpy only."""

    def __init__(self, n: int, h: np.ndarray, r: np.ndarray, t: np.ndarray, n_rel: int):
        self.n, self.n_rel = n, n_rel
        key = r.astype(np.int64) * n + h                      # out: rows (rel, head)
        o = np.argsort(key, kind="stable")
        self.out_ptr = np.searchsorted(key[o], np.arange(n_rel * n + 1))
        self.out_t = t[o]
        o2 = np.argsort(t, kind="stable")                      # in: rows = tail
        self.in_ptr = np.searchsorted(t[o2], np.arange(n + 1))
        self.in_h, self.in_r = h[o2], r[o2]
        self.edges = set(zip(h.tolist(), r.tolist(), t.tolist()))

    def project(self, nodes: np.ndarray, rel: int) -> np.ndarray:
        if nodes.size == 0:
            return nodes
        rows = rel * self.n + nodes
        starts, ends = self.out_ptr[rows], self.out_ptr[rows + 1]
        lens = ends - starts
        if lens.sum() == 0:
            return np.empty(0, dtype=np.int64)
        idx = np.repeat(starts - np.cumsum(np.r_[0, lens[:-1]]), lens) + np.arange(lens.sum())
        return np.unique(self.out_t[idx])

    def incoming(self, node: int) -> tuple[np.ndarray, np.ndarray]:
        s, e = self.in_ptr[node], self.in_ptr[node + 1]
        return self.in_h[s:e], self.in_r[s:e]


def inverse(rel: int) -> int:
    return rel ^ 1


def execute(q: tuple, g: Graph, ignore_neg: bool = False) -> np.ndarray:
    """Answer set (sorted int array) of a BetaE query tuple on graph g."""
    if isinstance(q[0], (int, np.integer)):                  # chain (e, (r, ...))
        s = np.array([q[0]], dtype=np.int64)
        for r in q[1]:
            if r == NEG:
                if not ignore_neg:
                    s = np.setdiff1d(np.arange(g.n), s)
            else:
                s = g.project(s, r)
        return s
    if q[-1] == (UNION,):                                    # union of branches
        out = execute(q[0], g, ignore_neg)
        for b in q[1:-1]:
            out = np.union1d(out, execute(b, g, ignore_neg))
        return out
    if len(q) == 2 and all(isinstance(x, (int, np.integer)) for x in q[1]):   # (inner, (r, ...))
        s = execute(q[0], g, ignore_neg)
        for r in q[1]:
            s = np.setdiff1d(np.arange(g.n), s) if (r == NEG and not ignore_neg) else (s if r == NEG else g.project(s, r))
        return s
    out = execute(q[0], g, ignore_neg)                       # intersection
    for b in q[1:]:
        out = np.intersect1d(out, execute(b, g, ignore_neg), assume_unique=True)
    return out


# ----------------------------------------------------------------------------------------------
def _is_chain_shape(s) -> bool:
    return s[0] == "e"


def _is_relpath(x) -> bool:
    return isinstance(x, tuple) and len(x) > 0 and all(v in ("r", "n") for v in x)


def ground(shape, target: int, g: Graph, rng: random.Random, path: list) -> tuple | None:
    """Ground `shape` backwards so that `target` is reachable; append used edges to `path`."""
    if _is_chain_shape(shape):
        rels: list[int] = []
        cur, nxt_rel = target, None
        for sym in reversed(shape[1]):
            if sym == "n":
                rels.append(NEG)
                continue
            hs, rs = g.incoming(cur)
            if hs.size == 0:
                return None
            for _ in range(8):                                # avoid x -r-> y -r^-1-> x
                k = rng.randrange(hs.size)
                h, r = int(hs[k]), int(rs[k])
                if nxt_rel is None or not (r == inverse(nxt_rel[0]) and h == nxt_rel[1]):
                    break
            else:
                return None
            path.append((h, r, cur))
            rels.append(r)
            nxt_rel = (r, cur)
            cur = h
        return (cur, tuple(reversed(rels)))
    if shape[-1] == ("u",):
        branches = [ground(b, target, g, rng, path) for b in shape[:-1]]
        if any(b is None for b in branches) or len(set(branches)) < len(branches):
            return None
        return tuple(branches) + ((UNION,),)
    if len(shape) == 2 and _is_relpath(shape[1]):           # (inner, (r...)): walk back, then inner
        rels, cur = [], target
        for sym in reversed(shape[1]):
            if sym == "n":
                rels.append(NEG)
                continue
            hs, rs = g.incoming(cur)
            if hs.size == 0:
                return None
            k = rng.randrange(hs.size)
            h, r = int(hs[k]), int(rs[k])
            path.append((h, r, cur))
            rels.append(r)
            cur = h
        inner = ground(shape[0], cur, g, rng, path)
        if inner is None:
            return None
        return (inner, tuple(reversed(rels)))
    branches = [ground(b, target, g, rng, path) for b in shape]   # intersection
    if any(b is None for b in branches) or len(set(branches)) < len(branches):
        return None
    return tuple(branches)


# ----------------------------------------------------------------------------------------------
@dataclass
class SplitQueries:
    queries: dict[str, set] = field(default_factory=lambda: defaultdict(set))   # type -> queries
    easy: dict[tuple, set] = field(default_factory=dict)
    hard: dict[tuple, set] = field(default_factory=dict)
    company_q: set = field(default_factory=set)        # queries whose grounding uses only company-company edges
    attempts: dict[str, int] = field(default_factory=lambda: defaultdict(int))


def sample_split(qtypes: list[str], n_per_type: dict[str, int], g_eval: Graph, g_prev: Graph | None,
                 rng: random.Random, max_answers: int = 100, max_attempts_factor: int = 200,
                 is_company: np.ndarray | None = None, exclude: set | None = None,
                 log=print) -> SplitQueries:
    """Sample queries of each type on g_eval. With g_prev (valid/test), require hard answers.

    `exclude`: queries already used by an earlier split (BetaE keeps splits disjoint).
    """
    out = SplitQueries()
    exclude = exclude or set()
    targets = np.nonzero(np.diff(g_eval.in_ptr) > 0)[0]
    for qt in qtypes:
        shape, want = STRUCTURES[qt], n_per_type[qt]
        got: set = set()
        tries = 0
        while len(got) < want and tries < want * max_attempts_factor:
            tries += 1
            path: list = []
            q = ground(shape, int(targets[rng.randrange(targets.size)]), g_eval, rng, path)
            if q is None or q in got or q in exclude:
                continue
            ans = execute(q, g_eval)
            if ans.size == 0 or ans.size > max_answers:
                continue
            if qt in NEGATION_TYPES and np.array_equal(ans, execute(q, g_eval, ignore_neg=True)):
                continue
            if g_prev is not None:
                easy = execute(q, g_prev)
                hard = np.setdiff1d(ans, easy, assume_unique=True)
                if hard.size == 0:
                    continue
                out.easy[q], out.hard[q] = set(easy.tolist()), set(hard.tolist())
            else:
                out.easy[q] = set(ans.tolist())
            got.add(q)
            if is_company is not None and all(is_company[h] and is_company[t] for h, _, t in path):
                out.company_q.add(q)
        out.queries[qt] = got
        out.attempts[qt] = tries
        log(f"  {qt}: {len(got):,} / {want:,} queries ({tries:,} attempts)")
    return out


def one_hop_queries(g_eval: Graph, g_prev: Graph | None, new_edges: set | None, max_answers: int,
                    is_company: np.ndarray | None = None) -> SplitQueries:
    """All 1p queries: train = every (h, r) of G_train; valid/test = (h, r) of the split's new edges."""
    out = SplitQueries()
    pairs = {(h, r) for h, r, _ in (new_edges if new_edges is not None else g_eval.edges)}
    for h, r in sorted(pairs):
        q = (h, (r,))
        ans = g_eval.project(np.array([h]), r)
        if ans.size == 0 or ans.size > max_answers:
            continue
        if g_prev is not None:
            easy = g_prev.project(np.array([h]), r)
            hard = np.setdiff1d(ans, easy, assume_unique=True)
            if hard.size == 0:
                continue
            out.easy[q], out.hard[q] = set(easy.tolist()), set(hard.tolist())
        else:
            out.easy[q] = set(ans.tolist())
        out.queries["1p"].add(q)
        if is_company is not None and is_company[h] and all(is_company[a] for a in ans.tolist()):
            out.company_q.add(q)
    return out
