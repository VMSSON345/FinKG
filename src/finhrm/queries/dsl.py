"""FinLogic DSL (D63 (1)): the query language of the advisor's draft, Appendix C, on FinReflectKG-sub v1.

Grammar (EBNF of Appendix C; ENTITY is a quoted surface name, linked to the KG afterwards):

    query    ::= "?" VAR "." [ "∃" varlist ":" ] formula
    varlist  ::= VAR { "," VAR }
    formula  ::= conj { "∨" conj }
    conj     ::= literal { "∧" literal }
    literal  ::= [ "¬" ] atom | "(" formula ")"
    atom     ::= RELATION [ "⁻¹" ] "(" term "," term ")"
    term     ::= VAR | ENTITY
    VAR      ::= capital letter followed by digits, e.g. X, Y, Z1
    RELATION ::= one of the 17 relation names of v1;  r⁻¹(a, b) ≡ r(b, a)
    ENTITY   ::= '"' any characters except '"' and newline '"'

`r(a, b)` means the KG edge (a, +r, b) (v1 train.txt: `authority:a.m. best +regulates co:cinf`).

Semantic checks after parsing (Appendix C): the answer variable occurs in at least one non-negated atom; every
negated atom sits in a conjunction with at least one non-negated literal. Domain/range types are not checked (v1
has none; limitation recorded in D63). The compiler turns the formula into a query tree rooted at the answer
variable: an expression of

    ("e", ent) | ("p", rel_id, child) | ("n", child) | ("i", (children...)) | ("u", (children...))

which maps to ULTRA's nested BetaE tuple (`to_nested`, tier 2) and to the postfix program of
`finhrm.kg.symbolic.SymbolicExecutor` (`to_postfix`, tier 1). A formula that is not a tree (cycle, shared
variable reached twice, unconstrained variable) raises `DSLError`. Negation is supported only on an atom whose other
argument is an entity (2in, 3in, inp); a negated atom through an intermediate variable (pin, pni) has no faithful
reading under a prenex ∃ and is rejected.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

import numpy as np

NEG, UNION = -2, -1
EXISTS, AND, OR, NOT, INV = "∃", "∧", "∨", "¬", "⁻¹"


class DSLError(ValueError):
    """Parse, semantic or compile error; `kind` is one of syntax / semantic / link / not_tree / unsupported."""

    def __init__(self, kind: str, msg: str):
        super().__init__(f"{kind}: {msg}")
        self.kind = kind


# ---------------------------------------------------------------- expression trees (ids)
def from_nested(q) -> tuple:
    """BetaE nested tuple with ids -> expression (same recursion as `symbolic.nested_to_postfix`)."""
    if len(q) == 2 and isinstance(q[-1][-1], (int, np.integer)):
        var, ops = q
        x = from_nested(var) if isinstance(var, tuple) else ("e", int(var))
        for op in ops:
            x = ("n", x) if op == NEG else ("p", int(op), x)
        return x
    if len(q[-1]) > 1:
        return ("i", tuple(from_nested(b) for b in q))
    return ("u", tuple(from_nested(b) for b in q[:-1]))


def canonical(x: tuple) -> tuple:
    """Flatten nested and/or of the same kind and sort their children (order-free equality)."""
    k = x[0]
    if k == "e":
        return x
    if k == "p":
        return ("p", x[1], canonical(x[2]))
    if k == "n":
        return ("n", canonical(x[1]))
    kids = []
    for c in (canonical(c) for c in x[1]):
        kids += list(c[1]) if c[0] == k else [c]
    return (k, tuple(sorted(kids, key=repr)))


def strip_entities(x: tuple) -> tuple:
    """Replace every anchor by 0 (structure + relations only)."""
    k = x[0]
    if k == "e":
        return ("e", 0)
    if k == "p":
        return ("p", x[1], strip_entities(x[2]))
    if k == "n":
        return ("n", strip_entities(x[1]))
    return (k, tuple(strip_entities(c) for c in x[1]))


def anchors(x: tuple) -> list[int]:
    k = x[0]
    if k == "e":
        return [x[1]]
    if k == "p":
        return anchors(x[2])
    if k == "n":
        return anchors(x[1])
    return [a for c in x[1] for a in anchors(c)]


def to_postfix(x: tuple) -> list[tuple]:
    """Postfix tokens for `SymbolicExecutor.run_postfix` (binary and/or folded from the left)."""
    k = x[0]
    if k == "e":
        return [("e", x[1])]
    if k == "p":
        return to_postfix(x[2]) + [("p", x[1])]
    if k == "n":
        return to_postfix(x[1]) + [("n",)]
    out: list[tuple] = []
    for i, c in enumerate(x[1]):
        out += to_postfix(c)
        if i >= 1:
            out.append((k,))
    return out


def to_nested(x: tuple) -> tuple:
    """Expression -> BetaE nested tuple with ids (input of ULTRA's `Query.from_nested`)."""
    k = x[0]
    if k in ("p", "n"):
        ops: list[int] = []
        while x[0] in ("p", "n"):
            ops.append(NEG if x[0] == "n" else x[1])
            x = x[1] if x[0] == "n" else x[2]
        ops.reverse()
        if x[0] == "e":
            return (x[1], tuple(ops))
        return (to_nested(x), tuple(ops))
    if k == "i":
        return tuple(to_nested(c) for c in x[1])
    if k == "u":
        return tuple(to_nested(c) for c in x[1]) + ((UNION,),)
    raise DSLError("unsupported", "a bare entity is not a query")


# ---------------------------------------------------------------- relations
@dataclass(frozen=True)
class Relations:
    """Base relation names <-> v1 relation ids ('+r' = r(a, b) read from a, '-r' read from b)."""

    rel2id: dict

    @property
    def names(self) -> list[str]:
        return sorted({k[1:] for k in self.rel2id})

    def oriented(self, base: str, from_subject: bool) -> int:
        return int(self.rel2id[("+" if from_subject else "-") + base])

    def split(self, rid: int) -> tuple[str, bool]:
        name = next(k for k, v in self.rel2id.items() if int(v) == int(rid))
        return name[1:], name[0] == "+"


# ---------------------------------------------------------------- expression -> DSL text
VAR_NAMES = ["X", "Z", "W", "V", "U", "T", "S"]


def to_text(x: tuple, rels: Relations, ent_name: Callable[[int], str], answer: str = "Y") -> str:
    """Gold DSL text of an expression (entities written with `ent_name`)."""
    pool = iter(VAR_NAMES)
    used: list[str] = []

    def atom(rid: int, src: str, dst: str) -> str:
        base, plus = rels.split(rid)
        return f"{base}({src}, {dst})" if plus else f"{base}({dst}, {src})"

    def emit(e: tuple, var: str) -> list[str]:
        k = e[0]
        if k in ("p", "n"):
            neg = k == "n"
            p = e[1] if neg else e
            if p[0] != "p":
                raise DSLError("unsupported", "negation of a non-projection")
            child = p[2]
            if child[0] == "e":
                lit = atom(p[1], f'"{ent_name(child[1])}"', var)
                return [(NOT if neg else "") + lit]
            if neg:
                raise DSLError("unsupported", "negation through an intermediate variable (pin/pni)")
            u = next(pool)
            used.append(u)
            return [atom(p[1], u, var)] + emit(child, u)
        if k == "i":
            return [lit for c in e[1] for lit in emit(c, var)]
        if k == "u":
            parts = []
            for c in e[1]:
                lits = emit(c, var)
                parts.append(lits[0] if len(lits) == 1 else "(" + f" {AND} ".join(lits) + ")")
            return ["(" + f" {OR} ".join(parts) + ")"]
        raise DSLError("unsupported", f"node {k}")

    lits = emit(x, answer)
    if len(lits) == 1 and lits[0].startswith("(") and x[0] == "u":
        body = lits[0][1:-1]
    else:
        body = f" {AND} ".join(lits)
    head = f"?{answer} ."
    if used:
        head += f" {EXISTS}" + ", ".join(used) + " :"
    return f"{head} {body}"


# ---------------------------------------------------------------- parser
TOKEN = re.compile(r'\s*(?:(?P<str>"[^"\n]*")|(?P<var>[A-Z][0-9]*)(?![A-Za-z_])|(?P<rel>[a-z][a-z_]*)'
                   r'|(?P<sym>⁻¹|[?.∃,:∨∧¬()]))')


@dataclass
class Atom:
    rel: str
    a: tuple            # ("var", name) | ("ent", surface)
    b: tuple
    neg: bool = False
    inv: bool = False   # written as rel⁻¹(b, a); a, b are already in rel(a, b) order


def atom_text(at: Atom) -> str:
    """The atom as written in the query (whitespace normalised), e.g. operates_in("United States", X)."""
    def term(t):
        return t[1] if t[0] == "var" else f'"{t[1]}"'
    a, b = (at.b, at.a) if at.inv else (at.a, at.b)
    return f"{NOT if at.neg else ''}{at.rel}{INV if at.inv else ''}({term(a)}, {term(b)})"


@dataclass
class Junction:
    kind: str           # "and" | "or"
    items: list


@dataclass
class Parsed:
    answer: str
    exists: list[str]
    formula: object


def tokenize(text: str) -> list[tuple[str, str]]:
    toks, pos, text = [], 0, text.strip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise DSLError("syntax", f"unexpected character at {pos}: {text[pos:pos + 12]!r}")
        kind = m.lastgroup
        toks.append((kind, m.group(kind)))
        pos = m.end()
    return toks


class _Parser:
    def __init__(self, toks, relations: set[str]):
        self.t, self.i, self.rels = toks, 0, relations

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self, kind=None, val=None):
        k, v = self.peek()
        if k is None or (kind and k != kind) or (val and v != val):
            raise DSLError("syntax", f"expected {val or kind} at token {self.i}, got {v!r}")
        self.i += 1
        return v

    def query(self) -> Parsed:
        self.take("sym", "?")
        ans = self.take("var")
        self.take("sym", ".")
        ex: list[str] = []
        if self.peek() == ("sym", EXISTS):
            self.take()
            ex.append(self.take("var"))
            while self.peek() == ("sym", ","):
                self.take()
                ex.append(self.take("var"))
            self.take("sym", ":")
        f = self.formula()
        if self.i != len(self.t):
            raise DSLError("syntax", f"trailing tokens from {self.i}")
        return Parsed(ans, ex, f)

    def formula(self):
        items = [self.conj()]
        while self.peek() == ("sym", OR):
            self.take()
            items.append(self.conj())
        return items[0] if len(items) == 1 else Junction("or", items)

    def conj(self):
        items = [self.literal()]
        while self.peek() == ("sym", AND):
            self.take()
            items.append(self.literal())
        return items[0] if len(items) == 1 else Junction("and", items)

    def literal(self):
        if self.peek() == ("sym", "("):
            self.take()
            f = self.formula()
            self.take("sym", ")")
            return f
        neg = False
        if self.peek() == ("sym", NOT):
            self.take()
            neg = True
        rel = self.take("rel")
        if rel not in self.rels:
            raise DSLError("syntax", f"unknown relation {rel!r}")
        inv = False
        if self.peek() == ("sym", INV):
            self.take()
            inv = True
        self.take("sym", "(")
        a = self.term()
        self.take("sym", ",")
        b = self.term()
        self.take("sym", ")")
        return Atom(rel, b, a, neg, inv=True) if inv else Atom(rel, a, b, neg)

    def term(self):
        k, v = self.peek()
        if k == "var":
            self.take()
            return ("var", v)
        if k == "str":
            self.take()
            s = v[1:-1].strip()
            if not s:
                raise DSLError("syntax", "empty entity")
            return ("ent", s)
        raise DSLError("syntax", f"expected a variable or an entity, got {v!r}")


