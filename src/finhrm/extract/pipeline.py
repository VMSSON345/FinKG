"""Run all pilot extractors on one OCR document."""

from __future__ import annotations

from .meta import auditor, exchange, headquarters, reporting_entity
from .ocr_doc import OcrDoc
from .people import extract_officers
from .schema import DocFacts
from .structure import extract_holdings, extract_shareholders


def extract_doc(rel: str) -> DocFacts:
    doc = OcrDoc(rel)
    aud, aud_page = auditor(doc)
    return DocFacts(
        rel=rel, ticker=doc.ticker, year=doc.year, doc_type=doc.doc_type,
        reporting_entity=reporting_entity(doc),
        holdings=extract_holdings(doc),
        shareholders=extract_shareholders(doc),
        officers=extract_officers(doc),
        auditor=aud, auditor_page=aud_page,
        exchange=exchange(doc),
        headquarters=headquarters(doc),
    )
