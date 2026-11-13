"""Hand-written Horn rules for FinReflectKG-sub, their train statistics, and forward chaining (D58 step 1, RQ2).

A rule derives head(X, Y) from a body path X -> ... -> Y of one or two atoms. An atom is (relation name,
forward); a backward atom uses the edge in the opposite direction (`regulates` read from the regulated
company to the authority). Variables X, M (middle), Y may carry a family guard (node families of
`build/nodes.tsv`: company, authority, goods, place, event, sector, market).

Edges are pandas frames with columns `h`, `r`, `t` (node keys and relation names, forward direction only;
inverse relations are not materialised here). Statistics follow AMIE:
    support      = |body pairs ∩ head pairs|
    std_conf     = support / |body pairs|
    pca_conf     = support / |body pairs whose X has some head-relation edge|
    head_cov     = support / |head pairs|
Pairs with X == Y are dropped. Everything is NumPy/pandas only (env `finkg`).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

Atom = tuple[str, bool]          # (relation, forward)
FAMILIES = ("company", "authority", "goods", "place", "event", "sector", "market")


@dataclass(frozen=True)
class Rule:
    name: str
    head: str
    body: tuple[Atom, ...]
    guards: dict[str, frozenset[str]] = field(default_factory=dict)   # var ("X", "M", "Y") -> families
    rationale: str = ""

    def __post_init__(self) -> None:
        if len(self.body) not in (1, 2):
            raise ValueError(f"{self.name}: body must have 1 or 2 atoms")
        bad = set(self.guards) - {"X", "M", "Y"}
        if bad or ("M" in self.guards and len(self.body) == 1):
            raise ValueError(f"{self.name}: bad guard variables {sorted(self.guards)}")

    def text(self) -> str:
        v = ["X", "M", "Y"] if len(self.body) == 2 else ["X", "Y"]
        atoms = []
        for i, (rel, fwd) in enumerate(self.body):
            a, b = v[i], v[i + 1]
            atoms.append(f"{rel}({a}, {b})" if fwd else f"{rel}({b}, {a})")
        g = "".join(f" [{k} ∈ {{{', '.join(sorted(s))}}}]" for k, s in sorted(self.guards.items()))
        return f"{' ∧ '.join(atoms)} → {self.head}(X, Y){g}"


def _co(*fams: str) -> frozenset[str]:
    return frozenset(fams)


# Candidate rules (finance rationale in `rationale`). Admission into the system is decided on train
# statistics (docs/decisions.md D59), not here.
CANDIDATES: list[Rule] = [
    Rule("partners_sym", "partners_with", (("partners_with", False),),
         {"X": _co("company"), "Y": _co("company")}, "a partnership is reported by both sides"),
    Rule("competes_sym", "competes_with", (("competes_with", False),),
         {"X": _co("company"), "Y": _co("company")}, "competition is symmetric"),
    Rule("regulated_subject", "subject_to", (("regulates", False),),
         {"X": _co("company"), "Y": _co("authority")}, "a regulated company is subject to its regulator"),
    Rule("subject_regulates", "regulates", (("subject_to", False),),
         {"X": _co("authority"), "Y": _co("company")}, "converse of the previous rule"),
    Rule("impacted_impacts", "impacts", (("impacted_by", False),),
         {"X": _co("event"), "Y": _co("company")}, "converse of impacted_by"),
    Rule("acquire_stake", "has_stake_in", (("acquires", True),),
         {"X": _co("company"), "Y": _co("company")}, "an acquisition gives an ownership stake"),
    Rule("invest_stake", "has_stake_in", (("invests_in", True),),
         {"X": _co("company"), "Y": _co("company")}, "an equity investment gives a stake"),
    Rule("stake_transitive", "has_stake_in", (("has_stake_in", True), ("has_stake_in", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("company")},
         "indirect stake through a held company (existence, not the ratio; CLAUDE.md section 8)"),
    Rule("acquire_product", "produces", (("acquires", True), ("produces", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("goods")},
         "the acquirer's product line includes the target's products"),
    Rule("acquire_region", "operates_in", (("acquires", True), ("operates_in", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("place", "sector")},
         "the acquirer operates where the target operates"),
    Rule("stake_region", "operates_in", (("has_stake_in", True), ("operates_in", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("place", "sector")},
         "exposure through a held company (weaker: a stake is not control)"),
    Rule("shortage_impact", "impacted_by", (("depends_on", True), ("causes_shortage_of", False)),
         {"X": _co("company"), "M": _co("goods"), "Y": _co("event", "company", "authority")},
         "supply risk: an event causing a shortage of an input impacts the dependent company"),
    Rule("supplier_dependence", "depends_on", (("depends_on", True), ("supplies", False)),
         {"X": _co("company"), "M": _co("goods"), "Y": _co("company")},
         "a company depending on an input depends on that input's supplier (weak: other suppliers exist)"),
    Rule("competitor_product", "produces", (("competes_with", True), ("produces", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("goods")},
         "competitors tend to produce the same products (weak)"),
    Rule("partner_region", "operates_in", (("partners_with", True), ("operates_in", True)),
         {"X": _co("company"), "M": _co("company"), "Y": _co("place")},
         "partnerships are often regional (weak, expected to fail)"),
]


# ----------------------------------------------------------------------------------------------
def _check(edges: pd.DataFrame) -> None:
    missing = {"h", "r", "t"} - set(edges.columns)
    if missing:
        raise ValueError(f"edges need columns h, r, t; missing {sorted(missing)}")


def atom_pairs(edges: pd.DataFrame, atom: Atom, a: str, b: str) -> pd.DataFrame:
    rel, fwd = atom
    d = edges.loc[edges["r"] == rel, ["h", "t"]]
    return d.rename(columns={"h": a, "t": b}) if fwd else d.rename(columns={"t": a, "h": b})


def body_pairs(edges: pd.DataFrame, rule: Rule, families: pd.Series | None = None) -> pd.DataFrame:
    """Frame with columns X, Y (and M for length-2 bodies; one row per grounding), X != Y, guards applied."""
    _check(edges)
    if len(rule.body) == 1:
        f = atom_pairs(edges, rule.body[0], "X", "Y")
    else:
        f = atom_pairs(edges, rule.body[0], "X", "M").merge(atom_pairs(edges, rule.body[1], "M", "Y"), on="M")
    f = f[f["X"] != f["Y"]]
    if families is not None:
        for var, fams in rule.guards.items():
            f = f[f[var].map(families).isin(fams)]
    return f.reset_index(drop=True)


def rule_stats(edges: pd.DataFrame, rule: Rule, families: pd.Series | None = None,
               filers: set[str] | None = None) -> dict:
    """AMIE statistics on `edges`. With `filers` (node keys of companies whose own filings were extracted),
    also the standard confidence on body pairs where X and Y are both filers: in a filer-centric KG the
    head edge can only have been extracted when its subject is a filer, so this is the fair estimate for
    rules whose head subject is a company."""
    body = body_pairs(edges, rule, families)[["X", "Y"]].drop_duplicates()
    head = edges.loc[edges["r"] == rule.head, ["h", "t"]].rename(columns={"h": "X", "t": "Y"}).drop_duplicates()
    head = head[head["X"] != head["Y"]]                      # self-loops can never be derived (X != Y)
    hit = body.merge(head, on=["X", "Y"])
    support, n_body, n_head = len(hit), len(body), len(head)
    has_head = body["X"].isin(head["X"])
    out = {"rule": rule.name, "text": rule.text(), "head": rule.head, "support": support, "body_pairs": n_body,
           "head_pairs": n_head, "std_conf": support / n_body if n_body else 0.0,
           "pca_conf": support / int(has_head.sum()) if has_head.any() else 0.0,
           "head_cov": support / n_head if n_head else 0.0, "new_pairs": n_body - support}
    if filers is not None:
        both = body[body["X"].isin(filers) & body["Y"].isin(filers)]
        hit_f = both.merge(head, on=["X", "Y"])
        out |= {"body_pairs_filers": len(both), "support_filers": len(hit_f),
                "std_conf_filers": len(hit_f) / len(both) if len(both) else 0.0}
    return out


def closure(edges: pd.DataFrame, rules: list[Rule], families: pd.Series | None = None,
            max_rounds: int = 5) -> pd.DataFrame:
    """Forward chaining to saturation (or max_rounds). Returns the derived edges only, columns
    h, r, t, rule, round, via (middle node or '' for length-1 bodies); a pair derived by several
    groundings keeps the first one. Derived edges feed later rounds."""
    _check(edges)
    cur = edges[["h", "r", "t"]].drop_duplicates()
    out: list[pd.DataFrame] = []
    for rnd in range(1, max_rounds + 1):
        new_frames = []
        for rule in rules:
            b = body_pairs(cur, rule, families)
            if b.empty:
                continue
            b = b.drop_duplicates(subset=["X", "Y"])
            have = cur.loc[cur["r"] == rule.head, ["h", "t"]].rename(columns={"h": "X", "t": "Y"})
            b = b.merge(have, on=["X", "Y"], how="left", indicator=True)
            b = b[b["_merge"] == "left_only"]
            if b.empty:
                continue
            d = pd.DataFrame({"h": b["X"].values, "r": rule.head, "t": b["Y"].values, "rule": rule.name,
                              "round": rnd, "via": b["M"].values if "M" in b.columns else ""})
            new_frames.append(d)
        if not new_frames:
            break
        new = pd.concat(new_frames).drop_duplicates(subset=["h", "r", "t"])
        out.append(new)
        cur = pd.concat([cur, new[["h", "r", "t"]]]).drop_duplicates()
    if not out:
        return pd.DataFrame(columns=["h", "r", "t", "rule", "round", "via"])
    return pd.concat(out).reset_index(drop=True)


def relation_ranges(edges: pd.DataFrame, families: pd.Series, min_frac: float = 0.01,
                    min_count: int = 20) -> dict[str, dict]:
    """Per relation: family distribution of heads and tails and the admitted tail families (share >= min_frac
    and count >= min_count). An answer whose family is outside the admitted tail families of the query's last
    relation violates the relation's range (consistency metric, D58 step 1)."""
    _check(edges)
    out: dict[str, dict] = {}
    hf, tf = edges["h"].map(families).fillna("?"), edges["t"].map(families).fillna("?")
    for rel, idx in edges.groupby("r").groups.items():
        n = len(idx)
        heads = hf.loc[idx].value_counts()
        tails = tf.loc[idx].value_counts()
        allowed = sorted(f for f, c in tails.items() if c / n >= min_frac and c >= min_count)
        out[str(rel)] = {"n": int(n), "head_families": {str(k): int(v) for k, v in heads.items()},
                         "tail_families": {str(k): int(v) for k, v in tails.items()}, "tail_allowed": allowed,
                         "tail_allowed_share": float(sum(tails.get(f, 0) for f in allowed) / n)}
    return out
