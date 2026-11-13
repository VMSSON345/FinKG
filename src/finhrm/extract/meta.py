"""Reporting entity name, auditor, listing exchange, head-office province (pilot v0)."""

from __future__ import annotations

import re
from collections import Counter

from .ocr_doc import OcrDoc, fold

ENTITY_START = re.compile(r"^(ngan hang|cong ty|tong cong ty|tap doan)")

# Canonical auditor brands, matched on accent-folded text. Order matters (first match wins).
AUDITOR_BRANDS: list[tuple[str, str]] = [
    (r"deloitte", "Deloitte Việt Nam"),
    (r"kpmg", "KPMG Việt Nam"),
    (r"pwc|pricewaterhouse", "PwC Việt Nam"),
    (r"ernst|\bey viet nam", "Ernst & Young Việt Nam"),
    (r"grant thornton", "Grant Thornton Việt Nam"),
    (r"\ba ?& ?c\b|kiem toan va tu van a&c|baker tilly", "A&C"),
    (r"\baasc\b", "AASC"),
    (r"\bafc\b", "AFC Việt Nam"),
    (r"\buhy\b", "UHY"),
    (r"\bbdo\b", "BDO Việt Nam"),
    (r"mazars", "Forvis Mazars Việt Nam"),
    (r"\brsm\b", "RSM Việt Nam"),
    (r"crowe", "Crowe Việt Nam"),
    (r"\bvaco\b", "VACO"),
    (r"cpa viet ?nam", "CPA Việt Nam"),
    (r"nhan tam viet", "Nhân Tâm Việt"),
    (r"moore|\baisc\b", "Moore AISC"),
    (r"\bdfk\b", "DFK Việt Nam"),
    (r"\bifc\b", "IFC"),
    (r"\bsao viet\b", "Sao Việt"),
    (r"\ban viet\b", "An Việt"),
    (r"\basco\b", "ASCO"),
    (r"vietland", "Vietland"),
    (r"\bdat viet\b", "Đất Việt"),
    (r"\bchuan viet\b|vietvalues", "Chuẩn Việt (Vietvalues)"),
    (r"\bpkf\b", "PKF"),
    (r"\bfac\b", "FAC"),
    (r"e-?jung", "E-Jung"),
    (r"\baac\b", "AAC"),
    (r"\bavn\b", "AVN"),
    (r"tu van ke toan va kiem toan viet nam|\bava\b", "AVA"),
]

EXCHANGE_PATTERNS = [
    ("UPCoM", r"upcom|thi truong (giao dich )?(chung khoan )?(cua )?cac cong ty (dai chung )?chua niem yet"),
    ("HOSE", r"\bhose\b|\bhsx\b|so giao dich chung khoan (thanh pho |tp\.? ?)?(ho chi minh|hcm)"),
    ("HNX", r"\bhnx\b|so giao dich chung khoan ha noi"),
]

PROVINCES = [
    "Hà Nội", "Hồ Chí Minh", "Hải Phòng", "Đà Nẵng", "Cần Thơ", "An Giang", "Bà Rịa - Vũng Tàu", "Bắc Giang",
    "Bắc Kạn", "Bạc Liêu", "Bắc Ninh", "Bến Tre", "Bình Định", "Bình Dương", "Bình Phước", "Bình Thuận",
    "Cà Mau", "Cao Bằng", "Đắk Lắk", "Đắk Nông", "Điện Biên", "Đồng Nai", "Đồng Tháp", "Gia Lai", "Hà Giang",
    "Hà Nam", "Hà Tĩnh", "Hải Dương", "Hậu Giang", "Hòa Bình", "Hưng Yên", "Khánh Hòa", "Kiên Giang", "Kon Tum",
    "Lai Châu", "Lâm Đồng", "Lạng Sơn", "Lào Cai", "Long An", "Nam Định", "Nghệ An", "Ninh Bình", "Ninh Thuận",
    "Phú Thọ", "Phú Yên", "Quảng Bình", "Quảng Nam", "Quảng Ngãi", "Quảng Ninh", "Quảng Trị", "Sóc Trăng",
    "Sơn La", "Tây Ninh", "Thái Bình", "Thái Nguyên", "Thanh Hóa", "Thừa Thiên Huế", "Tiền Giang", "Trà Vinh",
    "Tuyên Quang", "Vĩnh Long", "Vĩnh Phúc", "Yên Bái",
]
_PROV_FOLDED = sorted(((fold(p).replace(" - ", " "), p) for p in PROVINCES), key=lambda x: -len(x[0]))
_PROV_ALIASES = {"tp hcm": "Hồ Chí Minh", "tp.hcm": "Hồ Chí Minh", "tphcm": "Hồ Chí Minh", "sai gon": "Hồ Chí Minh",
                 "vung tau": "Bà Rịa - Vũng Tàu", "hue": "Thừa Thiên Huế", "thanh hoa": "Thanh Hóa", "hoa binh": "Hòa Bình",
                 "khanh hoa": "Khánh Hòa"}


