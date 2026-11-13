"""Question language for the demo (D75 (15)): Vietnamese iff the text has a Vietnamese letter.

Vietnamese letter = one of ă â đ ê ô ơ ư (any case), or a vowel carrying the hook above / dot below (marks that only
Vietnamese uses among the languages of the questions), or at least two letters with a grave / acute / tilde accent
(a single é, as in "Nestlé", stays English). Questions typed without diacritics are not detected (known limit; the
page has a Vietnamese / English switch).
"""

from __future__ import annotations

import unicodedata

VI_LETTERS = set("ăâđêôơưĂÂĐÊÔƠƯ")
VI_ONLY_MARKS = {"̉", "̣"}          # hook above, dot below
TONE_MARKS = {"̀", "́", "̃"}    # grave, acute, tilde


def is_vietnamese(text: str) -> bool:
    toned = 0
    for c in text:
        if c in VI_LETTERS:
            return True
        marks = set(unicodedata.normalize("NFD", c)[1:])
        if marks & VI_ONLY_MARKS:
            return True
        if marks & TONE_MARKS:
            toned += 1
            if toned >= 2:
                return True
    return False
