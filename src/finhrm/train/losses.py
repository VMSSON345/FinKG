"""FinHRM losses (docs/decisions.md D47, D48): L = sum_m [rank_m] + act_loss_weight * L_ACT.

rank_m: UltraQuery's BCE with self-adversarial negative weights on the target node after segment m
(`ultra_query_loss`, unchanged). L_rule is not implemented here (needs a rule set; M4).

ACT (D48): reward r_m = 1 / filtered rank of the best-scoring positive answer after segment m
(other positives are not competitors; no gradient). Q_halt,m learns r_m by BCE with logits;
Q_continue,m learns sigmoid(max(Q_halt,m+1, Q_continue,m+1)) (detached), and r_M at the last segment.
"""

from __future__ import annotations

import torch
from torch import Tensor
from torch.nn import functional as F

from finhrm.train.ultra_query_trainer import ultra_query_loss

rank_loss = ultra_query_loss


@torch.no_grad()
def best_answer_rr(logits: Tensor, target: Tensor) -> Tensor:
    """(B, |E|) scores and 0/1 targets -> (B,) reciprocal filtered rank of the best positive.
    Queries without a positive get reward 0."""
    pos = target > 0.5
    has = pos.any(-1)
    best = logits.masked_fill(~pos, float("-inf")).max(-1).values
    above = ((logits > best.unsqueeze(-1)) & ~pos).sum(-1)
    rr = 1.0 / (1 + above).float()
    return torch.where(has, rr, torch.zeros_like(rr))


def act_loss(q: list[Tensor], rewards: list[Tensor]) -> Tensor:
    """q: per segment (B, 2) logits (halt, continue); rewards: per segment (B,) in [0, 1]."""
    if len(q) != len(rewards) or not q:
        raise ValueError("one (B, 2) q tensor and one (B,) reward per segment")
    total = torch.zeros((), device=q[0].device)
    n = len(q)
    for m in range(n):
        halt_target = rewards[m].detach()
        if m + 1 < n:
            cont_target = torch.sigmoid(q[m + 1].detach().max(-1).values)
        else:
            cont_target = rewards[-1].detach()
        total = total + F.binary_cross_entropy_with_logits(q[m][:, 0], halt_target) \
                      + F.binary_cross_entropy_with_logits(q[m][:, 1], cont_target)
    return total / n
