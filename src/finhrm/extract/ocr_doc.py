"""Load TiniX OCR documents: pages, HTML tables as grids, document type.

File format (see CLAUDE.md 3.1): pages start with "===== PAGE n =====", tables are
single-line HTML. Some directory names end with a dot, so files are opened through
extended-length paths on Windows.
"""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from lxml import html as lxml_html

PROJECT_ROOT = Path(__file__).resolve().parents[3]
OCR_ROOT = PROJECT_ROOT / "ocr_annual_financials"
PAGE_RE = re.compile(r"^===== PAGE (\d+) =====\s*$")


def ext_path(root: Path, rel: str) -> str:
    p = str(root.absolute())
    if rel:
        p = p.rstrip("\\/") + os.sep + rel.replace("/", os.sep)
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        p = "\\\\?\\" + p
    return p


def norm_text(s: str) -> str:
    """NFC, lowercase, collapse whitespace. Keeps diacritics."""
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")


def fold(s: str) -> str:
    """Accent-insensitive key: lowercase, no diacritics, single spaces."""
    return re.sub(r"\s+", " ", strip_accents(unicodedata.normalize("NFC", s)).lower()).strip()


@dataclass
class Table:
    page: int
    line_no: int  # 0-based line index in the document
    grid: list[list[str]]  # rows x cols after rowspan/colspan expansion
    raw: str

    @property
    def n_cols(self) -> int:
        return max((len(r) for r in self.grid), default=0)


def parse_table(raw: str) -> list[list[str]]:
    """Parse one HTML table into a rectangular grid, expanding rowspan/colspan."""
    try:
        root = lxml_html.fragment_fromstring(raw, create_parent="div")
    except Exception:
        return []
    tables = root.xpath(".//table")
    if not tables:
        return []
    rows = tables[0].xpath(".//tr")
    grid: list[list[str | None]] = []
    pending: dict[tuple[int, int], str] = {}  # (row, col) -> text from a rowspan above
    for r_idx, tr in enumerate(rows):
        row: list[str | None] = []
        col = 0
        cells = tr.xpath("./td|./th")
        ci = 0
        while ci < len(cells) or (r_idx, col) in pending:
            if (r_idx, col) in pending:
                row.append(pending.pop((r_idx, col)))
                col += 1
                continue
            td = cells[ci]
            ci += 1
            text = re.sub(r"\s+", " ", td.text_content()).strip()
            try:
                rs = max(1, int(td.get("rowspan", "1")))
            except ValueError:
                rs = 1
            try:
                cs = max(1, min(int(td.get("colspan", "1")), 50))
            except ValueError:
                cs = 1
            for k in range(cs):
                row.append(text)
                for dr in range(1, rs):
                    pending[(r_idx + dr, col + k)] = text
            col += cs
        grid.append(row)
    width = max((len(r) for r in grid), default=0)
    return [[c or "" for c in r] + [""] * (width - len(r)) for r in grid]


@dataclass
class OcrDoc:
    rel: str  # path relative to OCR_ROOT, forward slashes
    root: Path = OCR_ROOT
    _text: str | None = field(default=None, repr=False)

    @property
    def ticker(self) -> str:
        return self.rel.split("/")[0]

    @property
    def year(self) -> int:
        return int(self.rel.split("/")[1])

    @property
    def doc_name(self) -> str:
        return self.rel.split("/")[2]

    @property
    def text(self) -> str:
        if self._text is None:
            with open(ext_path(self.root, self.rel), encoding="utf-8", errors="replace") as f:
                self._text = f.read()
        return self._text

    @cached_property
    def lines(self) -> list[str]:
        return self.text.split("\n")

    @cached_property
    def line_pages(self) -> list[int]:
        """Page number for each line (0 before the first marker)."""
        out, page = [], 0
        for line in self.lines:
            m = PAGE_RE.match(line)
            if m:
                page = int(m.group(1))
            out.append(page)
        return out

    @cached_property
    def tables(self) -> list[Table]:
        out = []
        for i, line in enumerate(self.lines):
            if "<table" in line:
                grid = parse_table(line)
                if grid:
                    out.append(Table(self.line_pages[i], i, grid, line))
        return out

    @cached_property
    def doc_type(self) -> str:
        """'consolidated', 'separate' or 'single' (no consolidation mentioned in the title pages)."""
        name = fold(self.doc_name)
        if re.search(r"hop_?nhat|hopnhat|_hn_|_hn$|consolidated", name):
            return "consolidated"
        if re.search(r"congtyme|cong_ty_me|rieng|separate", name):
            return "separate"
        head = fold(" ".join(self.lines[:400]))
        if "bao cao tai chinh hop nhat" in head:
            return "consolidated"
        if "bao cao tai chinh rieng" in head:
            return "separate"
        return "single"

    def page_text(self, first: int, last: int) -> str:
        return "\n".join(l for l, p in zip(self.lines, self.line_pages) if first <= p <= last)
