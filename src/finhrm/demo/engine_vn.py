"""Demo engine for FinKG-VN (session 76): question -> DSL -> tier 1 + trace, with the frozen version 2 of the FinKG-VN
question parser (D93 (is)-(jt), commit `462b7c7`). Nothing frozen is edited; this file only wraps it.

  parser   `scripts/finkg_vn_qa2_run.Pipeline2` (the measured pipeline: Vietnamese system message, fixed few-shot
           examples `vn.fixed_shots`, GBNF `dsl.gbnf(kg.rels, vn.MAX_ENTITY_CHARS)`, checker `vn.build_checker` with the
           kind check, model cache `data/cache/finkg_vn_qa/`). "think" = configuration `main` (thinking + checker loop),
           "fast" = configuration `fast` (checker loop, no thinking); both were measured on the 132 test questions.
  linker   `VNEntityLinker2.from_kg(kg, official_names.tsv, nickname files)` with the nickname table; the files are
           chosen by `finkg_vn_qa2_run.nickname_files` with no option, as the measured run.
  tier 1   `VNDemoKG` (finhrm.demo.kg_vn): exact execution on the FY2024 graph + the inferred control edges; the DSL is
           compiled inside `linker.asking(question)`, as the scorer does.
  tier 2   none: FinKG-VN has no prediction tier. Results carry `tier2: None` and `no_tier2: True`.

`progress(event)` reports stages as `DemoEngine` does (lang, llm attempts, checker retries, link, tier1, tier2 skipped);
it only reports.
"""

from __future__ import annotations

import argparse
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

from finhrm.demo.engine import TIER1_SHOWN, _emit
from finhrm.demo.kg_vn import VNDemoKG
from finhrm.queries import dsl

ROOT = Path(__file__).resolve().parents[3]


def _run2():
    """`scripts/finkg_vn_qa2_run.py` as a module (the frozen measured pipeline)."""
    p = str(ROOT / "scripts")
    if p not in sys.path:
        sys.path.insert(0, p)
    import finkg_vn_qa2_run as run2  # noqa: PLC0415
    return run2


