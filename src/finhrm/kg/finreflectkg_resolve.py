"""Entity resolution and generic-name detection for FinReflectKG-sub (Phase 2B.3).

FinReflectKG names are lower-cased and lemmatised but not deduplicated: the same entity shows up as
"united state" / "u.s ." / "us", "sec" / "security and exchange commission", "jpmorgan chase & co"
/ "jpmorgan chase". This module holds the pieces used by scripts/build_finreflectkg_sub.py:

  * name_key / squash_key: normalisation keys (punctuation, "&", possessives, plural tokens);
  * SYNONYM_GROUPS: hand-written rules for frequent hubs whose variants share no key;
  * acronym_pair: data-driven "Long Name (ABBR)" evidence mined from the source chunks;
  * parse_cover: registrant (legal) names from the 10-K cover page, used to map COMP names to filers;
  * is_generic / is_event_category: names that do not denote one identifiable entity.

Every merge is written to alias.tsv with the rule that caused it, so it can be audited.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

# ----------------------------------------------------------------------------------------------
# normalisation

_TOKEN_SPACING = [
    (re.compile(r"\s+([.,;:'’)])"), r"\1"),      # "u.s ." -> "u.s.", "moody 's" -> "moody's"
    (re.compile(r"([(])\s+"), r"\1"),
    (re.compile(r"\s+"), " "),
]


def display_name(raw: str) -> str:
    """Readable form of a raw FinReflectKG name (undo tokeniser spacing, decode &amp;)."""
    s = raw.replace("&amp;", "&").strip().lower()
    for pat, rep in _TOKEN_SPACING:
        s = pat.sub(rep, s)
    return s.strip(" ,;:")


_NO_SINGULAR = {"news", "series", "species", "chassis", "means", "lens", "always", "plus", "perhaps"}


def singular(tok: str) -> str:
    """Crude singular form of one token; only used inside keys, never shown."""
    if len(tok) <= 3 or tok in _NO_SINGULAR or tok.endswith(("ss", "us", "is", "ics")):
        return tok
    if tok.endswith("ies") and len(tok) > 4:
        return tok[:-3] + "y"
    if tok.endswith("s"):
        return tok[:-1]
    return tok


def name_key(raw: str) -> str:
    """Token key: lower, & -> and, drop possessive and punctuation, leading 'the', singular tokens."""
    s = display_name(raw)
    s = re.sub(r"\([^()]*\)", " ", s)              # "epa (u.s.)", "bermuda monetary authority (bma)"
    s = s.replace("&", " and ")
    s = re.sub(r"['’]s\b", "s", s)
    s = re.sub(r"['’]", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    toks = s.split()
    while toks and toks[0] == "the":
        toks = toks[1:]
    return " ".join(singular(t) for t in toks)


def squash_key(raw: str) -> str:
    """name_key without spaces: merges 'cyber attack' / 'cyber-attack' / 'cyberattack', 'u.s' / 'us'."""
    return name_key(raw).replace(" ", "")


_LEGAL_TOKENS = {
    "inc", "incorporated", "corp", "corporation", "co", "company", "companie", "ltd", "limited",
    "llc", "plc", "lp", "llp", "na", "n", "a", "sa", "ag", "nv", "se", "spa", "bv", "gmbh", "holding",
    "group", "and", "the", "of", "lllp", "pllc", "lp", "nv", "sa", "public",
}


def company_tokens(raw: str) -> list[str]:
    """name_key tokens with runs of single letters joined ('l p' -> 'lp') and trailing legal forms dropped."""
    toks: list[str] = []
    for t in name_key(raw).split():
        if len(t) == 1 and t.isalpha() and toks and len(toks[-1]) <= 2 and toks[-1].isalpha()                 and (len(toks) == 1 or len(toks[-1]) == 1 or toks[-1] in {"lp", "na", "nv", "sa"}):
            toks[-1] += t
        else:
            toks.append(t)
    while len(toks) > 1 and toks[-1] in _LEGAL_TOKENS:
        toks.pop()
    return toks


def company_squash(raw: str) -> str:
    """Company key: name_key minus trailing legal-form tokens ('jpmorgan chase & co' -> 'jpmorganchase').

    "bank" is kept on purpose: 'jpmorgan chase bank, n.a.' is a subsidiary, not the filer.
    """
    return "".join(company_tokens(raw))


# ----------------------------------------------------------------------------------------------
# hand-written synonym rules (squash keys). Only groups whose variants do not already share a key
# or an acronym with evidence. The first entry is the display name of the merged node.

SYNONYM_GROUPS: list[list[str]] = [
    ["united states", "us", "usa", "unitedstate", "unitedstatesofamerica", "unitedstateofamerica",
     "usa", "theunitedstate", "america usa"],
    ["united kingdom", "uk", "unitedkingdom", "unitedkingdomofgreatbritainandnorthernireland"],
    ["european union", "eu"],
    ["china", "prc", "peoplesrepublicofchina", "thepeoplesrepublicofchina"],
    ["united arab emirates", "uae"],
    ["u.s. government", "usgovernment", "unitedstategovernment", "usfederalgovernment",
     "unitedstatefederalgovernment", "federalgovernment"],
    ["covid-19", "covid19", "covid19pandemic", "covid", "covidpandemic", "coronavirus",
     "coronaviruspandemic", "covid19outbreak", "coronavirusdisease2019", "globalcovid19pandemic",
     "novelcoronavirus", "sarscov2", "covid19crisis", "coronaviruscovid19", "coronaviruscovid19pandemic",
     "novelcoronaviruscovid19", "coronavirusdisease2019covid19", "covid19virus", "ongoingcovid19pandemic"],
    ["sec", "securityandexchangecommission", "ussecurityandexchangecommission",
     "unitedstatesecurityandexchangecommission", "securityexchangecommission"],
    ["pcaob", "publiccompanyaccountingoversightboard", "publiccompanyaccountingoversightboardunitedstate",
     "publiccompanyaccountingoversightboardus"],
    ["new york stock exchange", "nyse", "newyorkstockexchangellc", "thenewyorkstockexchange"],
    ["nasdaq", "nasdaqglobalselectmarket", "nasdaqstockmarket", "nasdaqstockmarketllc",
     "nasdaqglobalmarket", "nasdaqglobalselect", "nasdaqcapitalmarket"],
    ["s&p 500 index", "sandp500", "sandp500index", "sandp500stockindex", "standardandpoor500index",
     "standardandpoor500", "standardandpoors500index", "sandp500compositeindex", "standardandpoor500stockindex"],
    ["moody's", "moody", "moodysinvestorsservice", "moodyinvestorservice", "moodyinvestorsservice",
     "moodysinvestorservice"],
    ["fitch", "fitchrating", "fitchratingsinc", "fitchratinginc"],
    ["federal reserve", "federalreserveboard", "federalreservesystem",
     "boardofgovernorofthefederalreservesystem", "fed", "frb", "usfederalreserve"],
    ["irs", "internalrevenueservice", "usinternalrevenueservice"],
    ["fda", "foodanddrugadministration", "usfoodanddrugadministration", "usfda"],
    ["epa", "environmentalprotectionagency", "usenvironmentalprotectionagency", "usepa"],
    ["fasb", "financialaccountingstandardboard"],
    ["russia-ukraine war", "warinukraine", "russiaukraineconflict", "russiaukrainewar",
     "conflictbetweenrussiaandukraine", "russiasinvasionofukraine", "russianinvasionofukraine",
     "warbetweenrussiaandukraine", "russiaukraine", "ukraineconflict", "ukrainewar",
     "militaryconflictbetweenrussiaandukraine", "russiaandukraineconflict", "invasionofukraine"],
    ["ernst & young", "ernstandyoung", "ey"],
    ["pricewaterhousecoopers", "pwc"],
    ["deloitte & touche", "deloitteandtouche", "deloitte"],
    ["kpmg"],
]


# US state postal codes, applied in the place family only ("mi" -> michigan). Codes that are common
# words or other places are left out: in, or, me, hi, ok, la (Los Angeles), de, co, pa, ma, al.
_STATE_CODES = {
    "ak": "alaska", "az": "arizona", "ar": "arkansas", "ca": "california", "ct": "connecticut",
    "fl": "florida", "ga": "georgia", "id": "idaho", "il": "illinois", "ia": "iowa", "ks": "kansas",
    "ky": "kentucky", "md": "maryland", "mi": "michigan", "mn": "minnesota", "ms": "mississippi",
    "mo": "missouri", "mt": "montana", "ne": "nebraska", "nv": "nevada", "nh": "new hampshire",
    "nj": "new jersey", "nm": "new mexico", "ny": "new york", "nc": "north carolina", "nd": "north dakota",
    "oh": "ohio", "ri": "rhode island", "sc": "south carolina", "sd": "south dakota", "tn": "tennessee",
    "tx": "texas", "ut": "utah", "vt": "vermont", "va": "virginia", "wa": "washington", "wv": "west virginia",
    "wi": "wisconsin", "wy": "wyoming", "dc": "district of columbia",
}
PLACE_SYNONYM_GROUPS = [[full, code] for code, full in _STATE_CODES.items()] + [["district of columbia", "washington dc"]]


def place_synonym_map() -> dict[str, str]:
    m: dict[str, str] = {}
    for grp in PLACE_SYNONYM_GROUPS:
        for v in grp:
            m[squash_key(v)] = squash_key(grp[0])
    return m


def synonym_map() -> dict[str, str]:
    """squash key -> squash key of the group's display name."""
    m: dict[str, str] = {}
    for grp in SYNONYM_GROUPS:
        head = squash_key(grp[0])
        for v in grp:
            m[squash_key(v)] = head
    return m


