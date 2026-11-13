"""Board of directors, executive board and supervisory board (pilot v0).

Scans the first pages (company information + management report) line by line; tables are
read row by row. A heading switches the current body; person rows start with an honorific
(Ông/Bà/Mr/Ms). Titles are matched on accent-folded text, which also absorbs common OCR
errors ("Chú tịch" -> "chu tich").
"""

from __future__ import annotations

import re
from datetime import date

from .ocr_doc import OcrDoc, fold
from .schema import Officer, Provenance

EXTRACTOR = "officers_v0"
MAX_PAGE = 14

HONORIFIC = re.compile(r"(?<![\wÀ-ỹ])(Ông|Bà|ÔNG|BÀ|Mr\.?|Ms\.?|Mrs\.?|Madam|Dr\.?|TS\.?|PGS\.?)\s+(?=[A-ZÀ-ỸĐ])")
TITLE_RE = re.compile(
    r"pho chu tich|chu tich|pho tong giam doc|tong giam doc|pho giam doc|giam doc|"
    r"thanh vien|uy vien|ke toan truong|truong ban|truong phong|nguoi phu trach"
)
TITLE_START_TOKENS = {"chu", "pho", "tong", "thanh", "uy", "giam", "ke", "truong", "kiem", "doc", "nguoi"}
NOTE_RE = re.compile(r"^\W*(xin )?(mienh? nhiem|tu nhiem|tu chuc|thoi |nghi huu|bo nhiem|tai bo nhiem)")
LEFT_RE = re.compile(r"mienh? nhiem|tu nhiem|tu chuc(?! danh)|thoi (giu|lam|dam nhiem)|nghi huu|den ngay|het nhiem ky|tu tran|ket thuc")
JOIN_RE = re.compile(r"bo nhiem|tu ngay|bau")
APPOINT_RE = re.compile(r"bo nhiem|tai cu|bau")  # "từ ngày" also ends "từ nhiệm từ ngày ...": not an appointment
DATE_RE = re.compile(r"(\d{1,2})\s*[/.-]\s*(\d{1,2})\s*[/.-]\s*(\d{4})|ngay (\d{1,2}) thang (\d{1,2}) nam (\d{4})")


def _body_mentions(f: str) -> set[str]:
    out = set()
    if re.search(r"hoi dong (quan tri|thanh vien)|\bhdqt\b", f):
        out.add("board")
    if re.search(r"ban (tong )?giam doc|ban dieu hanh|hoi dong dieu hanh", f) or re.fullmatch(r"\s*(tong )?giam doc\s*:?\s*", f):
        out.add("executive")
    if re.search(r"ban kiem soat", f):
        out.add("supervisory")
    if re.search(r"ban kiem toan", f):  # audit committee / internal audit board
        out.add("other")
    return out


HEADING_CELL = re.compile(r"^(cac thanh vien )?(hoi dong (quan tri|thanh vien|dieu hanh)|ban (tong )?giam doc|ban dieu hanh|ban kiem soat|(uy )?ban kiem toan)\b")
# A row | Tổng Giám đốc | Bà X | Tổng Giám đốc |: the first cell labels the body when another cell holds the title.
BARE_EXEC_LABEL = re.compile(r"^(tong )?giam doc\s*:?$")

STOP_RE = re.compile(
    r"^nguoi dai dien|nguoi dai dien theo phap luat|cong ty kiem toan|don vi kiem toan|kiem toan vien|tru so|"
    r"trach nhiem cua|xac nhan cua|cam ket cua|bao cao kiem toan doc lap|giay chung nhan|von dieu le"
)


REAPPOINT_RE = re.compile(r"tai bo nhiem|bo nhiem lai|tai cu")
CONCURRENT_DUTY = re.compile(r"kiem (?:quan ly|phu trach)")
# Page header that repeats a section title on a continuation page: "(tiếp theo)" / "(tiep theo)" / "(cont.)".
CONTINUED_RE = re.compile(r"\(\s*(?:tiep theo|tiep|cont(?:inued|\.)?)\s*\)")
# A deputy who runs the company: "Phó Tổng Giám đốc (Phụ trách điều hành)".
IN_CHARGE_RE = re.compile(r"phu trach\s*(?:dieu hanh|hoat dong|cong ty)|dieu hanh (?:hoat dong )?cong ty")