def province_of(address: str | None) -> str | None:
    """Last Vietnamese province mentioned in an address (addresses end with the province)."""
    if not address:
        return None
    f = fold(address).replace("-", " ")
    f = re.sub(r"\s+", " ", f)
    best: tuple[int, str] | None = None
    for key, name in _PROV_FOLDED + [(k, v) for k, v in _PROV_ALIASES.items()]:
        for m in re.finditer(r"(?<![a-z])" + re.escape(key) + r"(?:(?![a-z])|(?=viet ?nam))", f):  # "Minh" glued to "Việt Nam"
            if best is None or m.start() > best[0]:
                best = (m.start(), name)
    return best[1] if best else None


NOT_NAME_LINE = re.compile(r"^(bao cao|thong tin|cong hoa|so[: ]|muc luc|dia chi|doc lap|ngay|cho nam|tai ngay|=)")


def _is_caps(t: str) -> bool:
    return bool(t) and t.upper() == t and bool(re.search(r"[A-ZÀ-Ỹ]", t))


def reporting_entity(doc: OcrDoc) -> str:
    """First all-caps entity line in the title pages; wrapped continuation lines are joined
    when they contain Vietnamese diacritics (English translations are skipped)."""
    lines = doc.lines[:120]
    for i, line in enumerate(lines):
        t = re.sub(r"<[^>]+>", " ", line).strip()
        if t and len(t) < 160 and _is_caps(t) and ENTITY_START.match(fold(t)):
            name = t
            for nxt in lines[i + 1:i + 3]:
                n = re.sub(r"<[^>]+>", " ", nxt).strip()
                if not (_is_caps(n) and len(n) < 70) or NOT_NAME_LINE.match(fold(n)):
                    break
                if fold(n) == n.lower():  # no diacritics: likely the English name
                    break
                name += " " + n
            return re.sub(r"\s+", " ", name)
    return ""


BRAND_ONLY = re.compile(r"deloitte|kpmg|pwc|pricewaterhouse|ernst|grant thornton")
# "Công ty [TNHH] <words> kiểm toán <words>": the middle words allow names like "Công ty TNHH Dịch vụ
# Tư vấn Tài chính Kế toán và Kiểm toán Phía Nam"; an optional "(ALIAS)" may follow.
AUDIT_FIRM_RE = re.compile(r"cong ty (?:[a-z0-9&]+ ){0,10}?kiem toan(?: [a-z0-9&]+){0,7}(?: \([a-z0-9 .&-]{2,16}\))?")
# Words that end a firm name inside a sentence ("... Kiểm toán Phía Nam là đơn vị được chỉ định ...").
FIRM_SENTENCE = {"la", "da", "duoc", "de", "thuc", "cua", "se", "ve", "do", "boi", "trong", "theo", "cho", "nhu",
                 "nay", "ma", "voi", "dua", "tiep"}
FIRM_TAIL_STOP = FIRM_SENTENCE | {"ky", "ngay", "chap", "doc", "khac", "nha", "noi", "thanh", "vien"}
FIRM_GENERIC = {"cong", "ty", "tnhh", "tnh", "co", "phan", "cp", "mtv", "mot", "thanh", "vien", "hang", "kiem", "toan",
                "va", "tu", "van", "dich", "vu", "tai", "chinh", "ke", "doc", "lap", "khac", "nha", "nuoc", "noi", "bo"}


