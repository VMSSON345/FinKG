"""DSL checker loop for the question parser (D67).

A predicted query goes through four checks, in order, stopping at the first error: syntax (`dsl.parse`), the
semantic checks of Appendix C (same order as `dsl.check`), compilation to a tree (`dsl.compile_query` with the
linker of D63), and relation direction. On an error the LLM gets a fixed message for that error kind (slots copied
mechanically from its own output, from the compiler message, or from `nl2dsl.GLOSSARY`) and writes the query again,
at most `max_retries` times.

Relation direction uses only train: H(r) / T(r) are the node families (build/nodes.tsv) holding >= 1% and >= 20
of the heads / tails of r on train (the D59 (2) rule applied to both ends; counts from
results/rq2/relation_ranges_train.json). Families are propagated up the compiled tree: an entity has its family,
`+r` needs a source family in H(r) and yields T(r), `-r` needs T(r) and yields H(r), an intersection keeps the
families common to its non-negated children (all families if none are common), a union joins them, a negation
yields all families. A projection is flagged when its source families miss the required set but meet the other
end's set (the atom would fit if its arguments were swapped); the first flagged projection in postfix order is
reported. `anchors_only` restricts the check to projections whose source is a named entity (fallback of D67 (3)).

D75 (7) h2, Vietnamese branch only: an optional fifth check (e) after (d), same propagation and same flag rule, with
H(r) / T(r) = the intended domain / range of the ontology specification (`ontology_types.type_ranges`); its message
is MESSAGES["type"]. Without `types` the checker is the D67 one.
"""

from __future__ import annotations

import csv
import json
import pickle
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

from finhrm.queries import dsl
from finhrm.queries.nl2dsl import GLOSSARY

FAMILIES = ("company", "authority", "goods", "place", "event", "sector", "market")
ALL = frozenset(FAMILIES)

# D67 (4): one message per error kind; {} slots are filled mechanically (never written for a question).
MESSAGES = {
    "syntax": "Your query does not follow the query language. Write the corrected query.",
    "answer_quantified": "The answer variable {var} must not be listed after ∃. Write the corrected query.",
    "undeclared": ("Your query uses the variable(s) {vars} without declaring them: every variable other than the "
                   "answer variable must be listed after ∃, as in ?Y . ∃X, Z : ... Write the corrected query."),
    "answer_unbound": "The answer variable {var} must appear in at least one atom without ¬. Write the corrected query.",
    "negation": "Every atom with ¬ must be joined by ∧ to at least one atom without ¬. Write the corrected query.",
    "not_tree": ("Your query is not a tree ({detail}): every variable other than the answer variable must connect the "
                 "answer variable to the entities in double quotes through exactly one chain of atoms, with no cycle "
                 "and no unused variable, and every part joined by ∨ must mention the answer variable. Write the "
                 "corrected query."),
    "unsupported": ("¬ can only be put before an atom whose other argument is an entity in double quotes. Write the "
                    "corrected query."),
    "direction": "The atom {atom} has its two arguments in the wrong order; {rel}(a, b) means: {gloss}. Write the corrected query.",
    # D75 (7) h2
    "type": ("The atom {atom} does not fit the relation: {rel}(a, b) needs a to be {dom} and b to be {rng}. "
             "Write the corrected query."),
}


def ranges_from_counts(js: dict, min_frac: float = 0.01, min_count: int = 20) -> dict[str, tuple[frozenset, frozenset]]:
    """relation -> (H, T): families with share >= min_frac and count >= min_count among heads / tails on train."""
    out = {}
    for rel, v in js.items():
        n = v["n"]

        def adm(c: dict) -> frozenset:
            return frozenset(f for f, k in c.items() if f in ALL and k / n >= min_frac and k >= min_count)

        out[rel] = (adm(v["head_families"]), adm(v["tail_families"]))
        if "tail_allowed" in v and set(v["tail_allowed"]) - {"?"} != set(out[rel][1]):
            raise ValueError(f"{rel}: tail range differs from the stored D59 range")
    return out


def direction_flags(expr: tuple, fam_of: Callable[[int], str], ranges: dict, rels: dsl.Relations,
                    anchors_only: bool = False) -> list[tuple]:
    """Projection nodes of `expr` whose arguments look swapped, in postfix order (see module doc)."""
    flagged: list[tuple] = []

    def go(x: tuple) -> frozenset:
        k = x[0]
        if k == "e":
            f = fam_of(x[1])
            return frozenset({f}) if f in ALL else ALL
        if k == "p":
            src = go(x[2])
            base, plus = rels.split(x[1])
            h, t = ranges[base]
            need, out = (h, t) if plus else (t, h)
            if (not anchors_only or x[2][0] == "e") and not (src & need) and (src & out):
                flagged.append(x)
            return out
        if k == "n":
            go(x[1])
            return ALL
        kids = [go(c) for c in x[1]]
        if k == "i":
            pos = [f for c, f in zip(x[1], kids) if c[0] != "n"]
            inter = frozenset.intersection(*pos) if pos else ALL
            return inter or ALL
        if k == "u":
            return frozenset().union(*kids)
        raise ValueError(f"node {k}")

    go(expr)
    return flagged


@dataclass
class CheckResult:
    ok: bool                       # passes every check
    compiled: bool                 # compiles to a tree (expr is set)
    kind: str | None = None        # error kind (a key of MESSAGES)
    message: str | None = None     # message sent back to the LLM
    expr: tuple | None = None


