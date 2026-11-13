"""Entity linking for the FinKG-VN question parser, version 2 (D93 (is)-(iz)): the frozen version-1 linker
(`finkg_vn_linker.VNEntityLinker`, untouched) plus two changes, and nothing else.

(A) Nickname table. `from_kg(kg, official_tsv, nickname_tsvs)` adds every (ticker, nickname) row of the given TSV files
    (columns `ticker`, `nickname`; other columns are ignored) to the name table of the `co` node with that ticker. The
    nickname goes through the same three steps as every other name (equal after normalisation, equal after removing
    diacritics, fuzzy WRatio). It is added with `setdefault`: a name that the version-1 table already holds is never
    overwritten. A ticker that is not a `co` node of the graph is an error.

(B) Ticker-in-parentheses rule, applied before every other step.
    (B1) the string ends with "(XXX)", XXX a ticker of the graph (case-insensitive; the whole string may be just "(XXX)"):
         the node with that ticker (kind `ticker_paren`, score 100).
    (B2) a question context is set (`linker.question`, or `with linker.asking(question): ...`), the string contains no
         "(XXX)" group, and in the question (both sides normalised) the string occurs immediately followed (only
         whitespace between) by "(XXX)" with XXX a ticker of the graph: that node (kind `ticker_question`, score 100).
         An occurrence counts only when it does not start inside a longer word (the character before it is not a letter
         or a digit). (B2) applies only when **every** counted occurrence is followed by the same ticker: several
         different tickers, or one occurrence with a ticker and another without (e.g. "FPT" alone and "... FPT (FOX)"),
         leave the string to the ordinary steps (narrowed by the main session before any version-2 run with the model;
         D93 (jh)).
    A bare ticker such as "PLX" is already linked by the version-1 exact match; unchanged.
    Guard (D93 (js), added after the independent code review, before the freeze): (B1) and (B2) are NOT applied when
    the text before the ticker (B1: the string without its final "(XXX)" group; B2: the string itself) is, after
    normalisation or after removing diacritics, a name of a node that is not a company (node type other than `co` and
    `org`: person, province, auditor, exchange, sector). A ticker belongs to a company, so "Hồ Chí Minh (HCM)" is the
    province and not the company with the ticker HCM. A fuzzy match does not trigger the guard; a string that is only
    "(XXX)" has no text before the ticker and is linked by (B1) as before.

With an empty nickname list and no question context the linker gives the version-1 result on every string except the
strings that end with a "(XXX)" group of a graph ticker (rule B1 does not need a context).
"""

from __future__ import annotations

import csv
import re
from contextlib import contextmanager
from pathlib import Path

from finhrm.queries.finkg_vn_linker import VNEntityLinker, VNLink, noaccent, norm

PAREN_CODE = re.compile(r"\(\s*([A-Za-z0-9]{3})\s*\)")
_END_CODE = re.compile(r"\(\s*([A-Za-z0-9]{3})\s*\)\s*$")
_START_CODE = re.compile(r"\s*\(\s*([A-Za-z0-9]{3})\s*\)")
COMPANY_TYPES = frozenset(("co", "org"))