def audit_firms(f: str) -> list[str]:
    """Audit-firm names in a line of accent-folded text. Format problems handled: a firm named
    only by brand ("Deloitte Việt Nam"), names with an alias in parentheses, a sentence that
    merely says "Công ty kiểm toán khác" or "Kiểm toán Nhà nước" (no distinctive word: rejected),
    and the OCR dropping the last letter of "TNHH"."""
    out = []
    pos = 0
    while (m := AUDIT_FIRM_RE.search(f, pos)):
        seg = m.group(0)
        inner = seg.rfind("cong ty ")
        if inner > 0:  # "Công ty A đã được kiểm toán bởi Công ty B": the last "công ty" starts the name
            pos = m.start() + inner
            continue
        pos = m.end()
        head, _, tail = seg.partition("kiem toan")
        if set(head.split()) & FIRM_SENTENCE:     # "công ty đã được kiểm toán": a sentence, not a name
            continue
        words = []
        for w in tail.split(" "):
            if w in FIRM_TAIL_STOP:
                break
            words.append(w)
        seg = re.sub(r"\btnh\b", "tnhh", (head + "kiem toan" + " ".join(words)).strip())
        if any(w not in FIRM_GENERIC for w in re.findall(r"[a-z0-9&]+", seg)):
            out.append(seg)
    if not out and BRAND_ONLY.search(f):
        out.append(f)  # brand named without "Công ty TNHH Kiểm toán ..."
    return out


def _wrapped_caps(lines: list[str], i: int) -> str:
    """Text of line i; an all-caps line is joined with the next non-empty all-caps line (a firm
    name in a signature block wraps: "CÔNG TY TNHH KIỂM TOÁN" / "VÀ THẨM ĐỊNH GIÁ VIỆT NAM")."""
    t = re.sub(r"<[^>]+>", " ", lines[i]).strip()
    if t and _is_caps(t) and len(t) < 70:
        for nxt in lines[i + 1:i + 4]:
            n = re.sub(r"<[^>]+>", " ", nxt).strip()
            if n:
                if _is_caps(n) and len(n) < 70:
                    return t + " " + n
                break
    return t


def auditor(doc: OcrDoc) -> tuple[str | None, int | None]:
    """Audit firm that signed the independent auditor's report: mentions on the report's pages
    (the heading "Báo cáo kiểm toán độc lập" outside the table of contents, and the two pages
    after it) weigh 3, mentions elsewhere in the first 16 pages weigh 1."""
    report_pages: set[int] = set()
    for i, line in enumerate(doc.lines):
        if "bao cao kiem toan doc lap" in fold(line) and len(line) < 120:
            p = doc.line_pages[i]
            if p > 1:  # skip the table of contents
                report_pages.update({p, p + 1, p + 2})
    votes: Counter[str] = Counter()
    first_page: dict[str, int] = {}
    aliases: dict[str, str] = {}  # "(AASCs)" printed after a name on some other page
    for i in range(len(doc.lines)):
        p = doc.line_pages[i]
        if p > 16:
            break
        f = fold(_wrapped_caps(doc.lines, i))
        if "kiem toan" not in f and not BRAND_ONLY.search(f):
            continue
        for seg in audit_firms(f):
            w = 3 if p in report_pages else 1
            for pat, brand in AUDITOR_BRANDS:
                if re.search(pat, seg):
                    votes[brand] += w
                    first_page.setdefault(brand, p)
                    break
            else:
                alias = re.search(r" \([a-z0-9 .&-]{2,16}\)$", seg)
                name = re.sub(r"\s+(viet nam|chi nhanh.*)$", "", seg[:alias.start()] if alias else seg).strip(" ,.")
                votes[name] += 2 if p in report_pages else 1
                first_page.setdefault(name, p)
                if alias:
                    aliases.setdefault(name, alias.group(0))
    if not votes:
        return None, None
    best = votes.most_common(1)[0][0]
    return best + aliases.get(best, ""), first_page[best]


ABBREV_BEFORE_DOT = {"tp", "q", "p", "tx", "tt", "h", "x"}
SUBJECT_RE = re.compile(
    r"co phieu (pho thong )?cua (cong ty|ngan hang|tong cong ty|tap doan)|"
    r"(cong ty|ngan hang|tong cong ty|tap doan) (da |duoc |chinh thuc |hien |nay |dang )*(niem yet|dang ky giao dich|giao dich)|"
    r"ma (chung khoan|co phieu|giao dich)")
# The reporting entity itself ("Công ty đã đăng ký giao dịch ..."), not "Công ty con ..." or "các công ty niêm yết".
SELF_SUBJECT_RE = re.compile(
    r"(?<![a-z])(cong ty|ngan hang|tong cong ty|tap doan) (da |duoc |chinh thuc |hien |nay |dang )*"
    r"(niem yet|dang ky giao dich|chuyen san)")
LISTING_VERB = re.compile(r"niem yet|dang ky giao dich|chuyen san|giao dich (tren|tai)|chap thuan giao dich")
DELISTING = re.compile(r"huy niem yet|rut niem yet|dinh chi giao dich")
TRANSITION = re.compile(r"chuyen (du lieu |san |giao dich |niem yet )?[^.]{0,80}?(sang|den|ve)\b")
LISTING_CLUSTER_LINES = 12
EXCHANGE_MAX_PAGE = 70