class DSLChecker:
    def __init__(self, rels: dsl.Relations, link: Callable[[str], int], fam_of: Callable[[int], str], ranges: dict,
                 anchors_only: bool = False, types: dict | None = None, type_words: dict | None = None):
        self.rels, self.link, self.fam_of, self.ranges, self.anchors_only = rels, link, fam_of, ranges, anchors_only
        self.types, self.type_words = types, type_words          # D75 (7) h2

    def _err(self, kind: str, compiled: bool = False, expr=None, **slots) -> CheckResult:
        return CheckResult(False, compiled, kind, MESSAGES[kind].format(**slots), expr)

    def check(self, text: str) -> CheckResult:
        try:
            p = dsl.parse(text, self.rels)
        except Exception:  # noqa: BLE001  (DSLError or anything the tokenizer trips on)
            return self._err("syntax")
        # Appendix C semantics, same order as dsl.check
        used = dsl._vars(p.formula)
        if p.answer in p.exists:
            return self._err("answer_quantified", var=p.answer)
        undeclared = sorted(used - set(p.exists) - {p.answer})
        if undeclared:
            return self._err("undeclared", vars=", ".join(undeclared))
        if p.answer not in dsl._positive_vars(p.formula):
            return self._err("answer_unbound", var=p.answer)
        try:
            dsl._check_negation(p.formula)
        except dsl.DSLError:
            return self._err("negation")
        atoms: dict[int, tuple] = {}
        try:
            expr = dsl.compile_query(p, self.rels, self.link, on_proj=lambda e, a: atoms.__setitem__(id(e), (e, a)))
        except dsl.DSLError as e:
            detail = str(e).split(": ", 1)[-1]
            if e.kind == "not_tree":
                return self._err("not_tree", detail=detail)
            if e.kind == "unsupported":
                return self._err("unsupported")
            return self._err("syntax")
        except Exception:  # noqa: BLE001
            return self._err("syntax")
        flags = direction_flags(expr, self.fam_of, self.ranges, self.rels, self.anchors_only)
        if flags:
            at = atoms[id(flags[0])][1]
            return self._err("direction", compiled=True, expr=expr, atom=dsl.atom_text(at), rel=at.rel,
                             gloss=GLOSSARY[at.rel])
        if self.types is not None:
            tflags = direction_flags(expr, self.fam_of, self.types, self.rels)
            if tflags:
                at = atoms[id(tflags[0])][1]
                dom, rng = self.type_words[at.rel]
                return self._err("type", compiled=True, expr=expr, atom=dsl.atom_text(at), rel=at.rel, dom=dom,
                                 rng=rng)
        return CheckResult(True, True, expr=expr)


@dataclass
class Attempt:
    dsl: str
    result: CheckResult
    resp: dict = field(default_factory=dict)


def choose(attempts: list[Attempt]) -> int:
    """D67 (5): first attempt passing every check; else the last one that compiles; else the last one."""
    for i, a in enumerate(attempts):
        if a.result.ok:
            return i
    comp = [i for i, a in enumerate(attempts) if a.result.compiled]
    return comp[-1] if comp else len(attempts) - 1


def run_loop(ask: Callable[[list[tuple[str, str]]], tuple[str, dict]], checker: DSLChecker,
             max_retries: int = 2) -> tuple[list[Attempt], int]:
    """`ask(history)` sends the prompt with the (previous answer, error message) turns of `history` and returns
    (answer text, raw response). Stops at the first answer passing every check or after max_retries retries."""
    history: list[tuple[str, str]] = []
    attempts: list[Attempt] = []
    for _ in range(max_retries + 1):
        text, resp = ask(list(history))
        res = checker.check(text)
        attempts.append(Attempt(text, res, resp))
        if res.ok:
            break
        history.append((text, res.message))
    return attempts, choose(attempts)


# ---------------------------------------------------------------- loading (finkg env: numpy + rapidfuzz)
def load_families(nodes_tsv: Path) -> dict[str, str]:
    with open(nodes_tsv, encoding="utf-8", newline="") as f:
        return {r["node"]: r["family"] for r in csv.DictReader(f, delimiter="\t")}


def build_checker(kg: Path, ranges_json: Path, anchors_only: bool = False, onto_spec: Path | None = None,
                  onto_skip: frozenset = frozenset()):
    """Checker on FinReflectKG-sub v1 with the D63 linker. Returns (checker, rels, linker, id2ent).
    `onto_spec` (D75 (7) h2): add the ontology type check, minus the relations in `onto_skip`."""
    from finhrm.queries.linker import EntityLinker, load_display

    kg = Path(kg)
    v1 = kg / "v1"
    with open(v1 / "id2ent.pkl", "rb") as f:
        id2ent = pickle.load(f)
    with open(v1 / "rel2id.pkl", "rb") as f:
        rels = dsl.Relations(pickle.load(f))
    tr = np.loadtxt(v1 / "train.txt", dtype=np.int64)
    deg = np.bincount(tr[:, 0], minlength=len(id2ent))
    linker = EntityLinker(id2ent, load_display(kg / "names" / "co_display.tsv"), deg)
    fam = load_families(kg / "build" / "nodes.tsv")
    ranges = ranges_from_counts(json.loads(Path(ranges_json).read_text(encoding="utf-8")))
    missing = set(rels.names) - set(ranges)
    if missing:
        raise ValueError(f"no train range for {sorted(missing)}")
    types = words = None
    if onto_spec is not None:
        from finhrm.queries.ontology_types import type_ranges, type_words

        types, words = type_ranges(Path(onto_spec), frozenset(onto_skip)), type_words(Path(onto_spec))
        if set(rels.names) - set(types):
            raise ValueError(f"no ontology types for {sorted(set(rels.names) - set(types))}")
    checker = DSLChecker(rels, lambda s: linker.link(s).ent, lambda i: fam.get(id2ent[i], "?"), ranges, anchors_only,
                         types, words)
    return checker, rels, linker, id2ent
