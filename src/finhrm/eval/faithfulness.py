"""Trace faithfulness of the tier-2 reasoner (D58 step 2; criteria D62). NumPy only.

A trace is the query DAG plus, for every non-anchor node, the top-k entities of its fuzzy set. The DAG of
`finhrm.models.executor.ExecState` (ULTRA's postfix program) and the node list of
`finhrm.kg.symbolic.SymbolicExecutor` share node ids (node j = postfix token j), so one `Program` describes
both tiers.

    prog = Program.from_arrays(op[b], arg[b], parents[b], n_nodes[b])     # ExecState row -> program
    exact = exact_node_sets(prog, graph)                                  # tier-1 sets on graph (list of arrays)
    w = ground(prog, graph, answer, allowed, exact)                       # grounding through the displayed sets

`ground` answers: can `answer` be derived on `graph` by assigning one entity to every node on the paths from the
anchors to the target such that every projection edge exists in `graph`, every negated branch excludes the
entity (checked on the exact set of the branch), and every restricted node j takes its entity from
`allowed[j]` (its displayed top-k)? It returns one witness assignment {node: entity} or None.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from finhrm.kg.symbolic import AND, ANCHOR, NOT, OR, PROJ, SymbolicExecutor
from finhrm.queries.sampler import Graph

# executor codes (finhrm.models.executor ANCHOR..NOT = 0..4) -> symbolic op names
CODE2OP = {0: ANCHOR, 1: PROJ, 2: AND, 3: OR, 4: NOT}


@dataclass
class Program:
    op: list[str]
    arg: list[int]                  # entity (anchor), relation (proj), -1 otherwise
    parents: list[list[int]]

    @classmethod
    def from_arrays(cls, op_row, arg_row, parents_row, n_nodes: int) -> "Program":
        """One query of an ExecState: op (M,), arg (M,), parents (M, 2) as ints; -1 = none."""
        n = int(n_nodes)
        op = [CODE2OP[int(o)] for o in op_row[:n]]
        arg = [int(a) if op[j] in (ANCHOR, PROJ) else -1 for j, a in enumerate(arg_row[:n])]
        par = [[int(p) for p in parents_row[j] if int(p) >= 0] for j in range(n)]
        return cls(op, arg, par)

    @classmethod
    def from_result(cls, res) -> "Program":
        return cls([nd.op for nd in res.nodes], [(-1 if nd.arg is None else int(nd.arg)) for nd in res.nodes],
                   [list(nd.parents) for nd in res.nodes])

    @property
    def n(self) -> int:
        return len(self.op)

    @property
    def target(self) -> int:
        return self.n - 1

    def tokens(self) -> list[tuple]:
        """Postfix tokens for `SymbolicExecutor.run_postfix` (nodes are in postfix order by construction)."""
        out = []
        for o, a in zip(self.op, self.arg):
            out.append({ANCHOR: ("e", a), PROJ: ("p", a), AND: ("i",), OR: ("u",), NOT: ("n",)}[o])
        return out

    def feeds(self) -> list[list[int]]:
        """Children of every node (nodes consuming it)."""
        ch: list[list[int]] = [[] for _ in range(self.n)]
        for j, ps in enumerate(self.parents):
            for p in ps:
                ch[p].append(j)
        return ch

    def displayed(self) -> list[int]:
        """Non-anchor, non-target nodes whose top-k a trace shows (criterion (alpha) of D62)."""
        return [j for j in range(self.n - 1) if self.op[j] in (PROJ, AND, OR)]

    def existential(self) -> list[int]:
        """Displayed nodes that feed a projection = existentially quantified variables (criterion (beta))."""
        ch = self.feeds()
        return [j for j in self.displayed() if any(self.op[c] == PROJ for c in ch[j])]

    def restricted(self, mode: str) -> list[int]:
        if mode == "all":
            return self.displayed()
        if mode == "exist":
            return self.existential()
        raise ValueError(f"unknown restriction mode {mode!r}")


def exact_node_sets(prog: Program, graph: Graph) -> list[np.ndarray]:
    """Tier-1 (exact) answer set of every node on `graph`."""
    return [nd.answers for nd in SymbolicExecutor(graph).run_postfix(prog.tokens()).nodes]


def _heads(graph: Graph, tails, rel: int) -> dict[int, int]:
    """{h: t} for edges (h, rel, t) with t in tails (one tail kept per head)."""
    out: dict[int, int] = {}
    for t in tails:
        h, r = graph.incoming(int(t))
        for hh in h[r == rel].tolist():
            out.setdefault(int(hh), int(t))
    return out


def ground(prog: Program, graph: Graph, answer: int, allowed: dict[int, set] | None,
           exact: list[np.ndarray] | None = None) -> dict[int, int] | None:
    """Witness {node: entity} deriving `answer` at the target with every restricted node j inside allowed[j],
    or None. Negated branches contribute no entity: their constraint (entity not in the branch's exact set on
    `graph`) is checked with `exact` (computed here if not given)."""
    allowed = allowed or {}
    if exact is None and NOT in prog.op:
        exact = exact_node_sets(prog, graph)
    not_sets = {j: set(exact[prog.parents[j][0]].tolist()) for j in range(prog.n) if prog.op[j] == NOT} if exact else {}

    def feasible(j: int, cands: set[int]) -> dict[int, int] | None:
        if j in allowed:
            cands = cands & allowed[j]
        if not cands:
            return None
        op = prog.op[j]
        if op == ANCHOR:
            return {j: prog.arg[j]} if prog.arg[j] in cands else None
        if op == PROJ:
            u = prog.parents[j][0]
            h2t = _heads(graph, sorted(cands), prog.arg[j])
            w = feasible(u, set(h2t)) if h2t else None
            if w is None:
                return None
            w[j] = h2t[w[u]]
            return w
        if op == NOT:
            for e in sorted(cands):
                if e not in not_sets[j]:
                    return {j: e}
            return None
        if op == AND:
            for e in sorted(cands):
                ws = [feasible(p, {e}) for p in prog.parents[j]]
                if all(w is not None for w in ws):
                    out = {j: e}
                    for w in ws:
                        out.update(w)
                    return out
            return None
        if op == OR:
            for p in prog.parents[j]:
                w = feasible(p, set(cands))
                if w is not None:
                    w[j] = w[p]
                    return w
            return None
        raise ValueError(op)

    return feasible(prog.target, {int(answer)})


def allowed_from_topk(prog: Program, topk: np.ndarray, k: int, mode: str) -> dict[int, set]:
    """allowed[j] = first k entries of topk[j] (row j of a (M, K) array) for the restricted nodes."""
    return {j: set(int(e) for e in topk[j][:k] if e >= 0) for j in prog.restricted(mode)}


def popularity_topk(graph: Graph, k: int) -> np.ndarray:
    """The k entities of highest degree (ties by id): the floor trace, the same set at every node."""
    deg = np.bincount(graph.in_h, minlength=graph.n) + np.bincount(graph.out_t, minlength=graph.n)
    order = np.lexsort((np.arange(graph.n), -deg))
    return order[:k]


def node_precision(prog: Program, topk: np.ndarray, k: int, exact: list[np.ndarray]) -> list[tuple[int, float]]:
    """(node, |top-k ∩ exact set| / k) for every non-target projection node whose exact set is non-empty."""
    out = []
    for j in range(prog.n - 1):
        if prog.op[j] != PROJ or len(exact[j]) == 0:
            continue
        top = [int(e) for e in topk[j][:k] if e >= 0]
        ex = set(exact[j].tolist())
        out.append((j, sum(e in ex for e in top) / k))
    return out
