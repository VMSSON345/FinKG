"""Vietnamese question templates for the D75 (6) template set: one question per query, built from the expression tree
of `finhrm.queries.dsl`, mirroring `nl_templates.py` phrase by phrase (same nesting, same ambiguities, e.g.
"things impacted by X" / "entities impacted by X" in both languages). Written before the 900 valid queries were
drawn; tried only on train queries; entity names are the English surface names (no name translation).
"""

from __future__ import annotations

from typing import Callable

# (+r phrase, -r phrase); {x} = the source entity or set
PHRASES: dict[str, tuple[str, str]] = {
    "acquires": ("các thực thể được {x} mua lại", "các thực thể đã mua lại {x}"),
    "announces": ("những thứ được {x} công bố", "các thực thể đã công bố {x}"),
    "causes_shortage_of": ("những thứ bị thiếu hụt do {x} gây ra", "các thực thể gây thiếu hụt {x}"),
    "competes_with": ("các thực thể mà {x} cạnh tranh", "các thực thể cạnh tranh với {x}"),
    "depends_on": ("những thứ mà {x} phụ thuộc vào", "các thực thể phụ thuộc vào {x}"),
    "has_stake_in": ("các thực thể mà {x} nắm cổ phần", "các thực thể nắm cổ phần trong {x}"),
    "impacted_by": ("những thứ mà {x} chịu tác động", "các thực thể chịu tác động của {x}"),
    "impacts": ("những thứ chịu tác động của {x}", "các thực thể tác động tới {x}"),
    "invests_in": ("những thứ mà {x} đầu tư vào", "các thực thể đầu tư vào {x}"),
    "involved_in": ("những thứ mà {x} có liên quan tới", "các thực thể có liên quan tới {x}"),
    "member_of": ("các nhóm mà {x} là thành viên", "các thành viên của {x}"),
    "operates_in": ("những nơi hoặc thị trường mà {x} hoạt động", "các thực thể hoạt động tại {x}"),
    "partners_with": ("các thực thể mà {x} hợp tác", "các thực thể hợp tác với {x}"),
    "produces": ("những thứ do {x} sản xuất", "các thực thể sản xuất {x}"),
    "regulates": ("các thực thể do {x} quản lý", "các thực thể quản lý {x}"),
    "subject_to": ("những thứ mà {x} chịu sự điều chỉnh", "các thực thể chịu sự điều chỉnh của {x}"),
    "supplies": ("những thứ do {x} cung cấp", "các thực thể cung cấp {x}"),
}


def noun_phrase(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    """Noun phrase for the answer set of expression `x` (see finhrm.queries.dsl)."""
    k = x[0]
    if k == "p":
        base, plus = split(x[1])
        child = x[2]
        src = name(child[1]) if child[0] == "e" else noun_phrase(child, split, name)
        return PHRASES[base][0 if plus else 1].format(x=src)
    if k == "i":
        parts = [noun_phrase(c, split, name) for c in x[1]]
        return "các thực thể " + ", ".join(f"vừa nằm trong số {p}" for p in parts)
    if k == "u":
        parts = [noun_phrase(c, split, name) for c in x[1]]
        return "các thực thể " + " hoặc ".join(f"nằm trong số {p}" for p in parts)
    if k == "n":
        return "các thực thể không nằm trong số " + noun_phrase(x[1], split, name)
    raise ValueError(f"no phrase for node {k}")


def question(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    return f"Cho biết {noun_phrase(x, split, name)}."