class VNEngine:
    graph_name = "finkg_vn"

    def __init__(self, server: str, graph_dir: Path | None = None, cache: Path | None = None):
        run2 = _run2()
        base, vn = run2.base, run2.vn
        self.server = server
        self.kg = VNDemoKG(Path(graph_dir) if graph_dir else base.GRAPH)
        nick = run2.nickname_files(argparse.Namespace(nicknames=None))
        self.nickname_files = [p.as_posix() for p in nick]
        self.linker = run2.VNEntityLinker2.from_kg(self.kg.qa, Path(base.OFFICIAL), nick)
        self.kg.linker = self.linker
        fewshot = run2.read_jsonl(base.QA_DIR / "fewshot" / "questions.jsonl")
        shots = vn.fixed_shots(fewshot)
        grammar = dsl.gbnf(self.kg.rels, vn.MAX_ENTITY_CHARS)
        checker = vn.build_checker(self.kg.qa, self.linker, Path(vn.ONTOLOGY_SPEC))
        self._local = threading.local()
        engine = self

        class DemoPipeline(run2.Pipeline2):
            """`Pipeline2` whose model calls also report progress (the request and the cache are the parent's)."""

            def ask(self, question, history, think):
                progress = getattr(engine._local, "progress", None)
                if history:
                    _emit(progress, stage="check", state="retry", attempt=len(history), message=history[-1][1])
                attempt = len(history) + 1
                _emit(progress, stage="llm", state="start", attempt=attempt, think=think)
                hits = self.hits
                text, resp = super().ask(question, history, think)
                cached = self.hits > hits
                _emit(progress, stage="llm", state="done", attempt=attempt, cached=cached,
                      seconds=0.0 if cached else round(resp.get("_seconds") or 0.0, 3), dsl=text)
                return text, resp

        self.pipe = DemoPipeline(self.kg.qa, self.linker, shots, [], server, Path(base.CACHE), checker, grammar)
        self.tier2 = None
        self.shots = [s["cid"] for s in shots]

    # ------------------------------------------------------------ status
    def llm_status(self) -> bool:
        try:
            with urllib.request.urlopen(self.server.rstrip("/") + "/health", timeout=2) as r:
                return b"ok" in r.read()
        except Exception:  # noqa: BLE001
            return False

    def resolve_lang(self, question: str, lang: str = "auto") -> str:
        return "vi"                                    # the FinKG-VN parser is Vietnamese only

    # ------------------------------------------------------------ pipeline
    def ask(self, question: str, lang: str = "auto", think: bool = True, progress=None) -> dict:
        config = "main" if think else "fast"
        _emit(progress, stage="lang", state="done", lang="vi", think=think)
        out: dict = {"question": question, "lang": "vi", "think": think, "graph": self.graph_name, "config": config,
                     "dsl": None, "error": None, "timings": {}}
        t0 = time.time()
        self._local.progress = progress
        calls, hits = self.pipe.calls, self.pipe.hits
        try:
            row = self.pipe.run_question(config, {"cid": "demo", "type": "", "question": question})
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            out["error"] = {"stage": "llm", "kind": "unavailable",
                            "message": f"Không gọi được llama-server ({self.server}): {e}. Có thể nhập DSL tay."}
            _emit(progress, stage="llm", state="error", message=out["error"]["message"])
            return out
        finally:
            self._local.progress = None
        att = row.get("attempts") or []
        k = row.get("chosen", 0)
        out["llm"] = {"cached": self.pipe.hits - hits == self.pipe.calls - calls, "seconds": row.get("seconds"), "chosen": k,
                      "attempts": [{"dsl": a["dsl"], "kind": a["kind"], "message": a["message"]} for a in att]}
        if att:
            _emit(progress, stage="check", state="done", attempts=len(att), chosen=k + 1, ok=bool(att[k]["ok"]),
                  kind=att[k]["kind"])
        out["timings"]["llm"] = round(time.time() - t0, 3)
        return self.run_dsl(row["pred_dsl"], out, progress)

    def run_dsl(self, text: str, out: dict | None = None, progress=None, question: str | None = None) -> dict:
        out = out if out is not None else {"question": question, "lang": "vi", "graph": self.graph_name,
                                           "error": None, "timings": {}}
        out["dsl"] = text
        out["no_tier2"] = True
        t0 = time.time()
        _emit(progress, stage="link", state="start")
        with self.linker.asking(out.get("question")):
            try:
                expr, links = self.kg.compile(text)
            except dsl.DSLError as e:
                out["error"] = {"stage": "parse", "kind": e.kind, "message": str(e)}
                _emit(progress, stage="link", state="error", kind=e.kind, message=str(e))
                return out
        out["links"] = [{"mention": lk.mention, "entity": lk.entity, "name": lk.name, "alias": lk.alias,
                         "score": round(lk.score, 1), "link_kind": lk.kind, "nickname": lk.nickname,
                         "homonyms": lk.homonyms, "warning": lk.warning, "candidates": lk.candidates} for lk in links]
        out["canonical"] = repr(dsl.canonical(expr))
        _emit(progress, stage="link", state="done", n=len(links), low=sum(lk.doubtful for lk in links),
              seconds=round(time.time() - t0, 3))
        _emit(progress, stage="tier1", state="start")
        res = self.kg.tier1(expr)
        nodes = self.kg.program_nodes(res)
        ans = res.answers
        order = ans[np.argsort(-self.kg.degree[ans], kind="stable")]
        out["tier1"] = {"n": int(ans.size), "shown": [{**self.kg.ent_json(a), "derivation": self.kg.derivation(res, a)}
                                                       for a in order[:TIER1_SHOWN]]}
        out["answer_ids"] = [self.kg.qa.ids[int(a)] for a in ans]     # the whole set (checked against the measured run)
        out["timings"]["tier1"] = round(time.time() - t0, 3)
        _emit(progress, stage="tier1", state="done", n=int(ans.size), seconds=out["timings"]["tier1"])
        out["tier2"] = None
        _emit(progress, stage="tier2", state="skipped")
        out["nodes"] = nodes
        return out

    def info(self) -> dict:
        c = self.kg.counts()
        return {"graph": "finkg_vn", "entities": c["entities"], "stored_edges": c["stored_edges"],
                "derived_edges": c["inferred_edges"], "relations": c["relations"], "below_recall": c["below_recall"],
                "tier2": None, "llm_model": "Qwen3-8B-Q4_K_M.gguf (llama.cpp b12121)", "checker": True,
                "parser": "FinKG-VN version 2 (frozen 462b7c7): main = thinking + checker, fast = checker",
                "nickname_files": self.nickname_files, "fixed_shots": self.shots, "version": "finkg_vn_v2"}