# ----------------------------------------------------------------------------------------------
# acronyms with evidence in the source text: "... Securities and Exchange Commission (SEC)"

_ACR_STOP = {"of", "and", "for", "the", "on", "in", "to", "&", "a"}
_ACR_MATCH = re.compile(
    r"((?:[A-Za-z][A-Za-z.&'’\-]*\s+){1,9}?)\(\s*(?:the\s+)?[\"“”']?([A-Z][A-Za-z&.\-]{1,9})[\"“”']?\s*\)$")


def acronym_pair(match: str) -> tuple[str, str] | None:
    """('long form', 'ABBR') if the words before the parenthesis spell the abbreviation.

    Tries the shortest suffix of the preceding words whose initials, with or without stop words,
    equal the abbreviation (case-insensitive, letters only). Returns None otherwise.
    """
    m = _ACR_MATCH.search(match.strip())
    if not m:
        return None
    words = re.split(r"[\s\-]+", m.group(1).strip())
    abbr = re.sub(r"[^a-z]", "", m.group(2).lower())
    if len(abbr) < 2:
        return None
    for k in range(2, len(words) + 1):
        tail = [w for w in words[-k:] if w]
        if tail[0].lower() in _ACR_STOP:
            continue
        full = "".join(w[0] for w in tail if w[0].isalpha()).lower()
        content = "".join(w[0] for w in tail if w.lower() not in _ACR_STOP and w[0].isalpha()).lower()
        if abbr in (full, content):
            return " ".join(tail), m.group(2)
    return None


