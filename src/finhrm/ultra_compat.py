"""Small extensions to the ULTRA submodule without editing it (third_party/ultra stays pristine).

* `FB15k237HLogicalQuery`: FB15k-237+H (Gregucci et al., ICML 2025). Same graph as BetaE
  FB15k-237; valid/test add the 4-hop patterns `4p` and `4i`, which ULTRA's `struct2type` lacks.
  ULTRA's `Query.from_nested` is generic, so declaring the patterns is enough.
* `use_generic_message_passing()`: route every GeneralizedRelationalConv through PyG's plain
  message/aggregate instead of the fused `rspmm` CUDA kernel. Needed when nvcc is unavailable
  (the kernel is JIT-compiled). Same maths, more memory (O(|E|·d) per layer instead of O(|V|·d)).

* `FinReflectKGSubLogicalQuery`, `FinDKGLogicalQuery`: our BetaE-format datasets (gen_queries.py);
  the processed cache is written next to, not inside, the frozen data folder.
* `LearnedRelations`: free relation embeddings in place of RelNBFNet -> GNN-QE-style model (D11).
  The paper's GNN-QE (query-dependent relations, PNA; D36) is `finhrm.models.baselines.gnnqe`,
  registered by `register_datasets()` as well.
* `patch_training_device_bug()`: device-safe `build_relation_graph`; ULTRA's version breaks
  UltraQuery training on GPU (CPU tensor concatenated with CUDA indices after traversal dropout).

Activated from scripts/run_ultra_query.py (env FINHRM_GENERIC_MP=1 for generic message passing).
"""

from __future__ import annotations

from torch import nn
from torch_geometric.nn import MessagePassing
from ultra import datasets_query, layers, models

_BASE_STRUCT2TYPE = dict(datasets_query.LogicalQueryDataset.struct2type)


class FB15k237HLogicalQuery(datasets_query.LogicalQueryDataset):
    """FB15k-237+H. `root` must contain the folder `FB15k-237+H` (no automatic download)."""

    name = "FB15k-237+H"
    url = None
    struct2type = {
        **_BASE_STRUCT2TYPE,
        ("e", ("r", "r", "r", "r")): "4p",
        (("e", ("r",)), ("e", ("r",)), ("e", ("r",)), ("e", ("r",))): "4i",
    }

    def download(self):
        raise RuntimeError(
            "FB15k-237+H is not auto-downloaded; extract iscqa-compl-benchmarks-v1.1.zip "
            "(see docs/data_card.md) so that <root>/FB15k-237+H exists.")


class _LocalLogicalQuery(datasets_query.LogicalQueryDataset):
    """BetaE-format query data written by scripts/gen_queries.py into <root>/<name>.

    The processed cache goes to <root>/_processed_<name>, not into <root>/<name>, so a frozen
    dataset folder (e.g. data/finreflectkg_sub/v1, gate G2) is never written to.
    """

    url = None
    struct2type = FB15k237HLogicalQuery.struct2type     # 14 BetaE types + 4p, 4i (valid/test only)

    def download(self):
        raise RuntimeError(f"{self.raw_dir} not found; run scripts/gen_queries.py (see docs/data_card.md)")

    @property
    def processed_dir(self):
        import os
        return os.path.join(self.root, f"_processed_{self.name}")


class FinReflectKGSubLogicalQuery(_LocalLogicalQuery):
    """FinReflectKG-sub v1. dataset.root = data/finreflectkg_sub."""
    name = "v1"


class FinDKGLogicalQuery(_LocalLogicalQuery):
    """FinDKG static-graph queries v1. dataset.root = data/findkg."""
    name = "v1"


class LearnedRelations(nn.Module):
    """Relation representations as a free embedding table (GNN-QE-style projection on ULTRA code).

    Drop-in replacement for ULTRA's RelNBFNet in `model.model.relation_model`: returns the same
    tensor shape (batch, num_relation, dim), but the vectors are learned per relation instead of
    being computed from the relation graph. With QueryNBFNet as entity model this gives an NBFNet
    projection with learned relation embeddings, i.e. GNN-QE (Zhu et al., ICML 2022) trained from
    scratch, differing from UltraQuery only in where relation vectors come from (D11).
    """

    def __init__(self, num_relation: int, input_dim: int, **_ignored):
        super().__init__()
        self.dims = [input_dim]      # as RelNBFNet.dims[0]: read by module H's tokenizer and build_finhrm (D92)
        self.embedding = nn.Embedding(num_relation, input_dim)
        nn.init.normal_(self.embedding.weight, std=input_dim ** -0.5)

    def forward(self, rel_graph, query):
        return self.embedding.weight.unsqueeze(0).expand(query.shape[0], -1, -1)


