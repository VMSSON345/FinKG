"""Demo engine (D64 (2)-(5)): question -> LLM DSL -> compile/link -> tier 1 (exact, train + closure(a)) -> tier 2
(B2 one pass, rules off, D61) -> trace. Runs in the `finhrm-demo` container (torch + rapidfuzz).

The LLM request is byte-identical to scripts/nl2dsl_run.py (finhrm.queries.nl2dsl) and uses the same response
cache (data/cache/nl2dsl/), so FinLogicQA questions already measured are answered without calling the LLM. With a
checker (D67 (9)) the answer goes through the same checker loop as `nl2dsl_run.py --checker`.
D75 (15): an optional Vietnamese parser (`vi`: few-shot, ontology type block, checker of the frozen main
configuration); `ask(question, lang)` with lang "auto" (finhrm.queries.lang.is_vietnamese), "vi" or "en".

Progress (2026-11-08, demo UI rewrite): `ask`, `to_dsl` and `run_dsl` take an optional `progress(event: dict)`
callback, called as each stage starts or ends (lang, llm attempts, checker retries, link, tier1, tier2). It only
reports; the requests, the checker loop and every returned value are the same with or without it.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
from pathlib import Path

import numpy as np

from finhrm.demo.kg import DemoKG
from finhrm.queries import dsl
from finhrm.queries.checker import DSLChecker, run_loop
from finhrm.queries.lang import is_vietnamese
from finhrm.queries.nl2dsl import answer_text, call, call_think, request_body, think_spec

TIER1_SHOWN = 50
TOPK = 10


def _emit(progress, **event) -> None:
    if progress is not None:
        progress(event)


class DemoEngine:
    def __init__(self, kg: DemoKG, fewshot: list[dict], llm_server: str, cache_dir: Path, tier2=None,
                 checker: DSLChecker | None = None, max_retries: int = 2, vi: dict | None = None):
        """`tier2`: callable nested_query -> (node_values (M, |E|) numpy, n_nodes) or None to disable tier 2.
        `checker`: D67 checker loop (None = the D63 parser alone).
        `vi`: {"fewshot", "types", "checker"} of the Vietnamese parser (D75), or None (English only)."""
        self.parsers = {"en": {"fewshot": fewshot, "types": None, "checker": checker}}
        if vi is not None:
            self.parsers["vi"] = vi
        self.checker = checker
        self.max_retries = max_retries
        self.kg = kg
        self.fewshot = fewshot
        self.server = llm_server
        self.cache = cache_dir
        self.cache.mkdir(parents=True, exist_ok=True)
        self.grammar = dsl.gbnf(kg.rels)
        self.tier2 = tier2

    # ------------------------------------------------------------ LLM
    def llm_status(self) -> bool:
        import urllib.request
        try:
            with urllib.request.urlopen(self.server.rstrip("/") + "/health", timeout=2) as r:
                return b"ok" in r.read()
        except Exception:  # noqa: BLE001
            return False

    def _ask(self, question: str, history: list[tuple[str, str]], lang: str = "en",
             think: bool = False, progress=None) -> tuple[str, dict]:
        """think = D71 our method (D70 (6) two-call thinking); False = fast mode (D67)."""
        ps = self.parsers[lang]
        body = (think_spec(ps["fewshot"], question, self.grammar, history, lang=lang, types=ps["types"]) if think
                else request_body(ps["fewshot"], question, self.grammar, history, lang=lang, types=ps["types"]))
        key = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        cf = self.cache / f"{key}.json"
        attempt = len(history) + 1
        if cf.exists():
            resp = json.loads(cf.read_text(encoding="utf-8"))
            text = answer_text(resp)
            _emit(progress, stage="llm", state="done", attempt=attempt, cached=True, seconds=0.0, dsl=text)
            return text, {"cached": True, "seconds": 0.0}
        _emit(progress, stage="llm", state="start", attempt=attempt, think=think)
        t0 = time.time()
        resp = call_think(self.server, body, timeout=900) if think else call(self.server, body, timeout=120)
        resp["_seconds"] = time.time() - t0
        cf.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
        text = answer_text(resp)
        _emit(progress, stage="llm", state="done", attempt=attempt, cached=False, seconds=round(resp["_seconds"], 3),
              dsl=text)
        return text, {"cached": False, "seconds": resp["_seconds"]}

    def resolve_lang(self, question: str, lang: str = "auto") -> str:
        if lang == "auto":
            lang = "vi" if is_vietnamese(question) else "en"
        return lang if lang in self.parsers else "en"

    def to_dsl(self, question: str, lang: str = "en", think: bool = False, progress=None) -> tuple[str, dict]:
        checker = self.parsers[lang]["checker"]
        if checker is None:
            return self._ask(question, [], lang, think, progress)

        def ask_with_history(h):
            if h:   # the previous attempt failed a check: its message is the last history turn
                _emit(progress, stage="check", state="retry", attempt=len(h), message=h[-1][1])
            return self._ask(question, h, lang, think, progress)

        attempts, k = run_loop(ask_with_history, checker, self.max_retries)
        info = {"cached": all(a.resp["cached"] for a in attempts), "seconds": sum(a.resp["seconds"] for a in attempts),
                "attempts": [{"dsl": a.dsl, "kind": a.result.kind, "message": a.result.message} for a in attempts],
                "chosen": k}
        _emit(progress, stage="check", state="done", attempts=len(attempts), chosen=k + 1,
              ok=bool(attempts[k].result.ok), kind=attempts[k].result.kind)
        return attempts[k].dsl, info

    # ------------------------------------------------------------ pipeline
    def ask(self, question: str, lang: str = "auto", think: bool = True, progress=None) -> dict:
        """think=True is our method (D71); think=False the fast mode."""
        lang = self.resolve_lang(question, lang)
        _emit(progress, stage="lang", state="done", lang=lang, think=think)
        out: dict = {"question": question, "lang": lang, "think": think, "dsl": None, "error": None, "timings": {}}
        t0 = time.time()
        try:
            text, info = self.to_dsl(question, lang, think, progress)
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            out["error"] = {"stage": "llm", "kind": "unavailable",
                            "message": f"Không gọi được llama-server ({self.server}): {e}. Có thể nhập DSL tay."}
            _emit(progress, stage="llm", state="error", message=out["error"]["message"])
            return out
        out["llm"] = info
        out["timings"]["llm"] = round(time.time() - t0, 3)
        return self.run_dsl(text, out, progress)

    def run_dsl(self, text: str, out: dict | None = None, progress=None) -> dict:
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
        out["canonical"] = repr(dsl.canonical(expr))
        # D86 (3), amended 2026-11-09: a doubtful (fuzzy, < 91) link is only a warning with candidates; the query runs
        low = sum(lk.doubtful for lk in links)
        _emit(progress, stage="link", state="done", n=len(links), low=low, seconds=round(time.time() - t0, 3))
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


def torch_tier2(cfg_args: list[str], log):
    """Build the B2 one-pass reasoner (as scripts/nl2dsl_e2e.py) and return the tier-2 callable."""
    import argparse
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from m0a_sharpen import load            # first: registers datasets via finhrm.ultra_compat (ULTRA import order)

    import torch
    from ultra.query_utils import Query

    from finhrm.models.executor import QueryExecutor
    from finhrm.models.l_module import ConditionedProjection
    from finhrm.train import ultra_query_trainer as T

    ap = argparse.ArgumentParser()
    ap.add_argument("-c", "--config", required=True)
    args, rest = ap.parse_known_args(cfg_args)
    tmp = Path("/tmp/finhrm_demo")
    tmp.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(0)
    cfg, _ctx, dataset, device = load(args, rest, tmp)
    model = T.build_model(cfg, log).to(device)
    if float(model.model.threshold) != 0.0:
        raise SystemExit("needs threshold 0 (D35)")
    ex = QueryExecutor(ConditionedProjection(model.model.model), dropout_ratio=model.dropout_ratio).to(device)
    # ULTRA's operand stack holds 2 sets, enough for the BetaE types; free-form DSL can nest deeper (e.g. a union of
    # unions). A larger stack only changes the allocation, not the computation.
    ex.stack_size = 8
    model.eval()
    ex.eval()
    vg = dataset.valid_graph                    # ULTRA's valid graph = train edges (the graph B2 was trained on)
    graph = vg.to(device) if device.type == "cuda" else vg

    def run(nested) -> tuple[np.ndarray, int]:
        q = Query.from_nested(nested)
        with torch.no_grad():
            st = ex.run(graph, Query(q.unsqueeze(0).to(device)))
        n = int(st.n_nodes[0])
        return st.node_values()[0, :n].float().cpu().numpy(), n

    return run