def split_sentences(f: str) -> list[str]:
    """Split accent-folded text at full stops, but not after 'TP.', 'Q.', 'P.' ('Sở Giao dịch Chứng
    khoán TP. Hồ Chí Minh' is one phrase)."""
    out, start = [], 0
    for m in re.finditer(r"\.\s+", f):
        before = re.search(r"([a-z]+)$", f[start:m.start()])
        if before and before.group(1) in ABBREV_BEFORE_DOT:
            continue
        out.append(f[start:m.start()])
        start = m.end()
    out.append(f[start:])
    return out


def _named_exchange(sent: str) -> str | None:
    """Exchange named in a sentence; for a transfer ("chuyển từ UPCoM sang HOSE") the one after
    "sang"/"đến"/"về", otherwise the first one named."""
    t = TRANSITION.search(sent)
    scope = sent[t.end():] if t else sent
    best = None
    for name, pat in EXCHANGE_PATTERNS:
        m = re.search(pat, scope)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), name)
    return best[1] if best else None


def exchange(doc: OcrDoc) -> str | None:
    """Exchange of the reporting entity's own shares at the end of the year. Sentences that list or
    register the entity's shares (subject = the company or its own ticker; subsidiaries, bonds and
    funds rejected) are events in document order; a delisting sentence removes the exchange it
    names. Reports tell the history in one place ("listed on HOSE in 2008 ... cancelled 2014 ...
    traded on UPCoM since 2015"), so the answer is the last event of the first group of events
    that lie within LISTING_CLUSTER_LINES lines of each other. Without any such sentence, the
    disclosure letter's addressee "Kính gửi: Sở Giao dịch Chứng khoán TP. HCM" gives HOSE (an
    addressee in Hà Nội is ambiguous between HNX and UPCoM and gives nothing)."""
    ticker = doc.ticker.lower()
    events: list[tuple[int, str | None]] = []  # (line index, exchange); None = delisting
    for i, line in enumerate(doc.lines):
        if doc.line_pages[i] > EXCHANGE_MAX_PAGE:
            break
        if "<table" in line:  # a flattened table row is not a sentence about the entity's own shares
            continue
        f = fold(line)
        if not LISTING_VERB.search(f) and not DELISTING.search(f):
            continue
        for sent in split_sentences(f):
            if not (LISTING_VERB.search(sent) or DELISTING.search(sent)):
                continue
            own_ticker = re.search(r"(?<![a-z0-9])" + re.escape(ticker) + r"(?![a-z0-9])", sent)
            self_subject = SELF_SUBJECT_RE.search(sent)
            own_shares = re.search(r"co phieu (pho thong )?cua (cong ty|ngan hang|tong cong ty|tap doan)(?! (con|lien))", sent)
            if not (own_ticker or self_subject or own_shares or (SUBJECT_RE.search(sent) and "co phieu" in sent)):
                continue
            if re.search(r"chua niem yet|trai phieu|chung chi quy|cong ty con|cong ty lien ket", sent)                     and not (own_ticker or own_shares):
                continue
            name = _named_exchange(sent)
            if name is None:
                continue
            events.append((i, None if DELISTING.search(sent) and not TRANSITION.search(sent) else name))
    if events:
        cluster = [events[0]]
        for ev in events[1:]:
            if ev[0] - cluster[-1][0] > LISTING_CLUSTER_LINES:
                break
            cluster.append(ev)
        current = None
        for _, name in cluster:
            if name is not None:
                current = name
        if current:
            return current
    for i, line in enumerate(doc.lines[:60]):
        if re.search(r"kinh gui", fold(line)):
            near = fold(" ".join(re.sub(r"<[^>]+>", " ", x) for x in doc.lines[i:i + 8]))
            hose = re.search(r"so giao dich chung khoan (thanh pho |tp\.? ?)?(ho chi minh|hcm)|\bhose\b|\bhsx\b", near)
            hanoi = re.search(r"so giao dich chung khoan (thanh pho |tp\.? ?)?ha noi|\bhnx\b", near)
            return "HOSE" if hose and not hanoi else None
    return None


HQ_KEY = re.compile(r"(?<![a-z])(tru so(?: chinh| dang ky| giao dich| hoat dong| lam viec)?|"
                    r"dia chi(?: tru so(?: chinh)?| dang ky| giao dich)?)(?![a-z])")
