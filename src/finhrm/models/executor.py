"""Query executor on the query DAG (milestone M2; docs/decisions.md D37).

Pass 1 replays ULTRA's postfix machine exactly (`QueryExecutor` subclasses `ultra.ultraquery.UltraQuery`
and only adds bookkeeping), so with L = `ConditionedProjection(cond=None)` the logits, the grouping of
projections into calls of L, and therefore traversal dropout and the training loss equal UltraQuery's.
While it runs, it records the query DAG and the fuzzy set of every node:

    state = executor.run(graph, query)          # pass 1 = UltraQuery
    executor.backward_node(state, graph, j, rows, alpha=.., eps=..)   # refine the parents of node j
    executor.refine_iteration(state, graph, alpha, eps)                # one backward-forward round (D38)
    executor.rule_path(state, graph, j, rows, bodies, weights)          # rule paths for projection node j
    executor.forward_pass(state, graph, recompute)   # recompute chosen nodes in topological order
    logits = state.logits()                     # target node, as UltraQuery.forward returns

Nodes are numbered in creation order (ULTRA's `var` stack), which is a topological order: every op of
the postfix program (anchor, projection, intersection, union, negation) creates one node; binary ops
have two parents (left, right), as ULTRA folds 3i/4i and DNF unions into binary ops.

`nn.Module.forward` stays UltraQuery's (graph, query) -> logits, so the executor is a drop-in model for
ULTRA's predict_and_target and the existing training loop. Later passes (D37 decisions; D31 L3): in training, a projection recomputed for node j (forward,
backward through r^-1 from j, rule paths of j) uses the edge-dropped graph that produced j in pass 1,
so traversal dropout is sampled once per node and reused. Inputs to L are detached inside L (D31 L2),
so gradients do not cross passes through the fuzzy sets. Only product logic (docs/model.md section 3).
The state keeps node values as a list of tensors and replaces entries out of place, so autograd works
through any sequence of primitives (e.g. gradients to rule weights chosen by module H).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import torch
from torch import Tensor
from ultra import ultraquery as UQ
from ultra.query_utils import Stack

from finhrm.models import fuzzy

ANCHOR, PROJ, AND, OR, NOT = 0, 1, 2, 3, 4
OP_NAMES = {ANCHOR: "anchor", PROJ: "proj", AND: "and", OR: "or", NOT: "not"}


@dataclass
class ExecState:
    """Query DAG and node fuzzy sets of a batch. M = max nodes (postfix length); -1 marks no node/parent."""

    x: list[Tensor]            # M tensors (B, |E|): fuzzy set of node j for every query (garbage where no node)
    n_nodes: Tensor            # (B,)
    op: Tensor                 # (B, M) op code (ANCHOR, PROJ, AND, OR, NOT)
    arg: Tensor                # (B, M) relation of PROJ nodes, entity of ANCHOR nodes
    parents: Tensor            # (B, M, 2)
    call: Tensor               # (B, M) pass-1 projection call that produced a PROJ node
    graphs: list               # graph of every pass-1 projection call (edge-dropped in training)
    base: list[Tensor]         # M tensors: node value before its refinement factor (= op(parents))
    factor: list               # M entries: refinement factor (B, |E|) of node j, or None (= 1)
    trace: list[dict] = field(default_factory=list)
    query: Tensor | None = None  # the postfix queries (for replay)

    def copy(self) -> "ExecState":
        """Independent state sharing the (immutable, replaced-out-of-place) tensors."""
        return ExecState(x=list(self.x), n_nodes=self.n_nodes, op=self.op, arg=self.arg, parents=self.parents,
                         call=self.call, graphs=self.graphs, base=list(self.base), factor=list(self.factor),
                         trace=list(self.trace), query=self.query)

    @property
    def target(self) -> Tensor:
        return self.n_nodes - 1

    def node_values(self) -> Tensor:
        return torch.stack(self.x, 1)                                    # (B, M, |E|)

    def target_prob(self) -> Tensor:
        b = torch.arange(len(self.n_nodes), device=self.n_nodes.device)
        return self.node_values()[b, self.target]

    def logits(self) -> Tensor:
        return fuzzy.to_logit(self.target_prob())

    def topk(self, k: int) -> tuple[Tensor, Tensor]:
        """Trace content (D58 step 2): top-k entities and memberships of every node slot, (B, M, k) each;
        index -1 and membership 0 where the slot holds no node."""
        s, i = self.node_values().detach().topk(k, dim=-1)
        exists = (self.op >= 0).unsqueeze(-1)
        return i.masked_fill(~exists, -1), s.masked_fill(~exists, 0.0)


def inverse_relation(r: Tensor, graph) -> Tensor:
    """r^-1 with the dataset's convention (as UltraQuery.traversal_dropout)."""
    if getattr(graph, "inverse_rel_plus_one", False):
        return r ^ 1
    half = graph.num_relations // 2
    return torch.where(r >= half, r - half, r + half)


