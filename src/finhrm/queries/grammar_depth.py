"""D91 (C): the GBNF of `finhrm.queries.dsl.gbnf` with a bound on the nesting depth of parentheses.

`gbnf_limited(rels, max_entity_chars, max_depth)` accepts the same language as `dsl.gbnf` except that a formula never
sits inside more than `max_depth` pairs of parentheses. The three recursive rules

    formula ::= conj (ws "∨" ws conj)*
    conj    ::= literal (ws "∧" ws literal)*
    literal ::= "¬"? atom | "(" ws formula ws ")"

are unrolled by level: `formula`, `conj`, `literal` are level 0 (outside every parenthesis), `formula1`, `conj1`,
`literal1` the level inside one pair, and so on. The `literal` of level d < max_depth keeps the parenthesis branch and
points to `formula{d+1}`; the `literal` of level max_depth has no parenthesis branch. Every other rule (root, exists,
atom, term, var, entity, rel, ws) is the line of `dsl.gbnf` byte for byte. With `max_depth` large the grammar equals
`dsl.gbnf` after the level suffix is dropped (checked in tests/test_d91_grammar.py).
"""

from __future__ import annotations

import re

from finhrm.queries import dsl
from finhrm.queries.dsl import gbnf as _base_gbnf   # bound at import: callers may replace `dsl.gbnf` with this module's output

_RECURSIVE = ("formula", "conj", "literal")
_NAME = re.compile(r"\b(formula|conj|literal)\b")


def paren_depth(text: str) -> int:
    """Largest nesting depth of *grouping* parentheses (`"(" formula ")"`) in a DSL text. The parentheses of an atom
    `rel(a, b)` (opened right after a relation name or `⁻¹`) are not grouping; quoted entity names (which may contain
    parentheses) are skipped."""
    stack: list[bool] = []                    # True = grouping parenthesis
    depth = best = 0
    in_quote = False
    prev = ""
    for ch in text:
        if ch == '"':
            in_quote = not in_quote
        elif not in_quote:
            if ch == "(":
                grouping = not (prev.isalnum() or prev == "_" or prev == "¹")
                stack.append(grouping)
                if grouping:
                    depth += 1
                    best = max(best, depth)
            elif ch == ")" and stack:
                if stack.pop():
                    depth -= 1
        prev = ch
    return best


def _level(rhs: str, d: int) -> str:
    """Rule body of level d: every reference to a recursive rule gets the level suffix of the same level."""
    return _NAME.sub(lambda m: m.group(1) + (str(d) if d else ""), rhs)


def gbnf_limited(rels: dsl.Relations, max_entity_chars: int = 80, max_depth: int = 2) -> str:
    if max_depth < 0:
        raise ValueError("max_depth must be >= 0")
    base = _base_gbnf(rels, max_entity_chars).rstrip("\n").split("\n")
    rules = {ln.split(" ::= ", 1)[0]: ln.split(" ::= ", 1)[1] for ln in base}
    for name in _RECURSIVE:
        assert name in rules, name
    lit = rules["literal"]
    paren = ' | "(" ws formula ws ")"'
    assert lit.endswith(paren), lit                                  # the shape this unrolling is written for
    lit_atom = lit[: -len(paren)]
    out = []
    for ln in base:
        name = ln.split(" ::= ", 1)[0]
        if name in _RECURSIVE:
            continue
        out.append(ln)
        if name == "root":                                           # level rules follow `root`, in level order
            for d in range(max_depth + 1):
                suf = str(d) if d else ""
                out.append(f"formula{suf} ::= {_level(rules['formula'], d)}")
                out.append(f"conj{suf} ::= {_level(rules['conj'], d)}")
                if d < max_depth:
                    out.append(f"literal{suf} ::= {_level(lit_atom, d)} | \"(\" ws formula{d + 1} ws \")\"")
                else:
                    out.append(f"literal{suf} ::= {_level(lit_atom, d)}")
    return "\n".join(out) + "\n"
