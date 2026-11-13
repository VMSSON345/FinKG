"""Argument types of the 17 v1 relations from the ontology specification (D75 (7)).

Source: `domain` / `range` of configs/data/finreflectkg_sub_ontology.yaml (intended types by meaning, D73 note
"hoàn thiện ontology"); the file is only read. Used by
  (h1) `type_block`: the "Argument types" lines added to the question-parser prompt of the +ont configuration;
  (h2) `type_ranges`: (H, T) node-family sets in the format of `checker.ranges_from_counts`, for the type check.
Fixed wording (D75 (7)): org -> "a company", agent -> "a company or an authority", authority -> "an authority",
place -> "a place", goods -> "a product or service", event -> "an event", market -> "a market", sector -> "a sector",
"*" -> "anything"; several entries joined with " or ". Node families are those of build/nodes.tsv used by the
checker (filers `co:` are in family company).
"""

from __future__ import annotations

from pathlib import Path

import yaml

SPEC = Path("configs/data/finreflectkg_sub_ontology.yaml")
CHECKER_FAMILIES = ("company", "authority", "goods", "place", "event", "sector", "market")
WORDS = {"org": "a company", "agent": "a company or an authority", "authority": "an authority", "place": "a place",
         "goods": "a product or service", "event": "an event", "market": "a market", "sector": "a sector",
         "*": "anything"}
FAMILY_SETS = {"org": {"company"}, "agent": {"company", "authority"}, "filer": {"company"}, "company": {"company"},
               "authority": {"authority"}, "place": {"place"}, "goods": {"goods"}, "event": {"event"},
               "market": {"market"}, "sector": {"sector"}}


def load_v1(spec: Path = SPEC) -> dict[str, tuple[list[str], list[str]]]:
    """relation -> (domain entries, range entries) for the relations of layer v1, in file order."""
    y = yaml.safe_load(Path(spec).read_text(encoding="utf-8"))
    return {r: (list(v["domain"]), list(v["range"])) for r, v in y["relations"].items() if v["layer"] == "v1"}


def words(entries: list[str]) -> str:
    return " or ".join(WORDS[e] for e in entries)


def type_block(relations: list[str], spec: Path = SPEC) -> str:
    """(h1) prompt block, one line per relation in the order of `relations` (the GLOSSARY order)."""
    t = load_v1(spec)
    lines = [f"  {r}(a, b): a is {words(t[r][0])}; b is {words(t[r][1])}" for r in relations]
    return "Argument types, relation(a, b):\n" + "\n".join(lines)


def _fams(entries: list[str]) -> frozenset:
    if "*" in entries:
        return frozenset(CHECKER_FAMILIES)
    out: set[str] = set()
    for e in entries:
        out |= FAMILY_SETS[e]
    return frozenset(out)


def type_ranges(spec: Path = SPEC, skip: frozenset = frozenset()) -> dict[str, tuple[frozenset, frozenset]]:
    """(h2) relation -> (H, T) family sets; relations in `skip` get (all, all), i.e. are never flagged."""
    every = frozenset(CHECKER_FAMILIES)
    return {r: ((every, every) if r in skip else (_fams(d), _fams(g))) for r, (d, g) in load_v1(spec).items()}


def type_words(spec: Path = SPEC) -> dict[str, tuple[str, str]]:
    """relation -> (domain words, range words) for the (h2) message."""
    return {r: (words(d), words(g)) for r, (d, g) in load_v1(spec).items()}