# ----------------------------------------------------------------------------------------------
# registrant names on the 10-K cover page

_SUFFIX = (r"(?:inc|incorporated|corp|corporation|co|company|companies|ltd|limited|plc|n\.?v|s\.?a|ag|se|"
           r"llc|l\.?p|lp|holdings?|group|trust|bancorp(?:oration)?|financial|technologies|"
           r"public limited company|public limited)")
_COVER_NAME = re.compile(r"([A-Z0-9][A-Za-z0-9&'’.,\- ]{1,90}?\b" + _SUFFIX + r"\b\.?)", re.I)
_COVER_BAD = re.compile(
    r"\b(act|commission|section|transition|registrants?|file number|fiscal|annual report|pursuant|form 10|"
    r"washington|identification|jurisdiction|incorporation|address|exchange|state of|employer)\b", re.I)
_US_STATES = (
    "alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|"
    "illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|"
    "mississippi|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|"
    "north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|"
    "south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|wisconsin|wyoming|"
    "ireland|bermuda|netherlands|england|jersey|switzerland|cayman islands|maryland|puerto rico")
_STATE_CUT = re.compile(rf"\s(?:{_US_STATES})\b|\s\(|\s\d", re.I)


def _clean_cover(s: str) -> str:
    s = s.replace("&amp;", "&").replace("\\_", " ").replace("#", " ")
    return re.sub(r"\s+", " ", s).strip(" ,.")


