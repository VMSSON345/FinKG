"""Helpers for reading and normalising FinReflectKG (HF domyn/FinReflectKG) lazily with DuckDB.

The parquet has 17.5M rows and a heavy `chunk_text` column, so everything here works on DuckDB
views/tables and only pulls small aggregates into Python. Findings that motivate the helpers
(docs/finreflectkg_sub.md):
  * `relationship` is free text after lemmatisation: 28k distinct values; canonical names appear
    in lemma form ("supply", "produce", "face", "have_stake_in"), so we map them back.
  * lemmatisation also corrupted some filer tickers in `entity` ("ms" -> "m", "are" -> "be"),
    so the filer (ORG head) is taken from the `ticker` column instead.
  * many COMP entities are placeholders invented by the extractor ("abc corp", "supplier x",
    "techco") that never occur in the source chunk; `grounded` flags whether the name occurs.
"""

from __future__ import annotations

import re

# The 29 relation types of the FinReflectKG schema (dataset card), lower-cased.
CANONICAL_RELATIONS = [
    "has_stake_in", "announces", "operates_in", "introduces", "produces", "regulates",
    "involved_in", "impacted_by", "impacts", "positively_impacts", "negatively_impacts",
    "related_to", "member_of", "invests_in", "increases", "decreases", "depends_on",
    "causes_shortage_of", "affects_stock", "stock_decline_due_to", "stock_rise_due_to",
    "market_reacts_to", "discloses", "faces", "guides_on", "complies_with", "subject_to",
    "supplies", "partners_with",
]

# The 24 entity types of the schema.
CANONICAL_TYPES = [
    "ORG", "ORG_GOV", "ORG_REG", "GPE", "PERSON", "COMP", "PRODUCT", "EVENT", "SECTOR",
    "ECON_IND", "FIN_INST", "FIN_MARKET", "CONCEPT", "RAW_MATERIAL", "LOGISTICS",
    "ACCOUNTING_POLICY", "RISK_FACTOR", "LITIGATION", "SEGMENT", "FIN_METRIC", "ESG_TOPIC",
    "MACRO_CONDITION", "REGULATORY_REQUIREMENT", "COMMENTARY",
]

# Off-schema relations that are frequent and structural; reported separately, never silently merged.
EXTRA_STRUCTURAL_RELATIONS = ["competes_with", "acquires"]

# Filter fixed in docs/decisions.md D8 (2026-11-03).
D8_RELATIONS = [
    "has_stake_in", "supplies", "depends_on", "partners_with", "invests_in", "produces",
    "operates_in", "member_of", "regulates", "involved_in", "impacted_by", "causes_shortage_of",
    "introduces", "subject_to", "impacts", "announces", "competes_with", "acquires",
]
D8_TYPES = [
    "ORG", "COMP", "ORG_GOV", "ORG_REG", "GPE", "PRODUCT", "SECTOR", "RAW_MATERIAL", "EVENT",
    "FIN_MARKET", "LOGISTICS",
]


def _first_token_variants(tok: str) -> set[str]:
    out = {tok}
    if tok == "has":
        out.add("have")
    if tok.endswith("ies"):
        out.add(tok[:-3] + "y")
    if tok.endswith("es"):
        out.add(tok[:-2])
    if tok.endswith("s"):
        out.add(tok[:-1])
    return out


def relation_alias_map() -> dict[str, str]:
    """Map lemma variants of canonical relation names to the canonical name."""
    m: dict[str, str] = {}
    for c in CANONICAL_RELATIONS + EXTRA_STRUCTURAL_RELATIONS:
        head, _, rest = c.partition("_")
        for v in _first_token_variants(head):
            m[v + ("_" + rest if rest else "")] = c
    # "competes_with" also appears as "compete_with"; "acquires" as "acquire"
    return m


LEGAL_SUFFIX = re.compile(
    r"\b(incorporated|inc|corporation|corp|company|co|limited|ltd|llc|l\.l\.c|plc|n\.a|na|lp|l\.p|"
    r"sa|s\.a|ag|nv|n\.v|se|holdings?|group|the)\b"
)


def company_key(name: str) -> str:
    """Normalisation key for company names: lower, drop punctuation and legal suffixes."""
    s = name.lower().replace("&", " and ")
    s = re.sub(r"[^\w\s.]", " ", s)
    s = LEGAL_SUFFIX.sub(" ", s)
    s = re.sub(r"[.\s]+", " ", s).strip()
    return s


# Generic nouns the extractor used as company names. Matched on the whole (lower-cased) name,
# optionally followed by a single letter/number placeholder ("supplier a", "customer 1").
_GENERIC = (
    r"(key |major |significant |large |primary |certain |other |our |the |strategic |"
    r"third[- ]party |external |independent |global |leading |unaffiliated |sole |single )*"
    r"(supplier|vendor|customer|client|partner|competitor|distributor|service provider|provider|"
    r"counterpart(y|ies)|bank|lender|financial institution|insurance company|insurer|subsidiary|"
    r"joint venture|acquisition|company|entity|manufacturer|contractor|third party|affiliate|"
    r"licensee|licensor|reseller|retailer|wholesaler|carrier|operator|government|agency|"
    r"cloud provider|technology company|investor|purchaser|buyer|seller|tenant|landlord)s?"
)
GENERIC_NAME = re.compile(rf"^{_GENERIC}( [a-z]| [0-9]+| [ivx]+)?$")
PLACEHOLDER_NAME = re.compile(r"^(abc|xyz|acme|techco|fooco)\b|^company [a-z]$")


def is_generic_name(name: str) -> bool:
    n = name.strip().lower()
    return bool(GENERIC_NAME.match(n) or PLACEHOLDER_NAME.match(n))
