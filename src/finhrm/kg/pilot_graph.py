"""Build the pilot FinKG-VN snapshot graph from extracted DocFacts (pilot v0).

Entity ids:
  co:<TICKER>         listed/registered company that has its own report in the corpus
  co:<key>            other company, keyed by normalize.company_key (exact-key merge only)
  p:<key>@<TICKER>    person, scoped to one company   (person_mode="scoped", conservative)
  p:<key>             person, merged across companies by folded name (person_mode="global")
  aud:<brand>, ex:<HOSE|HNX|UPCoM>, prov:<province>

No relation is inferred: `controls` is NOT derived from ownership > 50% (CLAUDE.md 8).
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from rapidfuzz import fuzz, process

from ..extract.meta import province_of
from ..extract.schema import DocFacts
from .normalize import company_key, person_key

HUB_RELATIONS = {"audited_by", "listed_on", "headquartered_in", "in_sector"}
EXPERIMENTAL_RELATIONS = {"shareholder_of"}


@dataclass
class PilotGraph:
    triples: set[tuple[str, str, str]] = field(default_factory=set)
    names: dict[str, str] = field(default_factory=dict)  # entity id -> display name
    provenance: dict[tuple[str, str, str], str] = field(default_factory=dict)  # triple -> file
    merge_log: list[tuple[str, str, str, float]] = field(default_factory=list)  # (name, entity, method, score)

    def add(self, h: str, r: str, t: str, src: str) -> None:
        if h == t:
            return
        tr = (h, r, t)
        self.triples.add(tr)
        self.provenance.setdefault(tr, src)

    def relation_counts(self) -> Counter:
        return Counter(r for _, r, _ in self.triples)

    def entity_types(self) -> Counter:
        ents = {h for h, _, _ in self.triples} | {t for _, _, t in self.triples}
        return Counter(e.split(":", 1)[0] for e in ents)


def build_graph(facts: list[DocFacts], person_mode: str = "scoped", fuzzy_listed: int = 95,
                include_experimental: bool = False) -> PilotGraph:
    g = PilotGraph()
    # 1. Listed companies: ticker <- reporting-entity name keys.
    listed_key: dict[str, str] = {}
    for f in facts:
        k = company_key(f.reporting_entity)
        if len(k) >= 4:
            listed_key.setdefault(k, f.ticker)
            g.names.setdefault(f"co:{f.ticker}", f.reporting_entity)
    listed_keys = list(listed_key)

    def company_id(name: str) -> str | None:
        k = company_key(name)
        if len(k) < 4:
            return None
        if k in listed_key:
            g.merge_log.append((name, f"co:{listed_key[k]}", "exact", 100.0))
            return f"co:{listed_key[k]}"
        hit = process.extractOne(k, listed_keys, scorer=fuzz.ratio, score_cutoff=fuzzy_listed)
        if hit:
            g.merge_log.append((name, f"co:{listed_key[hit[0]]}", "fuzzy", hit[1]))
            return f"co:{listed_key[hit[0]]}"
        eid = f"co:{k}"
        g.names.setdefault(eid, name)
        return eid

    def person_id(name: str, ticker: str) -> str | None:
        k = person_key(name)
        if len(k) < 5:
            return None
        eid = f"p:{k}@{ticker}" if person_mode == "scoped" else f"p:{k}"
        g.names.setdefault(eid, name)
        return eid

    for f in facts:
        me = f"co:{f.ticker}"
        src = f.rel
        for h in f.holdings:
            cid = company_id(h.name)
            if cid is None or cid == me:
                continue
            g.add(cid, "subsidiary_of" if h.kind == "subsidiary" else "associate_of", me, src)
            prov = province_of(h.address)
            if prov:
                g.add(cid, "headquartered_in", f"prov:{prov}", src)
        if include_experimental:
            for s in f.shareholders:
                if any(w in s.name.lower() for w in ("công ty", "tổng công ty", "tập đoàn", "ngân hàng", "quỹ")):
                    cid = company_id(s.name)
                    if cid and cid != me:
                        g.add(cid, "shareholder_of", me, src)
        for o in f.officers:
            if o.left_during_year or o.body == "supervisory":
                continue
            pid = person_id(o.name, f.ticker)
            if pid is None:
                continue
            if o.body == "board":
                g.add(pid, "chairman_of" if o.role == "chairman" else "board_member_of", me, src)
            elif o.body == "executive" and o.role == "ceo":
                g.add(pid, "ceo_of", me, src)
        if f.auditor:
            g.add(me, "audited_by", f"aud:{f.auditor}", src)
        if f.exchange:
            g.add(me, "listed_on", f"ex:{f.exchange}", src)
        if f.headquarters:
            g.add(me, "headquartered_in", f"prov:{f.headquarters}", src)
    return g


def components(triples: set[tuple[str, str, str]], exclude: set[str] = frozenset()) -> list[int]:
    """Sizes of weakly connected components (undirected), descending."""
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for h, r, t in triples:
        if r in exclude:
            continue
        a, b = find(h), find(t)
        if a != b:
            parent[a] = b
    sizes = Counter(find(x) for x in list(parent))
    return sorted(sizes.values(), reverse=True)


def degree_stats(triples: set[tuple[str, str, str]]) -> dict:
    deg: Counter = Counter()
    for h, _, t in triples:
        deg[h] += 1
        deg[t] += 1
    vals = sorted(deg.values())
    n = len(vals)
    if n == 0:
        return {}
    pct = lambda q: vals[min(n - 1, int(q * n))]  # noqa: E731
    return {"n": n, "mean": sum(vals) / n, "median": pct(0.5), "p90": pct(0.9), "p99": pct(0.99),
            "max": vals[-1], "share_degree_1": sum(1 for v in vals if v == 1) / n,
            "top": deg.most_common(15)}


def adjacency(triples) -> dict[str, dict[str, set[str]]]:
    """relation -> head -> tails, with inverse relations ("<r>_inv") added."""
    adj: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for h, r, t in triples:
        adj[r][h].add(t)
        adj[r + "_inv"][t].add(h)
    return adj
