"""M0c (docs/decisions.md D42): fixed rule paths at every projection node, 13-point grid, cross-fitted per type.

Grid point 0 = one forward pass; points 1-6 symbolic bodies, 7-12 neural bodies, each K in (1, 3) x beta in
(0.25, 0.5, 1); weight of body k = beta * conf_k. Analysis reuses finhrm.eval.m0b (cross-fitting, gate).
"""

from __future__ import annotations

BODIES = ("symbolic", "neural")
KS = (1, 3)
BETAS = (0.25, 0.5, 1.0)
TOP_K = max(KS)
TYPES = {"betae": ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2u-DNF", "up-DNF"],
         "plush": ["1p", "2p", "3p", "4p", "2i", "3i", "4i", "ip", "pi", "2u-DNF", "up-DNF"]}
MAX_PER_TYPE = 5000
SEED = 20261103


def grid() -> list[tuple[str, int, float]]:
    """(body, K, beta) in the fixed order; point 0 = ("none", 0, 0.0) = one forward pass."""
    return [("none", 0, 0.0)] + [(b, k, beta) for b in BODIES for k in KS for beta in BETAS]


def grid_labels() -> list[str]:
    return ["one-pass"] + [f"{b},K={k},beta={beta:g}" for b, k, beta in grid()[1:]]


def arm_columns(body: str) -> list[int]:
    """Point 0 plus the points of one arm (descriptive per-arm cross-fitting)."""
    return [0] + [i for i, (b, _, _) in enumerate(grid()) if b == body]


def apply_rules(ex, state, graph, bodies_tab, conf_tab, k: int, beta: float, body: str):
    """Rule paths at every projection node, in topological order (D42 (b)).

    bodies_tab (num_relations, TOP_K, 2) and conf_tab (num_relations, TOP_K) tensors on the state's device.
    Projection nodes: rule_path from the parent's current value; and/or/not nodes: recomputed from their
    parents; anchors unchanged. Works in place on `state` (use state.copy() first) and returns it.
    """
    import torch

    from finhrm.models.executor import ANCHOR, PROJ

    for j in range(state.op.shape[1]):
        op = state.op[:, j]
        rows = ((op >= 0) & (op != ANCHOR) & (op != PROJ)).nonzero(as_tuple=True)[0]
        if len(rows):
            ex.forward_node(state, graph, j, rows)
        rows = (op == PROJ).nonzero(as_tuple=True)[0]
        if len(rows):
            r = state.arg[rows, j]
            w = beta * conf_tab[r, :k]
            ex.rule_path(state, graph, j, rows, bodies_tab[r, :k], w.to(torch.float32), body=body)
    return state
