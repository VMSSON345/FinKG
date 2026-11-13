"""English question templates for FinLogicQA part (a) (D63 (3)): one question per query, built from the
expression tree of `finhrm.queries.dsl`. Written before the valid sample was drawn; independent of the data.

Every oriented relation has a noun phrase for its answer set with `{x}` for the source set: `+r` reads r(x, ·),
`-r` reads r(·, x). Chains nest the phrases ("the suppliers of the competitors of Apple Inc."), intersections
join them with "and also", unions with "or". The wording is deliberately mechanical; natural paraphrases are the
user-written part (c).
"""

from __future__ import annotations

from typing import Callable

# (+r phrase, -r phrase); {x} = the source entity or set
PHRASES: dict[str, tuple[str, str]] = {
    "acquires": ("entities acquired by {x}", "entities that acquired {x}"),
    "announces": ("things announced by {x}", "entities that announced {x}"),
    "causes_shortage_of": ("things whose shortage is caused by {x}", "entities that cause a shortage of {x}"),
    "competes_with": ("entities that {x} competes with", "entities that compete with {x}"),
    "depends_on": ("things that {x} depends on", "entities that depend on {x}"),
    "has_stake_in": ("entities in which {x} has a stake", "entities that have a stake in {x}"),
    "impacted_by": ("things by which {x} is impacted", "entities impacted by {x}"),
    "impacts": ("things impacted by {x}", "entities that impact {x}"),
    "invests_in": ("things that {x} invests in", "entities that invest in {x}"),
    "involved_in": ("things that {x} is involved in", "entities involved in {x}"),
    "member_of": ("groups that {x} is a member of", "members of {x}"),
    "operates_in": ("places or markets where {x} operates", "entities that operate in {x}"),
    "partners_with": ("entities that {x} partners with", "entities that partner with {x}"),
    "produces": ("things produced by {x}", "entities that produce {x}"),
    "regulates": ("entities regulated by {x}", "entities that regulate {x}"),
    "subject_to": ("things that {x} is subject to", "entities that are subject to {x}"),
    "supplies": ("things supplied by {x}", "entities that supply {x}"),
}


def noun_phrase(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    """Noun phrase for the answer set of expression `x` (see finhrm.queries.dsl)."""
    k = x[0]
    if k == "p":
        base, plus = split(x[1])
        child = x[2]
        src = name(child[1]) if child[0] == "e" else "the " + noun_phrase(child, split, name)
        return PHRASES[base][0 if plus else 1].format(x=src)
    if k == "i":
        parts = [noun_phrase(c, split, name) for c in x[1]]
        return "entities that are " + " and also ".join(f"among the {p}" for p in parts)
    if k == "u":
        parts = [noun_phrase(c, split, name) for c in x[1]]
        return "entities that are " + " or ".join(f"among the {p}" for p in parts)
    if k == "n":
        return "entities that are not among the " + noun_phrase(x[1], split, name)
    raise ValueError(f"no phrase for node {k}")


def question(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    return f"What are the {noun_phrase(x, split, name)}?"
