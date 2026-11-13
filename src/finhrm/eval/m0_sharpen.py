"""Milestone M0a (docs/decisions.md D34): sharpening of intermediate fuzzy sets, measured on UltraQuery.

Sharpening x' = sigmoid((x - theta) / tau) * x is applied to the input of every projection whose input
is an intermediate fuzzy set (anchors are one-hot and left alone). tau = None means the hard form
x * 1[x > theta], which is UltraQuery's `threshold`; (theta = 0, hard) is UltraQuery itself.

One (theta, tau) per query, shared by all its intermediate variables (D34). For each batch, the
projections whose inputs are anchors do not depend on the grid point, so they are computed once
(grid point 0) and replayed for every other grid point; only the later projections are re-run.
Batches must hold queries of a single structure, so that the k-th projection call of the stack
executor is the same operation for every row (all anchors or all intermediate).

This module wraps third_party/ultra objects without changing them.
"""

from __future__ import annotations

import math

import torch
from torch import Tensor, nn

THETAS = [0.0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9]
TAUS: list[float | None] = [None, 0.01, 0.03, 0.1]          # None = hard


def grid() -> list[tuple[float, float | None]]:
    """Fixed order (also the tie-break order of D34): hard tau first, then soft tau ascending; theta ascending."""
    return [(th, tau) for tau in TAUS for th in THETAS]


def grid_labels() -> list[str]:
    return [f"theta={th:g},tau={'hard' if tau is None else f'{tau:g}'}" for th, tau in grid()]


def sharpen(x: Tensor, theta: float, tau: float | None) -> Tensor:
    if tau is None:
        if theta <= 0.0:
            return x
        return x * (x > theta).to(x.dtype)
    return torch.sigmoid((x - theta) / tau) * x


FEATURE_NAMES = ["log_mass", "entropy", "max", "max_minus_10th", "log1p_n_gt_half"]


def fuzzy_set_features(x: Tensor) -> Tensor:
    """(B, |E|) fuzzy sets -> (B, 5) statistics (D34), computed before sharpening."""
    x = x.double()
    mass = x.sum(-1)
    p = x / mass.clamp_min(1e-30).unsqueeze(-1)
    ent = -(p * p.clamp_min(1e-30).log()).sum(-1)
    top = x.topk(min(10, x.shape[-1]), dim=-1).values
    return torch.stack([mass.clamp_min(1e-30).log(), ent, top[:, 0], top[:, 0] - top[:, -1],
                        (x > 0.5).sum(-1).double().log1p()], dim=-1)


def _is_anchor(h: Tensor) -> Tensor:
    """Rows that are one-hot (anchor entity sets)."""
    return ((h == 1).sum(-1) == 1) & ((h != 0).sum(-1) == 1)


class SharpenProjection(nn.Module):
    """Drop-in replacement for UltraQuery.model (a RelationProjection) during M0a.

    mode "record": compute every call, cache anchor-call outputs, record the features of the first
    intermediate input. mode "replay": anchor calls return the cache. In both modes intermediate
    inputs are sharpened with (theta, tau) before projection.
    """

    def __init__(self, base: nn.Module):
        super().__init__()
        self.base = base
        self.theta, self.tau = 0.0, None
        self.mode = "record"
        self.cache: dict[int, Tensor] = {}
        self.features: Tensor | None = None
        self.calls = 0
        self.n_intermediate_calls = 0

    def start(self, mode: str, theta: float = 0.0, tau: float | None = None) -> None:
        if mode not in ("record", "replay"):
            raise ValueError(mode)
        if mode == "record":
            self.cache, self.features = {}, None
        self.mode, self.theta, self.tau = mode, theta, tau
        self.calls = 0
        self.n_intermediate_calls = 0

    def forward(self, graph, h_prob: Tensor, r_index: Tensor) -> Tensor:
        k = self.calls
        self.calls += 1
        anchor = _is_anchor(h_prob)
        if anchor.all():
            if self.mode == "replay":
                return self.cache[k]
            out = self.base(graph, h_prob, r_index)
            self.cache[k] = out
            return out
        if anchor.any():
            raise ValueError("mixed anchor / intermediate rows in one projection call; batch by query type")
        if self.mode == "record" and self.features is None:
            self.features = fuzzy_set_features(h_prob)
        self.n_intermediate_calls += 1
        return self.base(graph, sharpen(h_prob, self.theta, self.tau), r_index)


def install(uq: nn.Module) -> SharpenProjection:
    """Replace uq.model (RelationProjection) by a SharpenProjection around it; returns the wrapper."""
    if isinstance(uq.model, SharpenProjection):
        return uq.model
    if getattr(uq.model, "threshold", 0.0) != 0.0:
        raise ValueError("M0a expects UltraQuery built with threshold 0")
    wrapper = SharpenProjection(uq.model)
    uq.model = wrapper
    return wrapper


def uninstall(uq: nn.Module) -> None:
    if isinstance(uq.model, SharpenProjection):
        uq.model = uq.model.base


@torch.no_grad()
def batch_rr_grid(uq: nn.Module, graph, batch: dict, points: list[tuple[float, float | None]],
                  restrict_nodes: Tensor | None = None) -> tuple[Tensor, Tensor, int]:
    """Per-query filtered reciprocal rank for every grid point.

    Returns rr (B, G) float64 on CPU, features (B, 5) float64 on CPU, and the number of
    intermediate projection calls per execution (0 for structures without intermediate variables).
    """
    from ultra.query_utils import batch_evaluate
    from finhrm.train.query_eval import per_query_from_ranking

    wrapper = install(uq)
    uq.eval()
    query, qtype = batch["query"], batch["type"]
    easy, hard = batch["easy_answer"], batch["hard_answer"]
    if len(set(qtype.tolist())) != 1:
        raise ValueError("batch_rr_grid needs a batch of a single query type")
    num_hard = hard.sum(-1).cpu()
    cols = []
    for i, (theta, tau) in enumerate(points):
        wrapper.start("record" if i == 0 else "replay", theta, tau)
        pred = uq(graph, query, symbolic_traversal=False)
        ranking, _ = batch_evaluate(pred, (qtype, easy, hard), restrict_nodes)
        cols.append(per_query_from_ranking(ranking.cpu(), num_hard)["rr"])
    feats = wrapper.features
    if feats is None:
        feats = torch.full((len(query), len(FEATURE_NAMES)), math.nan, dtype=torch.float64)
    return torch.stack(cols, 1), feats.cpu(), wrapper.n_intermediate_calls
