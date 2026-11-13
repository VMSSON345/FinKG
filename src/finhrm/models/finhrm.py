"""FinHRM: HRM-style loop of module H (controller) over module L (frozen UltraQuery projections)
on the query DAG (docs/decisions.md D45-D49; docs/model.md).

    pass 1: executor.run(graph, query)            = UltraQuery, bit for bit (D37)
    for segment m in 1..M:                        deep supervision, states detached between segments
        for pass s in 1..N*T:                     one-step gradient: only the last pass keeps the graph
            tokens  <- DAG, node statistics (current and previous pass), pass/segment index
            z_L, z_H, cond <- controller.step(...)   (z_H updated when s % T == 0)
            x       <- executor.replay(state, graph, cond)   (pass 1 again with cond, same call grouping)
        logits_m = state.logits();  q_m = controller.q_logits(z_H)

Training (D48): all M segments run; `segment_loss(target, adversarial_temperature)` after `forward`
sums the rank loss of every segment plus act_loss_weight * L_ACT. Inference: with `act`, a query
stops at the first segment where Q_halt > Q_continue (at least 1, at most M segments); otherwise all
M segments run. `use_h_module=False` (or M = 0) returns pass 1.

`forward(graph, query, symbolic_traversal)` has UltraQuery's signature, so run_query.predict_and_target,
finhrm.train.query_eval.evaluate and the trainer work unchanged; state_dict keys `executor.model.model.*`
hold the (frozen) Ultra weights.
"""

from __future__ import annotations

import copy
import logging

import torch
from torch import Tensor, nn

from finhrm.models.executor import QueryExecutor
from finhrm.models.h_module import Controller, node_stats
from finhrm.models.l_module import ConditionedProjection


