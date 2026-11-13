"""KG side of the demo (D64 (3), (6)); NumPy/pandas only, so it runs and is tested outside the torch container.

    kg = DemoKG.load(Path("data/finreflectkg_sub"), closure=..., evidence=...)
    expr, links = kg.compile(dsl_text)              # DSL -> expression (finhrm.queries.dsl) + linked mentions
    res = kg.tier1(expr)                            # exact execution on train + closure(a), node per postfix token
    kg.derivation(res, answer)                      # one witness derivation as named edges (with rule / evidence flags)
    kg.evidence(h, r, t)                            # 10-K chunk of a train edge

The graph is the **train** split plus the forward-chaining closure of rule set (a) (D59 (1)); valid and test edges
are never loaded.
"""

from __future__ import annotations

import pickle
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from finhrm.eval.faithfulness import Program, ground
from finhrm.kg.rules import CANDIDATES
from finhrm.kg.symbolic import ANCHOR, NOT, PROJ, Result, SymbolicExecutor, nested_to_postfix
from finhrm.queries import dsl
from finhrm.queries.linker import EntityLinker, load_display, surface
from finhrm.queries.sampler import Graph
from rapidfuzz.utils import default_process

RULES = {r.name: r for r in CANDIDATES}
WARN_BELOW = 91.0        # D86 (2), amended 2026-11-09: fuzzy links below this get a warning with 3 candidates in the
                         # demo and the query still runs (exact matches score 100)


@dataclass
class LinkInfo:
    mention: str
    entity: str
    name: str
    alias: str
    score: float
    homonyms: list[str] = field(default_factory=list)
    candidates: list[dict] = field(default_factory=list)   # D86: top-3 alternatives for a low-score link

    @property
    def doubtful(self) -> bool:
        return self.score < WARN_BELOW

    @property
    def warning(self) -> str | None:
        if self.doubtful:
            return "low_score"
        if self.homonyms:
            return "homonym"
        return None