def parse(text: str, rels: Relations) -> Parsed:
    return _Parser(tokenize(text), set(rels.names)).query()


# ---------------------------------------------------------------- semantic checks + compiler
def _vars(f) -> set[str]:
    if isinstance(f, Atom):
        return {t[1] for t in (f.a, f.b) if t[0] == "var"}
    return set().union(*(_vars(i) for i in f.items))


def _positive_vars(f) -> set[str]:
    if isinstance(f, Atom):
        return set() if f.neg else _vars(f)
    return set().union(*(_positive_vars(i) for i in f.items))


def _check_negation(f) -> None:
    if isinstance(f, Atom):
        if f.neg:
            raise DSLError("semantic", "a negated atom must sit in a conjunction with a positive literal")
        return
    if f.kind == "and":
        if all(isinstance(i, Atom) and i.neg for i in f.items):
            raise DSLError("semantic", "a conjunction of negated atoms only")
        for i in f.items:
            if not (isinstance(i, Atom) and i.neg):
                _check_negation(i)
    else:
        for i in f.items:
            _check_negation(i)


def check(p: Parsed) -> None:
    used = _vars(p.formula)
    if p.answer in p.exists:
        raise DSLError("semantic", "the answer variable is existentially quantified")
    undeclared = used - set(p.exists) - {p.answer}
    if undeclared:
        raise DSLError("semantic", f"undeclared variables {sorted(undeclared)}")
    if p.answer not in _positive_vars(p.formula):
        raise DSLError("semantic", "the answer variable has no non-negated atom")
    _check_negation(p.formula)