def parse_cover(pre: str | None, post: str | None) -> list[str]:
    """Candidate registrant names from the text before / after '(Exact name of registrant ...)'."""
    out: list[str] = []
    p = _clean_cover(pre or "")
    p = re.split(r"(?i)commission file number[: ]*[\d\-]*|\(mark one\)|\d{3}-\d{5}|\d-\d{3,5}", p)[-1].strip()
    q = _clean_cover(post or "")
    for seg, side in ((p, "pre"), (q, "post")):
        if not seg:
            continue
        ms = list(_COVER_NAME.finditer(seg))
        nm = ""
        if ms:
            # names with several suffix words ("The PNC Financial Services Group, Inc.", "Seagate
            # Technology Holdings public limited company") span several matches: join adjacent ones
            if side == "pre":
                i = len(ms) - 1
                while i > 0 and re.fullmatch(r"[\s,]*", seg[ms[i - 1].end():ms[i].start()]):
                    i -= 1
                span = seg[ms[i].start():ms[-1].end()]
                whole = seg[ms[0].start():ms[-1].end()]
                nm = whole if len(whole) <= 90 and not _COVER_BAD.search(whole) else span
            else:
                j = 0
                while j + 1 < len(ms) and re.fullmatch(r"[\s,]*", seg[ms[j].end():ms[j + 1].start()]):
                    j += 1
                nm = seg[ms[0].start():ms[j].end()]
            nm = nm.strip(" ,")
        elif side == "post":                       # "Johnson & Johnson New Jersey 22-1024240 ..."
            nm = _STATE_CUT.split(" " + seg, maxsplit=1)[0].strip()
        elif side == "pre" and 1 <= len(seg.split()) <= 6:   # "... 1-3215 ## JOHNSON & JOHNSON"
            nm = seg
        if nm and 3 <= len(nm) <= 90 and len(nm.split()) <= 9 and not _COVER_BAD.search(nm):
            out.append(nm)
    return out


_IDENT_TOKEN = re.compile(r"^(?:[ivxlc]+|[a-z]{1,3}|\w*\d\w*)$")


def fuzzy_compatible(a: list[str], b: list[str]) -> bool:
    """Guard for rapidfuzz merges: same token count, and every differing token pair is a spelling
    variant of a long word, never an identifier (roman numeral, short code, number):
    'block iv boat' / 'block v boat', 'wifi 6 router' / 'wifi 6e router', 'sce trust v' / 'vi' are
    different entities, 'alternate material' / 'alternative material' are not."""
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x != y and (_IDENT_TOKEN.match(x) or _IDENT_TOKEN.match(y) or len(x) < 4 or len(y) < 4):
            return False
    return True


# ----------------------------------------------------------------------------------------------
# generic names: words that stand for "some unspecified X", not for one identifiable entity.
# Criterion (docs/finreflectkg_sub.md 7.2): placeholders; role words (supplier, regulator,
# government); bare type nouns (product, raw material, market); business-function nouns that
# apply to almost any company (supply chain, office space, IT system, inventory, labor).
# Industry-specific kinds (steel, vaccine, pipeline, semiconductor) and named entities are kept.