def register_datasets() -> None:
    """Make extra classes visible to ULTRA's getattr / globals() lookups (datasets, relation model)."""
    datasets_query.FB15k237HLogicalQuery = FB15k237HLogicalQuery
    datasets_query.FinReflectKGSubLogicalQuery = FinReflectKGSubLogicalQuery
    datasets_query.FinDKGLogicalQuery = FinDKGLogicalQuery
    models.LearnedRelations = LearnedRelations          # Ultra() resolves classes via models.globals()
    from finhrm.models.baselines.gnnqe import GNNQEEntityNBFNet, GNNQEQuery   # GNN-QE as in the paper (D36)
    models.GNNQEQuery = GNNQEQuery
    models.GNNQEEntityNBFNet = GNNQEEntityNBFNet


def build_relation_graph_device_safe(graph):
    """Copy of ultra.tasks.build_relation_graph that creates its type columns on the graph's device.

    The original builds `torch.zeros(..., dtype=torch.long)` on the CPU and concatenates it with CUDA
    indices. Datasets call it on CPU graphs (fine), but UltraQuery TRAINING calls it again on the
    GPU graph after traversal dropout (ultraquery.UltraQuery.apply_projection), which raises
    "Expected all tensors to be on the same device". Inference never hits this path.
    """
    import torch
    from torch_geometric.data import Data
    from torch_scatter import scatter_add

    edge_index, edge_type = graph.edge_index, graph.edge_type
    num_nodes, num_rels = graph.num_nodes, graph.num_relations
    device = edge_index.device

    def side(nodes):
        e = torch.vstack([nodes, edge_type]).T.unique(dim=0)
        d = scatter_add(torch.ones_like(e[:, 1]), e[:, 0])
        eT = torch.sparse_coo_tensor(torch.flip(e, dims=[1]).T, torch.ones(e.shape[0], device=device) / d[e[:, 0]],
                                     (num_rels, num_nodes))
        e = torch.sparse_coo_tensor(e.T, torch.ones(e.shape[0], device=device), (num_nodes, num_rels))
        return e, eT

    Eh, EhT = side(edge_index[0])
    Et, EtT = side(edge_index[1])
    blocks = [torch.sparse.mm(EhT, Eh), torch.sparse.mm(EtT, Et), torch.sparse.mm(EhT, Et), torch.sparse.mm(EtT, Eh)]
    idx, typ = [], []
    for k, a in enumerate(blocks):              # 0 head-head, 1 tail-tail, 2 head-tail, 3 tail-head
        ind = a.coalesce().indices()
        idx.append(ind)
        typ.append(torch.full((ind.shape[1],), k, dtype=torch.long, device=device))
    graph.relation_graph = Data(edge_index=torch.cat(idx, dim=1), edge_type=torch.cat(typ), num_nodes=num_rels,
                                num_relations=4)
    return graph


def patch_training_device_bug() -> None:
    from ultra import tasks, ultraquery
    tasks.build_relation_graph = build_relation_graph_device_safe
    ultraquery.build_relation_graph = build_relation_graph_device_safe


_ORIG_PROPAGATE = layers.GeneralizedRelationalConv.propagate


def _generic_propagate(self, edge_index, size=None, **kwargs):
    # The rspmm kernel aggregates INTO edge_index[0] FROM edge_index[1] (CSR rows = edge_index[0]),
    # while PyG's default flow sends edge_index[0] -> edge_index[1]. Flip so both paths agree.
    # Note: ULTRA's own fallback (used when edge_weight.requires_grad, i.e. its visualisation mode)
    # does NOT flip, so it propagates in the opposite direction to the trained fused path.
    return MessagePassing.propagate(self, edge_index.flip(0), size, **kwargs)


def use_generic_message_passing(enable: bool = True) -> None:
    layers.GeneralizedRelationalConv.propagate = _generic_propagate if enable else _ORIG_PROPAGATE


def limit_test_queries(n: int, seed: int = 0) -> None:
    """Smoke tests only: evaluate on a fixed random subset of n test queries (all types mixed).

    Numbers obtained this way are NOT comparable with full-test results and must not be reported.
    """
    import torch
    from torch.utils import data as torch_data

    orig_split = datasets_query.LogicalQueryDataset.split

    def split(self):
        train, valid, test = orig_split(self)
        if len(test) > n:
            g = torch.Generator().manual_seed(seed)
            idx = torch.randperm(len(test), generator=g)[:n].sort().values.tolist()
            test = torch_data.Subset(test, idx)
        return train, valid, test

    datasets_query.LogicalQueryDataset.split = split
