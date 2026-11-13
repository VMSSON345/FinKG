"""Module H: a small Transformer controller over the query DAG (docs/decisions.md D47, D49).

Tokens: one per node of the query DAG (op type, the 64-d RelNBFNet vector of the projection's
relation, 5 fuzzy-set statistics of the node's current set and their change since the previous pass,
pass/segment indices) plus one global token. `QueryTokenizer` builds them from an `ExecState`.

`Controller` holds one Transformer encoder shared by every update, two per-token states and heads:
  kind "hrm": z_L (fast) <- enc(z_L + z_H + tok + role_L) after every pass; cond = head(z_L[nodes]);
              z_H (slow) <- enc(z_H + z_L + role_H) at the end of every cycle of T passes;
              Q (halt, continue) = head(z_H[global]).
  kind "trm": one state z <- enc(z + tok + role_L) after every pass; cond and Q read from z.
Both kinds have exactly the same parameters (the unused role embedding is kept), so the only
difference is whether a slow state exists (D49).

The cond head is not zero-initialised; the zero map `cond_proj` of module L (D31 L1) makes the model
equal UltraQuery at initialisation.
"""

from __future__ import annotations

import torch
from torch import Tensor, nn

from finhrm.models.executor import ANCHOR, PROJ, ExecState

N_OPS = 5            # anchor, proj, and, or, not
PAD_OP = N_OPS
N_STATS = 5


def node_stats(x: Tensor) -> Tensor:
    """(..., |E|) fuzzy sets -> (..., 5) float32 statistics (the five of M0a / D44, finite everywhere):
    log mass (clamped at -20), entropy of x / mass, max, max - 10th largest, log1p #{x > 0.5}."""
    x = x.float()
    mass = x.sum(-1)
    p = x / mass.clamp_min(1e-20).unsqueeze(-1)
    ent = -(p * p.clamp_min(1e-20).log()).sum(-1)
    top = x.topk(min(10, x.shape[-1]), dim=-1).values
    return torch.stack([mass.clamp_min(1e-20).log().clamp_min(-20.0), ent, top[..., 0],
                        top[..., 0] - top[..., -1], (x > 0.5).sum(-1).float().log1p()], dim=-1)


class QueryTokenizer(nn.Module):
    def __init__(self, d_model: int, rel_dim: int, max_passes: int = 64, max_segments: int = 64):
        super().__init__()
        self.op_emb = nn.Embedding(N_OPS + 1, d_model, padding_idx=PAD_OP)
        self.rel_proj = nn.Linear(rel_dim, d_model)
        self.stat_proj = nn.Linear(2 * N_STATS, d_model)
        self.pass_emb = nn.Embedding(max_passes, d_model)
        self.seg_emb = nn.Embedding(max_segments, d_model)
        self.global_token = nn.Parameter(torch.zeros(d_model))
        self.norm = nn.LayerNorm(d_model)
        self.max_passes, self.max_segments = max_passes, max_segments

    @torch.no_grad()
    def relation_vectors(self, relation_model: nn.Module, relation_graph, state: ExecState) -> Tensor:
        """(B, M, rel_dim): RelNBFNet's own-relation vector for projection nodes, 0 elsewhere (no grad)."""
        b, m = state.op.shape
        out = torch.zeros(b, m, relation_model.dims[0], device=state.op.device)
        rows, cols = (state.op == PROJ).nonzero(as_tuple=True)
        if len(rows):
            r = state.arg[rows, cols]
            reprs = relation_model(relation_graph, query=r)                     # (n, |R|, d)
            out[rows, cols] = reprs[torch.arange(len(r), device=r.device), r]
        return out

    def forward(self, state: ExecState, rel_vec: Tensor, stats: Tensor, prev_stats: Tensor,
                pass_idx: int, seg_idx: int) -> tuple[Tensor, Tensor]:
        """Tokens (B, 1 + M, d) and key padding mask (B, 1 + M) (True = padded)."""
        exists = state.op >= 0
        op = torch.where(exists, state.op, torch.full_like(state.op, PAD_OP))
        feats = torch.cat([stats, stats - prev_stats], -1)
        feats = torch.where(exists.unsqueeze(-1), feats, torch.zeros_like(feats))
        tok = self.op_emb(op) + self.rel_proj(rel_vec) + self.stat_proj(feats)
        dev = tok.device
        tok = tok + self.pass_emb(torch.tensor(min(pass_idx, self.max_passes - 1), device=dev)) \
                  + self.seg_emb(torch.tensor(min(seg_idx, self.max_segments - 1), device=dev))
        g = self.global_token.expand(tok.shape[0], 1, -1)
        tok = self.norm(torch.cat([g, tok], 1))
        mask = torch.cat([torch.zeros_like(exists[:, :1]), ~exists], 1)
        return tok, mask