_MODIFIERS = (
    "new|key|major|significant|certain|other|our|various|third party|third-party|external|global|local|"
    "foreign|domestic|existing|future|potential|strategic|primary|principal|large|small|sole|single|"
    "additional|multiple|related|unaffiliated|independent|innovative|proprietary|critical|leading|"
    "outside|qualified|limited number of|number of|some|such|these|those|its|their|commercial|"
    "important|current|prospective|international|all|any|similar|competing|alternative"
)
_HEADS = (
    # role words
    "supplier|vendor|customer|client|partner|business partner|strategic partner|joint venture partner|"
    "competitor|distributor|reseller|retailer|wholesaler|dealer|service provider|provider|contractor|"
    "subcontractor|manufacturer|contract manufacturer|third party|counterparty|counterparties|"
    "lender|bank|financial institution|insurer|insurance company|investor|consultant|advisor|"
    "affiliate|subsidiary|entity|company|business|firm|organization|licensee|licensor|carrier|"
    "operator|landlord|tenant|purchaser|buyer|seller|acquirer|regulator|regulatory agency|"
    "regulatory authority|regulatory body|government|government agency|governmental authority|"
    "governmental agency|governmental entity|governmental organization|government entity|"
    "government institution|government customer|government program|agency|authority|"
    "tax authority|taxing authority|law enforcement|labor union|union|audit committee|"
    "board of director|board|public accounting firm|registered public accounting firm|auditor|"
    "rating agency|credit rating agency|peer group|peer company|employee|personnel|management|"
    "vie|vies|comp|oem|oems|hospital|healthcare provider|health care provider|provider of healthcare|"
    "physician|payer|payor|compensation committee|nominating committee|committee|"
    "unconsolidated affiliate|unconsolidated entity|equity method investee|investee|channel partner|"
    "consumer|end user|user|broker|broker dealer|reinsurer|valuation specialist|specialist|expert|"
    "cloud service provider|cloud provider|insurance carrier|agent|trustee|custodian|underwriter|"
    "joint venture partner|co venturer|sponsor|guarantor|issuer|borrower|obligor|franchisee|franchisor|"
    "member|shareholder|stockholder|holder|owner|lessee|lessor|developer|supplier and vendor|"
    "customer and supplier|supplier and customer|key personnel|executive officer|officer|director|"
    "exchange|hedge fund|administrator|third party administrator|non profit organization|nonprofit|"
    "institutional investor|merchant|source supplier|single source supplier|sole source supplier|"
    # bare type nouns and generic objects
    "product|product line|product offering|product portfolio|product candidate|products and service|"
    "service|service offering|offering|solution|technology|software|hardware|equipment|component|"
    "material|raw material|commodity|commodity price|inventory|asset|brand|patent|trademark|"
    "trade name|trade secret|intellectual property|intellectual property right|website|tool|"
    "platform|digital platform|system|information system|information technology|"
    "information technology system|it system|erp system|data|technology platform|application|"
    "new product development|product development|research and development|"
    "item|good|goods|merchandise|other|"
    # business-function nouns
    "supply chain|supply chain disruption|logistics|logistics provider|distribution|"
    "distribution center|distribution channel|distribution network|distribution facility|warehouse|"
    "transportation|shipping|facility|manufacturing facility|manufacturing|manufacturing capacity|"
    "manufacturing operation|office|office space|corporate headquarters|headquarters|building|land|"
    "real estate|property|properties|lease|labor|workforce|infrastructure|capacity|store|retail store|"
    "collateral|hazardous material|hazardous substance|packaging material|construction material|"
    "energy|power|utility|utilities|leasehold improvement|technology system|professional service|"
    "technology infrastructure|network|computer system|operating system|"
    # market words
    "market|stock market|capital market|credit market|financial market|equity market|debt market|"
    "capital and credit market|debt capital market|equity capital market|commercial paper market|"
    "global financial market|global capital market|market condition|market price|market data|"
    "market volatility|access to capital market|credit rating|active market|spot market|"
    "broker quote|new market|industry|competition|competitive environment|competitive market|"
    "industry and market consideration|industrial market|industrial application|sector|segment|"
    "customized peer group|peer group index|performance peer group|compensation peer group|"
    "market participant|market valuation|public market|market information|market capitalization|"
    "equity price|stock price|share price|pricing service|market liquidity|observable market data|"
    "financial market condition|liquidity|market risk|interest rate|exchange rate|market transaction|"
    "market index|market comparable|market multiple|credit spread|financial market volatility|"
    # event words that stand for one unspecified transaction
    "acquisition|strategic acquisition|divestiture|disposition|merger|merger agreement|"
    "joint venture|business combination|transaction|restructuring|share repurchase program|"
    "stock repurchase program|event|other event|clinical trial|initial public offering|"
    "public offering|offering|strategic alliance|alliance|spin off|spinoff|separation|settlement|"
    "settlement agreement|annual meeting|annual meeting of stockholder|annual meeting of shareholder|"
    "litigation|lawsuit|legal proceeding|investigation|audit|stock split|dividend|tender offer|"
    "reorganization|bankruptcy|asset acquisition|asset sale|sale|purchase|investment|"
    "partnership|collaboration|agreement|contract|license agreement|business acquisition|"
    "restructuring plan|exchange offer|exercise|tabletop exercise|"
    # places without a referent
    "jurisdiction|foreign jurisdiction|country|foreign country|other country|region|"
    "international|worldwide|global|abroad|overseas|elsewhere|location|area|territory|"
    "state and local government|state government|local government|non us government|"
    "foreign government|government contract|government funding|government regulation"
)
def _alt(words: str) -> str:
    """Regex alternation of word lists, normalised with name_key so they match keys (singular tokens)."""
    forms = {name_key(w) for w in words.split("|") if w.strip()}
    return "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True))


