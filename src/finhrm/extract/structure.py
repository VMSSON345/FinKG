"""Subsidiary / associate / joint-venture tables and shareholder tables (v1).

A table is read as a company-structure table when one of these holds:

1. Its header has ratio columns (tỷ lệ sở hữu / lợi ích / vốn góp / biểu quyết) and the kind
   (subsidiary / associate / jv) is known from, in this order: the header (a title row spanning
   the table counts as header), section or label rows inside the table, the nearest preceding
   heading in the text. The nearest heading decides the class of the table: a shareholder,
   "other investments" or related-party heading closer than the kind heading rejects it.
2. Its header has no ratio column but names the kind in the name column ("Tên công ty con"):
   a name-only list. A heading such as "... nắm giữ 100% vốn" supplies the percentage.
3. It has no header and continues a previous structure table: same width, or the columns are
   aligned by content (which columns hold percentages / organisation names). This also covers
   a header that the OCR emitted as a table of its own, followed by the body in pieces.
4. It has no header at all, but the text right above it (or its section rows) names the kind
   and its columns hold organisation names and percentages.
5. No label near the table at all: the kind is what the rest of the report calls these entities
   (`relation_index`: a relationship cell that is exactly "Công ty con" / "Công ty liên kết", a name
   followed by "- công ty liên kết", names listed under such a label row).
6. Fallback, only for a kind for which 1-5 found nothing: the relation index itself, then prose
   under a heading ("Công ty con" followed by paragraphs that begin with a company name).

Rows are dropped when the name is a header repeated in the body, a total, a line of the income
statement or an equity reserve, a line of a movement table (no ratio in a table with ratio columns
and a name that does not begin like a company), or when the entity has no ratio at the fiscal-year
end while it had one at the beginning (disposed). A trailing address glued to the name is cut off.
A rowspan cell that holds several glued names is split, one name per row.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from rapidfuzz import fuzz

from .ocr_doc import OcrDoc, Table, fold, norm_text
from .schema import Holding, Provenance, Shareholder

EXTRACTOR = "structure_table_v1"

PCT_HDR = re.compile(r"t[ỷỉy] l[ệe]|biểu quyết|sở hữu|lợi ích|vốn góp|\(%\)|%")
NAME_HDR = re.compile(r"tên|công ty|đơn vị|doanh nghiệp|ngân hàng|nhận đầu tư|đối tượng")
NOT_NAME_HDR = re.compile(r"^địa chỉ|^nơi|^trụ sở|hoạt động|ngành|lĩnh vực|t[ỷỉ] l[ệe]|^stt$|giá trị|số tiền|vnd|^tên viết tắt|quan hệ")
SHAREHOLDER_CTX = re.compile(r"vốn góp của (các )?chủ sở hữu|vốn đầu tư của chủ sở hữu|cổ đông|cơ cấu vốn|vốn điều lệ")
NOT_SHAREHOLDER = re.compile(r"đại hội đồng cổ đông|đại hội cổ đông|cổ đông không kiểm soát|cổ đông thiểu số")
REJECT_CTX = re.compile(r"dự phòng|đòn bẩy|lãi suất|thuế suất|khấu hao|tỷ giá|nợ xấu|an toàn vốn|thanh khoản|cổ tức")
OTHER_INVEST = re.compile(
    r"đầu tư (góp vốn )?(dài hạn )?(vào )?(các )?(đơn vị|công ty|tổ chức|doanh nghiệp) khác|góp vốn vào (các )?đơn vị khác|"
    r"đầu tư (dài hạn |tài chính |góp vốn )?khác|chứng khoán kinh doanh|(nắm|nằm) giữ đến ngày đáo hạn|"
    r"chứng khoán (đầu tư|sẵn sàng)|đầu tư vào công cụ vốn")
NON_STRUCT_UNIT = re.compile(r"chi nhánh|đơn vị (trực thuộc|phụ thuộc|hạch toán phụ thuộc)|văn phòng đại diện|"
                             r"địa điểm kinh doanh|cửa hàng")
RATE_CTX = re.compile(r"lãi suất|thuế suất|tỷ giá|khấu hao|đòn bẩy|nợ xấu|an toàn vốn|thanh khoản|dự trữ bắt buộc")
RELATED_CTX = re.compile(r"b[êe]n li[êe]n quan")
# Section label glued to the first name of its section: "Công ty conCông ty Tài chính TNHH X".
LABEL_GLUED = re.compile(
    r"^((?:các )?(?:công ty con|công ty liên kết|công ty liên doanh|công ty liên doanh,? (?:và )?liên kết|"
    r"cơ sở kinh doanh đồng kiểm soát)(?: trực tiếp| gián tiếp)?)\s*(?:\(tiếp theo\))?\s*:?\s*"
    r"(?=[▪■●•◦\-–+\s]*(?:\(?\d{1,2}[.)]\s*)?(?:công ty|tổng công ty|ngân hàng|quỹ|ctcp)(?![a-zà-ỹ]))", re.I)
PARENT_CTX = re.compile(r"(trở thành|là) công ty mẹ|công ty mẹ (của công ty|của tập đoàn|trực tiếp|cấp cao|tối cao|cuối cùng)")
OTHER_UNIT_LABEL = re.compile(r"^(các )?(đơn vị|công ty|tổ chức|doanh nghiệp|bên|khoản đầu tư) khác\b")
ORG_WORDS = re.compile(
    r"công ty|cong ty|ngân hàng|tổng công ty|tập đoàn|quỹ|ctcp|tnhh|jsc|co\.|ltd|limited|inc\b|"
    r"corp|company|pte|llc|plc|gmbh|group|holdings|bệnh viện|trường|hợp tác xã|liên doanh|"
    r"chi nhánh|xí nghiệp|nhà máy|khách sạn|viện|trung tâm|ban quản lý|đại học|học viện|cao đẳng",
    re.I,
)
TOTAL_ROW = re.compile(r"^(tổng cộng|cộng|total|tong cong)\b|^tổng$")
PREFIX_NUM = re.compile(r"^\s*(\(?[0-9ivxIVX]{1,4}[.)]\s*|[-–•+*▪■●◦]\s*|[a-zA-Z][.)]\s+)")
FOOTNOTE = re.compile(r"\s*\((\*+|[0-9]{1,2}|[ivx]{1,4}|[a-h])\)\s*|\s*\*+\s*$")
FORMER_NAME = re.compile(r"\(\s*(tên cũ|tên gọi cũ|trước đây|tên trước đây|nay là|formerly)[^)]*\)?", re.I)
FORMER_TAIL = re.compile(r"\s*[-–,]\s*(trước đây là|trước đây|tên cũ là|tên cũ|tên gọi cũ)\b.*$", re.I)
QUOTED_ALIAS = re.compile(r"\(\s*[\"“”']?([^()\"“”']{1,25})[\"“”']?\s*\)\s*$")

# Rows that are never an entity (matched on the accent-folded cleaned name).
HEADER_NAME = re.compile(
    r"^(ten|danh sach)\b|^(stt|tt|so tt|noi dung|chi tieu|khoan muc|dien giai|ben lien quan|don vi|cong ty|"
    r"(cac )?cong ty con|(cac )?cong ty lien (ket|doanh)|cong ty me)$")
STATEMENT_NAME = re.compile(
    r"^(lai|lo|loi nhuan|loi ich|doanh thu|chi phi|phai thu|phai tra|du phong|gia tri|so du|tien|vay|cho vay|"
    r"thu nhap|co tuc|von|tang|giam|mua|ban|thanh ly|gop von|tra|nhan|phan (lai|lo|von|so huu)|tong(?! cong ?ty)|"
    r"trong do|dau tu|khoan dau tu|cac khoan|so dau|so cuoi|tai ngay|quyen|ty le|khac|"
    r"cac (cong ty|don vi|doi tuong|ben|to chuc|ca nhan) khac)\b")
LEGAL_START = re.compile(r"^(cong ty|tong cong ty|ngan hang|tap doan|ctcp|quy|truong|benh vien|vien|lien doanh|"
                         r"xi nghiep|nha may|khach san|trung tam|hop tac xa)\b")
RESERVE_FUND = re.compile(r"^quy (du tru|du phong|dau tu phat trien|khen thuong|phuc loi|khac|phat trien khoa hoc|"
                          r"bo sung|ho tro|binh on|thuong)")


def parse_pct(cell: str) -> float | None:
    """Parse '45,66%', '100', '99.8611', '56,3 %' into a float in [0, 100]."""
    s = FOOTNOTE.sub("", cell or "").strip()
    s = s.replace(" ", "").rstrip("%").strip()
    if not s or not re.fullmatch(r"\d{1,3}(?:[.,]\d{1,6})?", s):
        return None
    v = float(s.replace(",", "."))
    return v if 0.0 <= v <= 100.0 else None


_LEGAL_TOKEN = r"Công ty|CÔNG TY|Cổ [Pp]h[a-zà-ỹ]n|CỔ PH[A-ZÀ-Ỹ]N|TNHH|Trách nhiệm hữu hạn|Trách nhiệm Hữu hạn|Một thành viên|Một Thành viên|MTV"
_UNGLUE_AFTER = re.compile(rf"(?<![A-Za-zÀ-ỹ])({_LEGAL_TOKEN})(?=[A-ZÀ-ỸĐ][a-zà-ỹ])")
_UNGLUE_BEFORE = re.compile(rf"(?<=[a-zà-ỹ])(?=(?:{_LEGAL_TOKEN})(?![a-zà-ỹ]))")


def unglue_legal_form(s: str) -> str:
    """'Công tyCổ phầnQuản lý quỹ X' -> 'Công ty Cổ phần Quản lý quỹ X' (OCR drops the spaces
    of a wrapped cell). Only the legal-form words are separated; brand names stay as printed."""
    for _ in range(3):
        s2 = _UNGLUE_AFTER.sub(r"\1 ", s)
        s2 = _UNGLUE_BEFORE.sub(" ", s2)
        if s2 == s:
            break
        s = s2
    return s


def clean_entity_name(cell: str) -> tuple[str, str | None]:
    """Strip numbering, footnote marks and a trailing quoted alias. Returns (name, alias)."""
    s = re.sub(r"\s+", " ", cell).strip()
    s = unglue_legal_form(s)
    s = FORMER_NAME.sub(" ", s).strip()
    s = FORMER_TAIL.sub("", s).strip()
    for _ in range(2):
        s = PREFIX_NUM.sub("", s, count=1).strip()
    alias = None
    m = QUOTED_ALIAS.search(s)
    if m and not re.fullmatch(r"\*+|[0-9]{1,2}|[ivx]{1,4}|[a-h]", m.group(1).strip()):
        alias = m.group(1).strip()
        s = s[: m.start()].strip()
    s = FOOTNOTE.sub(" ", s).strip(" ,;:-–")
    return s, alias


_KIND_PATTERNS = (
    ("jv", r"li[êeế]n doanh|đồng ki[ểe]m so[áa]t"),
    ("associate", r"li[êeế]n k[ếêeề]t"),
    ("subsidiary", r"c[ôoổồố]ng ty con\b|đơn vị con\b"),
)


def kind_from_text(t: str) -> str | None:
    t = norm_text(t)
    hits = []
    for kind, pat in _KIND_PATTERNS:
        m = re.search(pat, t)
        if m:
            hits.append((m.start(), kind))
    if not hits:
        return None
    # "Công ty liên doanh, liên kết" -> treat as associate; otherwise first mention wins.
    kinds = {k for _, k in hits}
    if kinds == {"jv", "associate"}:
        return "associate"
    return min(hits)[1]


@dataclass
class ColumnMap:
    name_col: int
    own_col: int | None
    vote_col: int | None
    addr_col: int | None
    n_header: int
    n_cols: int
    pct_cols: list[int] = field(default_factory=list)   # every ratio column of the header, in order
    prev_cols: list[int] = field(default_factory=list)  # ratio columns of the previous period
    name_hdr: str = ""
    title: str = ""            # title row(s) above the header, inside the table
    name_has_addr: bool = False


ORG_NAME_START = re.compile(
    r"^(\(?\d{1,3}\)?[.)]?\s*)?[-–+•]?\s*(công ty (cổ phần|tnhh|trách nhiệm|liên doanh|cp)|tổng công ty|ngân hàng|trường|"
    r"bệnh viện|ctcp|quỹ)")


def is_section_row(row: list[str]) -> bool:
    """A row with a single distinct value: colspan-copied heading, or a lone label that is
    not itself a company name (a name alone on a row is a data row, HTC-style)."""
    nonempty = [c for c in row if c.strip()]
    if len(row) < 2 or len(set(nonempty)) != 1:
        return False
    if len(nonempty) >= 2:
        return True
    return not ORG_NAME_START.match(norm_text(nonempty[0]))


def _is_data_row(row: list[str]) -> bool:
    return any(parse_pct(c) is not None for c in row) or any(
        ORG_NAME_START.match(norm_text(c)) and len(c) > 15 for c in row)


def _period_score(h: str, fy: int) -> int:
    """0 = current FY end, 1 = unknown, 2 = previous FY end."""
    h2 = h.replace(f"01/01/{fy}", " ").replace(f"1/1/{fy}", " ").replace(f"01.01.{fy}", " ")
    cur = (str(fy) in h2) or "cuối năm" in h or "cuối kỳ" in h or "năm nay" in h
    prev = (str(fy - 1) in h) or "đầu năm" in h or "đầu kỳ" in h or "năm trước" in h or f"01/01/{fy}" in h \
        or f"1/1/{fy}" in h
    if cur:
        return 0
    if prev:
        return 2
    return 1


def _header_rows(t: Table) -> tuple[int, int]:
    """(index of the first header row, index of the first body row). Title rows spanning the
    whole table may precede the header."""
    grid = t.grid
    start = 0
    while start < min(2, len(grid) - 1) and is_section_row(grid[start]) and not _is_data_row(grid[start + 1]) \
            and not is_section_row(grid[start + 1]):
        start += 1
    end = start
    for r in grid[start:start + 5]:
        if is_section_row(r) or _is_data_row(r):
            break
        end += 1
    return start, end


KIND_NAME_HDR = re.compile(
    r"^(tên |danh sách )?(các )?(công ty con|công ty liên kết|công ty liên doanh|đơn vị liên kết|"
    r"công ty liên doanh,? (và )?liên kết|công ty liên kết,? (và )?liên doanh|cơ sở kinh doanh đồng kiểm soát)\b")


def map_columns(t: Table, fy: int, allow_name_only: bool = False) -> ColumnMap | None:
    grid = t.grid
    start, n_header = _header_rows(t)
    if n_header == start:
        return None
    width = t.n_cols
    title = norm_text(" ".join(grid[i][0] for i in range(start)))
    headers = []
    for c in range(width):
        parts = []
        for r in grid[start:n_header]:
            v = norm_text(r[c]) if c < len(r) else ""
            if v and v not in parts:
                parts.append(v)
        headers.append(" ".join(parts))
    name_col = next((i for i, h in enumerate(headers) if NAME_HDR.search(h) and not NOT_NAME_HDR.search(h)), None)
    if name_col is None:
        name_col = 1 if headers and headers[0] in ("stt", "tt", "số tt", "st t") and width > 1 else 0
    own_cands, vote_cands, pct_cols, prev_cols = [], [], [], []
    for i, h in enumerate(headers):
        if i == name_col or not PCT_HDR.search(h) or re.search(r"địa chỉ|giá trị|số tiền|vnd|giá gốc|dự phòng|vốn điều lệ$", h):
            continue
        ps = _period_score(h, fy)
        pct_cols.append(i)
        if ps == 2:
            prev_cols.append(i)
        if "biểu quyết" in h:
            vote_cands.append((ps, i))
            if re.search(r"sở hữu|lợi ích|vốn góp", h):  # "Tỷ lệ sở hữu và biểu quyết"
                own_cands.append((ps, 1, i))
        elif re.search(r"t[ỷỉ] l[ệe]|sở hữu|lợi ích|vốn góp|%", h):
            pri = 0 if "tổng" in h else (2 if re.search(r"trực tiếp|gián tiếp", h) else 1)
            own_cands.append((ps, pri, i))
    own_col = min(own_cands)[2] if own_cands else None
    vote_col = min(vote_cands)[1] if vote_cands else None
    name_hdr = headers[name_col] if name_col < len(headers) else ""
    # "STT | Tên công ty" merged into one header cell over two columns: the names are in the
    # first following column that is not a column of row numbers.
    body = [r for r in grid[n_header:] if not is_section_row(r)]
    while body and name_col + 1 < width and (name_col + 1) not in pct_cols \
            and _is_numbering([r[name_col] for r in body if name_col < len(r)]) \
            and any(len(r[name_col + 1]) > 8 for r in body if name_col + 1 < len(r)):
        name_col += 1
    if own_col is None and vote_col is None:
        if not (allow_name_only and KIND_NAME_HDR.match(name_hdr)):
            return None
    addr_col = next((i for i, h in enumerate(headers) if i != name_col
                     and re.search(r"địa chỉ|nơi thành lập|trụ sở|nơi đăng ký", h)), None)
    return ColumnMap(name_col, own_col, vote_col, addr_col, n_header, width, pct_cols, prev_cols, name_hdr, title,
                     bool(re.search(r"địa chỉ|trụ sở", name_hdr)))


def _context_lines(doc: OcrDoc, line_no: int, n: int = 12, skip_fragments: bool = False) -> list[str]:
    """Text lines above a table, nearest first, up to the previous table. With skip_fragments,
    one-column tables (OCR fragments of a split table) do not stop the scan."""
    out = []
    i = line_no - 1
    while i >= 0 and len(out) < n:
        line = doc.lines[i]
        if "<table" in line:
            if not (skip_fragments and line.count("<td") == line.count("<tr")):
                break
            i -= 1
            continue
        if line.strip() and not line.startswith("====="):
            out.append(line.strip())
        i -= 1
    return out  # nearest first


def _header_text(t: Table, cm: ColumnMap) -> str:
    return norm_text(" ".join(" ".join(r) for r in t.grid[: cm.n_header]))


def context_class(ctx: list[str]) -> tuple[str | None, str | None, str]:
    """Class of the table from the nearest heading above it: ('structure', kind, line),
    ('other', None, line) for other investments, ('shareholder', None, line), ('reject', None, line)
    or (None, None, ''). Lines are scanned nearest first; the first one that says something wins."""
    for k, line in enumerate(ctx):
        n = norm_text(line)
        if OTHER_INVEST.search(n) and len(n) < 160:
            return "other", None, n
        if PARENT_CTX.search(n):
            return "shareholder", None, n  # the line is about the parent of the reporting entity
        if RATE_CTX.search(n) and k < 3:
            return "reject", None, n  # interest / tax / depreciation rates "of the company and its subsidiaries"
        kind = kind_from_text(n)
        if kind:
            return "structure", kind, n
        if SHAREHOLDER_CTX.search(NOT_SHAREHOLDER.sub(" ", n)) and k < 3:
            return "shareholder", None, n
        if REJECT_CTX.search(n) and k < 3:
            return "reject", None, n
    return None, None, ""


INVEST_PREFIX = re.compile(
    r"^[-–+•]?\s*(đầu tư|khoản đầu tư|các khoản đầu tư|góp vốn) ?(vào|góp vốn vào)? ?(các )?"
    r"(công ty con|công ty liên kết|công ty liên doanh|cơ sở kinh doanh đồng kiểm soát|liên doanh|liên kết|"
    r"đơn vị liên kết)(,? ?(và )?(công ty )?(liên doanh|liên kết))?\s*[-–:,]?\s*", re.I)
KIND_LABEL = re.compile(
    r"^[-–+•]?\s*(\(?[0-9ivxa-d]{1,3}[.)]\s*)?(đầu tư |khoản đầu tư |các khoản đầu tư |góp vốn )?(vào )?(các )?"
    r"(công ty con|công ty liên kết|công ty liên doanh|cơ sở kinh doanh đồng kiểm soát|đơn vị liên kết|liên doanh|liên kết)"
    r"(,? ?(và )?(công ty )?(liên doanh|liên kết))?( trực tiếp| gián tiếp| cấp \d| sở hữu (trực|gián) tiếp)?"
    r"\s*(\([^)]{0,40}\))?\s*:?$")
# "Công ty con của Công ty TNHH X": a label for the indirect holdings that follow, not an entity.
# A cell that begins with "công ty con ..." / "công ty liên kết ..." is always a label (no company
# is called that); "công ty liên doanh ..." can start a real name, so it needs the owner phrase.
OWNER_LABEL = re.compile(
    r"^[-–+•▪■●◦]?\s*(\(?[0-9ivxa-d]{1,3}[.)]\s*)?(các )?((công ty con|công ty liên kết)\b(?!\s*[-–:]?\s*(công ty|tổng công ty|ngân hàng))|"
    r"công ty liên doanh( sở hữu)?( trực tiếp| gián tiếp)? (của|thuộc|do|thông qua|qua|sở hữu (bởi|qua|thông qua)) \S)")
# Several names in one rowspan cell: separated by a dash, or glued without any separator by the OCR
# ("... Thiên LongCông ty TNHH Một thành viên ...").
MULTI_NAME_SPLIT = re.compile(
    r"\s*[-–]\s*(?=(?:Công ty|CÔNG TY|Tổng Công ty|Ngân hàng)\b)|"
    r"(?<=[a-zà-ỹ0-9)])\s*(?=(?:Công ty|CÔNG TY)\s+(?:TNHH|Cổ|CỔ|Trách|Một|MTV)\b)|"
    # a footnote mark closes a name and the next name follows with no space and no legal-form prefix
    # ("... Tân Lục Miền Nam (i)Flexoffice Pte. Ltd.")
    r"(?:(?<=\([ivx\d*]\))|(?<=\([ivx]{2}\))|(?<=\([ivx]{3}\))|(?<=\([ivx]{4}\)))(?=[A-ZÀ-ỸĐ])")
ADDR_CUT = re.compile(r"\s*[.,;]?\s*[-–]?\s*(địa chỉ|trụ sở|địa chỉ trụ sở chính)\s*:.*$", re.I)

ADMIN_UNIT = re.compile(r"\b(phường|xã|quận|huyện|tỉnh|thành phố|thị trấn|thị xã|tp\.?|p\.|q\.|tx\.)\s", re.I)
ADDR_KEYWORD = r"Số|Tổ|Lô|Tầng|Lầu|Thôn|Ấp|Khu|KCN|Km|Đường|Tòa|Toà|Phòng|Xóm|Ngõ|Khối|Cụm|Quốc lộ|Tỉnh lộ"
_ADDR_KW_RE = re.compile(rf"(?<![A-Za-zÀ-ỹ])(?:{ADDR_KEYWORD})(?=\s+\S)|(?<=[a-zà-ỹA-Z])(?:{ADDR_KEYWORD})(?=\s+(?:\d|[a-zà-ỹ]))")
_ADDR_NUM_RE = re.compile(r"(?<![\w.,/-])\d{1,4}[A-Za-z]?(?:[-–/]\d{1,4}[A-Za-z]?)*(?=\s+\(?[A-ZÀ-ỸĐ])|"
                          r"(?<=[a-zà-ỹ])\d{1,4}[A-Z]?(?=\s+[A-ZÀ-ỸĐ])")


def split_name_address(cell: str, doc_text_folded: str | None = None) -> tuple[str, str | None]:
    """Cut a trailing address off a company name: 'Công ty X Phía Nam38E Trần Cao Vân, Phường 6,
    Quận 3' -> ('Công ty X Phía Nam', '38E Trần Cao Vân, Phường 6, Quận 3'). The cut is tried at
    address keywords (Số, Tổ, Lô, ...) and at house numbers before the first comma; a cut whose
    left part occurs elsewhere in the document wins, else the first keyword, else the last number.
    Nothing is cut unless the right part names at least two administrative units."""
    s = re.sub(r"\s+", " ", cell).strip()
    comma = s.find(",")
    head = s if comma < 0 else s[:comma]
    cands: list[tuple[int, str]] = []
    depth = 0
    paren_spans = []
    for i, ch in enumerate(head):
        if ch == "(":
            depth += 1
            if depth == 1:
                paren_start = i
        elif ch == ")" and depth:
            depth -= 1
            if depth == 0:
                paren_spans.append((paren_start, i))
    in_paren = lambda p: any(a <= p <= b for a, b in paren_spans)  # noqa: E731
    for m in _ADDR_KW_RE.finditer(head):
        if m.start() > 12 and not in_paren(m.start()):
            cands.append((m.start(), "kw"))
    for m in _ADDR_NUM_RE.finditer(head):
        if m.start() > 12 and not in_paren(m.start()):
            cands.append((m.start(), "num"))
    cands = sorted(set(cands))
    cands = [(p, k) for p, k in cands if len(ADMIN_UNIT.findall(s[p:] + " ")) >= 2]
    if not cands:
        return s, None
    best = None
    if doc_text_folded:
        whole = fold(s)
        n_whole = doc_text_folded.count(whole)
        for p, k in sorted(cands, reverse=True):
            left = fold(s[:p]).strip(" ,;-")
            if len(left) >= 15 and doc_text_folded.count(left) > n_whole:
                best = p
                break
    if best is None:
        kws = [p for p, k in cands if k == "kw"]
        best = kws[0] if kws else cands[-1][0]
    return s[:best].strip(" ,;-–"), s[best:].strip()


def _header_cells(t: Table, n: int) -> set[str]:
    return {fold(c) for r in t.grid[:n] for c in r if c.strip()}


def _same_header(a: Table, b: Table, n: int) -> bool:
    """Continuation table: same width and mostly the same header cells (OCR may alter a few)."""
    if n == 0 or a.n_cols != b.n_cols:
        return False
    ha, hb = _header_cells(a, 4), _header_cells(b, n)
    if not ha or not hb:
        return False
    fuzzy_hits = sum(1 for x in hb if any(fuzz.ratio(x, y) >= 85 for y in ha))
    return fuzzy_hits / len(hb) >= 0.6


def _is_numbering(vals: list[str]) -> bool:
    """A column of row numbers: 1, 2, 3 ... or (1), (2), a), b)."""
    xs = [v.strip() for v in vals if v.strip()]
    if not xs:
        return True
    if all(re.fullmatch(r"\(?[0-9]{1,3}[.)]?|\(?[a-zivx]{1,4}[.)]", x) for x in xs):
        nums = [int(re.sub(r"\D", "", x)) for x in xs if re.sub(r"\D", "", x)]
        return len(nums) < 2 or all(0 <= b - a <= 2 for a, b in zip(nums, nums[1:]))
    return False


def _content_profile(rows: list[list[str]], width: int) -> tuple[int | None, list[int]]:
    """(name column, ratio columns) of a headerless table, from the cell contents."""
    data = [r for r in rows if not is_section_row(r)]
    if not data:
        return None, []
    name_col, pct_cols = None, []
    for c in range(width):
        cells = [r[c] for r in data if c < len(r)]
        filled = [x for x in cells if x.strip() and x.strip() not in ("-", "–")]
        if not filled:
            continue
        if _is_numbering(cells):
            continue
        n_org = sum(1 for x in filled if ORG_WORDS.search(x) and len(x) > 8)
        n_pct = sum(1 for x in filled if parse_pct(x) is not None)
        if name_col is None and n_org / len(filled) >= 0.5:
            name_col = c
        elif n_pct / len(filled) >= 0.6:
            pct_cols.append(c)
    return name_col, pct_cols


def _align_headerless(t: Table, pcm: ColumnMap) -> ColumnMap | None:
    """Column map for a headerless table that continues a table with map pcm."""
    width = t.n_cols
    if width == pcm.n_cols:
        return ColumnMap(pcm.name_col, pcm.own_col, pcm.vote_col, pcm.addr_col, 0, width, list(pcm.pct_cols),
                         list(pcm.prev_cols), pcm.name_hdr, "", pcm.name_has_addr)
    name_col, pct_cols = _content_profile(t.grid, width)
    if name_col is None:
        return None
    if not pcm.pct_cols:  # name-only list continues
        return ColumnMap(name_col, None, None, None, 0, width, [], [], pcm.name_hdr, "", pcm.name_has_addr)
    if len(pct_cols) != len(pcm.pct_cols):
        return None
    tr = dict(zip(pcm.pct_cols, pct_cols))
    return ColumnMap(name_col, tr.get(pcm.own_col), tr.get(pcm.vote_col), None, 0, width, pct_cols,
                     [tr[c] for c in pcm.prev_cols if c in tr], pcm.name_hdr, "", pcm.name_has_addr)


IMPLIED_FULL = re.compile(r"(n[ắằa]m gi[ữưu]|s[ởo] h[ữưu]u)[^.;:]{0,25}100 ?%|100 ?% v[ốo]n")


def _money_columns(rows: list[list[str]], width: int) -> int:
    n = 0
    for c in range(width):
        cells = [r[c].strip() for r in rows if c < len(r) and r[c].strip()]
        if cells and sum(1 for x in cells if re.fullmatch(r"\(?\d{1,3}(\.\d{3}){2,}\)?", x)) / len(cells) >= 0.5:
            n += 1
    return n


@dataclass
class _State:
    table: Table
    cm: ColumnMap
    kind: str | None
    implied: float | None = None


EXACT_RELATION = re.compile(
    r"^(các )?(công ty con|công ty liên kết|công ty liên doanh|cơ sở kinh doanh đồng kiểm soát|"
    r"công ty liên doanh,? (và )?liên kết|công ty liên kết,? (và )?liên doanh|đơn vị liên kết|liên doanh|liên kết)"
    r"( trực tiếp| gián tiếp| cấp \d)?\s*(\(tiếp theo\))?\s*:?$")
# "Công ty X – công ty liên kết (i)": the relationship follows the name in the same cell.
SUFFIXED_RELATION = re.compile(r"^(.+?)\s*[–-]\s*(công ty con|công ty liên kết|công ty liên doanh)\s*(?:\(\w{1,4}\))?\s*$", re.I)
OTHER_PARTY_LABEL = re.compile(
    r"^(các )?(bên liên quan|bên thứ ba|công ty mẹ|cổ đông|bên khác|khách hàng|nhà cung cấp|đối tượng khác|"
    r"các bên khác|thành viên|cá nhân|ban |hội đồng|nhân sự|công ty (cùng|trong|thuộc|có|khác|liên quan))")


def relation_index(doc: OcrDoc) -> dict[str, tuple[str, str, int]]:
    """Document-wide evidence of what the report calls an entity: company key -> (kind, name, page).
    Two sources: (a) a relationship cell that is exactly "Công ty con" / "Công ty liên kết" /
    "Công ty liên doanh" next to a name (lists of related parties); (b) names listed under a
    section row with such a label, in any table. Labels like "Công ty con của công ty mẹ" do not
    count. The first label found for an entity is kept."""
    from ..kg.normalize import company_key

    idx: dict[str, tuple[str, str, int]] = {}

    def add(raw: str, kind: str, page: int) -> None:
        name, _ = clean_entity_name(ADDR_CUT.sub("", raw))
        if _bad_name(name) or not ORG_NAME_START.match(norm_text(name)) or len(name) > 150:
            return
        key = company_key(name)
        if key and key not in idx:
            idx[key] = (kind, name, page)

    for t in doc.tables:
        if t.n_cols < 2:
            continue
        current: str | None = None
        for r in t.grid:
            cells = [c.strip() for c in r]
            if is_section_row(r):
                label = norm_text(next(c for c in cells if c))
                if current and ORG_NAME_START.match(label):  # a name spanning the row (rowspan/colspan copy)
                    add(next(c for c in cells if c), current, t.page)
                    continue
                current = kind_from_text(label) if EXACT_RELATION.match(label) else None
                continue
            suffixed = SUFFIXED_RELATION.match(cells[0]) if cells else None
            if suffixed:  # "Công ty X – công ty liên kết (i)"
                add(suffixed.group(1), kind_from_text(norm_text(suffixed.group(2))), t.page)
                continue
            first = norm_text(cells[0]) if cells else ""
            if EXACT_RELATION.match(first):  # label row with amounts
                current = kind_from_text(first)
                continue
            if OTHER_PARTY_LABEL.match(first) or OTHER_INVEST.search(first) or TOTAL_ROW.match(first):
                current = None
                continue
            rel = next((j for j, c in enumerate(cells[1:], 1) if EXACT_RELATION.match(norm_text(c))), None)
            if rel is not None:
                name_cell = next((c for c in cells[:rel] if ORG_NAME_START.match(norm_text(c))), None)
                if name_cell:
                    add(name_cell, kind_from_text(norm_text(cells[rel])), t.page)
                continue
            if current and cells and ORG_NAME_START.match(first):
                add(cells[0], current, t.page)
    return idx


TEXT_HEADING = re.compile(
    r"^(\(?[0-9ivxa-d]{1,3}[.)]\s*|[0-9]{1,2}\.[0-9]{1,2}\.?\s*|[-–+•▪]\s*)?(các |danh sách (các )?|thông tin về (các )?)?"
    r"(công ty con|công ty liên kết|công ty liên doanh|cơ sở kinh doanh đồng kiểm soát|"
    r"công ty liên doanh,? (và )?liên kết|công ty liên kết,? (và )?liên doanh)"
    r"( được hợp nhất| trực tiếp| gián tiếp| của (công ty|ngân hàng|tập đoàn|tổng công ty))?\s*:?$")
TEXT_NAME_END = re.compile(
    r"\s+(được thành lập|là (một )?(công ty|doanh nghiệp|ngân hàng|đơn vị)|hoạt động theo|được cấp|có trụ sở|"
    r"\(sau đây|\(gọi tắt|\(viết tắt|được tổ chức|thành lập (theo|tại|ngày)|tiền thân)|\s*[:;]|\s+[-–]\s+|,\s")


def text_list_holdings(doc: OcrDoc, kind_wanted: set[str]) -> list[tuple[str, str, float | None, int]]:
    """Entities described in prose under a heading: a short line "Công ty con" / "Công ty liên kết"
    followed by paragraphs that begin with a company name ("Công ty TNHH X được thành lập theo ...
    tỷ lệ góp vốn là 100%"). Returns (kind, name, pct, page)."""
    out = []
    lines = doc.lines
    for i, line in enumerate(lines):
        s = line.strip()
        if not s or len(s) > 90 or "<table" in s:
            continue
        n = norm_text(s)
        if not TEXT_HEADING.match(n):
            continue
        kind = kind_from_text(n)
        if kind not in kind_wanted and not (kind == "associate" and "jv" in kind_wanted):
            continue
        taken = 0
        for j in range(i + 1, min(i + 14, len(lines))):
            p = lines[j].strip()
            if not p:
                continue
            if "<table" in p or p.startswith("====="):
                break
            pn = norm_text(p)
            if not ORG_NAME_START.match(pn):
                if taken or len(p) < 90:
                    break  # next heading, or the list is over
                continue
            m = TEXT_NAME_END.search(p)
            if not m or m.start() < 12:
                break
            name, _ = clean_entity_name(p[: m.start()])
            if _bad_name(name) or len(name) > 130:
                break
            pm = re.search(r"(\d{1,3}(?:[.,]\d{1,4})?)\s?%", p)
            pct = parse_pct(pm.group(1)) if pm else None
            out.append((kind, name, pct, doc.line_pages[j]))
            taken += 1
    return out


def _bad_name(name: str) -> bool:
    """True for a cell text that is never an entity: a header, a total, a reserve fund, a line of the
    income statement or balance sheet."""
    f = fold(name)
    if len(f) < 4 or not re.search(r"[a-z]", f):
        return True
    if TOTAL_ROW.match(norm_text(name)) or HEADER_NAME.search(f) or RESERVE_FUND.match(f):
        return True
    return bool(STATEMENT_NAME.match(f)) and not LEGAL_START.match(f)


def _label_kinds(cm: ColumnMap, body: list[list[str]]) -> list[str | None]:
    """Kinds announced by label rows inside a table: section rows, and name cells that are only a label
    ("Đầu tư vào công ty liên kết", "Công ty con của ...")."""
    kinds = [kind_from_text(next(c for c in r if c.strip())) for r in body if is_section_row(r)]
    for r in body:
        if cm.name_col < len(r):
            nn = norm_text(r[cm.name_col])
            if KIND_LABEL.match(nn) or INVEST_PREFIX.match(nn) or OWNER_LABEL.match(nn):
                kinds.append(kind_from_text(nn))
    return kinds


def _strip_kind_prefix(raw_name: str, current: str | None) -> tuple[str, str | None, str | None]:
    """Section label glued to the first name of its section ("Công ty conCông ty X": the kind in force
    changes) and "Đầu tư vào công ty liên kết - Công ty X" (the kind of this row only).
    Returns (name cell without the label, kind in force, kind of this row)."""
    nname = norm_text(raw_name)
    row_kind = None
    glued = LABEL_GLUED.match(re.sub(r"\s+", " ", raw_name).strip())
    if glued and not OWNER_LABEL.match(nname):
        current = kind_from_text(glued.group(1))
        raw_name = re.sub(r"\s+", " ", raw_name).strip()[glued.end():]
        nname = norm_text(raw_name)
    prefix = INVEST_PREFIX.match(nname)
    if prefix:
        row_kind = kind_from_text(prefix.group(0))
        raw_name = raw_name[prefix.end():] if len(raw_name) >= prefix.end() else raw_name
    return raw_name, current, row_kind


def _plausible_entity(name: str, has_pct: bool, cm: ColumnMap) -> bool:
    """Whether a cleaned name can be a company. A name without a legal form ("Đất Xanh Miền Nam") is
    kept when the row has a ratio and the name looks like a proper noun (two capitalised words), or when
    the name column is headed "Tên công ty liên doanh" (a one-word name: "Vietubes"). In a table with
    ratio columns a row without a ratio is a line of a movement / reconciliation table ("Phần chia lỗ
    trong công ty liên kết") unless it begins like a name."""
    if not ORG_WORDS.search(name) and not (has_pct and (
            len(re.findall(r"(?<![\wÀ-ỹ])[A-ZÀ-ỸĐ]", name)) >= 2
            or (KIND_NAME_HDR.match(cm.name_hdr) and name[:1].isupper()))):
        return False
    if not has_pct and (cm.own_col is not None or cm.vote_col is not None) and not LEGAL_START.match(fold(name)):
        return False
    return True


def _disposed(row: list[str], cm: ColumnMap, own: float | None, vote: float | None) -> bool:
    """0% at the fiscal-year end, or a ratio at the beginning of the year and none at the end: the
    entity was disposed of during the year."""
    if own == 0.0 and not vote:
        return True
    has_pct = own is not None or vote is not None
    return not has_pct and bool(cm.prev_cols) and any(parse_pct(row[c]) for c in cm.prev_cols if c < len(row))


class _HoldingExtractor:
    """Reads the structure tables of one document, in order, into Holding records.

    `state` is the previous structure table: a table without a header (the OCR cut the report table
    into pieces) continues it. `trace`, when given, receives one (page, line_no, decision, detail)
    tuple per table looked at."""

    def __init__(self, doc: OcrDoc, trace: list | None):
        self.doc = doc
        self.trace = trace
        self.out: list[Holding] = []
        self.seen: set[str] = set()
        self.state: _State | None = None
        self._folded: str | None = None
        self._relations: dict[str, tuple[str, str, int]] | None = None

    # -- document-wide evidence ------------------------------------------------------------
    def index(self) -> dict[str, tuple[str, str, int]]:
        if self._relations is None:
            self._relations = relation_index(self.doc)
        return self._relations

    def folded_text(self) -> str:
        if self._folded is None:
            self._folded = fold(re.sub(r"<[^>]+>", " ", self.doc.text))
        return self._folded

    def log(self, t: Table, decision: str, detail: str = "") -> None:
        if self.trace is not None:
            self.trace.append((t.page, t.line_no, decision, detail))

    # -- rows ------------------------------------------------------------------------------
    def read_rows(self, t: Table, cm: ColumnMap, body: list[list[str]], kind: str | None, implied: float | None,
                  need_pct: bool = False, use_index: bool = False) -> str | None:
        """Read the body rows of a table; returns the kind in force after the last row. A row is an
        entity, or a label that changes the kind in force (section row, "Đầu tư vào công ty liên kết"
        with amounts, "Đơn vị khác")."""
        from ..kg.normalize import company_key  # local import: kg depends on extract

        current = kind
        pending_name: str | None = None
        occ: dict[str, int] = {}
        cell_count = Counter(r[cm.name_col] for r in body if cm.name_col < len(r))
        for r in body:
            if is_section_row(r):
                label = norm_text(next(c for c in r if c.strip()))
                if kind_from_text(label):
                    current = kind_from_text(label)
                elif OTHER_INVEST.search(label) or NON_STRUCT_UNIT.search(label) or OTHER_UNIT_LABEL.match(label):
                    current = None
                pending_name = None
                continue
            if cm.name_col >= len(r):
                continue
            raw_name = r[cm.name_col]
            nname = norm_text(raw_name)
            if KIND_LABEL.match(nname) or OWNER_LABEL.match(nname):  # label row with amounts
                current = kind_from_text(nname)
                pending_name = None
                continue
            if (OTHER_INVEST.search(nname) or NON_STRUCT_UNIT.fullmatch(nname.strip(" :"))) \
                    and not ORG_NAME_START.match(nname):
                current = None
                pending_name = None
                continue
            raw_name, current, row_kind = _strip_kind_prefix(raw_name, current)
            # One cell holding several names, repeated by rowspan: take the k-th name.
            pieces = [x for x in MULTI_NAME_SPLIT.split(raw_name) if x.strip()]
            if len(pieces) > 1 and cell_count[r[cm.name_col]] > 1:
                k_occ = occ.get(r[cm.name_col], 0)
                occ[r[cm.name_col]] = k_occ + 1
                if k_occ >= len(pieces):
                    continue
                raw_name = pieces[k_occ]
            own = parse_pct(r[cm.own_col]) if cm.own_col is not None and cm.own_col < len(r) else None
            vote = parse_pct(r[cm.vote_col]) if cm.vote_col is not None and cm.vote_col < len(r) else None
            others_empty = all(not c.strip() for i, c in enumerate(r) if i != cm.name_col)
            # Name alone on one row, percentages on the following address row.
            if re.match(r"^\s*[-–]?\s*(địa chỉ|trụ sở)", raw_name, re.I) and pending_name \
                    and (own is not None or vote is not None):
                raw_name = pending_name
            elif others_empty and ORG_WORDS.search(raw_name) and (cm.own_col is not None or cm.vote_col is not None):
                pending_name = raw_name
                continue
            pending_name = None
            raw_name = ADDR_CUT.sub("", raw_name)
            addr = r[cm.addr_col] if cm.addr_col is not None and cm.addr_col < len(r) else None
            if len(ADMIN_UNIT.findall(raw_name + " ")) >= 2:  # the address is glued to the name
                raw_name, cut_addr = split_name_address(raw_name, self.folded_text())
                addr = addr or cut_addr
            name, _alias = clean_entity_name(raw_name)
            if _bad_name(name):
                continue
            has_pct = own is not None or vote is not None
            if not _plausible_entity(name, has_pct, cm) or (need_pct and not has_pct) or _disposed(r, cm, own, vote):
                continue
            key = company_key(name)
            k = row_kind or current
            if k is None and use_index and key in self.index():
                k = self.index()[key][0]
            if k is None or not key or key in self.seen:
                continue
            self.seen.add(key)
            self.out.append(Holding(
                name=name, kind=k, ownership_pct=implied if not has_pct and implied is not None else own,
                voting_pct=vote, address=addr,
                prov=Provenance(ticker=self.doc.ticker, year=self.doc.year, file=self.doc.rel, page=t.page,
                                extractor=EXTRACTOR, confidence=0.9 if has_pct else 0.6),
            ))
        return current

    # -- tables with a header ---------------------------------------------------------------
    def kind_from_report(self, cm: ColumnMap, body: list[list[str]], cls: str | None, name_only: bool
                         ) -> tuple[str | None, bool] | None:
        """A table with no label near it: ask what the rest of the report calls these entities.
        Returns (kind, use_index) or None when the table cannot be classified. use_index lets rows
        take their kind from the report; the kind of the whole table is set when at least two thirds
        of the rows are known and agree."""
        from ..kg.normalize import company_key

        keys = []
        for r in body:
            if cm.name_col < len(r) and not is_section_row(r):
                nm, _ = clean_entity_name(r[cm.name_col])
                if ORG_WORDS.search(nm) and not _bad_name(nm):
                    keys.append(company_key(nm))
        found = [self.index()[k][0] for k in keys if k in self.index()]
        if cls is not None or name_only or not found or len(found) * 2 < len(keys):
            return None
        kind = found[0] if len(set(found)) == 1 and len(found) * 3 >= len(keys) * 2 else None
        return kind, True

    def read_header_table(self, t: Table, cm: ColumnMap) -> None:
        """A table whose header has ratio columns, or a name column headed "Tên công ty con". The kind
        comes from, in this order: the title row, the name column header, the heading above the table,
        the other header cells, the previous table with the same header (continued on the next page),
        the report's own relation labels."""
        state = self.state
        body = t.grid[cm.n_header:]
        name_only = cm.own_col is None and cm.vote_col is None
        ctx = _context_lines(self.doc, t.line_no, skip_fragments=name_only)
        hdr = _header_text(t, cm)
        # Header columns like "Vốn điều lệ" are common in structure tables, so only "cổ đông" in the
        # header marks a shareholder table. ("Dự phòng" is an ordinary column of an investment table,
        # so only rate words reject.)
        if "cổ đông" in NOT_SHAREHOLDER.sub(" ", hdr) or RATE_CTX.search(hdr) or "cổ tức" in hdr:
            self.log(t, "skip", "header: shareholder/reject")
            self.state = None
            return
        # The other header cells decide only as a last resort: a ratio column may say "thông qua công ty con".
        kind = kind_from_text(cm.title) or kind_from_text(cm.name_hdr)
        cls, ctx_kind, ctx_line = context_class(ctx)
        label_kinds = _label_kinds(cm, body)
        implied = None
        if name_only:
            kind = kind_from_text(cm.name_hdr)
            if _money_columns(body, t.n_cols) or RELATED_CTX.search(norm_text(" ".join(ctx[:2]))) \
                    or (cls in ("other", "shareholder", "reject")):
                self.log(t, "skip", "name-only table with amounts / wrong context")
                self.state = None
                return
            if IMPLIED_FULL.search(cm.title) or (cls == "structure" and IMPLIED_FULL.search(ctx_line)):
                implied = 100.0
            elif cls is None and state is not None and state.implied is not None and state.kind == kind \
                    and 0 < t.line_no - state.table.line_no <= 60:
                implied = state.implied  # same list continued on the next page
        elif kind is None:
            if NON_STRUCT_UNIT.search(cm.name_hdr):
                self.log(t, "skip", "header: branches / dependent units")
                self.state = _State(t, cm, None)
                return
            if cls == "structure":
                kind = ctx_kind
            elif kind_from_text(hdr):
                kind = kind_from_text(hdr)
            elif cls in ("shareholder", "other", "reject") and not any(label_kinds):
                self.log(t, "skip", f"context: {cls}: {ctx_line[:60]}")
                self.state = _State(t, cm, None)
                return
            if kind is None and state is not None and _same_header(state.table, t, cm.n_header) \
                    and 0 < t.line_no - state.table.line_no <= 80:
                kind = state.kind
        use_index = False
        if kind is None and not any(label_kinds):
            guess = self.kind_from_report(cm, body, cls, name_only)
            if guess is None:
                self.log(t, "skip", "no kind")
                self.state = _State(t, cm, None)
                return
            kind, use_index = guess
        n0 = len(self.out)
        last = self.read_rows(t, cm, body, kind, implied, use_index=use_index)
        self.log(t, "read", f"kind={kind} rows+={len(self.out) - n0} name_only={name_only} hdr={hdr[:50]}")
        self.state = _State(t, cm, last if body else kind, implied)

    # -- tables without a header ------------------------------------------------------------
    def read_headerless_table(self, t: Table) -> None:
        """A table without a header: the continuation of the previous structure table (or of a header
        that the OCR emitted as a table of its own), else a table whose header was lost and whose
        columns are guessed from the cell contents."""
        state = self.state
        ctx = _context_lines(self.doc, t.line_no)
        cls, ctx_kind, _ = context_class(ctx[:4])
        if state is not None and 0 < t.line_no - state.table.line_no <= 60:
            acm = _align_headerless(t, state.cm)
            if acm is None:
                self.log(t, "skip", "headerless: columns do not align")
                return
            if cls in ("other", "shareholder"):
                self.state = _State(state.table, state.cm, None, None)
                self.log(t, "skip", f"headerless: context {cls}")
                return
            kind = ctx_kind if cls == "structure" else state.kind
            if cls is None and ctx and NON_STRUCT_UNIT.search(norm_text(ctx[0])) and len(ctx[0]) < 80:
                kind = None
            label_kinds = _label_kinds(acm, t.grid)
            if kind is None and not any(label_kinds):
                self.log(t, "skip", "headerless: no kind")
                self.state = _State(t, acm, None, None) if acm.n_cols == state.cm.n_cols else state
                return
            n0 = len(self.out)
            last = self.read_rows(t, acm, t.grid, kind, state.implied if not acm.pct_cols else None,
                                  need_pct=bool(acm.pct_cols) and not any(label_kinds))
            self.log(t, "read", f"continuation kind={kind} rows+={len(self.out) - n0}")
            self.state = _State(t, acm, last, state.implied)
            return
        name_col, pct_cols = _content_profile(t.grid, t.n_cols)
        section_kinds = [kind_from_text(next(c for c in r if c.strip())) for r in t.grid if is_section_row(r)]
        if name_col is not None and 1 <= len(pct_cols) <= 2 and (cls == "structure" or any(section_kinds)) \
                and not _money_columns(t.grid, t.n_cols):
            acm = ColumnMap(name_col, pct_cols[0], pct_cols[1] if len(pct_cols) > 1 else None, None, 0, t.n_cols,
                            pct_cols)
            n0 = len(self.out)
            last = self.read_rows(t, acm, t.grid, ctx_kind if cls == "structure" else None, None, need_pct=True)
            for h in self.out[n0:]:
                h.prov.confidence = 0.6  # column roles are guessed
            self.log(t, "read", f"headerless, no state kind={ctx_kind} rows+={len(self.out) - n0}")
            self.state = _State(t, acm, last)
        else:
            self.log(t, "skip", "headerless: not a structure table")

    # -- fallbacks --------------------------------------------------------------------------
    def add_fallbacks(self) -> None:
        """Only for a kind with no entity so far: the report's own relation labels, then prose under a
        heading ("Công ty con" followed by paragraphs that begin with a company name)."""
        from ..kg.normalize import company_key

        for group in ({"subsidiary"}, {"associate", "jv"}):
            if any(h.kind in group for h in self.out):
                continue
            cands = [(k, name, None, page, "relation_index_v1") for k, name, page in self.index().values() if k in group]
            if not cands:
                cands = [(k, name, pct, page, "text_list_v1") for k, name, pct, page in text_list_holdings(self.doc, group)]
            for k, name, pct, page, ext in cands:
                key = company_key(name)
                if not key or key in self.seen:
                    continue
                self.seen.add(key)
                self.out.append(Holding(name=name, kind=k, ownership_pct=pct, voting_pct=None, address=None,
                                        prov=Provenance(ticker=self.doc.ticker, year=self.doc.year, file=self.doc.rel,
                                                        page=page, extractor=ext, confidence=0.5)))
                if self.trace is not None:
                    self.trace.append((page, -1, "fallback", f"{ext} {k}: {name[:60]}"))

    def run(self) -> list[Holding]:
        for t in self.doc.tables:
            if t.n_cols < 2:
                continue  # OCR fragment; does not interrupt a continuation
            cm = map_columns(t, self.doc.year, allow_name_only=True)
            if cm is not None:
                self.read_header_table(t, cm)
                continue
            start, n_header = _header_rows(t)
            if n_header > start:
                # A table with its own header that is not a structure table ends any continuation.
                self.log(t, "skip", "other header")
                self.state = None
                continue
            self.read_headerless_table(t)
        self.add_fallbacks()
        return self.out


def extract_holdings(doc: OcrDoc, trace: list | None = None) -> list[Holding]:
    """Subsidiaries, associates and joint ventures at the fiscal-year end. `trace`, when given,
    receives one (page, line_no, decision, detail) tuple per table looked at."""
    return _HoldingExtractor(doc, trace).run()


SH_SKIP = re.compile(r"số lượng|cổ phiếu|cổ đông khác|các cổ đông khác|cổ phiếu quỹ|^cộng|^tổng|thặng dư|vốn khác|cổ đông nhà nước$|^vốn góp")


def extract_shareholders(doc: OcrDoc) -> list[Shareholder]:
    """Owners of the reporting entity's capital (experimental, organizations and persons)."""
    out: list[Shareholder] = []
    seen: set[str] = set()
    fy = doc.year
    for t in doc.tables:
        ctx = _context_lines(doc, t.line_no, n=4)
        near = norm_text(" ".join(ctx))
        hdr0 = norm_text(" ".join(" ".join(r) for r in t.grid[:2]))
        if not (re.search(r"vốn góp của (các )?chủ sở hữu|vốn đầu tư của chủ sở hữu|cổ đông", near)
                or re.search(r"cổ đông", hdr0)):
            continue
        if re.search(r"biến động|đối chiếu|cổ tức|lợi ích cổ đông không kiểm soát", near + " " + hdr0):
            continue
        cm = map_columns(t, fy)
        if cm is None:
            continue
        for r in t.grid[cm.n_header:]:
            if is_section_row(r) or cm.name_col >= len(r):
                continue
            name, _ = clean_entity_name(r[cm.name_col])
            nn = norm_text(name)
            if len(nn) < 4 or SH_SKIP.search(nn) or not re.search(r"[a-zà-ỹ]", nn):
                continue
            pct = parse_pct(r[cm.own_col]) if cm.own_col is not None and cm.own_col < len(r) else None
            key = fold(name)
            if key in seen or pct is None:
                continue
            seen.add(key)
            out.append(Shareholder(name=name, pct=pct, prov=Provenance(
                ticker=doc.ticker, year=doc.year, file=doc.rel, page=t.page,
                extractor="shareholder_table_v0", confidence=0.7)))
    return out