class Controller(nn.Module):
    def __init__(self, d_model: int = 128, n_layers: int = 2, n_heads: int = 4, cond_dim: int = 64,
                 rel_dim: int = 64, kind: str = "hrm", dim_feedforward: int | None = None,
                 dropout: float = 0.0, rule_k: int = 0, rule_bias: float = -4.0):
        super().__init__()
        if kind not in ("hrm", "trm"):
            raise ValueError(f"unknown controller kind {kind!r}")
        self.kind, self.d_model, self.cond_dim = kind, d_model, cond_dim
        self.tokenizer = QueryTokenizer(d_model, rel_dim)
        layer = nn.TransformerEncoderLayer(d_model, n_heads, dim_feedforward or 2 * d_model, dropout=dropout,
                                           batch_first=True, norm_first=True)
        # final LayerNorm: the states are fed back (z_L + z_H + tok, z_H + z_L) many times, so without it the
        # pre-norm residual stream grows geometrically over passes (HRM normalises its states as well)
        self.enc = nn.TransformerEncoder(layer, n_layers, norm=nn.LayerNorm(d_model), enable_nested_tensor=False)
        self.role = nn.Parameter(torch.zeros(2, d_model))        # role_L, role_H
        self.cond_head = nn.Linear(d_model, cond_dim)
        self.q_head = nn.Linear(d_model, 2)                       # (halt, continue) logits
        # rule head (rules mode "learned"): one logit per rule body of each node; zero weights and a negative
        # bias, so at initialisation every body has weight conf * sigmoid(rule_bias) (about 0.018 conf)
        self.rule_head = None
        if rule_k > 0:
            self.rule_head = nn.Linear(d_model, rule_k)
            nn.init.zeros_(self.rule_head.weight)
            nn.init.constant_(self.rule_head.bias, rule_bias)

    def init_state(self, batch_size: int, n_tokens: int, device) -> tuple[Tensor, Tensor]:
        z = torch.zeros(batch_size, n_tokens, self.d_model, device=device)
        return z, z.clone()

    def step(self, tok: Tensor, mask: Tensor, z_l: Tensor, z_h: Tensor, cycle_end: bool
             ) -> tuple[Tensor, Tensor, Tensor]:
        """One pass: update the fast state (and the slow one at a cycle end); return (z_l, z_h, cond)
        with cond (B, M, cond_dim) for the DAG nodes (global token excluded)."""
        if self.kind == "hrm":
            z_l = self.enc(z_l + z_h + tok + self.role[0], src_key_padding_mask=mask)
            cond = self.cond_head(z_l[:, 1:])
            if cycle_end:
                z_h = self.enc(z_h + z_l + self.role[1], src_key_padding_mask=mask)
        else:
            z_l = self.enc(z_l + tok + self.role[0], src_key_padding_mask=mask)
            cond = self.cond_head(z_l[:, 1:])
            z_h = z_l
        return z_l, z_h, cond

    def rule_logits(self, z_l: Tensor) -> Tensor:
        """(B, M, rule_k) logits for the DAG nodes from the fast state (the one that also gives cond)."""
        return self.rule_head(z_l[:, 1:])

    def q_logits(self, z_h: Tensor) -> Tensor:
        return self.q_head(z_h[:, 0])
