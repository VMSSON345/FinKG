"""Exact (set-semantics) execution of BetaE queries with a per-node trace (D58 step 1, tier 1 "matched on the
current KG"). NumPy only; reuses `finhrm.queries.sampler.Graph`.

    g = Graph(n, h, r, t, n_rel)                 # ids; both directions present as in v1 train.txt
    res = SymbolicExecutor(g).run(query)          # query: BetaE tuple with ids, 'n' = NEG, 'u' = UNION
    res.answers                                   # sorted int array
    res.nodes                                     # list of Node, one per postfix token, in creation order

Node order (D58 step 2): the query is first turned into ULTRA's postfix program with *binary* intersections and
unions (`nested_to_postfix`, the same recursion as `ultra.query_utils.Query.nested_to_postfix`), and every token
creates exactly one node, so node j here is node j of `finhrm.models.executor.ExecState` for the same query:
3i = and(and(b1, b2), b3), parents [left, right]. `run_postfix` accepts the tokens of a `Query` row directly
(ULTRA's bit encoding, `decode_ultra`), so tier 1 and tier 2 can be driven by the same tensor.

Negation is set complement over all entities (as `sampler.execute`). The answer set equals
`sampler.execute(query, g)`. To answer with forward chaining, build the Graph from original plus derived edges
(`finhrm.kg.rules.closure`) and keep the derived set to mark which answers used a rule.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from finhrm.queries.sampler import NEG, UNION, Graph

ANCHOR, PROJ, AND, OR, NOT = "anchor", "proj", "and", "or", "not"

# ULTRA's Query encoding (ultra.query_utils.Query); the symbols are kept here so tier 1 needs no torch.
U_PROJ, U_AND, U_OR, U_NOT, U_STOP = 1 << 58, 1 << 59, 1 << 60, 1 << 61, 1 << 62
U_OPERATION = U_PROJ | U_AND | U_OR | U_NOT | U_STOP


@dataclass
class Node:
    op: str
    arg: int | None                 # entity (anchor) or relation (proj)
    parents: list[int]
    answers: np.ndarray


@dataclass
class Result:
    nodes: list[Node] = field(default_factory=list)

    @property
    def answers(self) -> np.ndarray:
        return self.nodes[-1].answers

    def add(self, op: str, arg: int | None, parents: list[int], answers: np.ndarray) -> int:
        self.nodes.append(Node(op, arg, parents, np.asarray(answers, dtype=np.int64)))
        return len(self.nodes) - 1


def nested_to_postfix(nested: tuple) -> list[tuple]:
    """BetaE nested tuple -> postfix tokens ("e", id) | ("p", rel) | ("n",) | ("i",) | ("u",), the same order
    as `ultra.query_utils.Query.nested_to_postfix(nested, binary_op=True)` (n-ary ops folded from the left)."""
    out: list[tuple] = []
    if len(nested) == 2 and isinstance(nested[-1][-1], (int, np.integer)):      # (var, (ops...))
        var, unary = nested
        if isinstance(var, tuple):
            out += nested_to_postfix(var)
        else:
            out.append(("e", int(var)))
        for op in unary:
            out.append(("n",) if op == NEG else ("p", int(op)))
        return out
    if len(nested[-1]) > 1:                                                     # intersection of branches
        branches, op = nested, ("i",)
    else:                                                                       # (b1, ..., bk, (UNION,))
        branches, op = nested[:-1], ("u",)
    for i, b in enumerate(branches):
        out += nested_to_postfix(b)
        if i >= 1:
            out.append(op)
    return out


def decode_ultra(tokens) -> list[tuple]:
    """Tokens of one `ultra.query_utils.Query` row (ints) -> the token tuples of `nested_to_postfix`; stops at
    the first stop token."""
    out: list[tuple] = []
    for t in (int(x) for x in tokens):
        if t & U_STOP:
            break
        if t & U_PROJ:
            out.append(("p", t & ~U_OPERATION))
        elif t & U_AND:
            out.append(("i",))
        elif t & U_OR:
            out.append(("u",))
        elif t & U_NOT:
            out.append(("n",))
        else:
            out.append(("e", t))
    return out


class SymbolicExecutor:
    def __init__(self, graph: Graph):
        self.g = graph

    def run(self, q: tuple) -> Result:
        return self.run_postfix(nested_to_postfix(q))

    def run_postfix(self, tokens: list[tuple]) -> Result:
        """Execute postfix tokens (see `nested_to_postfix`/`decode_ultra`); node j = token j."""
        res = Result()
        stack: list[int] = []
        n = self.g.n
        for tok in tokens:
            kind = tok[0]
            if kind == "e":
                stack.append(res.add(ANCHOR, tok[1], [], np.array([tok[1]], dtype=np.int64)))
            elif kind == "p":
                u = stack.pop()
                stack.append(res.add(PROJ, tok[1], [u], self.g.project(res.nodes[u].answers, tok[1])))
            elif kind == "n":
                u = stack.pop()
                stack.append(res.add(NOT, None, [u], np.setdiff1d(np.arange(n), res.nodes[u].answers)))
            elif kind in ("i", "u"):
                right, left = stack.pop(), stack.pop()
                a, b = res.nodes[left].answers, res.nodes[right].answers
                ans = np.intersect1d(a, b, assume_unique=True) if kind == "i" else np.union1d(a, b)
                stack.append(res.add(AND if kind == "i" else OR, None, [left, right], ans))
            else:
                raise ValueError(f"unknown token {tok!r}")
        if len(stack) != 1:
            raise ValueError("malformed query: stack does not end with one element")
        return res


def graph_from_triples(n: int, n_rel: int, h: np.ndarray, r: np.ndarray, t: np.ndarray,
                       add_inverse: bool = False) -> Graph:
    """Graph from id triples; with add_inverse, every (h, r, t) also gets (t, r ^ 1, h)."""
    h, r, t = (np.asarray(a, dtype=np.int64) for a in (h, r, t))
    if add_inverse:
        h, r, t = np.r_[h, t], np.r_[r, r ^ 1], np.r_[t, h]
    return Graph(n, h, r, t, n_rel)
