"""D91: fix the direction of a projection by its execution result on the symbolic-tier graph.

Bottom-up. At every projection node `("p", rid, child)`: the source set is the result of the (already fixed) child;
if it is non-empty, the projection along `rid` is empty and the projection along the reverse direction
(`rid ^ 1`: even "+r" <-> odd "-r") is non-empty, the node takes the reverse relation. Each projection node is
examined once. Entity, intersection, union and negation nodes keep their structure; a negation is the complement over
all nodes, as in `finhrm.queries.sampler.execute`. Pure function, no model call, no state.
"""

from __future__ import annotations

import numpy as np

from finhrm.queries.sampler import Graph

Flip = tuple[tuple[int, ...], int, int]        # (position, old relation id, new relation id)


def fix_directions(expr: tuple, graph: Graph) -> tuple[tuple, list[Flip]]:
    """Returns (fixed expression, flips). A position is the path of child indices from the root (a projection or
    negation node has the single child 0; an intersection or union child i is i)."""
    flips: list[Flip] = []
    universe = np.arange(graph.n)

    def walk(x: tuple, pos: tuple[int, ...]) -> tuple[tuple, np.ndarray]:
        k = x[0]
        if k == "e":
            return x, np.array([int(x[1])], dtype=np.int64)
        if k == "p":
            child, src = walk(x[2], pos + (0,))
            rid = int(x[1])
            out = graph.project(src, rid)
            if src.size and not out.size:
                alt = graph.project(src, rid ^ 1)
                if alt.size:
                    flips.append((pos, rid, rid ^ 1))
                    rid, out = rid ^ 1, alt
            return ("p", rid, child), out
        if k == "n":
            child, s = walk(x[1], pos + (0,))
            return ("n", child), np.setdiff1d(universe, s)
        kids, sets = [], []
        for i, c in enumerate(x[1]):
            nc, s = walk(c, pos + (i,))
            kids.append(nc)
            sets.append(s)
        out = sets[0]
        for s in sets[1:]:
            out = np.intersect1d(out, s) if k == "i" else np.union1d(out, s)
        return (k, tuple(kids)), out

    fixed, _ = walk(expr, ())
    return fixed, flips
