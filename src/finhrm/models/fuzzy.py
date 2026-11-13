"""Product fuzzy logic on entity fuzzy sets x in [0, 1]^|E| (docs/model.md section 3).

Same operators as ULTRA's UltraQuery with logic="product": conjunction x*y, disjunction x+y-x*y,
negation 1-x. The n-ary forms equal folding the binary ones, which is how UltraQuery executes 3i or
DNF unions on its stack. No learnable parameters.
"""

from __future__ import annotations

from functools import reduce

import torch
from torch import Tensor

EPS = 1e-10   # as in UltraQuery.forward


def conj(*xs: Tensor) -> Tensor:
    """Product t-norm, n-ary."""
    if not xs:
        raise ValueError("conj needs at least one operand")
    return reduce(torch.mul, xs)


def disj(*xs: Tensor) -> Tensor:
    """Probabilistic sum (dual of the product t-norm), n-ary: 1 - prod(1 - x)."""
    if not xs:
        raise ValueError("disj needs at least one operand")
    return reduce(lambda x, y: x + y - x * y, xs)


def neg(x: Tensor) -> Tensor:
    return 1 - x


def to_logit(p: Tensor) -> Tensor:
    """Probability to logit exactly as UltraQuery.forward does before scoring."""
    return ((p + EPS) / (1 - p + EPS)).log()
