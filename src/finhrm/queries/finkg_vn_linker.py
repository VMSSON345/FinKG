"""Entity linking for the FinKG-VN question parser (D93 (ho)): surface string -> node of the QA graph.

Name table: the `name` of every node; for `co` nodes also the ticker, the official name of the two exchanges
(`data/finkg_vn/v1/alias/official_names.tsv`) and the forms of both names with the legal-form phrases of `LEGAL_FORMS`
removed from the start or the end (repeatedly at the start; never an alias shorter than 3 characters); provinces also
"tỉnh X", "thành phố X", "TP. X", "TP X" (and the usual spellings of Ho Chi Minh City); exchanges also the full
names; audit firms also the name without a trailing "Việt Nam"; HNX sectors also "<name> (HNX)".

Matching (no rejection threshold, D86): (1) equal to an alias after normalisation (NFC, lower case, single spaces,
trimmed); (2) equal after removing Vietnamese diacritics on both sides; (3) rapidfuzz WRatio over every normalised
alias, best score. Several nodes with the same alias: the node with the higher degree on the QA graph, then the smaller
node id. The interface follows `finhrm.queries.linker.EntityLinker` (`link`, `candidates`); `link(s).ent` is the node
index in the order of `nodes.tsv`.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from rapidfuzz import fuzz, process

LEGAL_FORMS = ("Công ty Cổ phần", "Công ty CP", "CTCP", "Công ty TNHH Một thành viên", "Công ty TNHH MTV",
               "Công ty TNHH", "Tổng Công ty Cổ phần", "Tổng Công ty", "Ngân hàng Thương mại Cổ phần",
               "Ngân hàng TMCP", "Tập đoàn")
DASH_SUFFIXES = ("- CTCP", "- Công ty Cổ phần")
MIN_ALIAS = 3
HCM_EXTRA = ("TP.HCM", "TPHCM", "HCM", "Sài Gòn")
EXCHANGE_EXTRA = {
    "HOSE": ("Sở Giao dịch Chứng khoán Thành phố Hồ Chí Minh", "Sở Giao dịch Chứng khoán TP. Hồ Chí Minh", "HSX"),
    "HNX": ("Sở Giao dịch Chứng khoán Hà Nội",),
}


def norm(s: str) -> str:
    """NFC, lower case, single spaces, trimmed."""
    return " ".join(unicodedata.normalize("NFC", s).lower().split())


def noaccent(s: str) -> str:
    """Remove Vietnamese diacritics (and map đ to d) from an already normalised string."""
    d = unicodedata.normalize("NFD", s)
    return "".join(c for c in d if unicodedata.category(c) != "Mn").replace("đ", "d")


_FORMS = sorted((norm(f) for f in LEGAL_FORMS), key=len, reverse=True)
_DASH = sorted((norm(f) for f in DASH_SUFFIXES), key=len, reverse=True)


def _strip_head(s: str) -> str:
    changed = True
    while changed:
        changed = False
        for f in _FORMS:
            if s.startswith(f + " "):
                s = s[len(f) + 1:].lstrip()
                changed = True
                break
    return s


def _strip_tail(s: str) -> str:
    changed = True
    while changed:
        changed = False
        for d in _DASH:
            if s.endswith(d) and len(s) > len(d):
                s = s[: -len(d)].rstrip()
                changed = True
                break
        else:
            for f in _FORMS:
                if s.endswith(" " + f):
                    s = s[: -len(f) - 1].rstrip()
                    changed = True
                    break
    return s


def legal_form_variants(name: str) -> list[str]:
    """Forms of a company name without legal-form phrases at the start, at the end, and at both (normalised)."""
    n = norm(name)
    head = _strip_head(n)
    tail = _strip_tail(n)
    both = _strip_tail(head)
    out: list[str] = []
    for v in (head, tail, both):
        if v and v != n and len(v) >= MIN_ALIAS and v not in out:
            out.append(v)
    return out


@dataclass(frozen=True)
class VNLink:
    ent: int
    score: float
    alias: str
    kind: str          # exact | noaccent | fuzzy


class VNEntityLinker:
    def __init__(self, ids: list[str], types: list[str], names: list[str], tickers: list[str], degree,
                 official: dict[str, str] | None = None):
        official = official or {}
        pairs: list[tuple[str, int]] = []                      # (alias as written, node index)
        for i, (nid, typ, name, ticker) in enumerate(zip(ids, types, names, tickers)):
            als = [name]
            if typ == "co":
                tk = ticker or nid.split(":", 1)[1]
                als.append(tk)
                if tk in official:
                    als.append(official[tk])
                for base in (name, official.get(tk)):
                    if base:
                        als += legal_form_variants(base)
            elif typ == "province":
                for pre in ("tỉnh ", "thành phố ", "TP. ", "TP "):
                    als.append(pre + name)
                if norm(name) in ("hồ chí minh", "ho chi minh"):
                    als += list(HCM_EXTRA)
            elif typ == "exchange":
                als += list(EXCHANGE_EXTRA.get(name.upper(), ()))
            elif typ == "auditor":
                if norm(name).endswith(" việt nam") and len(norm(name)) - len(" việt nam") >= MIN_ALIAS:
                    als.append(name[: -len(" Việt Nam")].rstrip())
            elif typ == "sector" and nid.startswith("sector:HNX:"):
                als.append(f"{name} (HNX)")
            for a in als:
                if a and a.strip():
                    pairs.append((a, i))
        self.ids = ids
        self.degree = [int(d) for d in degree]
        # priority: higher degree first, then smaller node id; first alias of a normalised form wins
        pairs.sort(key=lambda p: (-self.degree[p[1]], ids[p[1]], p[0]))
        self.exact: dict[str, int] = {}
        self.exact_raw: dict[str, str] = {}
        self.noacc: dict[str, int] = {}
        self.noacc_raw: dict[str, str] = {}
        self.names: list[str] = []
        self.raw: list[str] = []
        self.owner: list[int] = []
        seen: set[tuple[str, int]] = set()
        for raw, i in pairs:
            n = norm(raw)
            if (n, i) in seen:
                continue
            seen.add((n, i))
            self.names.append(n)
            self.raw.append(raw)
            self.owner.append(i)
            self.exact.setdefault(n, i)
            self.exact_raw.setdefault(n, raw)
            na = noaccent(n)
            self.noacc.setdefault(na, i)
            self.noacc_raw.setdefault(na, raw)

    @classmethod
    def from_kg(cls, kg, official_tsv: Path | None = None) -> "VNEntityLinker":
        """`kg`: `finhrm.queries.finkg_vn_qa.KG`."""
        official = load_official(official_tsv) if official_tsv is not None else {}
        return cls(kg.ids, [r["type"] for r in kg.rows], [r["name"] for r in kg.rows],
                   [r.get("ticker") or "" for r in kg.rows], kg.degree, official)

    def _exact_or_noaccent(self, s: str) -> VNLink | None:
        q = norm(s)
        if q in self.exact:
            return VNLink(self.exact[q], 100.0, self.exact_raw[q], "exact")
        qa = noaccent(q)
        if qa in self.noacc:
            return VNLink(self.noacc[qa], 100.0, self.noacc_raw[qa], "noaccent")
        return None

    def link(self, s: str) -> VNLink:
        hit = self._exact_or_noaccent(s)
        if hit is not None:
            return hit
        _name, score, k = process.extractOne(norm(s), self.names, scorer=fuzz.WRatio, processor=None)
        return VNLink(self.owner[k], float(score), self.raw[k], "fuzzy")

    def candidates(self, s: str, k: int = 3) -> list[VNLink]:
        """An exact or diacritic-free match alone; otherwise the k distinct nodes with the best WRatio."""
        hit = self._exact_or_noaccent(s)
        if hit is not None:
            return [hit]
        q = norm(s)
        limit = max(10 * k, 10)
        while True:
            out: list[VNLink] = []
            for _name, score, j in process.extract(q, self.names, scorer=fuzz.WRatio, processor=None, limit=limit):
                if all(self.owner[j] != o.ent for o in out):
                    out.append(VNLink(self.owner[j], float(score), self.raw[j], "fuzzy"))
                if len(out) == k:
                    return out
            if limit >= len(self.names):
                return out
            limit *= 4


def load_official(path: Path) -> dict[str, str]:
    """ticker -> official name from `alias/official_names.tsv` (columns ticker, exchange, name, source)."""
    out: dict[str, str] = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            out.setdefault(r["ticker"], r["name"])
    return out


_QUOTED = re.compile(r'"([^"\n]*)"')


def quoted_strings(text: str) -> list[str]:
    """Entity strings of a DSL text, in order of appearance."""
    return _QUOTED.findall(text)
