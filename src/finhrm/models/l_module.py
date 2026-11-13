"""Module L: relation projection of an entity fuzzy set with ULTRA's NBFNet, conditioned on module H.

Interface fixed by docs/decisions.md D31 (docs/model.md section 2). Wraps an `ultra.models.Ultra`
(RelNBFNet over the relation graph + QueryNBFNet over entities) without changing third_party/ultra.

    x_out = L(graph, x_in, r_index, cond=None)

- With cond=None (and at initialisation for any cond) the output equals ULTRA's
  `ultra.ultraquery.RelationProjection` with the same weights.
- L1: cond (B, cond_dim) goes through a zero-initialised linear map to the relation dimension and is
  added to every relation representation of RelNBFNet (broadcast over relations, so it does not depend
  on the KG's relation vocabulary). The query vector q is read from the conditioned representations,
  so cond reaches the boundary condition, the readout and the messages of all six layers (each layer
  projects the relation representations with its own MLP).
- L2: the input set is detached as in UltraQuery.apply_projection; flag detach_projection_input.
- L4: rel_mix (relation mixture beta) is reserved; not implemented until milestone M0 shows a gain.
- L5: return_hidden=True also returns the final node states (B, |E|, hidden + input dim) used by
  module H's Pool(x, z_L) and by the TRM-KG variant.
Sharpening, backward refinement and rule paths are not part of L (they live in the query executor).
"""

from __future__ import annotations

import torch
from torch import Tensor, nn


class ConditionedProjection(nn.Module):
    def __init__(self, ultra: nn.Module, cond_dim: int = 0, threshold: float = 0.0,
                 detach_projection_input: bool = True):
        super().__init__()
        self.model = ultra                       # same attribute name as RelationProjection.model
        self.threshold = threshold
        self.detach_projection_input = detach_projection_input
        self.cond_dim = cond_dim
        self.rel_dim = ultra.entity_model.dims[0]
        if cond_dim > 0:
            self.cond_proj = nn.Linear(cond_dim, self.rel_dim)
            nn.init.zeros_(self.cond_proj.weight)
            nn.init.zeros_(self.cond_proj.bias)
        else:
            self.cond_proj = None

    def forward(self, graph, x_in: Tensor, r_index: Tensor, cond: Tensor | None = None,
                rel_mix: Tensor | None = None, return_hidden: bool = False):
        if rel_mix is not None:
            raise NotImplementedError("rel_mix is reserved (D31 L4); implement after milestone M0")
        if self.detach_projection_input:
            x_in = x_in.detach()
        bs = r_index.shape[0]
        rel_reprs = self.model.relation_model(graph.relation_graph, query=r_index)   # (B, |R|, d)
        if cond is not None:
            if self.cond_proj is None:
                raise ValueError("cond given but the module was built with cond_dim=0")
            rel_reprs = rel_reprs + self.cond_proj(cond).unsqueeze(1)
        query = rel_reprs[torch.arange(bs, device=r_index.device), r_index]          # (B, d)
        h = x_in
        if self.threshold > 0.0:
            # UltraQuery's multi-source propagation fix: drop small intermediate scores
            h = h.masked_fill(h <= self.threshold, 0.0)
        node_input = torch.einsum("bn, bd -> bnd", h, query)
        # QueryNBFNet.forward, unrolled so that the node states can be returned
        ent = self.model.entity_model
        for layer in ent.layers:
            layer.relation = rel_reprs
        out = ent.bellmanford(graph, node_input, query)
        score = ent.mlp(out["node_feature"]).squeeze(-1)                             # (B, |E|)
        x_out = torch.sigmoid(score)
        if return_hidden:
            return x_out, out["node_feature"]
        return x_out
