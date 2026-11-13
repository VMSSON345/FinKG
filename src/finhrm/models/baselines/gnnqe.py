"""GNN-QE (Zhu et al., ICML 2022) on ULTRA code, as in the paper (docs/decisions.md D36).

ULTRA's UltraQuery executor (fuzzy sets, product logic, traversal dropout, detached projection
inputs) is the GNN-QE executor; only the projection network differs. GNN-QE's projection is an
NBFNet whose message relations depend on the query relation (`dependent: yes` in the GNN-QE repo's
config/fb15k237.yaml): layer l uses relation vectors W_l q_r + b_l, where q_r is a learned query
embedding. Paper hyperparameters for FB15k-237 (App. B, Table 7): 4 layers x 32, PNA aggregation,
DistMult messages, short-cut, layer norm, 2-layer MLP read-out on [h, q_r] (64 -> 64 -> 1).

Two drop-in classes for `Ultra(rel_model_cfg, entity_model_cfg)` (registered into `ultra.models`
by `finhrm.ultra_compat.register_datasets()`):
* `GNNQEQuery`: relation "representations" = the query embedding table, broadcast over the batch.
  `RelationProjection` picks row r as q_r (boundary condition and read-out), as UltraQuery does.
* `GNNQEEntityNBFNet`: QueryNBFNet with dependent relation layers (ULTRA's GeneralizedRelationalConv
  with dependent=True); ignores the relation tensor it is handed.

Not the same as `finhrm.ultra_compat.LearnedRelations` (job03a B2), whose relation table does not
depend on the query relation.
"""

from __future__ import annotations

from torch import nn
from ultra import layers
from ultra.models import QueryNBFNet


class GNNQEQuery(nn.Module):
    """Query relation embeddings q_r (nn.Embedding default init, as torch/TorchDrug)."""

    def __init__(self, num_relation: int, input_dim: int, **_ignored):
        super().__init__()
        self.query = nn.Embedding(num_relation, input_dim)

    def forward(self, rel_graph, query):
        return self.query.weight.unsqueeze(0).expand(query.shape[0], -1, -1)


class GNNQEEntityNBFNet(QueryNBFNet):
    """NBFNet with query-dependent relation vectors in every layer (GNN-QE's projection)."""

    def __init__(self, input_dim, hidden_dims, num_relation, **kwargs):
        super().__init__(input_dim, hidden_dims, num_relation, **kwargs)
        self.layers = nn.ModuleList(
            layers.GeneralizedRelationalConv(
                self.dims[i], self.dims[i + 1], num_relation, self.dims[0], self.message_func,
                self.aggregate_func, self.layer_norm, self.activation, dependent=True)
            for i in range(len(self.dims) - 1))

    def forward(self, data, node_features, relation_representations, query):
        # relation_representations unused: each layer computes its relations from `query`
        output = self.bellmanford(data, node_features, query)
        return self.mlp(output["node_feature"]).squeeze(-1)