# Fiscal period of the report: "năm tài chính kết thúc ngày 30/09/2024", "cho năm tài chính từ 01/10/2023 đến
# 30/09/2024", "Năm 2024 (từ 01/10/2023 đến 30/09/2024)". The leading phrase is followed by the date(s).
FY_END_RE = re.compile(r"(?:nam|ky|nien do)(?: tai chinh| ke toan)? (?:ket thuc|tai)\s*(?:vao\s+)?")
FY_RANGE_RE = re.compile(r"(?:nam|ky|nien do)(?: tai chinh| ke toan)?(?: \d{4})?\s*\(?\s*tu\s+")


def _parse_dates(f: str) -> list[date]:
    out = []
    for m in DATE_RE.finditer(f):
        g = [x for x in m.groups() if x is not None]
        try:
            out.append(date(int(g[2]), int(g[1]), int(g[0])))
        except ValueError:
            pass
    return out


def _dated_events(f: str) -> list[tuple[date, int, str]]:
    """(date, position, 'left' | 'joined') for each leaving / appointment phrase of a title
    segment that is followed by a date."""
    out = []
    for pat, kind in ((LEFT_RE, "left"), (APPOINT_RE, "joined")):
        for m in pat.finditer(f):
            ds = _parse_dates(f[m.end():m.end() + 45])
            if ds:
                out.append((ds[0], m.start(), kind))
    return out


TITLE_PAIRS = {("chu", "tich"), ("thanh", "vien"), ("uy", "vien"), ("tong", "giam"), ("giam", "doc"),
               ("ke", "toan"), ("truong", "ban"), ("kiem", "soat"), ("nguoi", "phu"), ("doc", "lap")}


def _starts_title(ft: str, nxt: str) -> bool:
    if ft == "pho" and nxt.split(" ")[0] in {"chu", "tong", "giam"}:
        return True
    return (ft, nxt.split(" ")[0]) in TITLE_PAIRS


def _split_persons(text: str) -> list[str]:
    text = re.sub(r"(?<=[a-zà-ỹ\.])(?=(Ông|Bà|ÔNG|BÀ|Dr|TS|PGS)\s)", " ", text)
    starts = [m for m in HONORIFIC.finditer(text)]
    names = []
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        chunk = text[m.end():end]
        toks = []
        raw_toks = re.split(r"\s+", chunk.strip())
        for j, tok in enumerate(raw_toks):
            t = tok.strip(",;:")
            if not t or not (t[0].isupper()) or re.search(r"[\d(]", t):
                break
            ft = fold(t)
            nxt = fold(raw_toks[j + 1]) if j + 1 < len(raw_toks) else ""
            if _starts_title(ft, nxt) and (len(toks) >= 2 or not toks):  # "Ông Tổng Giám đốc": no name follows
                break
            toks.append(t)
            if len(toks) >= 6 or tok.endswith((",", ";", ":")):
                break
        # Glued title, e.g. "Nguyễn Văn KhoaTổng" -> drop the glued part.
        if toks:
            m2 = re.match(r"^(.*?[a-zà-ỹ])([A-ZÀ-ỸĐ][a-zà-ỹ]+)$", toks[-1])
            # [A-ZÀ-ỸĐ] spans code points and also matches accented lowercase letters ("Thùy" -> "Th" + "ùy"),
            # so the glued part must really start with an uppercase letter.
            if m2 and m2.group(2)[0].isupper() and fold(m2.group(2)) in TITLE_START_TOKENS:
                toks[-1] = m2.group(1)
        if 2 <= len(toks) <= 6:
            names.append(" ".join(toks))
    return names