def load_nicknames(paths: list[Path]) -> list[tuple[str, str, str]]:
    """(ticker, nickname, file) rows of the given nickname TSV files, in order; blank nicknames are skipped."""
    out: list[tuple[str, str, str]] = []
    for p in paths:
        with open(p, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                t, n = (r.get("ticker") or "").strip(), (r.get("nickname") or "").strip()
                if t and n:
                    out.append((t, n, Path(p).as_posix()))
    return out


class VNEntityLinker2(VNEntityLinker):
    def __init__(self, ids, types, names, tickers, degree, official=None, nicknames=None):
        super().__init__(ids, types, names, tickers, degree, official)
        self.question: str | None = None
        self.node_types: list[str] = list(types)
        self.ticker_node: dict[str, int] = {}
        for i, (nid, typ, ticker) in enumerate(zip(ids, types, tickers)):
            if typ == "co":
                self.ticker_node.setdefault((ticker or nid.split(":", 1)[1]).upper(), i)
        self.nick_names: set[str] = set()                       # normalised forms added from the nickname tables
        self.nick_pairs: set[tuple[int, str]] = set()           # (node, normalised form) that exist only as nicknames
        self.n_nicknames = 0
        have = {(n, o) for n, o in zip(self.names, self.owner)}
        for ticker, nick, _src in nicknames or []:
            node = self.ticker_node.get(ticker.upper())
            if node is None:
                raise ValueError(f"nickname {nick!r}: ticker {ticker!r} is not a company node of the graph")
            n = norm(nick)
            self.n_nicknames += 1
            self.nick_names.add(n)
            if (n, node) not in have:
                have.add((n, node))
                self.names.append(n)
                self.raw.append(nick)
                self.owner.append(node)
                self.nick_pairs.add((node, n))
            self.exact.setdefault(n, node)
            self.exact_raw.setdefault(n, nick)
            na = noaccent(n)
            self.noacc.setdefault(na, node)
            self.noacc_raw.setdefault(na, nick)

    @classmethod
    def from_kg(cls, kg, official_tsv: Path | None = None, nickname_tsvs: list[Path] | None = None) -> "VNEntityLinker2":
        from finhrm.queries.finkg_vn_linker import load_official

        official = load_official(official_tsv) if official_tsv is not None else {}
        return cls(kg.ids, [r["type"] for r in kg.rows], [r["name"] for r in kg.rows],
                   [r.get("ticker") or "" for r in kg.rows], kg.degree, official,
                   load_nicknames([Path(p) for p in (nickname_tsvs or [])]))

    # ---- question context
    @contextmanager
    def asking(self, question: str | None):
        """Set the question context and always restore `None`, so that one question never leaks into the next."""
        self.question = question
        try:
            yield self
        finally:
            self.question = None

    def from_nickname(self, lk: VNLink) -> bool:
        """True when the link was reached through an alias that exists only in the nickname table."""
        return (lk.ent, norm(lk.alias)) in self.nick_pairs

    # ---- rule (B)
    def _ticker_link(self, code: str, kind: str) -> VNLink | None:
        node = self.ticker_node.get(code.upper())
        return None if node is None else VNLink(node, 100.0, code.upper(), kind)

    def _names_non_company(self, text: str) -> bool:
        """Guard of D93 (js): `text` is, exactly or after removing diacritics, a name of a node that is not a company."""
        if not norm(text):
            return False
        hit = self._exact_or_noaccent(text)
        return hit is not None and self.node_types[hit.ent] not in COMPANY_TYPES

    def _rule_b(self, s: str) -> VNLink | None:
        t = s.strip()
        m = _END_CODE.search(t)
        if m:
            if self._names_non_company(t[: m.start()]):
                return None
            hit = self._ticker_link(m.group(1), "ticker_paren")
            if hit is not None:
                return hit
        if self.question is None or PAREN_CODE.search(s):
            return None
        needle = norm(s)
        if not needle or self._names_non_company(s):
            return None
        nq = norm(self.question)
        codes: set[str] = set()
        bare = False                                    # an occurrence that no graph ticker in parentheses follows
        start = nq.find(needle)
        while start >= 0:
            if start == 0 or not nq[start - 1].isalnum():           # occurrences inside a longer word do not count
                mm = _START_CODE.match(nq, start + len(needle))
                if mm and mm.group(1).upper() in self.ticker_node:
                    codes.add(mm.group(1).upper())
                else:
                    bare = True
            start = nq.find(needle, start + 1)
        if len(codes) == 1 and not bare:
            return self._ticker_link(next(iter(codes)), "ticker_question")
        return None

    def link(self, s: str) -> VNLink:
        hit = self._rule_b(s)
        return hit if hit is not None else super().link(s)

    def candidates(self, s: str, k: int = 3) -> list[VNLink]:
        hit = self._rule_b(s)
        return [hit] if hit is not None else super().candidates(s, k)
