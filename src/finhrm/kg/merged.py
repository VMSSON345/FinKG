"""D91: merged graph G+ for the symbolic tier, with the merge axioms read from the ontology spec.

Levels: `G` (no merge), `M1` (converse pair regulates / subject_to + the relations the spec marks `symmetric_meaning`),
`M2` (M1 + the pair impacts / impacted_by, merged by the meaning of the names only). The axioms live in
`configs/data/finreflectkg_sub_ontology.yaml`: `characteristics: [symmetric_meaning]`, `inverse_of` (M1 and M2),
`inverse_of_m2` (M2 only), `inverse_canonical: true` (the pair member that the other one is rewritten with). Nothing
about relation names is hard-coded here. The graph construction is the one of scripts/d85_merged_graph.py (D85).

Even relation id = "+r", odd id r + 1 = "-r" (reverse direction).
"""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import yaml

from finhrm.kg import rules as R
from finhrm.queries import dsl
from finhrm.queries.sampler import Graph, execute

LEVELS = ("G", "M1", "M2")
SPEC = Path("configs/data/finreflectkg_sub_ontology.yaml")
KG = Path("data/finreflectkg_sub")
MAX_ROUNDS = 5


class Axioms(tuple):
    """(converse table, symmetric relation set) as `load_axioms` returns them; `.canonical` = the relations of the
    spec marked `inverse_canonical` whose pair is merged at this level."""

    def __new__(cls, converse: dict, symmetric: set, canonical: set):
        self = super().__new__(cls, (converse, symmetric))
        self.canonical = canonical
        return self

    @property
    def converse(self) -> dict:
        return self[0]

    @property
    def symmetric(self) -> set:
        return self[1]


def load_axioms(spec_path: Path | str, level: str) -> Axioms:
    if level not in LEVELS:
        raise ValueError(f"level {level!r} not in {LEVELS}")
    if level == "G":
        return Axioms({}, set(), set())
    spec = yaml.safe_load(Path(spec_path).read_text(encoding="utf-8"))
    converse: dict[str, str] = {}
    symmetric: set[str] = set()
    for name, r in spec["relations"].items():
        if "symmetric_meaning" in r.get("characteristics", []):
            symmetric.add(name)
        if "inverse_of" in r:
            converse[name] = r["inverse_of"]
        if level == "M2" and "inverse_of_m2" in r:
            converse[name] = r["inverse_of_m2"]
    canonical = {n for n, r in spec["relations"].items() if r.get("inverse_canonical") and n in converse}
    for a, b in converse.items():                       # every merged pair has one canonical member
        assert converse.get(b) == a and (a in canonical) != (b in canonical), (a, b)
    return Axioms(converse, symmetric, canonical)


# ---------------------------------------------------------------- graph construction (as in scripts/d85_merged_graph.py)
def merge_edges(ids: np.ndarray, rel2id: dict, converse: dict, symmetric: set) -> np.ndarray:
    """Id edges (both directions present) plus the converse / symmetric counterparts, both directions, deduplicated.
    For a forward edge (h, +r, t): converse adds (t, +c(r), h) and (h, -c(r), t); symmetric adds (t, +r, h) and
    (h, -r, t)."""
    id2rel = {int(v): k for k, v in rel2id.items()}
    fwd = ids[ids[:, 1] % 2 == 0]
    extra = [ids]
    for h, r, t in fwd.tolist():
        base = id2rel[r][1:]
        if base in converse:
            c = int(rel2id["+" + converse[base]])
            extra.append(np.array([[t, c, h], [h, c + 1, t]], dtype=np.int64))
        if base in symmetric:
            extra.append(np.array([[t, r, h], [h, r + 1, t]], dtype=np.int64))
    return np.unique(np.concatenate(extra), axis=0)


def named_forward(ids: np.ndarray, id2ent: dict, rel2id: dict) -> pd.DataFrame:
    id2rel = {int(v): k for k, v in rel2id.items()}
    fwd = ids[ids[:, 1] % 2 == 0]
    return pd.DataFrame({"h": [id2ent[int(x)] for x in fwd[:, 0]], "r": [id2rel[int(x)][1:] for x in fwd[:, 1]],
                         "t": [id2ent[int(x)] for x in fwd[:, 2]]})


def with_derived(ids: np.ndarray, derived: pd.DataFrame, ent2id: dict, rel2id: dict) -> np.ndarray:
    if not len(derived):
        return ids
    dh = derived["h"].map(ent2id).to_numpy(dtype=np.int64)
    dt = derived["t"].map(ent2id).to_numpy(dtype=np.int64)
    dr = derived["r"].map(lambda x: rel2id["+" + x]).to_numpy(dtype=np.int64)
    both = np.concatenate([np.stack([dh, dr, dt], 1), np.stack([dt, dr + 1, dh], 1)])
    return np.unique(np.concatenate([ids, both]), axis=0)


def make_graph(ids: np.ndarray, n: int, n_rel: int) -> Graph:
    return Graph(n, ids[:, 0].astype(np.int64), ids[:, 1].astype(np.int64), ids[:, 2].astype(np.int64), n_rel)


