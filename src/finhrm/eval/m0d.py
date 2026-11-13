"""M0d (docs/decisions.md D55): one pass vs K fixed message-passing rounds on non-tree query graphs.

A query graph is a `finhrm.queries.nontree.Formula` (anchors, variables in a fixed order, one relation
per edge, every edge from an earlier to a later node). Fuzzy sets are (B, |E|) tensors in [0, 1];
conjunction is the product t-norm (`finhrm.models.fuzzy.conj`); `project(x, r)` is module L
(`ultraquery.pth` through `ConditionedProjection` in M0d) and `inverse(r)` the inverse relation id.

* one pass (D55 (c)): in order, every variable = product of L(x_u, r) over all its incoming edges.
* one round (D55 (d), same form as D38 (a)): backward sweep in reverse order, every non-target
  variable v gets x_v = b_v * (eps + msg_v)^alpha, msg_v = product of L(x_w, r^-1) over its outgoing
  edges v -> w (current x_w); the factor replaces the previous one. Forward sweep: every variable's
  b is recomputed from the current values of its predecessors, x = b * factor (target: no factor).
  Projections whose inputs are all anchors are computed once and reused.
On a chain (2p, 3p) both are the same computation as UltraQuery pass 1 and M0b's refine_iteration.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Callable

from finhrm.queries.nontree import FORMULAS, Formula

if TYPE_CHECKING:                     # torch is imported lazily: the grid helpers are used by NumPy-only reports
    from torch import Tensor

KS = (1, 2, 3)
ALPHAS = (0.5, 1.0)
EPSS = (1e-3, 0.1)

# chain formulas for the pre-check against UltraQuery / M0b (D55 (f)); not M0d types
CHAINS: dict[str, Formula] = {
    "2p": Formula("2p", "type0001", ("s1",), ("e1", "f1"), (("s1", "e1"), ("e1", "f1"))),
    "3p": Formula("3p", "type0002", ("s1",), ("e1", "e2", "f1"), (("s1", "e1"), ("e1", "e2"), ("e2", "f1"))),
}
for _f in CHAINS.values():
    _f.check()


def formula(name: str) -> Formula:
    return FORMULAS[name] if name in FORMULAS else CHAINS[name]


def grid() -> list[tuple[int, float, float]]:
    """13 points in the fixed order of D55 (d) (also the tie-break order): K = 0, then K, alpha, eps."""
    return [(0, 0.0, 0.0)] + [(k, a, e) for k in KS for a in ALPHAS for e in EPSS]


def column(k: int, alpha_i: int, eps_i: int) -> int:
    return 1 + (k - 1) * len(ALPHAS) * len(EPSS) + alpha_i * len(EPSS) + eps_i


def grid_labels() -> list[str]:
    return ["one-pass"] + [f"K={k},alpha={a},eps={e}" for k, a, e in grid()[1:]]


@dataclass
class State:
    x: dict[str, Tensor]                                   # current fuzzy set of every node
    base: dict[str, Tensor]                                # value before the refinement factor
    factor: dict[str, Tensor] = field(default_factory=dict)

    def copy(self) -> "State":
        return State(dict(self.x), dict(self.base), dict(self.factor))


class ConstraintExecutor:
    def __init__(self, project: Callable[[Tensor, Tensor], Tensor], inverse: Callable[[Tensor], Tensor]):
        self.project, self.inverse = project, inverse

    @staticmethod
    def _incoming(f: Formula, v: str) -> list[tuple[int, str]]:
        return [(k, h) for k, (h, t) in enumerate(f.edges) if t == v]

    def _compute(self, f: Formula, st: State, rels: Tensor, v: str, cache: dict) -> Tensor:
        from finhrm.models import fuzzy
        out = None
        for k, h in self._incoming(f, v):
            if h in f.anchors:
                if k not in cache:
                    cache[k] = self.project(st.x[h], rels[:, k])
                p = cache[k]
            else:
                p = self.project(st.x[h], rels[:, k])
            out = p if out is None else fuzzy.conj(out, p)
        return out

    def one_pass(self, f: Formula, anchors: Tensor, rels: Tensor, num_entity: int) -> tuple[State, dict]:
        """anchors (B, len(f.anchors)) entity ids, rels (B, len(f.edges)) relation ids."""
        import torch
        x = {a: torch.nn.functional.one_hot(anchors[:, i], num_entity).float() for i, a in enumerate(f.anchors)}
        st, cache = State(x, {}), {}
        for v in f.variables:
            st.base[v] = self._compute(f, st, rels, v, cache)
            st.x[v] = st.base[v]
        return st, cache

    def refine(self, f: Formula, st: State, rels: Tensor, alpha: float, eps: float, cache: dict) -> State:
        """One backward-forward round (D55 (d)); modifies and returns `st`."""
        from finhrm.models import fuzzy
        target = f.variables[-1]
        for v in reversed(f.variables[:-1]):
            msg = None
            for k, (h, t) in enumerate(f.edges):
                if h == v:
                    m = self.project(st.x[t], self.inverse(rels[:, k]))
                    msg = m if msg is None else fuzzy.conj(msg, m)
            st.factor[v] = (eps + msg) ** alpha
            st.x[v] = st.base[v] * st.factor[v]
        for v in f.variables:
            preds = [h for _, h in self._incoming(f, v)]
            if any(h not in f.anchors for h in preds):          # anchor-only inputs: base unchanged
                st.base[v] = self._compute(f, st, rels, v, cache)
            st.x[v] = st.base[v] if v == target else st.base[v] * st.factor[v]
        return st

    @staticmethod
    def logits(f: Formula, st: State) -> Tensor:
        from finhrm.models import fuzzy
        return fuzzy.to_logit(st.x[f.variables[-1]])
