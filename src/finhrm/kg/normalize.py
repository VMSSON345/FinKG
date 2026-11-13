"""Name normalization keys for companies and persons (pilot v0).

Keys are accent-folded, lowercase, with legal-form words removed and all non-alphanumeric
characters dropped. Dropping spaces makes the key robust to OCR glueing ("Đầu tưCầu đường").
Folding diacritics also absorbs most OCR diacritic errors, at the cost of merging names that
differ only by tone marks (rare for company names, more common for person names).
"""

from __future__ import annotations

import re

from ..extract.ocr_doc import fold

LEGAL_FORMS = [
    "cong ty trach nhiem huu han mot thanh vien", "cong ty trach nhiem huu han", "cong ty tnhh mot thanh vien",
    "cong ty tnhh mtv", "cong ty tnhh", "cong ty co phan", "cong ty cp", "ctcp", "cong ty", "tnhh mtv", "tnhh",
    "mot thanh vien", "co phan", "joint stock company", "jsc", "company limited", "co., ltd", "co.,ltd",
    "co. ltd", "ltd", "limited", "corporation", "corp", "inc", "pte", "llc", "plc", "mtv",
]
_LEGAL_RE = re.compile(r"(?<![a-z])(" + "|".join(re.escape(x) for x in LEGAL_FORMS) + r")(?![a-z])")
_HONORIFIC_RE = re.compile(r"^(ong|ba|mr|ms|mrs|madam)\.?\s+")


def company_key(name: str) -> str:
    f = fold(name)
    f = re.sub(r"\(.*?\)", " ", f)  # parenthetical aliases / former names
    f = f.replace("- ctcp", " ").replace("-ctcp", " ")
    f = _LEGAL_RE.sub(" ", f)
    return re.sub(r"[^a-z0-9]", "", f)


def person_key(name: str) -> str:
    f = _HONORIFIC_RE.sub("", fold(name))
    return re.sub(r"[^a-z]", "", f)