HQ_STRONG = re.compile(r"tru so|dang ky")
# Not the reporting entity's own head office: auditors, branches, subsidiaries, other parties.
HQ_NOT_OWN = re.compile(r"kiem toan|chi nhanh|van phong dai dien|cong ty con|lien ket|lien doanh|cong ty me\b|"
                        r"website|email|dien thoai|noi nhan|dia diem")
HQ_MAX_PAGE = 45
# The preceding lines introduce the auditor ("Đơn vị kiểm toán", "Công ty TNHH Kiểm toán X"): its address is not the entity's.
HQ_AUDITOR_CTX = re.compile(r"(don vi|cong ty|to chuc|ten) (tnhh |co phan )?kiem toan|kiem toan vien")


def _address_after(folded: str, end: int, limit: int = 260) -> str:
    """Folded text of the address that follows a head-office keyword: up to a full stop (not
    after 'TP.', 'Q.', 'P.'), a semicolon, or an ' va ' that comes after a province was named."""
    tail = folded[end:end + limit]
    for m in re.finditer(r"\.\s|;\s|\s(?:va|and)\s", tail):
        before = re.search(r"([a-z]+)$", tail[:m.start()])
        if m.group(0).startswith(".") and before and before.group(1) in ABBREV_BEFORE_DOT:
            continue
        if m.group(0).strip() in ("va", "and") and not province_of(tail[:m.start()]):
            continue  # "Tầng 2, 5, 11 và 12, Quận 1, TP. HCM": the address has not ended yet
        return tail[:m.start()]
    return tail


def _text_units(doc: OcrDoc, max_page: int) -> list[tuple[int, str]]:
    """(page, text) of every text line and table row up to max_page; the distinct cells of a
    table row are joined with spaces."""
    tables = {t.line_no: t for t in doc.tables}
    out = []
    for i, line in enumerate(doc.lines):
        page = doc.line_pages[i]
        if page > max_page:
            break
        if i in tables:
            for row in tables[i].grid:
                cells = [c for k, c in enumerate(row) if c and (k == 0 or c != row[k - 1])]
                if cells:
                    out.append((page, " ".join(cells)))
        elif line.strip() and not line.startswith("====="):
            out.append((page, line.strip()))
    return out


def headquarters(doc: OcrDoc) -> str | None:
    """Province of the reporting entity's head office, voted over the "Trụ sở chính ...",
    "Địa chỉ ..." lines and table rows of the first pages. Format problems handled: the address
    is in the same cell/line as the keyword or in the next unit (a label cell "Trụ sở chính" with
    the address in the next cell or line); the keyword may be preceded by "-" or a number or a
    subject ("Công ty có trụ sở chính tại"); auditors, branches and subsidiaries use the same
    keywords (rejected by HQ_NOT_OWN and by an auditor mention in the preceding units); the last
    province named in the address is the province ("Phường Hà Nội, Quận 1, TP. HCM")."""
    votes: Counter[str] = Counter()
    first: dict[str, int] = {}
    units = _text_units(doc, HQ_MAX_PAGE)
    folded = [fold(t) for _, t in units]
    for k, (page, _) in enumerate(units):
        after_auditor = bool(HQ_AUDITOR_CTX.search(" ".join(folded[max(0, k - 3):k])))
        sentences = split_sentences(folded[k])
        for j, f in enumerate(sentences):
            m = HQ_KEY.search(f)
            if not m or len(f) > 600 or m.start() > 40 or HQ_NOT_OWN.search(f[:m.start()]):
                continue
            if after_auditor and not HQ_STRONG.search(m.group(0)):  # a bare "Địa chỉ" under the auditor's name
                continue
            # The address follows the keyword in the same sentence, or (a label alone) fills the next unit(s).
            if len(f) - m.end() >= 12 or j + 1 < len(sentences):
                tails = [f[m.end():]]
            else:
                tails = [folded[k + 1] if k + 1 < len(folded) else "", " ".join(folded[k + 1:k + 3])]
            prov = None
            for tail in tails:
                address = _address_after(tail, 0)
                if not HQ_NOT_OWN.search(address):
                    prov = province_of(address)
                if prov:
                    break
            if prov:
                votes[prov] += (3 if HQ_STRONG.search(m.group(0)) else 1) + (1 if page <= 25 else 0)
                first.setdefault(prov, page)
    if not votes:
        return None
    return max(votes, key=lambda p: (votes[p], -first[p]))