def compile_query(p: Parsed, rels: Relations, link: Callable[[str], int],
                  on_proj: Callable[[tuple, Atom], None] | None = None) -> tuple:
    """Parsed query -> expression tree rooted at the answer variable (raises DSLError). `on_proj(node, atom)` is
    called for every projection node with the atom it was built from (used by `finhrm.queries.checker`)."""
    check(p)

    def items_of(f) -> list:
        return f.items if isinstance(f, Junction) and f.kind == "and" else [f]

    def build(f, v: str, banned: frozenset) -> tuple:
        if isinstance(f, Junction) and f.kind == "or":
            kids = []
            for d in f.items:
                if v not in _vars(d):
                    raise DSLError("not_tree", f"a disjunct does not mention {v}")
                kids.append(build(d, v, banned))
            return ("u", tuple(kids))
        items = list(items_of(f))
        direct = [i for i in items if v in _vars(i)]
        rest = [i for i in items if v not in _vars(i)]
        if not direct:
            raise DSLError("not_tree", f"variable {v} is unconstrained")
        parts = []
        for it in direct:
            if isinstance(it, Atom):
                ends = [it.a, it.b]
                if ends == [("var", v), ("var", v)]:
                    raise DSLError("not_tree", "self-loop atom")
                v_is_object = it.b == ("var", v)
                other = it.a if v_is_object else it.b
                rid = rels.oriented(it.rel, from_subject=v_is_object)
                if other[0] == "ent":
                    sub = ("e", link(other[1]))
                else:
                    u = other[1]
                    if u in banned:
                        raise DSLError("not_tree", f"variable {u} reached twice (cycle)")
                    if it.neg:
                        raise DSLError("unsupported", "negated atom through an intermediate variable")
                    comp, frontier = [], {u}
                    while True:
                        add = [r for r in rest if _vars(r) & frontier]
                        if not add:
                            break
                        for r in add:
                            rest.remove(r)
                            comp.append(r)
                            frontier |= _vars(r) - {v}
                    if not comp:
                        raise DSLError("not_tree", f"variable {u} is unconstrained")
                    sub = build(Junction("and", comp) if len(comp) > 1 else comp[0], u, banned | {v})
                e = ("p", rid, sub)
                if on_proj is not None:
                    on_proj(e, it)
                parts.append(("n", e) if it.neg else e)
            else:
                others = _vars(it) - {v}
                if any(_vars(r) & others for r in rest):
                    raise DSLError("not_tree", "a sub-formula shares variables with the rest")
                parts.append(build(it, v, banned))
        if rest:
            raise DSLError("not_tree", "constraints not connected to the answer variable")
        return parts[0] if len(parts) == 1 else ("i", tuple(parts))

    return build(p.formula, p.answer, frozenset())


def compile_text(text: str, rels: Relations, link: Callable[[str], int]) -> tuple:
    return compile_query(parse(text, rels), rels, link)


# ---------------------------------------------------------------- GBNF (llama.cpp)
def gbnf(rels: Relations, max_entity_chars: int = 80) -> str:
    rel_alt = " | ".join(f'"{r}"' for r in rels.names)
    return "\n".join([
        'root ::= "?" var ws "." ws exists? formula',
        f'exists ::= "{EXISTS}" ws var (ws "," ws var)* ws ":" ws',
        f'formula ::= conj (ws "{OR}" ws conj)*',
        f'conj ::= literal (ws "{AND}" ws literal)*',
        f'literal ::= "{NOT}"? atom | "(" ws formula ws ")"',
        f'atom ::= rel "{INV}"? "(" ws term ws "," ws term ws ")"',
        "term ::= var | entity",
        "var ::= [A-Z] [0-9]?",
        f'entity ::= "\\"" [^"\\n]{{1,{max_entity_chars}}} "\\""',
        f"rel ::= {rel_alt}",
        'ws ::= " "?',
    ]) + "\n"