# The top executive post: "Tổng Giám đốc" (not "Phó Tổng Giám đốc", not the heading "Ban Tổng Giám đốc"),
# or a title that is just "Giám đốc" ("Giám đốc Khối ...", "Giám đốc Cao cấp - Tài chính" are not).
# A date note after the bare title ("Giám đốc (Miễn nhiệm ngày ...)") does not make it another post.
CEO_TITLE = re.compile(r"(?<!ban )(?<!pho )tong giam doc(?! (tai chinh|khoi|chi nhanh|ngan hang (?!tmcp|thuong mai|tnhh|co phan|cp\b)))|"
                       r"^\W*(quyen )?giam doc( cong ty)?(?=\W*$|\s*\(|\s+(?:tai bo nhiem|bo nhiem|mien nhiem|tu nhiem|tu ngay|den ngay)\b)")


def _title_segments(tf: str, n_names: int) -> list[str]:
    """Split a folded title text into one segment per title occurrence. A title that follows "kiêm"
    continues the person's title ("Phó Tổng Giám đốc kiêm Giám đốc Khối X") unless splitting at every
    title is what makes the segments match the number of names (titles glued in one cell)."""
    def split(starts: list[int]) -> list[str]:
        return [tf[a:b] for a, b in zip(starts, starts[1:] + [len(tf)])] or [tf]

    every = [m.start() for m in TITLE_RE.finditer(tf) if not tf[:m.start()].endswith("ban ")]  # "Ban Tổng Giám đốc" is a body
    # "kiêm", a dash or a slash joins two titles of one person ("Thành viên/ Tổng giám đốc").
    merged = [p for p in every if not tf[:p].endswith("kiem ") and not tf[:p].rstrip().endswith(("-", "–", "/"))]
    return split(every) if len(every) == n_names and len(merged) != n_names else split(merged)


def _latest_started(current: list[str]) -> str:
    """Among the title segments in force of one person ("Thành viên Từ ngày 27/6/2018 | Quyền Chủ tịch
    Từ ngày 27/11/2024") take the highest post (chairman / CEO, then vice / deputy, then the rest) and,
    among equals, the one that started last, provided at least two of them carry a start date;
    otherwise the first. The rank comes first so that a later, lower title ("Chủ tịch từ 2020 |
    Thành viên từ 2024") does not hide a top post that is still in force."""
    starts = [(ds[0] if (ds := _parse_dates(sg)) else None) for sg in current]
    if sum(d is not None for d in starts) < 2:
        return current[0]

    def rank(sg: str) -> int:
        return max({"chairman": 2, "vice_chairman": 1}.get(_role("board", sg), 0),
                   {"ceo": 2, "deputy_ceo": 1}.get(_role("executive", sg), 0))

    best = max(range(len(current)), key=lambda i: (rank(current[i]), starts[i] or date.min, -i))
    return current[best]


def _role(body: str, title_f: str) -> str:
    if body == "board":
        if "pho chu tich" in title_f:
            return "vice_chairman"
        if "chu tich" in title_f:
            return "chairman"
        return "member"
    if body == "executive":
        if "ke toan truong" in title_f:
            return "chief_accountant"
        if re.search(r"pho (tong )?giam doc", title_f):
            return "deputy_ceo"
        if CEO_TITLE.search(title_f):
            return "ceo"
        return "other"
    return "member" if "truong ban" not in title_f else "chairman"


def _body_from_title(title_f: str) -> str | None:
    if "giam doc" in title_f or "ke toan truong" in title_f:
        return "executive"
    if "chu tich" in title_f or "hdqt" in title_f or "hoi dong" in title_f:
        return "board"
    if "kiem soat" in title_f or "truong ban" in title_f:
        return "supervisory"
    return None


def _is_title_line(f: str) -> bool:
    """A short line that begins with a position ("Chủ tịch", "- Phó Tổng Giám đốc ..."): the title of
    the person named just above. A heading that merely mentions a body ("5. Trách nhiệm của Ban
    Tổng Giám đốc") is not a title."""
    return len(f) < 120 and bool(TITLE_RE.match(re.sub(r"^[^a-z0-9]+", "", f)))


