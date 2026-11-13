"""Query pool and sampling for Vietnamese question answering on FinKG-VN (D93 (hi)-(hm)).

The QA graph is every row of `graph/edges.tsv` plus every row of `graph/edges_inferred.tsv`, triples deduplicated,
no filtering by flag; relation `r` of the stored edge `(a, r, b)` becomes id `2i` (`+r`, read from a) and its inverse
id `2i + 1` (`-r`, read from b), i the index of `r` among the 10 relation names in alphabetical order (the same
convention as `scripts/finkg_vn_ontology.py` and `finhrm.queries.dsl.Relations`).

    kg = load_kg("data/finkg_vn/v1/graph")
    reason = validate(query, "2i", kg)      # None when valid, else one of REASONS (first failing condition)
    pools = sample_pool(kg, attempts=200000, seed=20261128)

A query is a BetaE nested tuple of ids (`sampler` encoding: -2 negation, -1 union). `validate` implements the
conditions of D93 (hj) in the order anchor, answers, from_person, backtrack, redundant. Nothing is filtered by how
natural a query sounds; that is the question writer's right to skip (D93 (hm)).
"""

from __future__ import annotations

import csv
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from finhrm.queries import dsl, sampler
from finhrm.queries import nl_templates_finkg_vn as nlt

QTYPES = ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2u", "up", "2in", "3in", "inp", "pin"]
REASONS = ("anchor", "answers", "from_person", "backtrack", "redundant")
RELATION_NAMES = ("associate_of", "audited_by", "ceo_of", "chairman_of", "controls", "headquartered_in", "in_group",
                  "in_sector", "listed_on", "subsidiary_of")            # alphabetical: the id order
MAX_ANSWERS = 50
AUDITOR_FLAG = "auditor_not_in_brand_list"
PERSON_RELATIONS = frozenset({"chairman_of", "ceo_of"})
UP = frozenset({("subsidiary_of", True), ("controls", False), ("in_group", True)})       # (name, forward?)
DOWN = frozenset({("subsidiary_of", False), ("controls", True), ("in_group", False)})


# ----------------------------------------------------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------------------------------------------------
def _read_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def node_family(node_id: str, typ: str) -> str:
    """Family of a node as in the ontology spec: co -> listed, org -> other_company, sector split by id prefix."""
    if typ == "co":
        return "listed"
    if typ == "org":
        return "other_company"
    if typ == "sector":
        return "hnx_sector" if node_id.startswith("sector:HNX:") else "vnallshare_sector"
    return typ


@dataclass
class KG:
    ids: list[str]                       # node id by index (order of nodes.tsv)
    index: dict[str, int]
    rows: list[dict]                     # nodes.tsv rows
    family: list[str]
    rels: dsl.Relations
    rel_base: list[str]                  # relation id -> base name
    rel_plus: list[bool]                 # relation id -> forward (+r)?
    rel_dir: list[int]                   # relation id -> +1 up, -1 down, 0 neither (control family)
    graph: sampler.Graph                 # both directions
    degree: np.ndarray                   # number of edges incident to each node (both directions counted once each)
    anchor_ok: np.ndarray                # bool per node
    targets: np.ndarray                  # nodes with at least one incoming edge, ascending
    triples: list[tuple[int, int, int]] = field(default_factory=list)   # (head, +rel id, tail), sorted, unique

    @property
    def n(self) -> int:
        return len(self.ids)


