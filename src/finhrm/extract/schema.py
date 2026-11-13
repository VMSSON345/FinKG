"""Extraction schema with provenance (CLAUDE.md section 6)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Method = Literal["parser", "llm"]


class Provenance(BaseModel):
    ticker: str
    year: int
    file: str  # path relative to ocr_annual_financials/
    page: int
    method: Method = "parser"
    extractor: str  # e.g. "structure_table_v0"
    confidence: float = Field(ge=0.0, le=1.0)


class Holding(BaseModel):
    """A subsidiary / associate / joint venture row from a company-structure table."""

    name: str
    kind: Literal["subsidiary", "associate", "jv"]
    ownership_pct: float | None = None
    voting_pct: float | None = None
    address: str | None = None
    prov: Provenance


class Shareholder(BaseModel):
    name: str
    pct: float | None = None
    prov: Provenance


class Officer(BaseModel):
    name: str
    body: Literal["board", "executive", "supervisory"]
    role: Literal["chairman", "vice_chairman", "member", "ceo", "deputy_ceo", "chief_accountant", "other"]
    left_during_year: bool = False
    raw_title: str = ""
    prov: Provenance


class DocFacts(BaseModel):
    """Everything extracted from one OCR document."""

    rel: str
    ticker: str
    year: int
    doc_type: str
    reporting_entity: str = ""
    holdings: list[Holding] = []
    shareholders: list[Shareholder] = []
    officers: list[Officer] = []
    auditor: str | None = None
    auditor_page: int | None = None
    exchange: str | None = None
    headquarters: str | None = None
