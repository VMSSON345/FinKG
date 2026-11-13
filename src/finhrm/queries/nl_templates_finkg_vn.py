"""Vietnamese template questions for FinKG-VN queries (D93 (hi)-(hm)): one question per query, built from the
expression tree of `finhrm.queries.dsl`, in the style of `nl_templates_vi.py`.

The template question only helps the person who writes the real question to understand the meaning of a query; it is
not shown to any model. It must be correct about direction: `(a, r, b)` is the stored edge, `+r` is read from a to
b ("forward"), `-r` from b to a. The three near-synonyms use three different wordings: subsidiary_of ("công ty
con/mẹ"), controls ("kiểm soát, trực tiếp hoặc gián tiếp"), in_group ("nhóm công ty").
"""

from __future__ import annotations

from typing import Callable

# relation -> (phrase for +r, phrase for -r); {x} = the source entity or the noun phrase of the source set
PHRASES: dict[str, tuple[str, str]] = {
    # subsidiary_of(a, b): a is a subsidiary of b
    "subsidiary_of": ("công ty mẹ của {x}", "công ty con của {x}"),
    # controls(a, b): a controls b, directly or through intermediaries
    "controls": ("các công ty mà {x} kiểm soát, trực tiếp hoặc gián tiếp", "các công ty kiểm soát {x}"),
    # in_group(a, g): a is in the company group headed by g
    "in_group": ("công ty đứng đầu nhóm công ty của {x}", "các công ty thuộc nhóm công ty của {x}"),
    # associate_of(a, b): a is an associate or joint venture of b
    "associate_of": ("các công ty có {x} là công ty liên kết, liên doanh", "công ty liên kết, liên doanh của {x}"),
    # chairman_of(person, company)
    "chairman_of": ("các công ty mà {x} là chủ tịch hội đồng quản trị", "chủ tịch hội đồng quản trị của {x}"),
    # ceo_of(person, company): head of operations
    "ceo_of": ("các công ty mà {x} là người đứng đầu điều hành", "người đứng đầu điều hành của {x}"),
    # audited_by(company, audit firm)
    "audited_by": ("hãng kiểm toán của {x}", "các công ty do {x} kiểm toán"),
    # headquartered_in(company, province)
    "headquartered_in": ("nơi đặt trụ sở chính của {x}", "các công ty có trụ sở chính tại {x}"),
    # listed_on(company, exchange)
    "listed_on": ("sàn niêm yết của {x}", "các công ty niêm yết trên {x}"),
    # in_sector(company, sector)
    "in_sector": ("ngành của {x}", "các công ty thuộc ngành {x}"),
}


def noun_phrase(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    """Noun phrase for the answer set of expression `x`; `split(rid) -> (relation name, forward?)`."""
    k = x[0]
    if k == "p":
        base, plus = split(x[1])
        child = x[2]
        src = name(child[1]) if child[0] == "e" else noun_phrase(child, split, name)
        return PHRASES[base][0 if plus else 1].format(x=src)
    if k == "i":
        parts = [("không nằm trong số " + noun_phrase(c[1], split, name)) if c[0] == "n"
                 else ("nằm trong số " + noun_phrase(c, split, name)) for c in x[1]]
        return "các thực thể " + ", ".join(f"vừa {p}" for p in parts)
    if k == "u":
        parts = [noun_phrase(c, split, name) for c in x[1]]
        return "các thực thể " + " hoặc ".join(f"nằm trong số {p}" for p in parts)
    if k == "n":
        return "các thực thể không nằm trong số " + noun_phrase(x[1], split, name)
    raise ValueError(f"no phrase for node {k}")


def question(x: tuple, split: Callable[[int], tuple[str, bool]], name: Callable[[int], str]) -> str:
    return f"Cho biết {noun_phrase(x, split, name)}."
