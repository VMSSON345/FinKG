"""Count valid BetaE-style test queries on a pilot graph (GP gate, docs/plan.md 2P).

A test query is valid when, on the full graph (train+valid+test), it has 1..100 answers and at
least one hard answer, i.e. an answer not reachable on train+valid (BetaE protocol: the hard
answer needs a test edge). Candidates are grounded on the full graph and enumerated in random
order under a budget, so reported counts are lower bounds when the budget or the cap is hit.
"""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass

from ..kg.pilot_graph import HUB_RELATIONS, adjacency

Adj = dict[str, dict[str, set[str]]]


def split_edges(triples: set[tuple[str, str, str]], seed: int = 0, ratios=(0.9, 0.05, 0.05)):
    edges = sorted(triples)
    random.Random(seed).shuffle(edges)
    n = len(edges)
    n_tr, n_va = int(ratios[0] * n), int(ratios[1] * n)
    return edges[:n_tr], edges[n_tr:n_tr + n_va], edges[n_tr + n_va:]


def proj(adj: Adj, s: set[str], r: str) -> set[str]:
    out: set[str] = set()
    m = adj.get(r)
    if not m:
        return out
    for x in s:
        out |= m.get(x, set())
    return out


def base(r: str) -> str:
    return r[:-4] if r.endswith("_inv") else r


@dataclass
class TypeResult:
    valid: int = 0
    valid_no_hub: int = 0
    valid_company_only: int = 0
    candidates: int = 0
    capped: bool = False


COMPANY_RELS = {"subsidiary_of", "associate_of", "shareholder_of"}


def _answers(qtype: str, q: tuple, adj: Adj) -> set[str]:
    if qtype == "2p":
        a, r1, r2 = q
        return proj(adj, proj(adj, {a}, r1), r2)
    if qtype == "3p":
        a, r1, r2, r3 = q
        return proj(adj, proj(adj, proj(adj, {a}, r1), r2), r3)
    if qtype == "2i":
        (a1, r1), (a2, r2) = q
        return proj(adj, {a1}, r1) & proj(adj, {a2}, r2)
    if qtype == "ip":
        (a1, r1), (a2, r2), r3 = q
        return proj(adj, proj(adj, {a1}, r1) & proj(adj, {a2}, r2), r3)
    if qtype == "pi":
        (a1, r1, r2), (a2, r3) = q
        return proj(adj, proj(adj, {a1}, r1), r2) & proj(adj, {a2}, r3)
    raise ValueError(qtype)


def _relations(qtype: str, q: tuple) -> list[str]:
    if qtype in ("2p", "3p"):
        return list(q[1:])
    if qtype == "2i":
        return [q[0][1], q[1][1]]
    if qtype == "ip":
        return [q[0][1], q[1][1], q[2]]
    return [q[0][1], q[0][2], q[1][1]]


def _out_edges(adj: Adj) -> dict[str, list[tuple[str, str]]]:
    """entity -> [(relation, neighbour)] over all relations incl. inverses."""
    out: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for r, m in adj.items():
        for h, ts in m.items():
            for t in ts:
                out[h].append((r, t))
    return out


def _candidates(qtype: str, full: Adj, rng: random.Random, per_node: int = 30):
    """Yield grounded query structures (deduplication happens in the caller)."""
    out = _out_edges(full)
    inn: dict[str, list[tuple[str, str]]] = defaultdict(list)  # t -> [(anchor, r)] with t in r(anchor)
    for h, lst in out.items():
        for r, t in lst:
            inn[t].append((h, r))
    nodes = sorted(out)
    rng.shuffle(nodes)
    if qtype in ("2p", "3p"):
        for a in nodes:
            e1 = out[a][:]
            rng.shuffle(e1)
            for r1, m in e1[:per_node]:
                e2 = out.get(m, [])[:]
                rng.shuffle(e2)
                for r2, m2 in e2[:per_node]:
                    if qtype == "2p":
                        yield (a, r1, r2)
                    else:
                        e3 = out.get(m2, [])[:]
                        rng.shuffle(e3)
                        for r3, _ in e3[:5]:
                            yield (a, r1, r2, r3)
    elif qtype in ("2i", "ip"):
        targets = sorted(inn)
        rng.shuffle(targets)
        for t in targets:
            ins = inn[t][:]
            if len(ins) < 2:
                continue
            rng.shuffle(ins)
            ins = ins[:per_node]
            for i in range(len(ins)):
                for j in range(i + 1, min(len(ins), i + 6)):
                    pair = tuple(sorted([ins[i], ins[j]]))
                    if pair[0] == pair[1]:
                        continue
                    if qtype == "2i":
                        yield pair
                    else:
                        e3 = out.get(t, [])[:]
                        rng.shuffle(e3)
                        for r3, _ in e3[:5]:
                            yield (pair[0], pair[1], r3)
    elif qtype == "pi":
        targets = sorted(inn)
        rng.shuffle(targets)
        for t in targets:
            ins = inn[t][:]
            if len(ins) < 2:
                continue
            rng.shuffle(ins)
            for m, r2 in ins[:per_node]:
                mins = inn.get(m, [])[:]
                rng.shuffle(mins)
                for a1, r1 in mins[:5]:
                    for a2, r3 in ins[:per_node]:
                        if (a2, r3) == (m, r2):
                            continue
                        yield ((a1, r1, r2), (a2, r3))


def count_queries(triples: set[tuple[str, str, str]], qtypes=("2p", "3p", "2i", "ip", "pi"), seed: int = 0,
                  max_candidates: int = 400_000, cap_valid: int = 20_000, max_answers: int = 100) -> dict:
    train, valid, test = split_edges(triples, seed)
    full = adjacency(triples)
    easy = adjacency(set(train) | set(valid))
    results: dict[str, TypeResult] = {}
    for qt in qtypes:
        rng = random.Random(seed)
        res = TypeResult()
        seen: set = set()
        for q in _candidates(qt, full, rng):
            if q in seen:
                continue
            seen.add(q)
            res.candidates += 1
            if res.candidates > max_candidates:
                res.capped = True
                break
            ans = _answers(qt, q, full)
            if not (1 <= len(ans) <= max_answers):
                continue
            hard = ans - _answers(qt, q, easy)
            if not hard:
                continue
            res.valid += 1
            rels = {base(r) for r in _relations(qt, q)}
            if not rels & HUB_RELATIONS:
                res.valid_no_hub += 1
            if rels <= COMPANY_RELS:
                res.valid_company_only += 1
            if res.valid >= cap_valid:
                res.capped = True
                break
        results[qt] = res
    return {"split_sizes": {"train": len(train), "valid": len(valid), "test": len(test)},
            "types": {k: vars(v) for k, v in results.items()}}
