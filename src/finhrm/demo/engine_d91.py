"""D91 demo engine: `DemoEngine` with the new version of the question parser (D91 (x)).

  English: GBNF with nested parentheses at most 2 deep (`finhrm.queries.grammar_depth.gbnf_limited`; the request is
           byte-identical to `scripts/d91_nl2dsl_run.py --checker [--think --think_seed 0] --grammar_depth 2`, so the
           answers already measured come from the cache `data/cache/nl2dsl/`), and the direction fix
           (`finhrm.queries.direction_fix.fix_directions`) on the compiled expression: a projection whose direction gives
           an empty result while the reverse direction gives a non-empty one takes the reverse direction. Both tiers and the
           trace run on the fixed expression.
  Vietnamese: unchanged from `DemoEngine` (grammar `dsl.gbnf`, no direction fix): the parser measured in D75 / D71 on the
           original graph; only the graph under it (`MergedDemoKG`) is shared.
  Typed DSL (`run_dsl` called directly, the "standard DSL" button): runs as typed, no fix.

`run_dsl` is the block of `DemoEngine.run_dsl` plus the fix step (checked in tests/test_d91_demo.py: with no flip the
result equals `DemoEngine.run_dsl` on the same KG apart from the extra key `direction_fix`). The "this call is an English
`ask`" flag is thread-local and is reset in a `finally`, so nothing of one question reaches the next.
"""

from __future__ import annotations

import threading
import time

import numpy as np

from finhrm.demo.engine import TIER1_SHOWN, TOPK, DemoEngine, _emit
from finhrm.queries import dsl
from finhrm.queries.direction_fix import fix_directions
from finhrm.queries.grammar_depth import gbnf_limited

GRAMMAR_DEPTH = 2


class D91Engine(DemoEngine):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.grammar_vi = self.grammar                                   # dsl.gbnf(kg.rels), as DemoEngine
        self.grammar_en = gbnf_limited(self.kg.rels, max_depth=GRAMMAR_DEPTH)
        self._flags = threading.local()

    # ------------------------------------------------------------ LLM request: grammar by language
    def _ask(self, question, history, lang="en", think=False, progress=None):
        saved = self.grammar
        self.grammar = self.grammar_en if lang == "en" else self.grammar_vi
        try:
            return super()._ask(question, history, lang, think, progress)
        finally:
            self.grammar = saved

    # ------------------------------------------------------------ pipeline
    def ask(self, question: str, lang: str = "auto", think: bool = True, progress=None) -> dict:
        lang = self.resolve_lang(question, lang)
        self._flags.fix = lang == "en"
        try:
            return super().ask(question, lang, think, progress)
        finally:
            self._flags.fix = False

    def run_dsl(self, text: str, out: dict | None = None, progress=None) -> dict:
        fix = bool(getattr(self._flags, "fix", False))
        out = out if out is not None else {"question": None, "error": None, "timings": {}}
        out["dsl"] = text
        t0 = time.time()
        _emit(progress, stage="link", state="start")
        try:
            expr, links = self.kg.compile(text)
        except dsl.DSLError as e:
            out["error"] = {"stage": "parse", "kind": e.kind, "message": str(e)}
            _emit(progress, stage="link", state="error", kind=e.kind, message=str(e))
            return out
        out["links"] = [{"mention": lk.mention, "entity": lk.entity, "name": lk.name, "alias": lk.alias,
                         "score": round(lk.score, 1), "homonyms": lk.homonyms, "warning": lk.warning,
                         "candidates": lk.candidates} for lk in links]
        flips: list = []
        if fix:
            expr, flips = fix_directions(expr, self.kg.graph)
        out["direction_fix"] = self._fix_json(fix, expr, flips)
        out["canonical"] = repr(dsl.canonical(expr))                    # of the expression that is executed
        low = sum(lk.doubtful for lk in links)
        _emit(progress, stage="link", state="done", n=len(links), low=low, seconds=round(time.time() - t0, 3))
        if fix:
            _emit(progress, stage="fix", state="done", n_flips=len(flips))
        _emit(progress, stage="tier1", state="start")
        res = self.kg.tier1(expr)
        nodes = self.kg.program_nodes(res)
        ans = res.answers
        order = ans[np.argsort(-self.kg.degree[ans], kind="stable")]
        shown = []
        for a in order[:TIER1_SHOWN]:
            shown.append({**self.kg.ent_json(a), "derivation": self.kg.derivation(res, a)})
        out["tier1"] = {"n": int(ans.size), "shown": shown}
        out["timings"]["tier1"] = round(time.time() - t0, 3)
        _emit(progress, stage="tier1", state="done", n=int(ans.size), seconds=out["timings"]["tier1"])
        out["tier2"] = None
        if self.tier2 is None:
            _emit(progress, stage="tier2", state="skipped")
        else:
            _emit(progress, stage="tier2", state="start")
            t1 = time.time()
            vals, n_nodes = self.tier2(dsl.to_nested(expr))
            if n_nodes != len(nodes):
                raise RuntimeError(f"tier-2 DAG has {n_nodes} nodes, tier 1 {len(nodes)} (D62 (1) alignment broken)")
            for nd in nodes:
                if nd["op"] not in ("anchor", "not"):
                    v = vals[nd["j"]]
                    idx = np.argsort(-v, kind="stable")[:TOPK]
                    nd["tier2_top"] = [{**self.kg.ent_json(e), "score": round(float(v[e]), 4)} for e in idx]
            target = vals[len(nodes) - 1].copy()
            target[ans] = -np.inf                                    # D62 (2): tier-2 answers exclude tier 1
            idx = np.argsort(-target, kind="stable")[:TOPK]
            out["tier2"] = {"top": [{**self.kg.ent_json(e), "score": round(float(target[e]), 4)} for e in idx]}
            out["timings"]["tier2"] = round(time.time() - t1, 3)
            _emit(progress, stage="tier2", state="done", n=len(out["tier2"]["top"]), seconds=out["timings"]["tier2"])
        out["nodes"] = nodes
        return out

    def _fix_json(self, applied: bool, expr: tuple, flips: list) -> dict:
        """`applied`: the fix step ran for this result (English question); `n_flips` > 0: it changed something.
        `flips[i].position` is the path of child indices from the root of the expression the fix examined."""
        id2rel = self.kg.id2rel
        out = {"applied": applied, "n_flips": len(flips),
               "flips": [{"rel": id2rel[old][1:], "before": id2rel[old], "after": id2rel[new], "position": list(pos)}
                         for pos, old, new in flips], "dsl_fixed": None}
        if flips:
            try:
                out["dsl_fixed"] = dsl.to_text(expr, self.kg.rels, self.kg.name)
            except Exception:  # noqa: BLE001  (the canonical form is shown anyway)
                out["dsl_fixed"] = None
        return out