HONOR_ONLY = re.compile(r"^\s*((Ông|Bà|ÔNG|BÀ)\s*:?\s*){1,30}$")  # "Ông Bà Bà" or "Ông:" (honorific alone in its cell)


def camel_split(s: str) -> list[str]:
    """Split glued names: 'Mai Trần Thanh TrangLý Điền Sơn' -> ['Mai Trần Thanh Trang', 'Lý Điền Sơn']."""
    parts, cur = [], ""
    for ch in s:
        if cur and cur[-1].islower() and ch.isupper():
            parts.append(cur.strip())
            cur = ""
        cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _merge_honorific_column(cells: list[str]) -> list[str]:
    """| Ông Bà Bà | Name1Name2Name3 | -> | Ông Name1 Bà Name2 Bà Name3 |"""
    out = list(cells)
    for i, c in enumerate(out[:-1]):
        if c and HONOR_ONLY.match(c):
            hons = re.findall(r"Ông|Bà|ÔNG|BÀ", c)
            names = camel_split(out[i + 1])
            if len(names) == len(hons):
                out[i] = ""
                out[i + 1] = " ".join(f"{h} {n}" for h, n in zip(hons, names))
    return [c for c in out if c != ""] or out


DATE_COL_HEADER = re.compile(r"^(ngay )?(tai )?(bo nhiem|mien nhiem)$")
BARE_DATE = re.compile(r"^\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*\d{4}$")


def _label_date_columns(cells: list[str]) -> list[str]:
    """Rows under a header "Bổ nhiệm | Miễn nhiệm": a bare date is the appointment date, a second bare date
    right after it the dismissal date. Writes them as phrases ("bổ nhiệm ngày ...") so the usual
    serving-at-year-end logic applies."""
    out, run = [], 0
    for c in cells:
        if BARE_DATE.match(c.strip()):
            run += 1
            out.append(("bổ nhiệm ngày " if run == 1 else "miễn nhiệm ngày ") + c.strip())
        else:
            run = 0
            out.append(c)
    return out


NOTE_START = re.compile(r"tai bo nhiem|bo nhiem|mien nhiem|tu nhiem|tu chuc|tu ngay")


def _note_phrases(f: str) -> list[int]:
    """Start positions of the dated note phrases in a folded note cell ("Miễn nhiệm ngày 3/10/2024Bổ nhiệm
    ngày 3/10/2024"). A keyword opens a new phrase only after the previous one has a date."""
    starts: list[int] = []
    for m in NOTE_START.finditer(f):
        if not starts or _parse_dates(f[starts[-1]:m.start()]):
            starts.append(m.start())
    return starts


def _pair_titles_with_notes(other_cells: list[str]) -> str:
    """Title text of a row. When one cell holds several glued titles and another cell holds as many glued
    dated notes ("Chủ tịchChủ tịchThành viên" | "Miễn nhiệm ngày ...Bổ nhiệm ngày ...Miễn nhiệm ngày ..."),
    the i-th note belongs to the i-th title: interleave them so each title segment keeps its own note."""
    plain = " ".join(other_cells)
    title_cells = [c for c in other_cells if TITLE_RE.search(fold(c))]
    note_cells = [c for c in other_cells if not TITLE_RE.search(fold(c))]
    if len(title_cells) != 1 or len(note_cells) != 1:
        return plain
    t, n = title_cells[0], note_cells[0]
    ft, fn = fold(t), fold(n)
    if len(ft) != len(t) or len(fn) != len(n):  # offsets of the folded text must hold in the original
        return plain
    t_starts = [m.start() for m in TITLE_RE.finditer(ft) if not ft[:m.start()].endswith(("ban ", "kiem "))]
    n_starts = _note_phrases(fn)
    if len(t_starts) < 2 or len(t_starts) != len(n_starts) or t_starts[0] != 0:
        return plain
    if not all(_parse_dates(fn[a:b]) for a, b in zip(n_starts, n_starts[1:] + [len(fn)])):
        return plain
    t_parts = [t[a:b] for a, b in zip(t_starts, t_starts[1:] + [len(t)])]
    n_parts = [n[a:b] for a, b in zip(n_starts, n_starts[1:] + [len(n)])]
    return " ".join(f"{a} {b}" for a, b in zip(t_parts, n_parts))