class _Identity(torch.nn.Module):
    def forward(self, graph, h_prob, r_index):
        return h_prob


class QueryExecutor(UQ.UltraQuery):
    """UltraQuery whose projection is module L, recording the query DAG; plus refinement primitives."""

    def __init__(self, projection, logic: str = "product", dropout_ratio: float = 0.25,
                 more_dropout: float = 0.0, trace_topk: int = 0):
        if logic != "product":
            raise ValueError("only product logic is implemented (docs/model.md section 3)")
        super().__init__(projection.model, logic=logic, dropout_ratio=dropout_ratio,
                         threshold=getattr(projection, "threshold", 0.0), more_dropout=more_dropout)
        self.model = projection          # state_dict keys model.model.* as UltraQuery (ultraquery.pth loads)
        self.trace_topk = trace_topk
        self._replay = None              # (graphs of pass 1, per-node cond, rule weights, symbolic model) in replay()
        self.register_buffer("rule_bodies", None, persistent=False)   # (|R|, K, 2) set by set_rules
        self.register_buffer("rule_conf", None, persistent=False)     # (|R|, K)
        self.rule_body = "symbolic"

    def set_rules(self, bodies, conf, body: str = "symbolic") -> None:
        """Rule table for rule paths inside replay(): bodies (|R|, K, 2) relation ids, conf (|R|, K); body
        "symbolic" (ULTRA's SymbolicTraversal, D42 (b)) or "neural" (L o L). Not saved in checkpoints."""
        if body not in ("symbolic", "neural"):
            raise ValueError(f"unknown rule body mode {body!r}")
        dev = next(self.parameters()).device
        self.rule_bodies = torch.as_tensor(bodies, dtype=torch.long, device=dev)
        self.rule_conf = torch.as_tensor(conf, dtype=torch.float32, device=dev)
        self.rule_body = body

    # ---- pass 1: ULTRA's postfix machine + bookkeeping ------------------------------------------------
    def execute(self, graph, query, symbolic_traversal):
        b, m = query.shape
        dev = query.device
        self._ids = Stack(b, self.stack_size, dtype=torch.long, device=dev)
        self._op = torch.full((b, m), -1, dtype=torch.long, device=dev)
        self._arg = torch.full((b, m), -1, dtype=torch.long, device=dev)
        self._par = torch.full((b, m, 2), -1, dtype=torch.long, device=dev)
        self._call = torch.full((b, m), -1, dtype=torch.long, device=dev)
        self._graphs = []
        super().execute(graph, query, symbolic_traversal)

    def _record(self, mask, op, arg=None, n_parents=0):
        rows = mask.nonzero(as_tuple=True)[0]
        nid = self.var.SP[mask].clone()          # id of the node the op is about to create
        pars = [self._ids.pop(mask) for _ in range(n_parents)][::-1]       # (left, right)
        self._op[rows, nid] = op
        if arg is not None:
            self._arg[rows, nid] = arg
        for k, p in enumerate(pars):
            self._par[rows, nid, k] = p
        self._ids.push(mask, nid)
        return rows, nid

    def apply_operand(self, mask, h_index, num_node):
        self._record(mask, ANCHOR, arg=h_index)
        super().apply_operand(mask, h_index, num_node)

    def apply_intersection(self, mask):
        self._record(mask, AND, n_parents=2)
        super().apply_intersection(mask)

    def apply_union(self, mask):
        self._record(mask, OR, n_parents=2)
        super().apply_union(mask)

    def apply_negation(self, mask):
        self._record(mask, NOT, n_parents=1)
        super().apply_negation(mask)

    def apply_projection(self, mask, graph, r_index):
        rows, nid = self._record(mask, PROJ, arg=r_index, n_parents=1)
        # UltraQuery.apply_projection, unchanged except that the graph of the call is kept
        h_prob = self.stack.pop(mask)
        if self._replay is not None:
            # replay(): the dropped graph of the same call of pass 1, per-node cond, detach left to L (D46)
            graphs, cond, rule_w, sym_model = self._replay
            graph = graphs[len(self._graphs)]
            if self.symbolic_traversal:
                sym_h_prob = self.symbolic_stack.pop(mask)
            c = None if cond is None else cond[rows, nid]
            t_prob = self.model(graph, h_prob, r_index, **({} if c is None else {"cond": c}))
            if rule_w is not None:
                t_prob = self._with_rule_bodies(graph, t_prob, h_prob, r_index, c, rule_w[rows, nid], sym_model)
        else:
            if self.training:
                sym_h_prob = self.symbolic_stack.pop(mask)
                graph = self.traversal_dropout(graph, sym_h_prob, r_index)
                graph = UQ.build_relation_graph(graph)
            else:
                if self.symbolic_traversal:
                    sym_h_prob = self.symbolic_stack.pop(mask)
            h_prob = h_prob.detach()
            t_prob = self.model(graph, h_prob, r_index)
        self.stack.push(mask, t_prob)
        self.var.push(mask, t_prob)
        if self.symbolic_traversal:
            sym_t_prob = self.symbolic_model(graph, sym_h_prob, r_index)
            self.symbolic_stack.push(mask, sym_t_prob)
            self.symbolic_var.push(mask, sym_t_prob)
        self.IP[mask] += 1
        self._call[rows, nid] = len(self._graphs)
        self._graphs.append(graph)

    def run(self, graph, query, symbolic_traversal: bool | None = None) -> ExecState:
        """Pass 1. Returns the DAG and every node's fuzzy set; state.logits() = UltraQuery.forward(...)."""
        if symbolic_traversal is None:
            symbolic_traversal = self.training
        self.execute(graph, query, symbolic_traversal)
        if (self.stack.SP != 1).any():
            raise ValueError("malformed query: stack does not end with one element")
        m = query.shape[1]
        x = [self.var.stack[:, j] for j in range(m)]
        state = ExecState(x=x, n_nodes=self.var.SP.clone(), op=self._op, arg=self._arg, parents=self._par,
                          call=self._call, graphs=self._graphs, base=list(x), factor=[None] * m, query=query)
        self._log(state, "pass1", None, None)
        return state

    def _with_rule_bodies(self, graph, direct: Tensor, x: Tensor, r: Tensor, cond: Tensor | None, w: Tensor,
                          sym_model) -> Tensor:
        """disj(direct, w_1 B_1(x), ..., w_K B_K(x)) with the bodies of relation r (D42 (b)); w (n, K)."""
        n, k = w.shape
        bodies = self.rule_bodies[r, :k]                                  # (n, K, 2)
        rep = lambda t: t.repeat_interleave(k, 0)                        # noqa: E731
        if self.rule_body == "neural":
            kw = {} if cond is None else {"cond": rep(cond)}
            mid = self.model(graph, rep(x), bodies[..., 0].reshape(-1), **kw)
            alt = self.model(graph, mid, bodies[..., 1].reshape(-1), **kw)
        else:
            mid = sym_model(graph, rep(x), bodies[..., 0].reshape(-1))
            alt = sym_model(graph, mid, bodies[..., 1].reshape(-1))
        alt = alt.view(n, k, -1) * w.unsqueeze(-1)
        return fuzzy.disj(direct, *alt.unbind(1))

    def replay(self, state: ExecState, graph, cond: Tensor | None = None, rule_w: Tensor | None = None) -> ExecState:
        """Pass 1 again with per-node cond (B, M, d) (module H, D47): the same postfix machine, the same
        grouping of projections into calls (so the same kernels and, with cond_proj = 0, the same bits),
        the same dropped graphs as pass 1 (D31 L3); no symbolic traversal; the input of every projection
        is detached only if L does so (D46). rule_w (B, M, K): weights of the rule bodies of every
        projection node (set_rules first); weight 0 gives the plain projection exactly. Returns a new
        state with the same DAG."""
        if cond is not None and cond.shape[:2] != state.op.shape:
            raise ValueError("cond must be (B, M, d) with M = number of DAG slots")
        if rule_w is not None:
            if self.rule_bodies is None:
                raise ValueError("rule_w given but no rule table (set_rules)")
            if rule_w.shape[:2] != state.op.shape:
                raise ValueError("rule_w must be (B, M, K)")
        self._replay = (state.graphs, cond, rule_w, self.symbolic_model)
        sym = self.symbolic_model
        if self.training:                 # UltraQuery.execute insists on symbolic traversal in training;
            self.symbolic_model = _Identity()   # its result is only used for dropout, which replay does not resample
        try:
            new = self.run(graph, state.query, symbolic_traversal=self.training)
        finally:
            self._replay = None
            self.symbolic_model = sym
        if not (torch.equal(new.op, state.op) and torch.equal(new.call, state.call)):
            raise RuntimeError("replay produced a different DAG")
        new.trace = list(state.trace) + [{"op": "replay", "node": None, "n_rows": None}]
        return new

    # ---- helpers ------------------------------------------------------------------------------------
    def _read(self, state: ExecState, rows: Tensor, nodes: Tensor) -> Tensor:
        return state.node_values()[rows, nodes]

    def _write(self, state: ExecState, j: int, rows: Tensor, values: Tensor) -> None:
        state.x[j] = state.x[j].index_put((rows,), values)

    def _set_base(self, state: ExecState, j: int, rows: Tensor, values: Tensor) -> None:
        """New op value of node j; its value is that times the node's current factor (if any)."""
        state.base[j] = state.base[j].index_put((rows,), values)
        f = state.factor[j]
        self._write(state, j, rows, values if f is None else values * f[rows])

    def _set_factor(self, state: ExecState, j: int, rows: Tensor, factor: Tensor) -> None:
        """Replace node j's refinement factor for these rows: x_j = base_j * factor."""
        f = state.factor[j]
        if f is None:
            f = torch.ones_like(state.base[j])
        state.factor[j] = f.index_put((rows,), factor)
        self._write(state, j, rows, state.base[j][rows] * factor)

    def _project(self, state: ExecState, graph, x_in: Tensor, r: Tensor, calls: Tensor,
                 cond: Tensor | None) -> Tensor:
        """L(x_in, r) row by row; in training each row uses the dropped graph of its pass-1 call."""
        kw = {} if cond is None else {"cond": cond}
        if not self.training:
            return self.model(graph, x_in, r, **kw)
        out = torch.zeros_like(x_in)
        for c in calls.unique().tolist():
            sel = (calls == c).nonzero(as_tuple=True)[0]
            ckw = {} if cond is None else {"cond": cond[sel]}
            out = out.index_put((sel,), self.model(state.graphs[c], x_in[sel], r[sel], **ckw))
        return out

    def _log(self, state: ExecState, name: str, j: int | None, rows: Tensor | None, **info) -> None:
        rec = {"op": name, "node": j, "n_rows": None if rows is None else int(len(rows)), **info}
        if self.trace_topk and j is not None and rows is not None and len(rows):
            s, i = state.x[j][rows].detach().topk(self.trace_topk, dim=-1)
            rec["topk"] = (rows.cpu(), i.cpu(), s.cpu())
        state.trace.append(rec)

    # ---- primitives ---------------------------------------------------------------------------------
    def forward_node(self, state: ExecState, graph, j: int, rows: Tensor, cond: Tensor | None = None) -> None:
        """Recompute node j of the given queries from its parents' current values (times its factor).

        The plain op is recomputed: rule paths applied to j earlier are not kept.
        """
        op = state.op[rows, j]
        if (op == ANCHOR).any() or (op < 0).any():
            raise ValueError("only existing non-anchor nodes are recomputed")
        for code in (PROJ, AND, OR, NOT):
            sel = rows[op == code]
            if len(sel) == 0:
                continue
            p0 = self._read(state, sel, state.parents[sel, j, 0])
            if code == PROJ:
                new = self._project(state, graph, p0, state.arg[sel, j], state.call[sel, j],
                                    None if cond is None else cond[sel])
            elif code == NOT:
                new = fuzzy.neg(p0)
            else:
                p1 = self._read(state, sel, state.parents[sel, j, 1])
                new = fuzzy.conj(p0, p1) if code == AND else fuzzy.disj(p0, p1)
            self._set_base(state, j, sel, new)
        self._log(state, "forward", j, rows)

    def forward_pass(self, state: ExecState, graph, recompute: Tensor | None = None,
                     cond: Tensor | None = None) -> ExecState:
        """Recompute the nodes marked in `recompute` (B, M) in topological order; default: all non-anchors.

        cond: None, (B, d) one vector per query, or (B, M, d) one vector per node (module H, D47).
        """
        exists = state.op >= 0
        mask = exists & (state.op != ANCHOR)
        if recompute is not None:
            if (recompute & (state.op == ANCHOR)).any():
                raise ValueError("anchors are not recomputed")
            mask = mask & recompute
        per_node = cond is not None and cond.dim() == 3
        if per_node and cond.shape[:2] != state.op.shape:
            raise ValueError("per-node cond must be (B, M, d) with M = number of DAG slots")
        for j in range(state.op.shape[1]):
            rows = mask[:, j].nonzero(as_tuple=True)[0]
            if len(rows):
                self.forward_node(state, graph, j, rows, cond[:, j] if per_node else cond)
        return state

    def backward_node(self, state: ExecState, graph, j: int, rows: Tensor, alpha: float | Tensor,
                      eps: float, cond: Tensor | None = None) -> list[tuple[Tensor, int]]:
        """Send node j's current set back to its parents and refine them (D38 a):

            x_p = base_p * (eps + msg)^alpha          (the factor replaces the parent's previous one)

        msg for a projection child (r): L(x_j, r^-1), the entities that reach x_j through r; for an
        intersection child: x_j itself (each operand must contain the result). Unions and negations
        send nothing. Anchor parents are never changed. alpha: scalar or (len(rows),) tensor.
        Returns the refined (rows, parent id) pairs.
        """
        op = state.op[rows, j]
        alpha = torch.as_tensor(alpha, dtype=state.x[0].dtype, device=rows.device)
        if alpha.dim() == 0:
            alpha = alpha.expand(len(rows))
        refined: list[tuple[Tensor, int]] = []
        for code, targets in ((PROJ, (0,)), (AND, (0, 1))):
            pick = op == code
            for k in targets:
                par_all = state.parents[rows, j, k]
                ok = pick & (par_all >= 0)
                ok = ok & (state.op[rows, par_all.clamp(min=0)] != ANCHOR)
                if not ok.any():
                    continue
                sel, par, a = rows[ok], par_all[ok], alpha[ok].unsqueeze(-1)
                xj = self._read(state, sel, torch.full_like(sel, j))
                if code == PROJ:
                    msg = self._project(state, graph, xj, inverse_relation(state.arg[sel, j], graph),
                                        state.call[sel, j], None if cond is None else cond[sel])
                else:
                    msg = xj
                for pid in par.unique().tolist():
                    w = par == pid
                    self._set_factor(state, pid, sel[w], (eps + msg[w]) ** a[w])
                    refined.append((sel[w], pid))
        self._log(state, "backward", j, rows, alpha=alpha.detach().cpu(), eps=eps)
        return refined

    def refine_iteration(self, state: ExecState, graph, alpha: float | Tensor, eps: float,
                         cond: Tensor | None = None) -> ExecState:
        """One backward-forward round of D38 (a) ("refine, then re-project").

        1. Factors are reset; backward sweep over nodes in decreasing id order starting at the target:
           every non-anchor parent gets x_p = base_p * (eps + msg)^alpha from its (single) child.
        2. Forward sweep in topological order: a node whose parent changed is recomputed,
           base_j = op(parents), x_j = base_j * factor_j. Projections whose inputs did not change are
           not recomputed. Needs tree-shaped queries (each node feeds at most one op).
        """
        b, m = state.op.shape
        dev = state.op.device
        n_child = torch.zeros(b, m, dtype=torch.long, device=dev)
        for k in (0, 1):
            par = state.parents[:, :, k]
            n_child.scatter_add_(1, par.clamp(min=0), (par >= 0).long())
        if (n_child > 1).any():
            raise ValueError("refine_iteration needs tree-shaped queries")
        for j in range(m):                                     # new round: factors are replaced
            if state.factor[j] is not None:
                state.factor[j] = None
                state.x[j] = state.base[j]
        exists_op = (state.op >= 0) & (state.op != ANCHOR)
        changed = torch.zeros(b, m, dtype=torch.bool, device=dev)
        for j in reversed(range(m)):
            rows = exists_op[:, j].nonzero(as_tuple=True)[0]
            if len(rows):
                for r, pid in self.backward_node(state, graph, j, rows, alpha, eps, cond):
                    changed[r, pid] = True
        for j in range(m):
            par = state.parents[:, j, :]
            par_changed = ((par >= 0) & changed.gather(1, par.clamp(min=0))).any(-1)
            need = (exists_op[:, j] & par_changed).nonzero(as_tuple=True)[0]
            if len(need):
                self.forward_node(state, graph, j, need, cond)
                changed[need, j] = True
        self._log(state, "refine_iteration", None, None, alpha=float(torch.as_tensor(alpha).float().mean()),
                  eps=eps)
        return state

    def intervene(self, state: ExecState, graph, idx: Tensor, nodes: Tensor, mode: str,
                  cond: Tensor | None = None) -> ExecState:
        """Trace interventions (D62): for every node marked in `nodes` (B, M) keep only ("keep") or zero
        ("drop") the entities idx (B, M, k) (-1 = none) of its fuzzy set, then recompute every descendant in
        topological order. A marked node is first recomputed itself if one of its parents changed. Anchors are
        never marked. Returns a new state; `state` is unchanged."""
        if mode not in ("keep", "drop"):
            raise ValueError(f"unknown intervention mode {mode!r}")
        if (nodes & (state.op == ANCHOR)).any():
            raise ValueError("anchors are not intervened")
        new = state.copy()
        b, m = state.op.shape
        n_ent = state.x[0].shape[-1]
        changed = torch.zeros(b, m, dtype=torch.bool, device=state.op.device)
        exists_op = (state.op >= 0) & (state.op != ANCHOR)
        for j in range(m):
            par = state.parents[:, j, :]
            par_changed = ((par >= 0) & changed.gather(1, par.clamp(min=0))).any(-1)
            need = (exists_op[:, j] & par_changed).nonzero(as_tuple=True)[0]
            if len(need):
                self.forward_node(new, graph, j, need, cond)
                changed[need, j] = True
            sel = (exists_op[:, j] & nodes[:, j]).nonzero(as_tuple=True)[0]
            if len(sel):
                ids = idx[sel, j]
                mask = torch.zeros(len(sel), n_ent, dtype=torch.bool, device=ids.device)
                ok = ids >= 0
                mask[ok.nonzero(as_tuple=True)[0], ids[ok]] = True
                if mode == "drop":
                    mask = ~mask
                self._write(new, j, sel, new.x[j][sel] * mask)
                changed[sel, j] = True
        self._log(new, f"intervene_{mode}", None, None)
        return new

    def _sym_project(self, state: ExecState, graph, x_in: Tensor, r: Tensor, calls: Tensor) -> Tensor:
        """ULTRA's SymbolicTraversal (max over edges u -r-> v of x_in[u]); in training each row uses the
        dropped graph of its pass-1 call, as _project."""
        if not self.training:
            return self.symbolic_model(graph, x_in, r)
        out = torch.zeros_like(x_in)
        for c in calls.unique().tolist():
            sel = (calls == c).nonzero(as_tuple=True)[0]
            out = out.index_put((sel,), self.symbolic_model(state.graphs[c], x_in[sel], r[sel]))
        return out

    def rule_path(self, state: ExecState, graph, j: int, rows: Tensor, bodies: Tensor, weights: Tensor,
                  cond: Tensor | None = None, body: str = "neural") -> None:
        """Projection node j (u -r-> j) with rule bodies r <= r1 o r2:

            x_j = disj(L(x_u, r), w_1 B_1(x_u), ..., w_K B_K(x_u))

        body "neural": B_k(x) = L(L(x, r1_k), r2_k) (D37(b)); body "symbolic": B_k(x) = Sym(Sym(x, r1_k), r2_k)
        with ULTRA's SymbolicTraversal on the graph's edges (D42(b)). bodies (len(rows), K, 2) relation ids,
        weights (len(rows), K) in [0, 1]; weight 0 gives back L(x_u, r) exactly (pad unused bodies with
        weight 0). A negative r2_k marks a length-1 body (hand-written finance rules, D59): B_k(x) = Proj(x, r1_k).
        Gradients reach `weights`.
        """
        if body not in ("neural", "symbolic"):
            raise ValueError(f"unknown rule body mode {body!r}")
        if (state.op[rows, j] != PROJ).any():
            raise ValueError("rule_path needs projection nodes")
        k_rows, n_body = bodies.shape[:2]
        if k_rows != len(rows) or weights.shape != (k_rows, n_body):
            raise ValueError("bodies (rows, K, 2) and weights (rows, K) must match rows")
        xu = self._read(state, rows, state.parents[rows, j, 0])
        calls = state.call[rows, j]
        c = None if cond is None else cond[rows]
        out = self._project(state, graph, xu, state.arg[rows, j], calls, c)
        if n_body:
            rep = lambda t: t.repeat_interleave(n_body, 0) if t is not None else None   # noqa: E731
            r2 = bodies[..., 1].reshape(-1)
            one_hop = r2 < 0
            r2 = r2.clamp_min(0)
            if body == "neural":
                mid = self._project(state, graph, rep(xu), bodies[..., 0].reshape(-1), rep(calls), rep(c))
                alt = self._project(state, graph, mid, r2, rep(calls), rep(c))
            else:
                mid = self._sym_project(state, graph, rep(xu), bodies[..., 0].reshape(-1), rep(calls))
                alt = self._sym_project(state, graph, mid, r2, rep(calls))
            if one_hop.any():
                alt = torch.where(one_hop.unsqueeze(-1), mid, alt)
            alt = alt.view(k_rows, n_body, -1) * weights.unsqueeze(-1)
            out = fuzzy.disj(out, *alt.unbind(1))
        self._set_base(state, j, rows, out)
        self._log(state, "rule_path", j, rows, n_bodies=n_body)
