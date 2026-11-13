"""D91 demo KG: the symbolic tier on the merged graph G+ (level M2) plus the closure of two rules (D91 (x)).

    kg = MergedDemoKG.load_merged(Path("data/finreflectkg_sub"), spec=Path(".../finreflectkg_sub_ontology.yaml"),
                                  evidence=Path("data/finreflectkg_sub/demo/evidence.parquet"))

The execution graph is exactly `finhrm.kg.merged.tier1_graph("M2", ("regulated_subject", "acquire_stake"), kg, spec)`
(nothing is rebuilt here). This class only records, for the provenance shown in the page, where each directed edge of
that graph comes from, in this order of priority:

  kg      the edge is in the train split (the 10-K edges; some have a source passage);
  mirror  the edge is not in train but `merge_edges` added it: the converse of a train edge (axiom "inverse", a pair of
          relations of the ontology spec) or the same relation read backwards (axiom "symmetric"); `origin` is the train
          edge it mirrors. A mirror edge repeats the train edge, errors included: it is not a new fact;
  rule    the edge is derived by the closure of the two rules on the merged train; the (length-1) body edge is classified
          the same way (kg / mirror / rule of an earlier round).

Entity linking, degree tie-break, display names and the evidence lookup are the ones of `DemoKG` and use the train split of
the original graph (as `scripts/d91_score.py` `Context` does). NumPy / pandas only (no torch).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from finhrm.demo.kg import RULES as RULE_DEFS
from finhrm.demo.kg import DemoKG
from finhrm.kg import merged as M
from finhrm.kg import rules as R
from finhrm.kg.symbolic import SymbolicExecutor
from finhrm.queries.linker import load_display

LEVEL = "M2"
RULES = ("regulated_subject", "acquire_stake")


class MergedDemoKG(DemoKG):
    def __init__(self, data: M.KGData, display: dict, evidence: pd.DataFrame | None, spec: Path | str = M.SPEC,
                 kg_dir: Path | str = M.KG, level: str = LEVEL, rules: tuple[str, ...] = RULES):
        empty = pd.DataFrame({"h": [], "r": [], "t": [], "rule": []}, dtype=str)
        super().__init__(data.id2ent, data.rel2id, data.train, empty, display, evidence)   # linker, degree, names: train
        self.data, self.spec, self.kg_dir, self.level, self.rule_names = data, Path(spec), Path(kg_dir), level, tuple(rules)
        self.axioms = M.load_axioms(self.spec, level)
        self.graph = M.tier1_graph(level, self.rule_names, self.kg_dir, self.spec)       # the object the scorer executes on
        self.executor = SymbolicExecutor(self.graph)
        self.train_edges: set[tuple[int, int, int]] = set(map(tuple, data.train.tolist()))
        self.mirror: dict[tuple[int, int, int], dict] = {}
        self.rule_edge: dict[tuple[int, int, int], dict] = {}
        merged = M.merge_edges(data.train, data.rel2id, self.axioms.converse, self.axioms.symmetric)
        for h, r, t in merged.tolist():
            if (h, r, t) not in self.train_edges:
                self.mirror[(h, r, t)] = self._mirror_info(h, r, t)
        derived = R.closure(M.named_forward(merged, data.id2ent, data.rel2id), [RULE_DEFS[x] for x in self.rule_names],
                            data.fam, max_rounds=M.MAX_ROUNDS)
        self.n_rule_forward = len(derived)
        for h, r, t, rule in zip(derived["h"], derived["r"], derived["t"], derived["rule"]):
            self._add_rule_edge(h, r, t, rule)

    @classmethod
    def load_merged(cls, kg: Path, spec: Path, evidence: Path | None) -> "MergedDemoKG":
        data = M.load_data(str(kg))
        ev = pd.read_parquet(evidence) if evidence is not None else None
        return cls(data, load_display(kg / "names" / "co_display.tsv"), ev, spec, kg)

    # ------------------------------------------------------------ provenance of the edges
    def _mirror_info(self, h: int, r: int, t: int) -> dict:
        """Origin of an edge that merge_edges added: the train edge it mirrors (forward form, even relation id)."""
        fh, fr, ft = (t, r - 1, h) if r % 2 else (h, r, t)
        base = self.id2rel[fr][1:]
        conv = self.axioms.converse
        if base in conv:                                     # (t, +c(r0), h) is added for a train edge (h, +r0, t)
            o = (ft, int(self.rel2id["+" + conv[base]]), fh)
            if o in self.train_edges:
                return {"axiom": "inverse", "axiom_pair": [conv[base], base], "origin": o}   # [source relation, mirror relation]
        if base in self.axioms.symmetric:
            o = (ft, fr, fh)
            if o in self.train_edges:
                return {"axiom": "symmetric", "axiom_pair": None, "origin": o}
        raise ValueError(f"merged edge {(h, r, t)} has no train origin")

    def _body_info(self, bh: str, brel: str, bt: str) -> dict:
        key = (self.ent2id[bh], int(self.rel2id["+" + brel]), self.ent2id[bt])
        if key in self.train_edges:
            return {"kind": "kg", "named": (bh, brel, bt)}
        if key in self.mirror:
            return {"kind": "mirror", "named": (bh, brel, bt), **self.mirror[key]}
        if key in self.rule_edge:
            return {"kind": "rule", "named": (bh, brel, bt), "rule": self.rule_edge[key]["rule"]}
        raise ValueError(f"rule body edge {(bh, brel, bt)} is neither a train, a mirror nor an earlier derived edge")

    def _add_rule_edge(self, h: str, r: str, t: str, rule: str) -> None:
        rl = RULE_DEFS[rule]
        assert len(rl.body) == 1, rule                       # the two rules of D91 have a one-atom body
        body_rel, fwd = rl.body[0]
        bh, bt = (h, t) if fwd else (t, h)
        info = {"rule": rule, "rule_text": rl.text(), "body": [self._body_info(bh, body_rel, bt)]}
        hi, ti = self.ent2id[h], self.ent2id[t]
        self.rule_edge[(hi, int(self.rel2id["+" + r]), ti)] = info
        self.rule_edge[(ti, int(self.rel2id["-" + r]), hi)] = info

    def all_edges(self) -> set[tuple[int, int, int]]:
        """kg + mirror + rule directed edges (both directions): must equal `self.graph.edges`."""
        return self.train_edges | set(self.mirror) | set(self.rule_edge)

    def counts(self) -> dict:
        """Forward edge counts for the status page."""
        return {"train_edges": int((self.data.train[:, 1] % 2 == 0).sum()),
                "mirror_edges": sum(1 for k in self.mirror if k[1] % 2 == 0),
                "rule_edges": len({k for k in self.rule_edge if k[1] % 2 == 0})}

    def info(self) -> dict:
        return {"level": self.level, "rules": list(self.rule_names), **self.counts()}

    # ------------------------------------------------------------ JSON
    def _has_ev(self, h: str, r: str, t: str) -> bool:
        return bool(self.ev and (h, r, t) in self.ev)

    def _mirror_json(self, m: dict) -> dict:
        oh, orid, ot = m["origin"]
        name = self.id2rel[orid][1:]
        return {"axiom": m["axiom"], "axiom_pair": m["axiom_pair"],
                "source": {"h": self.ent_json(oh), "r": name, "t": self.ent_json(ot),
                           "has_evidence": self._has_ev(self.id2ent[oh], name, self.id2ent[ot])}}

    def _body_json(self, b: dict) -> dict:
        bh, brel, bt = b["named"]
        out = {"h": self.ent_json(self.ent2id[bh]), "r": brel, "t": self.ent_json(self.ent2id[bt]), "kind": b["kind"]}
        if b["kind"] == "kg":
            out["has_evidence"] = self._has_ev(bh, brel, bt)
        elif b["kind"] == "mirror":
            out["has_evidence"] = False
            out.update(self._mirror_json(b))
        else:
            out["has_evidence"] = False
            out["rule"] = b["rule"]
        return out

    def edge_json(self, src: int, rid: int, dst: int) -> dict:
        """As `DemoKG.edge_json`, with kind "mirror" (axiom, axiom_pair, source) and, for a rule edge, a `kind` on every
        body edge (and axiom / source for a mirror body)."""
        key = (int(src), int(rid), int(dst))
        m = self.mirror.get(key)
        d = self.rule_edge.get(key)
        out = super().edge_json(src, rid, dst)               # self.derived is empty: kind "kg" with h, r, t
        if m is not None:
            out["kind"] = "mirror"
            out["has_evidence"] = False                      # the mirror edge has no passage of its own: see `source`
            out.update(self._mirror_json(m))
        elif d is not None:
            out.pop("has_evidence", None)
            out.update({"kind": "rule", "rule": d["rule"], "rule_text": d["rule_text"],
                        "body": [self._body_json(b) for b in d["body"]]})
        return out