def _units(doc: OcrDoc):
    """Yield (page, cells) for each text line or table row in the first pages."""
    tables = {t.line_no: t for t in doc.tables}
    for i, line in enumerate(doc.lines):
        page = doc.line_pages[i]
        if page > MAX_PAGE:
            break
        if i in tables:
            rows = []
            for row in tables[i].grid:
                # de-duplicate colspan copies while keeping order
                cells = []
                for c in row:
                    if not cells or cells[-1] != c:
                        cells.append(c)
                rows.append(_merge_honorific_column(cells))
            # Merge consecutive rows that repeat the same person cell (rowspan): one person,
            # several role/date rows.
            merged: list[list[str]] = []
            for cells in rows:
                name_cell = next((c for c in cells if HONORIFIC.search(c)), None)
                prev_name = next((c for c in merged[-1] if HONORIFIC.search(c)), None) if merged else None
                if name_cell is not None and name_cell == prev_name:
                    extra = [c for c in cells if c != name_cell and c not in merged[-1]]
                    merged[-1] = merged[-1] + extra
                else:
                    merged.append(cells)
            for cells in merged:
                yield page, cells
        elif line.strip() and not line.startswith("====="):
            yield page, [line.strip()]


def fiscal_year_end(doc: OcrDoc) -> date:
    """Last day of the report's fiscal year, read from the phrases of the first pages. Falls back to 31 December
    of the folder year. Only dates in the folder year count (comparative periods name the previous year); the
    most frequent date wins, the earliest on a tie."""
    seen: dict[date, list[int]] = {}
    pos = 0
    for i, line in enumerate(doc.lines):
        if doc.line_pages[i] > MAX_PAGE:
            break
        f = fold(re.sub(r"<[^>]+>", " ", line))
        for m in FY_END_RE.finditer(f):
            ds = _parse_dates(f[m.end():m.end() + 40])
            if ds:
                seen.setdefault(ds[0], []).append(pos)
                pos += 1
        for m in FY_RANGE_RE.finditer(f):
            ds = _parse_dates(f[m.end():m.end() + 70])
            if len(ds) >= 2 and ds[0] < ds[1]:
                seen.setdefault(ds[1], []).append(pos)
                pos += 1
    cands = {d: v for d, v in seen.items() if d.year == doc.year}
    if not cands:
        return date(doc.year, 12, 31)
    return max(cands, key=lambda d: (len(cands[d]), -cands[d][0]))


def _promote_acting_head(out: list[Officer]) -> None:
    """A company that lists no chief executive in office but one deputy "phụ trách điều hành" (in charge of
    operations): that deputy runs the company, so counts as the chief executive. Only when exactly one deputy
    carries the phrase (a glued title cell would give it to every person of the row)."""
    if any(o.body == "executive" and o.role == "ceo" and not o.left_during_year for o in out):
        return
    cands = [o for o in out if o.body == "executive" and o.role == "deputy_ceo" and not o.left_during_year
             and IN_CHARGE_RE.search(fold(o.raw_title))]
    if len(cands) == 1:
        cands[0].role = "ceo"