_PLACEHOLDER_TAIL = r"( [a-z]| [0-9]+| [ivx]+| x| y| z)?"
_GENERIC_RE = re.compile(rf"^(?:(?:{_alt(_MODIFIERS)}) )*(?:{_alt(_HEADS)}){_PLACEHOLDER_TAIL}$")
_PLACEHOLDER_RE = re.compile(
    r"^(abc|xyz|acme|techco|fooco|company [a-z]|product [a-z]|supplier [a-z]|customer [a-z]|"
    r"john doe|jane doe|example|sample|n a|na|none|unknown|various|other|others)(\b.*)?$")

# Event categories: boilerplate risk-factor words that name a kind of event, not one event
# ("natural disaster", "pandemic", "terrorism"). Kept or dropped by a switch (user decision).
_EVENT_MODS = (
    "other|severe|extreme|major|significant|catastrophic|global|future|potential|natural|man made|"
    "widespread|large scale|regional|public health|health|geopolitical|military|political|social|"
    "economic|cyber|cybersecurity|security|information security|weather|climate|climate related|"
    "physical|unforeseen|unexpected|similar|business|adverse|international|disease|public health")
_EVENT_HEADS = (
    "natural disaster|disaster|pandemic|epidemic|outbreak|public health crisis|health crisis|"
    "public health emergency|terrorism|terrorist attack|terrorist act|act of terrorism|war|warfare|"
    "act of war|hostilities|conflict|military conflict|armed conflict|civil unrest|unrest|riot|"
    "political instability|instability|catastrophe|catastrophic event|event|weather|weather event|"
    "weather condition|climate change|hurricane|storm|tornado|flood|flooding|earthquake|wildfire|fire|"
    "drought|tsunami|cyberattack|cyber attack|cybersecurity incident|cyber incident|"
    "security breach|data breach|breach|cybersecurity attack|attack|ransomware attack|"
    "power outage|outage|strike|work stoppage|labor dispute|recession|economic downturn|downturn|"
    "inflation|crisis|financial crisis|disruption|shortage|accident|explosion|act of god|"
    "geopolitical event|geopolitical tension|trade war|tariff|sanction|government shutdown|issue|"
    "variant")
_EVENT_CATEGORY_RE = re.compile(rf"^(?:(?:{_alt(_EVENT_MODS)}) )*(?:{_alt(_EVENT_HEADS)})$")


# Type families: FinReflectKG entity types are noisy (banks and auditors typed ORG_REG, "nyse" typed
# ORG_REG or FIN_MARKET, "natural gas" typed PRODUCT or RAW_MATERIAL). Names are merged within a
# family; across families only when one family clearly dominates (build script).
TYPE_FAMILY = {
    "ORG": "company", "COMP": "company",
    "ORG_REG": "authority", "ORG_GOV": "authority",
    "FIN_MARKET": "market",
    "GPE": "place",
    "PRODUCT": "goods", "RAW_MATERIAL": "goods", "LOGISTICS": "goods",
    "EVENT": "event",
    "SECTOR": "sector",
}

# In the sector family a bare industry word ("technology", "energy", "real estate") names a sector,
# so only words that never name one are generic there.
_SECTOR_MODS = "new|other|certain|various|key|our|related|adjacent|competitive|target|existing|global"
_SECTOR_HEADS = (
    "industry|sector|market|segment|business|competition|competitive environment|competitive market|"
    "competitive landscape|research and development|industry and market consideration|industrial market|"
    "industrial application|end market|customer|other|economy|area|field|space")
_SECTOR_GENERIC_RE = re.compile(rf"^(?:(?:{_alt(_SECTOR_MODS)}) )*(?:{_alt(_SECTOR_HEADS)})$")


def is_generic(key: str, family: str | None = None) -> bool:
    """`key` is name_key(raw). True for placeholders and generic role/type/function words."""
    k = key.strip()
    if not k or len(k) <= 1 or k.isdigit():
        return True
    if _PLACEHOLDER_RE.match(k):
        return True
    if family == "sector":
        return bool(_SECTOR_GENERIC_RE.match(k))
    return bool(_GENERIC_RE.match(k))


def is_event_category(key: str) -> bool:
    return bool(_EVENT_CATEGORY_RE.match(key.strip()))


def first_or_none(it: Iterable):
    for x in it:
        return x
    return None
