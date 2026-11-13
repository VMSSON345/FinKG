"""D73: structured sources for FinReflectKG-sub (auxiliary set v1_struct).

- `wiki_constituents`: rows of the "constituents" table of Wikipedia "List of S&P 500 companies" (any revision),
  read by column name; the exchange is inferred from the Symbol template ({{NyseSymbol|..}} / {{NasdaqSymbol|..}}).
- `ex21_names`: candidate subsidiary names from an EDGAR Exhibit 21 document (HTML or text); hierarchy is ignored.
- `Matcher`: links an Exhibit 21 name to a company node of v1 (tier 1 = company_squash key equal to a key of an
  alias / filer alias of v1; tier 2 = rapidfuzz ratio >= 94 under the guards of the v1 build).
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from rapidfuzz import fuzz

from finhrm.kg.finreflectkg_resolve import company_squash, company_tokens, fuzzy_compatible

# ----------------------------------------------------------------------------------------------
# Wikipedia

_LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]")
_EXT_LINK = re.compile(r"\[https?://\S+\s*([^\]]*)\]")
_SYM = re.compile(r"\{\{\s*(\w+?)(?:Symbol| link)\s*\|\s*([^}|]+)")   # NyseSymbol, NasdaqSymbol, "BZX link"
EXCHANGE_OF_TEMPLATE = {"nyse": "nyse", "nasdaq": "nasdaq", "bzx": "cboe bzx"}


def _clean(cell: str) -> str:
    s = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", cell, flags=re.S)
    s = _LINK.sub(r"\1", s)
    s = _EXT_LINK.sub(r"\1", s)
    s = re.sub(r"\{\{[^}]*\}\}", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip().strip("|").strip()


def wiki_page(path: Path) -> tuple[str, int, str]:
    j = json.loads(path.read_text(encoding="utf-8"))
    p = next(iter(j["query"]["pages"].values()))
    r = p["revisions"][0]
    return r["slots"]["main"]["*"], int(r["revid"]), r["timestamp"]


def _header_name(h: str) -> str:
    h = _clean(h).lower()
    if "sub-industry" in h or "sub industry" in h:
        return "sub_industry"
    if "sector" in h:
        return "sector"
    if h.startswith("symbol"):
        return "symbol"
    if h == "security":
        return "security"
    if h == "cik":
        return "cik"
    return h


def wiki_constituents(path: Path) -> tuple[list[dict], dict]:
    """Rows (ticker, exchange, security, sector, sub_industry, cik) and info (revid, timestamp, bad rows)."""
    text, revid, ts = wiki_page(path)
    i = text.find('id="constituents"')
    if i < 0:
        raise ValueError(f"{path}: constituents table not found")
    j = text.find("\n|}", i)
    blocks = text[i:j].split("\n|-")
    header: list[str] = []
    for ln in blocks[1].split("\n"):
        if ln.startswith("!"):
            header += [_header_name(h) for h in ln.lstrip("!").split("!!")]
    rows, bad = [], 0
    for block in blocks[2:]:
        cells: list[str] = []
        for ln in block.strip().split("\n"):
            if ln.startswith("|") and not ln.startswith("|}"):
                cells += ln.lstrip("|").split("||")
        if len(cells) != len(header):
            bad += 1
            continue
        c = dict(zip(header, cells))
        m = _SYM.search(c["symbol"])
        if not m:
            bad += 1
            continue
        tmpl = m.group(1).lower()
        rows.append(dict(ticker=m.group(2).strip().upper().replace(".", "-"),
                         exchange=EXCHANGE_OF_TEMPLATE.get(tmpl, tmpl),
                         exchange_template=re.sub(r"\s+", " ", m.group(0).split("|")[0].lstrip("{").strip()),
                         security=_clean(c.get("security", "")),
                         sector=_clean(c.get("sector", "")), sub_industry=_clean(c.get("sub_industry", "")),
                         cik=re.sub(r"\D", "", _clean(c.get("cik", ""))).lstrip("0")))
    return rows, dict(revid=revid, timestamp=ts, header=header, bad_rows=bad)


# ----------------------------------------------------------------------------------------------
# Exhibit 21

_US = ("alabama alaska arizona arkansas california colorado connecticut delaware florida georgia hawaii idaho "
       "illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota mississippi "
       "missouri montana nebraska nevada new_hampshire new_jersey new_mexico new_york north_carolina north_dakota ohio "
       "oklahoma oregon pennsylvania rhode_island south_carolina south_dakota tennessee texas utah vermont virginia "
       "washington west_virginia wisconsin wyoming district_of_columbia puerto_rico guam us_virgin_islands "
       "virgin_islands")
_COUNTRIES = (
    "afghanistan albania algeria andorra angola anguilla antigua argentina armenia aruba australia austria azerbaijan "
    "bahamas bahrain bangladesh barbados belarus belgium belize benin bermuda bhutan bolivia bosnia botswana brazil "
    "british_virgin_islands brunei bulgaria burkina_faso cambodia cameroon canada cayman_islands chad chile china "
    "colombia congo costa_rica croatia cuba curacao cyprus czech_republic czechia denmark djibouti dominica "
    "dominican_republic ecuador egypt el_salvador england estonia ethiopia fiji finland france gabon gambia ghana "
    "gibraltar greece grenada guatemala guernsey guinea guyana haiti honduras hong_kong hungary iceland india "
    "indonesia iran iraq ireland isle_of_man israel italy ivory_coast cote_divoire jamaica japan jersey jordan "
    "kazakhstan kenya korea south_korea kosovo kuwait kyrgyzstan laos latvia lebanon lesotho liberia libya "
    "liechtenstein lithuania luxembourg macau macao madagascar malawi malaysia maldives mali malta marshall_islands "
    "mauritius mexico moldova monaco mongolia montenegro morocco mozambique myanmar namibia nepal netherlands "
    "netherlands_antilles new_zealand nicaragua niger nigeria north_macedonia macedonia northern_ireland norway oman "
    "pakistan panama papua_new_guinea paraguay peru philippines poland portugal qatar romania russia "
    "russian_federation rwanda saudi_arabia scotland senegal serbia seychelles sierra_leone singapore slovakia "
    "slovak_republic slovenia south_africa spain sri_lanka sudan suriname swaziland sweden switzerland syria taiwan "
    "tajikistan tanzania thailand togo trinidad_and_tobago tunisia turkey turkiye turks_and_caicos uganda ukraine "
    "united_arab_emirates uae united_kingdom uk united_states usa us uruguay uzbekistan venezuela vietnam viet_nam "
    "wales yemen zambia zimbabwe england_and_wales labuan mauritius_island delaware_usa "
    "alberta british_columbia manitoba new_brunswick newfoundland nova_scotia ontario quebec saskatchewan "
    "new_south_wales victoria queensland")
JURISDICTIONS = {w.replace("_", " ") for w in (_US + " " + _COUNTRIES).split()}

_HEADER_WORDS = {"name", "names", "subsidiary", "subsidiaries", "jurisdiction", "jurisdictions", "state", "country",
                 "organization", "incorporation", "incorporated", "percentage", "percent", "ownership", "owned",
                 "entity", "entities", "legal", "domicile", "place", "formation", "of", "or", "and", "other",
                 "doing", "business", "as", "the", "registrant", "company", "voting", "interest", "securities",
                 "held", "by", "under", "laws", "which", "organized", "list", "parent", "direct", "indirect",
                 "type", "location", "country/state", "state/country", "exhibit", "significant", "in", "to"}
_SKIP_START = re.compile(
    r"^(?:exhibit|ex-?\s?21|subsidiaries\b|significant subsidiaries|list of|name of|names of|jurisdiction|"
    r"state or|state of|country of|the following|following is|page\b|omitted|pursuant|certain\b|as of\b|"
    r"\*|\(\d+\)|\d+\.\s*$|notes?:|footnotes?|indentation|indented|all of the|each of the|unless otherwise|"
    r"other subsidiaries|the names of|in accordance)", re.I)
_SPLIT = re.compile(r"\t|\s{3,}|\.{3,}|…+|\s+_{3,}")
_A_CORP = re.compile(r",?\s+an?\s+[A-Z][\w .]*?\s(?:corporation|company|limited liability company|limited partnership|"
                     r"partnership|trust|bank|statutory trust|general partnership|entity)\s*$", re.I)
_DASH_JUR = re.compile(r"\s+[-–—]\s+([^-–—]+)$")
_PCT = re.compile(r"^[\d.,\s%()]+$")
_WS = re.compile(r"\s+")
BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "pre", "font", "center"}


def _norm_ws(s: str) -> str:
    return _WS.sub(" ", s.replace("\xa0", " ")).strip()


def is_jurisdiction(s: str) -> bool:
    k = re.sub(r"[^a-z ]", " ", s.lower().replace("&", " and "))
    k = _WS.sub(" ", k).strip()
    k = re.sub(r"^(?:the|state of|commonwealth of|republic of|kingdom of|province of|people s republic of)\s+", "", k)
    return k in JURISDICTIONS or all(w in JURISDICTIONS or w in {"and", "the", "of", "usa", "u", "s"}
                                     for w in k.split()) and bool(k)


def _is_header(s: str) -> bool:
    words = re.sub(r"[^a-z/ ]", " ", s.lower()).split()
    return bool(words) and all(w in _HEADER_WORDS for w in words)


def clean_candidate(s: str) -> str | None:
    """Name part of one Exhibit 21 line/cell, or None if the line is not a subsidiary name."""
    s = s.replace("\xa0", " ").strip()
    if not s:
        return None
    s = _norm_ws(_SPLIT.split(s)[0])
    s = _A_CORP.sub("", s).strip()
    m = _DASH_JUR.search(s)
    if m and is_jurisdiction(m.group(1)):
        s = s[: m.start()].strip()
    s = s.strip(" ,;:*†‡#").strip()
    s = re.sub(r"\s*\((?:\d+|[a-z]|\*+)\)\s*$", "", s)          # footnote markers "(1)", "(a)"
    if len(s) < 2 or len(s) > 150 or not re.search(r"[A-Za-z]", s) or _PCT.match(s):
        return None
    if _SKIP_START.match(s) or _is_header(s) or is_jurisdiction(s):
        return None
    if len(s.split()) > 18 or (s.endswith(".") and len(s.split()) > 10 and not re.search(r"\b(?:Inc|Co|Ltd|Corp|N\.V|S\.A|L\.P)\.$", s)):
        return None   # prose
    return s


def ex21_names(body: bytes, filename: str) -> list[tuple[str, str]]:
    """(name, raw text) for every candidate subsidiary name in an Exhibit 21 document, in document order."""
    out: list[tuple[str, str]] = []
    low = filename.lower()
    # EDGAR serves some documents inside an SGML wrapper (<DOCUMENT><TYPE>..<FILENAME>..<TEXT> ... </TEXT>)
    m = re.search(rb"<TEXT>(.*?)(?:</TEXT>|\Z)", body, re.S) if body.lstrip()[:10].upper().startswith(b"<DOCUMENT") else None
    if m:
        body = m.group(1)
    text = body.decode("utf-8", errors="replace") if b"\x00" not in body[:1000] else ""
    if low.endswith((".htm", ".html")) or re.search(r"<\s*(html|table|p|div)\b", text[:5000], re.I):
        import lxml.html
        try:
            doc = lxml.html.fromstring(body)
        except Exception:   # noqa: BLE001  (empty or broken document)
            return out
        for bad in doc.xpath("//script|//style|//head|//title"):
            bad.drop_tree()
        for tr in doc.xpath("//tr"):
            cells = [_norm_ws(td.text_content()) for td in tr.xpath("./td|./th")]
            cells = [c for c in cells if c and not _PCT.match(c) and c not in {"*", "†", "‡", "-", "—", "–"}]
            if cells:
                nm = clean_candidate(cells[0])
                if nm:
                    out.append((nm, " | ".join(cells)[:300]))
        for t in doc.xpath("//table"):
            t.drop_tree()
        for el in doc.iter():
            if isinstance(el.tag, str) and el.tag.lower() in BLOCK_TAGS:
                el.tail = "\n" + (el.tail or "")
        lines = doc.text_content().split("\n")
    else:
        lines = text.split("\n")
    for ln in lines:
        raw = ln.replace("\xa0", " ").rstrip()
        nm = clean_candidate(raw)
        if nm:
            out.append((nm, _norm_ws(raw)[:300]))
    return out


# ----------------------------------------------------------------------------------------------
# matching to v1

FUZZY_MIN = 94          # = scripts/build_finreflectkg_sub.py FUZZY_MIN (ratio on squash keys)
FUZZY_TIE = 2           # D73 (4): runner-up within 2 points of the best -> ambiguous
SHORT_KEY = 4           # D73 (4): keys of <= 4 characters only match at tier 1


def _read_tsv(path: Path) -> list[dict]:
    lines = [ln for ln in path.read_text(encoding="utf-8").split("\n") if ln and not ln.startswith("#")]
    return list(csv.DictReader(io.StringIO("\n".join(lines)), delimiter="\t", quoting=csv.QUOTE_NONE))


@dataclass
class Matcher:
    key_nodes: dict[str, set[str]]
    key_tokens: dict[str, list[str]]
    blocks: dict[str, list[str]] = field(default_factory=dict)

    @classmethod
    def from_v1(cls, build_dir: Path, v1_nodes: set[str]) -> "Matcher":
        key_nodes: dict[str, set[str]] = defaultdict(set)
        key_tokens: dict[str, list[str]] = {}
        for r in _read_tsv(build_dir / "alias.tsv"):
            node = r["node"]
            if node in v1_nodes and node.split(":", 1)[0] in ("company", "co"):
                k = company_squash(r["raw"])
                if len(k) >= 2:
                    key_nodes[k].add(node)
                    key_tokens.setdefault(k, company_tokens(r["raw"]))
        for r in _read_tsv(build_dir / "filer_alias.tsv"):
            node = f"co:{r['canonical_ticker']}"
            if r["ambiguous"] == "False" and node in v1_nodes:
                key_nodes[r["key"]].add(node)
                key_tokens.setdefault(r["key"], [r["key"]])
        return cls.build(dict(key_nodes), key_tokens)

    @classmethod
    def build(cls, key_nodes: dict[str, set[str]], key_tokens: dict[str, list[str]]) -> "Matcher":
        """Blocking by the first 4 characters of the key, as in the v1 fuzzy step."""
        m = cls(key_nodes, key_tokens)
        for k in m.key_nodes:
            if len(k) > SHORT_KEY:
                m.blocks.setdefault(k[:4], []).append(k)
        return m

    def match(self, name: str) -> dict:
        key = company_squash(name)
        toks = company_tokens(name)
        rec = dict(norm_key=key, one_word=len(toks) == 1, matched_node="", method="", score="", status="", reason="")
        if len(key) < 2:
            rec.update(status="unmatched", reason="empty_key")
            return rec
        nodes = self.key_nodes.get(key)
        if nodes:
            if len(nodes) > 1:
                rec.update(status="dropped", method="tier1", reason="ambiguous_key:" + ",".join(sorted(nodes)))
            else:
                rec.update(status="matched", method="tier1", matched_node=next(iter(nodes)), score=100)
            return rec
        if len(key) <= SHORT_KEY:
            rec.update(status="unmatched", reason="short_key_no_exact")
            return rec
        digits = re.sub(r"\D", "", key)
        cands = []
        for k in self.blocks.get(key[:4], ()):
            if abs(len(k) - len(key)) > 3 or re.sub(r"\D", "", k) != digits:
                continue
            s = fuzz.ratio(key, k)
            if s >= FUZZY_MIN - FUZZY_TIE and fuzzy_compatible(toks, self.key_tokens[k]):
                for n in self.key_nodes[k]:
                    cands.append((s, n, k))
        if not cands:
            rec.update(status="unmatched", reason="no_candidate")
            return rec
        cands.sort(key=lambda x: -x[0])
        best = cands[0]
        if best[0] < FUZZY_MIN:
            rec.update(status="unmatched", reason=f"below_threshold:{best[0]:.1f}")
            return rec
        rivals = [c for c in cands[1:] if c[1] != best[1] and c[0] >= best[0] - FUZZY_TIE]
        if rivals:
            rec.update(status="dropped", method="tier2", score=round(best[0], 1),
                       reason="near_tie:" + ",".join(sorted({c[1] for c in rivals} | {best[1]})))
            return rec
        rec.update(status="matched", method="tier2", matched_node=best[1], score=round(best[0], 1),
                   reason=f"via_key:{best[2]}")
        return rec


# ----------------------------------------------------------------------------------------------
# filers of v1 -> Wikipedia rows

WIKI_REVISIONS = ["raw.json", "rev_before_2025-01-01.json", "rev_before_2024-01-01.json",
                  "rev_before_2023-01-01.json", "rev_before_2022-01-01.json"]   # newest first (D73 (1))
CURRENT_REVISION = WIKI_REVISIONS[0]          # fetched 2026-11, after the 2024 snapshot of the KG
SNAPSHOT_REVISIONS = WIKI_REVISIONS[1:]       # before 2025-01-01, newest first (D73 decision (f))
GICS_2023_CHANGE = "2023-03-17"


def filer_tickers(build_dir: Path, v1_nodes: set[str]) -> dict[str, list[str]]:
    """co:<ticker> node -> its tickers (canonical first, then merged share classes / old tickers), upper case."""
    out = {n: [n[3:].upper()] for n in v1_nodes if n.startswith("co:")}
    for r in _read_tsv(build_dir / "filer_alias.tsv"):
        node = f"co:{r['canonical_ticker']}"
        tk = r["ticker"].upper().replace(".", "-")
        if node in out and tk not in out[node]:
            out[node].append(tk)
    return out


def wiki_lookup(src_dir: Path, tickers: dict[str, list[str]]) -> tuple[dict[str, dict], list[dict]]:
    """node -> row of the newest revision before 2025-01-01 that lists one of its tickers (sector, sub-industry
    and exchange all from that one revision); a node listed in none of them (joined the index after 2024) takes
    the current revision with label_after_snapshot = True (D73 decision (f)). Also returns the info of the
    5 revisions, in WIKI_REVISIONS order."""
    revs = {}
    for fn in WIKI_REVISIONS:
        rows, info = wiki_constituents(src_dir / fn)
        info["file"] = fn
        info["n_rows"] = len(rows)
        revs[fn] = (info, {r["ticker"]: r for r in rows})
    out: dict[str, dict] = {}
    for node, tks in tickers.items():
        for fn in SNAPSHOT_REVISIONS + [CURRENT_REVISION]:
            info, by_tk = revs[fn]
            hit = next((by_tk[t] for t in tks if t in by_tk), None)
            if hit:
                out[node] = dict(hit, revid=info["revid"], rev_timestamp=info["timestamp"], rev_file=fn,
                                 gics_version="pre-2023" if info["timestamp"][:10] < GICS_2023_CHANGE else "2023",
                                 label_after_snapshot=fn == CURRENT_REVISION)
                break
    return out, [revs[fn][0] for fn in WIKI_REVISIONS]


def wiki_ciks(src_dir: Path, tickers: dict[str, list[str]]) -> dict[str, list[str]]:
    """node -> every CIK listed for one of its tickers in any of the 5 revisions, newest revision first
    (D73 note (b): the current CIK can be a successor registrant, e.g. ExxonMobil Holdings Corp)."""
    out: dict[str, list[str]] = {n: [] for n in tickers}
    for fn in WIKI_REVISIONS:
        rows, _ = wiki_constituents(src_dir / fn)
        by_tk = {r["ticker"]: r for r in rows}
        for node, tks in tickers.items():
            for t in tks:
                c = by_tk.get(t, {}).get("cik")
                if c and c not in out[node]:
                    out[node].append(c)
    return out


def same_company_name(a: str, b: str) -> bool:
    """SEC title vs display name: equal company_squash key, or rapidfuzz ratio >= 94 on the keys."""
    ka, kb = company_squash(a), company_squash(b)
    return bool(ka) and (ka == kb or fuzz.ratio(ka, kb) >= FUZZY_MIN)
