"""KG side of the demo for FinKG-VN (session 76). Same interface as `finhrm.demo.kg.DemoKG` where the engine needs it
(`compile`, `tier1`, `program_nodes`, `derivation`, `ent_json`, `edge_json`, `rels`, `graph`, `degree`, `name`), on top
of the frozen FinKG-VN question-answering code (D93 (jt), commit `462b7c7`); nothing frozen is edited:

  * the graph is `finhrm.queries.finkg_vn_qa.load_kg(graph_dir)`: every row of `edges.tsv` (FY2024 snapshot) plus every
    row of `edges_inferred.tsv` (`controls`, `in_group` of the control rules, D93 (gm)), triples deduplicated; the same
    object the measured runs used (`scripts/finkg_vn_qa2_run.py`, `scripts/finkg_vn_qa2_eval.py`);
  * the linker is passed in (`VNEntityLinker2` with the nickname table, built by the engine); `compile` calls
    `dsl.compile_text(text, kg.rels, linker.link)` exactly as `scripts/finkg_vn_qa_eval.pred_expression`, so the caller
    must hold `linker.asking(question)` around it, as the scorer does;
  * tier 1 runs `SymbolicExecutor` on `kg.graph` (the graph `sampler.execute` reads in the scorer); the node-level sets
    and the witness derivation (`faithfulness.ground`) are the FinKG demo's.

Provenance. FinKG-VN keeps no source passage. An extracted edge carries its report file and page; a structured edge
(`listed_on`, `in_sector`) its source table; an inferred edge its rule and the stored edges it rests on (`support`).
Flags of `edges.tsv` (e.g. `below_recall_threshold` on `ceo_of`, tier B of `docs/finkg_vn_quality_rules.md`) are shown.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from finhrm.eval.faithfulness import Program, ground
from finhrm.kg.symbolic import ANCHOR, NOT, PROJ, Result, SymbolicExecutor, nested_to_postfix
from finhrm.queries import dsl
from finhrm.queries import finkg_vn_qa as qa

RULE_TEXT = {
    "controls_base": "subsidiary_of(b, a) → controls(a, b)",
    "controls_transitive": "controls(a, b) ∧ controls(b, c) → controls(a, c)",
    "in_group_top": "controls(g, x) ∧ g là công ty đứng đầu chuỗi kiểm soát mà đồ thị thấy → in_group(x, g)",
}
RULE_TEXT_EN = {
    "controls_base": "subsidiary_of(b, a) → controls(a, b)",
    "controls_transitive": "controls(a, b) ∧ controls(b, c) → controls(a, c)",
    "in_group_top": "controls(g, x) ∧ g is the top of the control chain the graph sees → in_group(x, g)",
}
# a link scored below this is a fuzzy match (exact, accent-free and ticker matches score 100), as the FinKG demo
WARN_BELOW = 91.0


def _read_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


@dataclass
class VNLinkInfo:
    mention: str
    entity: str
    name: str
    alias: str
    score: float
    kind: str
    nickname: bool
    homonyms: list[str] = field(default_factory=list)
    candidates: list[dict] = field(default_factory=list)

    @property
    def doubtful(self) -> bool:
        return self.score < WARN_BELOW

    @property
    def warning(self) -> str | None:
        return "low_score" if self.doubtful else None


class VNDemoKG:
    def __init__(self, graph_dir: Path):
        self.graph_dir = Path(graph_dir)
        self.qa = qa.load_kg(self.graph_dir)
        self.rels = self.qa.rels
        self.graph = self.qa.graph
        self.degree = self.qa.degree
        self.id2ent = dict(enumerate(self.qa.ids))
        self.id2rel = {rid: ("+" if self.qa.rel_plus[rid] else "-") + self.qa.rel_base[rid]
                       for rid in range(len(self.qa.rel_base))}
        self.executor = SymbolicExecutor(self.graph)
        self.linker = None                                   # set by the engine (VNEntityLinker2)
        self.stored: dict[tuple[str, str, str], dict] = {}
        self.by_edge_id: dict[str, dict] = {}
        for r in _read_tsv(self.graph_dir / "edges.tsv"):
            self.stored[(r["head"], r["rel"], r["tail"])] = r
            self.by_edge_id[r["edge_id"]] = r
        self.inferred: dict[tuple[str, str, str], dict] = {}
        inf = self.graph_dir / "edges_inferred.tsv"
        if inf.exists():
            for r in _read_tsv(inf):
                self.inferred.setdefault((r["head"], r["rel"], r["tail"]), r)

    # ------------------------------------------------------------ names
    def name(self, i: int) -> str:
        return self.qa.rows[int(i)]["name"]

    def family(self, i: int) -> str:
        return self.qa.family[int(i)]

    def ent_json(self, i: int) -> dict:
        i = int(i)
        row = self.qa.rows[i]
        out = {"id": i, "entity": self.qa.ids[i], "name": row["name"], "family": self.qa.family[i]}
        if row.get("ticker"):
            out["ticker"] = row["ticker"]
        return out

    def counts(self) -> dict:
        n_inf = len(self.inferred)
        return {"entities": self.qa.n, "stored_edges": len(self.stored), "inferred_edges": n_inf,
                "relations": len(qa.RELATION_NAMES),
                "below_recall": sum("below_recall_threshold" in (r.get("flags") or "").split(";")
                                    for r in self.stored.values())}

    # ------------------------------------------------------------ DSL (inside linker.asking(question))
    def compile(self, text: str) -> tuple[tuple, list[VNLinkInfo]]:
        links: list[VNLinkInfo] = []
        lk2 = self.linker

        def link(s: str) -> int:
            lk = lk2.link(s)
            cands = ([{"entity": self.qa.ids[c.ent], "name": self.name(c.ent), "alias": c.alias,
                       "score": round(c.score, 1)} for c in lk2.candidates(s)] if lk.score < WARN_BELOW else [])
            links.append(VNLinkInfo(s, self.qa.ids[lk.ent], self.name(lk.ent), lk.alias, lk.score, lk.kind,
                                    bool(lk2.from_nickname(lk)), [], cands))
            return lk.ent

        expr = dsl.compile_text(text, self.rels, link)
        return expr, links

    # ------------------------------------------------------------ tier 1
    def tier1(self, expr: tuple) -> Result:
        return self.executor.run_postfix(nested_to_postfix(dsl.to_nested(expr)))

    def _source(self, r: dict) -> dict:
        flags = [f for f in (r.get("flags") or "").split(";") if f]
        out = {"edge_id": r["edge_id"], "kind": r["source_kind"], "doc": r.get("doc") or None,
               "page": r.get("page") or None, "report_ticker": r.get("report_ticker") or None,
               "year": r.get("year") or None, "fy_end": r.get("fy_end") or None,
               "extractor": r.get("extractor") or None, "tier": r.get("tier") or None, "flags": flags}
        for k in ("raw_name", "raw_title", "ownership_pct", "voting_pct"):
            if r.get(k):
                out[k] = r[k]
        return out

    def stored_edge_json(self, r: dict) -> dict:
        h, t = self.qa.index[r["head"]], self.qa.index[r["tail"]]
        src = self._source(r)
        return {"h": self.ent_json(h), "r": r["rel"], "t": self.ent_json(t), "kind": "kg", "source": src,
                "flags": src["flags"], "below_recall": "below_recall_threshold" in src["flags"]}

    def edge_json(self, src: int, rid: int, dst: int) -> dict:
        """Projection step src -rid-> dst as a named edge (h, r, t) with its provenance."""
        base, plus = self.qa.rel_base[int(rid)], self.qa.rel_plus[int(rid)]
        h, t = (src, dst) if plus else (dst, src)
        key = (self.qa.ids[h], base, self.qa.ids[t])
        if key in self.stored:
            return self.stored_edge_json(self.stored[key])
        inf = self.inferred.get(key)
        out = {"h": self.ent_json(h), "r": base, "t": self.ent_json(t), "kind": "rule"}
        if inf is None:                                       # cannot happen: the graph is built from the two files
            out["kind"] = "unknown"
            return out
        flags = [f for f in (inf.get("flags") or "").split(";") if f and f != "inferred"]
        body = [self.stored_edge_json(self.by_edge_id[e]) for e in (inf.get("support") or "").split(",")
                if e in self.by_edge_id]
        out |= {"rule": inf["rule"], "rule_text": RULE_TEXT.get(inf["rule"], inf["rule"]),
                "rule_text_en": RULE_TEXT_EN.get(inf["rule"], inf["rule"]), "depth": inf.get("depth"),
                "flags": flags, "body": body}
        return out

    def derivation(self, res: Result, answer: int) -> list[dict] | None:
        prog = Program.from_result(res)
        exact = [nd.answers for nd in res.nodes]
        w = ground(prog, self.graph, int(answer), None, exact)
        if w is None:
            return None
        steps = []
        for j in range(prog.n):
            if prog.op[j] == PROJ and j in w and prog.parents[j][0] in w:
                steps.append({"node": j, **self.edge_json(w[prog.parents[j][0]], prog.arg[j], w[j])})
        return steps

    def program_nodes(self, res: Result) -> list[dict]:
        """Node list of the query program (as `DemoKG.program_nodes`), tier 1 only."""
        prog = Program.from_result(res)
        exist = set(prog.existential())
        out = []
        for j in range(prog.n):
            op = prog.op[j]
            nd = {"j": j, "op": op, "parents": prog.parents[j],
                  "role": "target" if j == prog.target else ("anchor" if op == ANCHOR else ("exist" if j in exist else "inner"))}
            if op == ANCHOR:
                nd["anchor"] = self.ent_json(prog.arg[j])
            elif op == PROJ:
                name = self.id2rel[prog.arg[j]]
                nd["rel"] = name[1:]
                nd["inverse"] = name[0] == "-"
            if op != ANCHOR:
                ans = res.nodes[j].answers
                nd["tier1_size"] = int(ans.size)
                if op != NOT:
                    top = ans[np.argsort(-self.degree[ans], kind="stable")[:10]] if ans.size else ans
                    nd["tier1_top"] = [self.ent_json(e) for e in top]
            out.append(nd)
        return out