def extract_officers(doc: OcrDoc) -> list[Officer]:
    fy_end = fiscal_year_end(doc)
    out: list[Officer] = []
    body: str | None = None
    pending: list[tuple[str, int]] = []  # persons waiting for a title on the next unit

    index: dict[tuple[str, str], int] = {}

    def _not_serving(seg: str) -> bool:
        """True if the title segment says the person was not in office at FY end."""
        # "Tổng Giám đốc Kiêm quản lý điều hành khối X (đến ngày ...)": the date ends the concurrent
        # management duty, not the post itself.
        seg = CONCURRENT_DUTY.split(seg, maxsplit=1)[0]
        ds = _parse_dates(seg)
        # Dismissed and appointed again ("miễn nhiệm ngày 25/4, bổ nhiệm lại ngày 06/9"): the
        # latest dated event decides.
        events = _dated_events(seg)
        if {kind for _, _, kind in events} == {"left", "joined"}:
            _, _, last = max(events)
            if last == "joined" and max(d for d, _, _ in events) <= fy_end:
                return False
        if LEFT_RE.search(seg):
            # "từ ngày A đến ngày B": the leaving date is the last one.
            if not ds or max(ds) <= fy_end:
                return True
        if JOIN_RE.search(seg) and not REAPPOINT_RE.search(seg):
            if ds and min(ds) > fy_end:
                return True  # first appointed after FY end
        return False

    touched: list[int] = []  # indices in `out` of the persons added or updated by the latest emit

    def add(name: str, b: str, role: str, not_serving: bool, raw_title: str, page: int, conf: float) -> None:
        key = (b, fold(name))
        touched.append(index.get(key, len(out)))
        if key in index:
            # Same person listed again (another role or period): serving if any row says so.
            o = out[index[key]]
            # An undated row that repeats the same post ("- Tổng Giám đốc" under "Đại diện pháp luật") does not
            # reinstate a person whose dated row says that post ended or had not begun at FY end. A row with
            # another post (deputy until a date, then chief executive) still does.
            if o.left_during_year and not not_serving and (role != o.role or _parse_dates(fold(raw_title))):
                o.left_during_year = False
                o.role = role
            return
        index[key] = len(out)
        out.append(Officer(
            name=name, body=b, role=role, left_during_year=not_serving, raw_title=raw_title[:120],
            prov=Provenance(ticker=doc.ticker, year=doc.year, file=doc.rel, page=page,
                            extractor=EXTRACTOR, confidence=conf),
        ))

    def emit(names: list[str], titles: list[str], raw_title: str, page: int) -> None:
        tf_all = fold(raw_title)
        # One segment per title occurrence, so a date phrase stays with its own person.
        segs = _title_segments(tf_all, len(names))
        aligned = len(segs) == len(names)
        for k, name in enumerate(names):
            if len(names) == 1 and len(segs) > 1:
                # One person, several roles/periods: in office if any segment is current.
                current = [sg for sg in segs if not _not_serving(sg)]
                seg = _latest_started(current) if current else segs[-1]
                ns = not current
                m = TITLE_RE.search(seg)
                tf = m.group(0) if m else ""
                b = body if body in ("board", "executive", "supervisory") else _body_from_title(tf)
                if b is None:
                    continue
                if b == "board" and re.search(r"(tong )?giam doc|ke toan truong", seg) and not re.search(
                        r"chu tich|thanh vien|uy vien|hoi dong|kiem soat|truong ban", seg):
                    b = "executive"
                add(name, b, _role(b, seg), ns, raw_title, page, 0.8)
                if b == "board" and re.search(r"kiem (tong )?giam doc", tf_all):  # "kiêm" ends one segment, the title opens the next
                    add(name, "executive", "ceo", ns, raw_title, page, 0.8)
                continue
            if len(names) == 1:
                seg = tf_all
            elif k < len(segs):
                seg = segs[k]
            else:
                seg = ""
            m = TITLE_RE.search(seg)
            tf = m.group(0) if m else ""
            b = body if body in ("board", "executive", "supervisory") else _body_from_title(tf)
            if b is None and re.search(r"(?:kiem|/)\s*(?:tong )?giam doc", seg):
                b = "board"  # a table of both bodies, "Thành viên / Tổng giám đốc": a board seat plus the CEO post
            if b is None:
                continue
            exec_only = re.search(r"(tong )?giam doc|ke toan truong", seg) and not re.search(
                r"chu tich|thanh vien|uy vien|hoi dong|kiem soat|truong ban", seg)
            if b == "board" and exec_only:
                b = "executive"
            conf = 0.85 if (aligned or len(names) == 1) else 0.5
            ns = _not_serving(seg)
            add(name, b, _role(b, seg), ns, raw_title, page, conf)
            # "Ủy viên HĐQT kiêm Tổng Giám đốc": also an executive role.
            if b == "board" and re.search(r"(?:kiem|/)\s*(?:tong )?giam doc", seg) and not re.search(r"kiem pho", seg):
                add(name, "executive", "ceo", ns, raw_title, page, conf)

    last_emitted: list[int] = []  # persons of the previous unit, for a note line that follows them
    date_cols = False  # inside a table whose header is "Bổ nhiệm | Miễn nhiệm"
    for page, cells in _units(doc):
        text = " ".join(cells)
        f = fold(text)
        has_person = bool(HONORIFIC.search(text))
        if not has_person:
            if pending and _is_title_line(f):
                touched.clear()
                emit([n for n, _ in pending], TITLE_RE.findall(f), text, pending[0][1])
                last_emitted = list(touched)
                pending = []
                continue
            if last_emitted and NOTE_RE.search(f) and not TITLE_RE.search(f) and _parse_dates(f):
                # "Miễn nhiệm từ ngày 25/03/2024" on the line below the person: applies to the person
                if _not_serving(f):
                    for idx in last_emitted:
                        out[idx].left_during_year = True
                continue
            last_emitted = []
            pending = []  # the title must come right after the name; later positions belong to someone else
            if len(cells) >= 2 and all(DATE_COL_HEADER.match(fold(c)) for c in cells):
                date_cols = True
                continue
            if CONTINUED_RE.search(f):
                continue  # running page header ("BÁO CÁO CỦA BAN GIÁM ĐỐC (tiếp theo)"): not a section heading
            if len(f) < 200:
                if STOP_RE.search(f):
                    body = None
                    date_cols = False
                mentions = _body_mentions(f)
                if mentions:
                    body = mentions.pop() if len(mentions) == 1 else "mixed"
                    date_cols = False
            continue
        if pending:
            emit([n for n, _ in pending], [], "", pending[0][1])
            pending = []
        name_cells = [c for c in cells if HONORIFIC.search(c)]
        other_cells = [c for c in cells if c not in name_cells]
        # Row-level heading in its own cell: | Hội đồng Quản trị | Ông A Ông B | Chủ tịch Thành viên |
        labelled_row = False
        first_name_idx = min(cells.index(c) for c in name_cells)
        for c in list(other_cells):
            fc = fold(c)
            if len(fc) < 60 and not TITLE_RE.match(fc) and (STOP_RE.search(fc) or fc.startswith("nguoi dai dien")):
                if not labelled_row:  # "| Tổng Giám đốc | Bà X | Tổng Giám đốc | Người đại diện theo pháp luật |"
                    body = None
                other_cells.remove(c)
            elif len(fc) < 60 and (HEADING_CELL.match(fc) or (BARE_EXEC_LABEL.match(fc) and cells.index(c) < first_name_idx and any(
                    TITLE_RE.search(fold(x)) for i, x in enumerate(other_cells) if i != other_cells.index(c)))):
                # a bare "Tổng Giám đốc" cell is a row label only when it comes before the name;
                # after the name it is one of the person's titles (| Bà A | Tổng Giám đốc | ... | Phó Tổng Giám đốc | ... |)
                ms = _body_mentions(fc)
                body = ms.pop() if len(ms) == 1 else "mixed"
                labelled_row = True
                other_cells.remove(c)
        if body is None or body == "other":  # "other": audit committee etc., not a board / executive post
            continue
        names = []
        for c in name_cells:
            names += _split_persons(c)
        if not names:
            continue
        if date_cols:
            other_cells = _label_date_columns(other_cells)
        title_text = _pair_titles_with_notes(other_cells)
        if not other_cells:
            # Title may follow the name in the same line: "Ông A    Chủ tịch"
            title_text = HONORIFIC.sub("", text)
        titles = TITLE_RE.findall(fold(title_text))
        if not titles and not other_cells:
            pending = [(n, page) for n in names]
            continue
        touched.clear()
        emit(names, titles, title_text, page)
        last_emitted = list(touched)
    if pending:
        emit([n for n, _ in pending], [], "", pending[0][1])
    _promote_acting_head(out)
    return out