class FinHRM(nn.Module):
    def __init__(self, executor: QueryExecutor, controller: Controller | None, M: int = 2, N: int = 2, T: int = 2,
                 act: bool = True, use_h_module: bool = True, act_loss_weight: float = 1.0, min_segments: int = 1,
                 rules: str = "off", rule_k: int = 0, rule_beta: float = 1.0):
        super().__init__()
        if use_h_module and controller is None:
            raise ValueError("use_h_module needs a controller")
        if rules not in ("off", "fixed", "learned"):
            raise ValueError(f"unknown rules mode {rules!r}")
        if rules != "off" and (executor.rule_bodies is None or rule_k < 1):
            raise ValueError("rules need executor.set_rules(...) and rule_k >= 1")
        if rules == "learned" and (not use_h_module or controller.rule_head is None):
            raise ValueError("rules 'learned' needs module H with a rule head (Controller(rule_k=...))")
        self.rules, self.rule_k, self.rule_beta = rules, rule_k, rule_beta
        if min(M, N, T) < 0 or (use_h_module and M > 0 and min(N, T) < 1):
            raise ValueError("need N, T >= 1 when M > 0")
        self.executor = executor
        self.controller = controller
        self.M, self.N, self.T = M, N, T
        self.act, self.use_h_module = act, use_h_module
        self.act_loss_weight = act_loss_weight
        self.min_segments = min_segments
        self.last: dict = {}
        self._halt_sum, self._halt_count = 0.0, 0

    # ---- properties used by the trainer -------------------------------------------------------------
    @property
    def training_parameters(self) -> list[nn.Parameter]:
        return [p for p in self.parameters() if p.requires_grad]

    def pop_halt_stats(self) -> tuple[float, int]:
        """Mean number of segments run per query at inference since the last call, and the count."""
        mean = self._halt_sum / self._halt_count if self._halt_count else float("nan")
        out = (mean, self._halt_count)
        self._halt_sum, self._halt_count = 0.0, 0
        return out

    # ---- rule weights --------------------------------------------------------------------------------
    def rule_weights(self, state, logits: Tensor | None = None) -> Tensor | None:
        """(B, M, K) weights of the rule bodies at projection nodes (0 elsewhere): "fixed" beta * conf (as an
        M0c grid point, D42 (b)); "learned" beta * conf * sigmoid(logits) (module H chooses). None if off."""
        if self.rules == "off":
            return None
        from finhrm.models.executor import PROJ
        ex = self.executor
        is_proj = state.op == PROJ
        rel = torch.where(is_proj, state.arg, torch.zeros_like(state.arg))   # arg of anchors is an entity id
        conf = ex.rule_conf[rel, :self.rule_k]                                 # (B, M, K)
        w = self.rule_beta * conf * is_proj.unsqueeze(-1)
        if self.rules == "learned":
            w = w * torch.sigmoid(logits)
        return w

    # ---- forward ------------------------------------------------------------------------------------
    def forward(self, graph, query, symbolic_traversal: bool | None = None) -> Tensor:
        ex = self.executor
        if self.rules != "off" and ex.rule_bodies.shape[0] != graph.num_relations:
            raise ValueError(f"rule table has {ex.rule_bodies.shape[0]} relations, graph {graph.num_relations}")
        state = ex.run(graph, query, symbolic_traversal)
        self.last = {"segments": [], "q": [], "halt_segment": None}
        if not self.use_h_module or self.M == 0:
            if self.rules == "fixed":       # module H off, fixed rule paths: one pass with rules (as M0c)
                state = ex.replay(state, graph, None, self.rule_weights(state))
            logits = state.logits()
            self.last["segments"] = [logits]   # segment_loss = UltraQuery's loss (no ACT without H)
            return logits
        ctrl = self.controller
        b, m_nodes = state.op.shape
        dev = state.op.device
        rel_graph = getattr(graph, "relation_graph", None)
        if rel_graph is None:
            rel_graph = state.graphs[0].relation_graph
        rel_vec = ctrl.tokenizer.relation_vectors(ex.model.model.relation_model, rel_graph, state)
        stats = node_stats(state.node_values().detach())
        prev_stats = stats
        z_l, z_h = ctrl.init_state(b, m_nodes + 1, dev)
        passes = self.N * self.T
        final = state.logits().detach() if not self.training else None
        done = torch.zeros(b, dtype=torch.bool, device=dev)
        halt_at = torch.full((b,), self.M, dtype=torch.long, device=dev)
        for m in range(self.M):
            for s in range(passes):
                last = s == passes - 1
                with torch.set_grad_enabled(self.training and last):
                    tok, mask = ctrl.tokenizer(state, rel_vec, stats, prev_stats, s, m)
                    z_l, z_h, cond = ctrl.step(tok, mask, z_l, z_h, cycle_end=(s + 1) % self.T == 0)
                    rule_w = self.rule_weights(state, ctrl.rule_logits(z_l) if self.rules == "learned" else None)
                    state = ex.replay(state, graph, cond, rule_w)
                    prev_stats, stats = stats, node_stats(state.node_values().detach())
            logits = state.logits()
            q = ctrl.q_logits(z_h)
            self.last["segments"].append(logits)
            self.last["q"].append(q)
            if not self.training:
                stop = (q[:, 0] > q[:, 1]) if self.act else torch.zeros_like(done)
                if m + 1 < self.min_segments:
                    stop = torch.zeros_like(done)
                take = ~done & (stop | torch.tensor(m == self.M - 1, device=dev))
                final = torch.where(take.unsqueeze(-1), logits, final)
                halt_at = torch.where(take, torch.full_like(halt_at, m + 1), halt_at)
                done = done | take
                if bool(done.all()):
                    break
            z_l, z_h = z_l.detach(), z_h.detach()
            state = state.copy()
            state.x = [x.detach() for x in state.x]
            state.base = [x.detach() for x in state.base]
        if self.training:
            return self.last["segments"][-1]
        self.last["halt_segment"] = halt_at
        self._halt_sum += float(halt_at.sum())
        self._halt_count += b
        return final

    def segment_loss(self, target: Tensor, adversarial_temperature: float) -> Tensor:
        """Sum over segments of the rank loss, plus act_loss_weight * L_ACT (D47, D48); call after forward."""
        from finhrm.train import losses

        segs = self.last.get("segments") or []
        if not segs:
            raise RuntimeError("segment_loss needs a forward first")
        ranks = [losses.rank_loss(p, target, adversarial_temperature) for p in segs]
        total = sum(ranks)
        act = torch.zeros((), device=total.device)
        rewards = [losses.best_answer_rr(p.detach(), target) for p in segs]
        if self.act_loss_weight > 0 and self.last.get("q"):   # no Q head without module H
            act = losses.act_loss(self.last["q"], rewards)
            total = total + self.act_loss_weight * act
        # logged by the trainer (loss_parts.csv): rank loss and mean ACT reward per segment, ACT loss
        self.last["parts"] = {**{f"rank{m + 1}": float(r) for m, r in enumerate(ranks)},
                              **{f"reward{m + 1}": float(r.mean()) for m, r in enumerate(rewards)},
                              "act": float(act)}
        return total