# ---------------------------------------------------------------- expressions
def canonical_rid(rid: int, axioms: Axioms, rel2id: dict) -> int:
    """Oriented relation id -> id of its canonical form at this level (converse pair: the non-canonical member
    becomes the canonical one with the opposite direction; symmetric relation: `-r` becomes `+r`)."""
    id2rel = {int(v): k for k, v in rel2id.items()}
    name = id2rel[int(rid)]
    sign, base = name[0], name[1:]
    if base in axioms.converse and base not in axioms.canonical:
        return int(rel2id[("-" if sign == "+" else "+") + axioms.converse[base]])
    if base in axioms.symmetric and sign == "-":
        return int(rel2id["+" + base])
    return int(rid)


def canonical_merged(expr: tuple, axioms: Axioms, rel2id: dict) -> tuple:
    """`dsl.canonical` after rewriting every projection with `canonical_rid` (negation and intersections included)."""
    cache: dict[int, int] = {}

    def rid_of(r: int) -> int:
        if r not in cache:
            cache[r] = canonical_rid(r, axioms, rel2id)
        return cache[r]

    def walk(x: tuple) -> tuple:
        k = x[0]
        if k == "e":
            return x
        if k == "p":
            return ("p", rid_of(int(x[1])), walk(x[2]))
        if k == "n":
            return ("n", walk(x[1]))
        return (k, tuple(walk(c) for c in x[1]))

    return dsl.canonical(walk(expr))


# ---------------------------------------------------------------- data and tier-1 graph
@dataclass
class KGData:
    id2ent: dict
    ent2id: dict
    rel2id: dict
    train: np.ndarray
    valid: np.ndarray
    fam: pd.Series
    n: int
    n_rel: int
    kg: Path


@lru_cache(maxsize=None)
def load_data(kg: str = str(KG)) -> KGData:
    kgp = Path(kg)
    v1 = kgp / "v1"

    def pk(name: str):
        with open(v1 / name, "rb") as f:
            return pickle.load(f)

    id2ent, ent2id, rel2id = pk("id2ent.pkl"), pk("ent2id.pkl"), pk("rel2id.pkl")
    fam = pd.read_csv(kgp / "build" / "nodes.tsv", sep="\t", dtype=str).set_index("node")["family"]
    return KGData(id2ent, ent2id, rel2id, np.loadtxt(v1 / "train.txt", dtype=np.int64),
                  np.loadtxt(v1 / "valid.txt", dtype=np.int64), fam, len(id2ent), len(rel2id), kgp)


def _rules(names: Iterable[str]) -> list[R.Rule]:
    by_name = {r.name: r for r in R.CANDIDATES}
    return [by_name[x] for x in names]


def _merged_train(level: str, kg: str, spec: str) -> tuple[KGData, Axioms, np.ndarray]:
    d = load_data(kg)
    ax = load_axioms(spec, level)
    return d, ax, merge_edges(d.train, d.rel2id, ax.converse, ax.symmetric)


@lru_cache(maxsize=None)
def _tier1_graph(level: str, rules: tuple[str, ...], kg: str, spec: str) -> Graph:
    d, ax, tr = _merged_train(level, kg, spec)
    derived = R.closure(named_forward(tr, d.id2ent, d.rel2id), _rules(rules), d.fam, max_rounds=MAX_ROUNDS)
    return make_graph(with_derived(tr, derived, d.ent2id, d.rel2id), d.n, d.n_rel)


def tier1_graph(level: str, rules: Iterable[str] = (), kg: str | Path = KG, spec: str | Path = SPEC) -> Graph:
    """G+(train) of this level plus the closure of the named rules (of `finhrm.kg.rules.CANDIDATES`) recomputed on
    G+(train): the graph the symbolic tier executes on."""
    return _tier1_graph(level, tuple(rules), str(kg), str(spec))


def closure_size(level: str, rules: Iterable[str], kg: str | Path = KG, spec: str | Path = SPEC) -> int:
    d, ax, tr = _merged_train(level, str(kg), str(spec))
    return len(R.closure(named_forward(tr, d.id2ent, d.rel2id), _rules(rules), d.fam, max_rounds=MAX_ROUNDS))


@lru_cache(maxsize=None)
def _gold_graphs(level: str, kg: str, spec: str) -> tuple[Graph, Graph]:
    d, ax, tr = _merged_train(level, kg, spec)
    va = merge_edges(d.valid, d.rel2id, ax.converse, ax.symmetric)
    return make_graph(tr, d.n, d.n_rel), make_graph(np.unique(np.concatenate([tr, va]), axis=0), d.n, d.n_rel)


def gold_sets(level: str, queries: Iterable[tuple], kg: str | Path = KG,
              spec: str | Path = SPEC) -> dict[tuple, tuple[set, set]]:
    """{nested query: (easy, hard)} recomputed on G+ of this level (BetaE definition: easy = answers on
    G+(train), hard = answers on G+(train ∪ valid) not in easy); gold = easy ∪ hard."""
    g_tr, g_tv = _gold_graphs(level, str(kg), str(spec))
    out = {}
    for q in queries:
        a_tr, a_tv = set(execute(q, g_tr).tolist()), set(execute(q, g_tv).tolist())
        out[q] = (a_tr, a_tv - a_tr)
    return out