class DemoKG:
    def __init__(self, id2ent: dict, rel2id: dict, train: np.ndarray, closure: pd.DataFrame, display: dict,
                 evidence: pd.DataFrame | None):
        self.id2ent = id2ent
        self.ent2id = {v: k for k, v in id2ent.items()}
        self.rel2id = rel2id
        self.id2rel = {int(v): k for k, v in rel2id.items()}
        self.rels = dsl.Relations(rel2id)
        self.display = display
        n = len(id2ent)
        self.degree = np.bincount(train[:, 0], minlength=n)
        self.linker = EntityLinker(id2ent, display, self.degree)
        self._same_alias: dict[str, list[int]] = {}
        for nm, i in zip(self.linker.names, self.linker.ids):
            lst = self._same_alias.setdefault(nm, [])
            if i not in lst:
                lst.append(i)
        # derived edges of closure (a), both directions, with the grounding body edge (length-1 rules only)
        self.derived: dict[tuple[int, int, int], dict] = {}
        dh, dr, dt = [], [], []
        for h, r, t, rule in zip(closure["h"], closure["r"], closure["t"], closure["rule"]):
            hi, ti = self.ent2id[h], self.ent2id[t]
            rp, rm = int(rel2id["+" + r]), int(rel2id["-" + r])
            body_rel, fwd = RULES[rule].body[0]
            body = (h, body_rel, t) if fwd else (t, body_rel, h)
            info = {"rule": rule, "rule_text": RULES[rule].text(), "body": [body]}
            self.derived[(hi, rp, ti)] = info
            self.derived[(ti, rm, hi)] = info
            dh += [hi, ti]
            dr += [rp, rm]
            dt += [ti, hi]
        h = np.r_[train[:, 0], np.array(dh, dtype=np.int64)]
        r = np.r_[train[:, 1], np.array(dr, dtype=np.int64)]
        t = np.r_[train[:, 2], np.array(dt, dtype=np.int64)]
        self.graph = Graph(n, h, r, t, len(rel2id))
        self.executor = SymbolicExecutor(self.graph)
        self.ev = None
        if evidence is not None:
            self.ev = {(a, b, c): i for i, (a, b, c) in enumerate(zip(evidence["h"], evidence["r"], evidence["t"]))}
            self.ev_df = evidence

    @classmethod
    def load(cls, kg: Path, closure: Path, evidence: Path | None) -> "DemoKG":
        v1 = kg / "v1"
        with open(v1 / "id2ent.pkl", "rb") as f:
            id2ent = pickle.load(f)
        with open(v1 / "rel2id.pkl", "rb") as f:
            rel2id = pickle.load(f)
        train = np.loadtxt(v1 / "train.txt", dtype=np.int64)
        clo = pd.read_csv(closure, sep="\t", dtype=str, keep_default_na=False)
        ev = pd.read_parquet(evidence) if evidence is not None else None
        return cls(id2ent, rel2id, train, clo, load_display(kg / "names" / "co_display.tsv"), ev)

    # ------------------------------------------------------------ names
    def name(self, i: int) -> str:
        return surface(self.id2ent[int(i)], self.display)

    def family(self, i: int) -> str:
        return self.id2ent[int(i)].split(":", 1)[0]

    def ent_json(self, i: int) -> dict:
        i = int(i)
        return {"id": i, "entity": self.id2ent[i], "name": self.name(i), "family": self.family(i)}

    # ------------------------------------------------------------ DSL
    def compile(self, text: str) -> tuple[tuple, list[LinkInfo]]:
        links: list[LinkInfo] = []

        def link(s: str) -> int:
            lk = self.linker.link(s)
            same = [j for j in self._same_alias.get(default_process(lk.alias), []) if j != lk.ent]
            cands = ([{"entity": self.id2ent[c.ent], "name": self.name(c.ent), "alias": c.alias, "score": round(c.score, 1)}
                      for c in self.linker.candidates(s)] if lk.score < WARN_BELOW else [])
            links.append(LinkInfo(s, self.id2ent[lk.ent], self.name(lk.ent), lk.alias, lk.score,
                                  [self.id2ent[j] for j in same], cands))
            return lk.ent

        expr = dsl.compile_text(text, self.rels, link)
        return expr, links

    # ------------------------------------------------------------ tier 1
    def tier1(self, expr: tuple) -> Result:
        return self.executor.run_postfix(nested_to_postfix(dsl.to_nested(expr)))

    def edge_json(self, src: int, rid: int, dst: int) -> dict:
        """Projection step src -rid-> dst as a named KG edge (h, r, t) with its provenance."""
        name = self.id2rel[int(rid)]
        base, plus = name[1:], name[0] == "+"
        h, t = (src, dst) if plus else (dst, src)
        key = (self.id2ent[h], base, self.id2ent[t])
        d = self.derived.get((int(src), int(rid), int(dst)))
        out = {"h": self.ent_json(h), "r": base, "t": self.ent_json(t), "kind": "rule" if d else "kg"}
        if d:
            out["rule"] = d["rule"]
            out["rule_text"] = d["rule_text"]
            out["body"] = [{"h": self.ent_json(self.ent2id[a]), "r": b, "t": self.ent_json(self.ent2id[c]),
                            "has_evidence": bool(self.ev and (a, b, c) in self.ev)} for a, b, c in d["body"]]
        else:
            out["has_evidence"] = bool(self.ev and key in self.ev)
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

    def evidence(self, h: str, r: str, t: str) -> dict | None:
        if not self.ev or (h, r, t) not in self.ev:
            return None
        row = self.ev_df.iloc[self.ev[(h, r, t)]]
        return {k: (None if pd.isna(row[k]) else str(row[k]))
                for k in ("triplet_id", "source_file", "page_id", "chunk_text", "rows", "filers", "years")}

    def program_nodes(self, res: Result) -> list[dict]:
        """Node list shared by both tiers (D62 (1)): op, anchor / relation, parents, role."""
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