# ---- construction from a config ----------------------------------------------------------------------
def build_finhrm(cfg, log: logging.Logger | None = None, init_from_ckpts: bool = True) -> FinHRM:
    """cfg.model: class FinHRM, model (Ultra config as UltraQuery), logic, dropout_ratio, threshold,
    more_dropout, finhrm: {use_h_module, controller, M, N, T, act, act_loss_weight, cond_dim, d_model,
    n_layers, n_heads, detach_projection_input, freeze_l}. cfg.ultraquery_ckpt initialises the executor
    (D45: ultraquery.pth); cfg.ultra_ckpt the Ultra weights only."""
    from ultra.models import Ultra

    log = log or logging.getLogger("finhrm.train")
    fh = dict(cfg.model.get("finhrm") or {})
    rel_cfg = copy.deepcopy(_plain(cfg.model.model.relation_model))
    ent_cfg = copy.deepcopy(_plain(cfg.model.model.entity_model))
    ultra = Ultra(rel_model_cfg=rel_cfg, entity_model_cfg=ent_cfg)
    use_h = bool(fh.get("use_h_module", True))
    cond_dim = int(fh.get("cond_dim", 64)) if use_h else 0
    proj = ConditionedProjection(ultra, cond_dim=cond_dim, threshold=float(cfg.model.get("threshold", 0.0)),
                                 detach_projection_input=bool(fh.get("detach_projection_input", False)))
    ex = QueryExecutor(proj, logic=cfg.model.get("logic", "product"), dropout_ratio=cfg.model.get("dropout_ratio", 0.25),
                       more_dropout=cfg.model.get("more_dropout", 0.0))
    if init_from_ckpts:
        if cfg.get("ultra_ckpt") is not None:
            ultra.load_state_dict(torch.load(cfg.ultra_ckpt, map_location="cpu")["model"])
            log.warning(f"init relation/entity model from {cfg.ultra_ckpt}")
        if cfg.get("ultraquery_ckpt") is not None:
            sd = torch.load(cfg.ultraquery_ckpt, map_location="cpu")["model"]
            missing, unexpected = ex.load_state_dict(sd, strict=False)
            if unexpected or any(not k.startswith("model.cond_proj") for k in missing):
                raise RuntimeError(f"UltraQuery checkpoint does not match: missing {missing}, unexpected {unexpected}")
            log.warning(f"init UltraQuery (executor) from {cfg.ultraquery_ckpt}")
    if bool(fh.get("freeze_l", True)):
        for p in ultra.parameters():
            p.requires_grad_(False)
    rc = dict(fh.get("rules") or {})
    rules_mode = str(rc.get("mode", "off"))
    rule_k = int(rc.get("K", 3)) if rules_mode != "off" else 0
    if rules_mode != "off":
        import json
        from pathlib import Path

        from finhrm.kg.rule_mining import rule_tensors
        rules = json.loads(Path(rc["file"]).read_text(encoding="utf-8"))
        bodies, conf = rule_tensors(rules, int(rules["num_relations"]), rule_k)
        ex.set_rules(bodies, conf, body=str(rc.get("body", "symbolic")))
        log.warning(f"rule paths: mode {rules_mode}, {rc['file']} ({rules.get('relations_with_rules')} relations "
                    f"with rules), K={rule_k}, beta={rc.get('beta', 1.0)}, body {ex.rule_body}")
    ctrl = None
    if use_h:
        ctrl = Controller(d_model=int(fh.get("d_model", 128)), n_layers=int(fh.get("n_layers", 2)),
                          n_heads=int(fh.get("n_heads", 4)), cond_dim=cond_dim, rel_dim=ultra.relation_model.dims[0],
                          kind=str(fh.get("controller", "hrm")), dropout=float(fh.get("dropout", 0.0)),
                          rule_k=rule_k if rules_mode == "learned" else 0)
    model = FinHRM(ex, ctrl, M=int(fh.get("M", 2)), N=int(fh.get("N", 2)), T=int(fh.get("T", 2)),
                   act=bool(fh.get("act", True)), use_h_module=use_h,
                   act_loss_weight=float(fh.get("act_loss_weight", 1.0)), min_segments=int(fh.get("min_segments", 1)),
                   rules=rules_mode, rule_k=rule_k, rule_beta=float(rc.get("beta", 1.0)))
    n_ctrl = sum(p.numel() for p in ctrl.parameters()) if ctrl is not None else 0
    log.warning(f"FinHRM: controller {fh.get('controller', 'hrm')} {n_ctrl:,} parameters, M={model.M} N={model.N} "
                f"T={model.T} act={model.act} cond_dim={cond_dim} detach={proj.detach_projection_input} "
                f"freeze_l={fh.get('freeze_l', True)}; trainable {sum(p.numel() for p in model.training_parameters):,}")
    return model


def _plain(x):
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    return x