def load_kg(graph_dir: str | Path) -> KG:
    graph_dir = Path(graph_dir)
    rows = _read_tsv(graph_dir / "nodes.tsv")
    ids = [r["id"] for r in rows]
    index = {nid: i for i, nid in enumerate(ids)}
    if len(index) != len(ids):
        raise ValueError("nodes.tsv: duplicate node ids")
    family = [node_family(r["id"], r["type"]) for r in rows]
    rels = dsl.Relations({f"{s}{n}": 2 * i + (s == "-") for i, n in enumerate(RELATION_NAMES) for s in "+-"})
    rel_index = {n: i for i, n in enumerate(RELATION_NAMES)}

    triples: set[tuple[str, str, str]] = set()
    flagged_auditors: set[str] = set()
    for r in _read_tsv(graph_dir / "edges.tsv"):
        triples.add((r["head"], r["rel"], r["tail"]))
        if r["rel"] == "audited_by" and AUDITOR_FLAG in (r.get("flags") or "").split(";"):
            flagged_auditors.add(r["tail"])
    inferred = graph_dir / "edges_inferred.tsv"
    if inferred.exists():
        for r in _read_tsv(inferred):
            triples.add((r["head"], r["rel"], r["tail"]))

    forward: list[tuple[int, int, int]] = []
    for a, rel, b in sorted(triples):
        if rel not in rel_index:
            raise ValueError(f"unknown relation {rel!r}")
        if a not in index or b not in index:
            raise ValueError(f"edge ({a}, {rel}, {b}): endpoint missing from nodes.tsv")
        forward.append((index[a], 2 * rel_index[rel], index[b]))
    h = np.array([f[0] for f in forward], dtype=np.int64)
    r = np.array([f[1] for f in forward], dtype=np.int64)
    t = np.array([f[2] for f in forward], dtype=np.int64)
    graph = sampler.Graph(len(ids), np.r_[h, t], np.r_[r, r ^ 1], np.r_[t, h], 2 * len(RELATION_NAMES))
    degree = np.diff(graph.in_ptr)

    anchor_ok = np.zeros(len(ids), dtype=bool)
    for i, row in enumerate(rows):
        typ = row["type"]
        if typ in ("co", "province", "sector", "exchange"):
            anchor_ok[i] = True
        elif typ == "auditor":
            anchor_ok[i] = ids[i] not in flagged_auditors

    rel_base = [RELATION_NAMES[rid // 2] for rid in range(2 * len(RELATION_NAMES))]
    rel_plus = [rid % 2 == 0 for rid in range(2 * len(RELATION_NAMES))]
    rel_dir = [1 if (b, p) in UP else -1 if (b, p) in DOWN else 0 for b, p in zip(rel_base, rel_plus)]
    return KG(ids=ids, index=index, rows=rows, family=family, rels=rels, rel_base=rel_base, rel_plus=rel_plus,
              rel_dir=rel_dir, graph=graph, degree=degree, anchor_ok=anchor_ok,
              targets=np.nonzero(degree > 0)[0], triples=forward)


def to_tuple(x):
    """JSON lists back to the nested tuples that `sampler.execute` expects."""
    return tuple(to_tuple(v) for v in x) if isinstance(x, (list, tuple)) else x


def display_name(kg: KG, node: int) -> str:
    """Name as shown in template questions: HNX sector names get the suffix ' (HNX)'."""
    name = kg.rows[node]["name"]
    return f"{name} (HNX)" if kg.family[node] == "hnx_sector" else name


# ----------------------------------------------------------------------------------------------------------------
# answers, pattern, gold DSL
# ----------------------------------------------------------------------------------------------------------------
def answers(query, kg: KG) -> np.ndarray:
    """Sorted array of answer node indices (exact execution with `sampler.execute` on the whole graph)."""
    return sampler.execute(to_tuple(query), kg.graph)


def _sig(x: tuple, kg: KG) -> str:
    k = x[0]
    if k == "e":
        return "e"
    if k == "p":
        return f"p({'+' if kg.rel_plus[x[1]] else '-'}{kg.rel_base[x[1]]},{_sig(x[2], kg)})"
    if k == "n":
        return f"n({_sig(x[1], kg)})"
    return f"{k}[" + ",".join(sorted(_sig(c, kg) for c in x[1])) + "]"


def pattern(query, qtype: str, kg: KG) -> str:
    """Type + the directed relations by position; branches of an intersection or union are sorted, anchors dropped."""
    return f"{qtype}|{_sig(dsl.from_nested(to_tuple(query)), kg)}"


def gold_dsl(query, kg: KG) -> str:
    """Gold DSL text; entity names are the `name` column of nodes.tsv."""
    return dsl.to_text(dsl.from_nested(to_tuple(query)), kg.rels, lambda i: kg.rows[i]["name"])


def anchor_records(query, kg: KG) -> list[dict]:
    """Distinct anchors in order of first appearance: id, name, ticker, family."""
    seen: list[int] = []
    for a in dsl.anchors(dsl.from_nested(to_tuple(query))):
        if a not in seen:
            seen.append(a)
    return [dict(id=kg.ids[a], name=kg.rows[a]["name"], ticker=kg.rows[a].get("ticker") or "", family=kg.family[a])
            for a in seen]


def template_question(query, kg: KG) -> str:
    return nlt.question(dsl.from_nested(to_tuple(query)), kg.rels.split, lambda i: display_name(kg, i))


def anchor_name_diagnostics(kg: KG) -> dict:
    """Diagnostics only (no condition): anchor-eligible nodes whose name would break the DSL or is not unique."""
    names = [kg.rows[i]["name"] for i in np.nonzero(kg.anchor_ok)[0]]
    counts = Counter(names)
    return dict(anchor_ok_nodes=len(names),
                names_with_quote_or_newline=sum(1 for n in names if '"' in n or "\n" in n),
                nodes_sharing_a_name=sum(c for c in counts.values() if c > 1))


# ----------------------------------------------------------------------------------------------------------------
# validity (D93 (hj))
# ----------------------------------------------------------------------------------------------------------------
def _projections(x: tuple):
    """Every projection node ("p", rel, child) of the expression, with its child."""
    k = x[0]
    if k == "p":
        yield x[1], x[2]
        yield from _projections(x[2])
    elif k == "n":
        yield from _projections(x[1])
    elif k in ("i", "u"):
        for c in x[1]:
            yield from _projections(c)


def _last_projections(x: tuple) -> list[int]:
    """Relations of the projections that produced the set `x` (through negation; every branch of i / u)."""
    k = x[0]
    if k == "e":
        return []
    if k == "p":
        return [x[1]]
    if k == "n":
        return _last_projections(x[1])
    return [r for c in x[1] for r in _last_projections(c)]


def _walk(x: tuple, g: sampler.Graph) -> tuple[np.ndarray, bool]:
    """(answer set of x, no junction of x is redundant). Same set semantics as `sampler.execute`."""
    k = x[0]
    if k == "e":
        return np.array([x[1]], dtype=np.int64), True
    if k == "p":
        s, ok = _walk(x[2], g)
        return g.project(s, x[1]), ok
    if k == "n":
        s, ok = _walk(x[1], g)
        return np.setdiff1d(np.arange(g.n), s), ok
    if k == "u":
        sets, oks = zip(*(_walk(c, g) for c in x[1]))
        ok = all(oks)
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                if np.setdiff1d(sets[i], sets[j]).size == 0 or np.setdiff1d(sets[j], sets[i]).size == 0:
                    ok = False          # one branch is contained in the other
        out = sets[0]
        for s in sets[1:]:
            out = np.union1d(out, s)
        return out, ok
    pos = [c for c in x[1] if c[0] != "n"]
    neg = [c for c in x[1] if c[0] == "n"]
    ok = True
    pos_sets = []
    for c in pos:
        s, o = _walk(c, g)
        pos_sets.append(s)
        ok = ok and o
    full = pos_sets[0]
    for s in pos_sets[1:]:
        full = np.intersect1d(full, s, assume_unique=True)
    if len(pos_sets) >= 2:
        for i in range(len(pos_sets)):
            others = None
            for j, s in enumerate(pos_sets):
                if j != i:
                    others = s if others is None else np.intersect1d(others, s, assume_unique=True)
            if full.size == others.size:
                ok = False              # dropping branch i does not enlarge the intersection
    out = full
    for c in neg:
        inner, o = _walk(c[1], g)
        ok = ok and o
        if np.intersect1d(full, inner, assume_unique=True).size == 0 or np.setdiff1d(full, inner).size == 0:
            ok = False                  # the negation removes nothing, or removes everything
        out = np.setdiff1d(out, inner)
    return out, ok


def validate(query, qtype: str, kg: KG) -> str | None:
    """None if the query is valid, else the first failing reason of REASONS.

    `qtype` is accepted for symmetry with the pool code; the conditions are read off the query structure."""
    del qtype
    q = to_tuple(query)
    x = dsl.from_nested(q)
    for a in dsl.anchors(x):
        if not kg.anchor_ok[a]:
            return "anchor"
    if not 1 <= answers(q, kg).size <= MAX_ANSWERS:
        return "answers"
    projections = list(_projections(x))
    for rid, _ in projections:
        if kg.rel_plus[rid] and kg.rel_base[rid] in PERSON_RELATIONS:
            return "from_person"
    for rid, child in projections:
        for prev in _last_projections(child):
            if rid == prev ^ 1 or (kg.rel_dir[rid] != 0 and kg.rel_dir[prev] == -kg.rel_dir[rid]):
                return "backtrack"
    if not _walk(x, kg.graph)[1]:
        return "redundant"
    return None


# ----------------------------------------------------------------------------------------------------------------
# pool (D93 (hk))
# ----------------------------------------------------------------------------------------------------------------
@dataclass
class TypeResult:
    attempts: int = 0
    not_grounded: int = 0
    rejected: Counter = field(default_factory=Counter)
    duplicates: int = 0                                          # valid queries already in the pool
    valid: dict = field(default_factory=dict)                    # query tuple -> (pattern, n_answers)
    seconds: float = 0.0


def sample_pool(kg: KG, attempts: int, seed: int, types: list[str] | None = None, log=None) -> dict[str, TypeResult]:
    """`attempts` grounding attempts per type from one `random.Random(seed)` used type after type (D93 (hk))."""
    rng = random.Random(seed)
    targets = kg.targets
    out: dict[str, TypeResult] = {}
    for qt in (types or QTYPES):
        shape = sampler.STRUCTURES[qt]
        res = TypeResult()
        verdict: dict[tuple, str | None] = {}                    # validity is a function of the query alone
        t0 = time.time()
        for _ in range(attempts):
            res.attempts += 1
            q = sampler.ground(shape, int(targets[rng.randrange(targets.size)]), kg.graph, rng, [])
            if q is None:
                res.not_grounded += 1
                continue
            if q not in verdict:
                verdict[q] = validate(q, qt, kg)
            reason = verdict[q]
            if reason is not None:
                res.rejected[reason] += 1
            elif q in res.valid:
                res.duplicates += 1
            else:
                res.valid[q] = (pattern(q, qt, kg), int(answers(q, kg).size))
        res.seconds = time.time() - t0
        out[qt] = res
        if log:
            log(f"  {qt}: {len(res.valid):,} valid distinct / {attempts:,} attempts ({res.seconds:.1f} s)")
    return out


def pool_key(query) -> str:
    return json.dumps(query)


# ----------------------------------------------------------------------------------------------------------------
# drawing (D93 (hl))
# ----------------------------------------------------------------------------------------------------------------
def draw_n(rng: np.random.Generator, patterns: list[str], n: int) -> list[int]:
    """Indices (into `patterns`, one pattern per remaining query, in pool order) of up to `n` drawn queries.

    Group by pattern, sort the pattern names, `perm = rng.permutation(#patterns)`, walk `perm` cyclically; at each
    pattern that still has queries take the k-th of its remaining list, `k = rng.integers(#remaining)`; stop when
    `n` are drawn or nothing is left."""
    groups: dict[str, list[int]] = defaultdict(list)
    for i, p in enumerate(patterns):
        groups[p].append(i)
    names = sorted(groups)
    if not names:
        return []
    perm = rng.permutation(len(names))
    left = len(patterns)
    picked: list[int] = []
    pos = 0
    while len(picked) < n and left > 0:
        group = groups[names[int(perm[pos % len(names)])]]
        pos += 1
        if not group:
            continue
        k = int(rng.integers(len(group)))
        picked.append(group.pop(k))
        left -= 1
    return picked
