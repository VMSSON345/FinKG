"""Entity linking for the DSL (D63 (1)): surface string -> v1 entity id.

Aliases: the name of every v1 entity without its family prefix ("company:mitsubishi tanabe pharma corporation" ->
"mitsubishi tanabe pharma corporation"), and for the 556 filers `co:<ticker>` the ticker and the display name of
`<kg>/names/co_display.tsv` (scripts/build_display_names.py), also without a trailing parenthesis ("(The)",
"(Class A)"), a leading "The" and a trailing legal suffix. Matching: exact alias match after lower-casing first;
otherwise rapidfuzz WRatio over the aliases of at least 4 characters, top-1 (D63). Short aliases (mostly tickers
such as "a", "el") match only exactly: WRatio scores a 1-2 letter alias found inside a longer name at 90. Exact homonyms
(same alias, several entities) go to the entity with the highest train degree when `degree` is given, else to the
alias listed first (filers first).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from rapidfuzz import fuzz, process
from rapidfuzz.utils import default_process

MIN_FUZZY = 4
SUFFIX = re.compile(r"[,\s]+(inc\.?|incorporated|corp\.?|corporation|company|co\.?|plc|ltd\.?|llc|l\.p\.|n\.v\.|s\.a\.|holdings?|group|companies)$",
                    re.I)


def load_display(path: Path) -> dict[str, str]:
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or line.startswith("ticker\t"):
            continue
        tk, ent, name, _src = line.split("\t")
        out[ent] = name
    return out


def surface(ent: str, display: dict[str, str]) -> str:
    """Name used in questions and gold DSL: display name for filers, otherwise the KG name without prefix, with
    short acronyms upper-cased and other words capitalised for places, authorities, sectors and markets."""
    if ent in display:
        return display[ent]
    fam, name = ent.split(":", 1)
    if fam in ("place", "authority", "sector", "market"):
        if len(name) <= 4 and " " not in name:
            return name.upper()
        return " ".join(w.upper() if ("." in w and len(w) <= 6) else (w if w.isupper() else w[:1].upper() + w[1:])
                        for w in name.split(" "))
    return name


@dataclass
class Link:
    ent: int
    score: float
    alias: str


class EntityLinker:
    def __init__(self, id2ent: dict[int, str], display: dict[str, str], degree=None):
        """`degree[i]` (train graph, optional) breaks ties between exact homonyms ("sector:information" vs
        "goods:information"): the entity with the higher degree wins; without it, the first listed wins."""
        aliases: list[tuple[str, int]] = []
        filers = sorted((i for i, e in id2ent.items() if e.startswith("co:")), key=lambda i: id2ent[i])
        others = sorted((i for i, e in id2ent.items() if not e.startswith("co:")), key=lambda i: id2ent[i])
        for i in filers:
            e = id2ent[i]
            aliases.append((e[3:], i))
            if e in display:
                aliases.append((display[e], i))
                # "Coca-Cola Company (The)" -> "Coca-Cola Company" -> "Coca-Cola"; "The Travelers Companies" likewise
                base = re.sub(r"\s*\([^)]*\)\s*$", "", display[e])
                base = re.sub(r"^the\s+", "", base, flags=re.I).strip()
                for alt in (base, SUFFIX.sub("", base).strip()):
                    if alt and alt not in [a for a, j in aliases if j == i]:
                        aliases.append((alt, i))
        for i in others:
            aliases.append((id2ent[i].split(":", 1)[1], i))
        self.names = [default_process(a) for a, _ in aliases]
        self.raw = [a for a, _ in aliases]
        self.ids = [i for _, i in aliases]
        self.fuzzy_idx = [k for k, nm in enumerate(self.names) if len(nm) >= MIN_FUZZY]
        self.fuzzy_names = [self.names[k] for k in self.fuzzy_idx]
        self.exact: dict[str, int] = {}
        for n, i in zip(self.names, self.ids):
            j = self.exact.get(n)
            if j is None or (degree is not None and degree[i] > degree[j]):
                self.exact[n] = i

    def link(self, s: str) -> Link:
        q = default_process(s)
        if q in self.exact:
            i = self.exact[q]
            return Link(i, 100.0, s)
        if q.startswith("the "):                      # "the SEC" -> "sec"
            q = q[4:]
            if q in self.exact:
                return Link(self.exact[q], 100.0, s)
        name, score, k = process.extractOne(q, self.fuzzy_names, scorer=fuzz.WRatio, processor=None)
        k = self.fuzzy_idx[k]
        return Link(self.ids[k], float(score), self.raw[k])

    def candidates(self, s: str, k: int = 3) -> list[Link]:
        """Top-k fuzzy matches (distinct entities) for the demo's rejection message (D86 (3)); `link` is unchanged."""
        q = default_process(s)
        out: list[Link] = []
        for _name, score, j in process.extract(q, self.fuzzy_names, scorer=fuzz.WRatio, processor=None, limit=4 * k):
            i = self.fuzzy_idx[j]
            if all(self.ids[i] != o.ent for o in out):
                out.append(Link(self.ids[i], float(score), self.raw[i]))
            if len(out) == k:
                break
        return out
