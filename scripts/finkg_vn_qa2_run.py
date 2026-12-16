"""Vietnamese question answering on FinKG-VN, version 2, run side (D93 (is)-(iz)): `run`.

Version 2 = the frozen version 1 (`scripts/finkg_vn_qa_run.py` and the modules it calls, none of them edited) with a
different entity linker only: `finhrm.queries.finkg_vn_linker2.VNEntityLinker2` (nickname table + ticker-in-parentheses
rule). Prompt, examples, grammar, checker loop, graph and metrics are unchanged. Every question is run inside
`linker.asking(question)`, so the question text is the context of rule (B2) and never leaks into the next question.

  PY="C:/Users/neo/anaconda3/envs/finkg/python.exe -I -X utf8"
  $PY scripts/finkg_vn_qa2_run.py run --config main --questions results/finkg_vn/qa2/test/questions.jsonl \
      --out results/finkg_vn/qa2/test/pred_main2.jsonl [--nicknames FILE ...]

Configurations: main, fast, nochecker, kbb, gold, as in version 1. The model cache is the version-1 cache
(`data/cache/finkg_vn_qa/`): the first request of a question is identical to version 1, so it is read from the cache.
Needs llama-server on port 8080 as in `scripts/finkg_vn_qa_run.py` for any request that is not cached.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import finkg_vn_qa_run as base  # noqa: E402
from finhrm.queries import dsl  # noqa: E402
from finhrm.queries import finkg_vn_nl2dsl as vn  # noqa: E402
from finhrm.queries import finkg_vn_qa as qa  # noqa: E402
from finhrm.queries.finkg_vn_linker import quoted_strings  # noqa: E402
from finhrm.queries.finkg_vn_linker2 import VNEntityLinker2  # noqa: E402
from m0a_report import commit  # noqa: E402

NICK_DIR = Path("data/finkg_vn/v1/alias/nicknames")
DEFAULT_NICKNAMES = [NICK_DIR / "checked.tsv", NICK_DIR / "alias_dev.tsv"]
read_jsonl = base.read_jsonl


class Pipeline2(vn.Pipeline):
    """The version-1 pipeline with the nickname flag added to the `entities` field of each row."""

    def entities(self, text: str) -> dict:
        out = {}
        for s in quoted_strings(text):
            if s not in out:
                lk = self.linker.link(s)
                out[s] = {"node": self.kg.ids[lk.ent], "score": round(lk.score, 2), "kind": lk.kind,
                          "nickname": bool(self.linker.from_nickname(lk))}
        return out

    def run_question(self, config: str, row: dict, gold_mentions: bool = False) -> dict:
        with self.linker.asking(row.get("question", "")):
            return super().run_question(config, row, gold_mentions)


def nickname_files(args) -> list[Path]:
    files = args.nicknames if args.nicknames is not None else [p for p in DEFAULT_NICKNAMES if (ROOT / p).exists()]
    return [Path(p) if Path(p).is_absolute() else ROOT / p for p in files]


def cmd_run(args) -> int:
    kg = qa.load_kg(args.graph)
    nick_files = nickname_files(args)
    linker = VNEntityLinker2.from_kg(kg, Path(args.official), nick_files)
    qs = read_jsonl(args.questions)
    if args.limit:
        qs = qs[: args.limit]
    fewshot = read_jsonl(args.fewshot) if args.config not in ("gold",) else []
    shots = vn.fixed_shots(fewshot) if fewshot else []
    pool = vn.kbb_pool(fewshot) if (fewshot and args.config == "kbb") else []
    if args.config in ("main", "fast", "nochecker") and not shots:
        print("run: the few-shot file has no example", file=sys.stderr)
        return 1
    if args.config == "kbb" and not pool:
        print("run: the few-shot file has no example", file=sys.stderr)
        return 1
    if args.config == "gold" and args.gold_mentions and any("mention_dsl" not in q for q in qs):
        print("run: --gold_mentions needs mention_dsl in every row", file=sys.stderr)
        return 1
    grammar = dsl.gbnf(kg.rels, vn.MAX_ENTITY_CHARS)
    checker = vn.build_checker(kg, linker, Path(args.ontology))
    pipe = Pipeline2(kg, linker, shots, pool, args.server, Path(args.cache), checker, grammar)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["cid"] for r in read_jsonl(out)} if out.exists() else set()
    todo = [q for q in qs if q["cid"] not in done]
    print(f"{args.config} (linker v2): {len(qs)} questions, {len(done)} already in {out.name}", file=sys.stderr)
    t_all = time.time()
    with open(out, "ab") as f:
        for i, q in enumerate(todo):
            row = pipe.run_question(args.config, q, args.gold_mentions)
            f.write((json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))
            f.flush()
            if (i + 1) % 10 == 0:
                print(f"{i + 1}/{len(todo)}  {time.time() - t_all:.0f} s", file=sys.stderr, flush=True)
    build = None
    if args.config not in ("gold",):
        try:
            build = json.loads(urllib.request.urlopen(args.server.rstrip("/") + "/props", timeout=3).read()).get("build_info")
        except Exception:  # noqa: BLE001
            build = None
    rows = read_jsonl(out)
    meta = {"decision": "D93 (is)-(iz)", "linker": "v2", "config": args.config, "n": len(rows),
            "questions": args.questions.as_posix(),
            "questions_sha256": hashlib.sha256(args.questions.read_bytes()).hexdigest(),
            "nickname_files": [{"path": p.as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in nick_files],
            "nickname_rows_loaded": linker.n_nicknames, "nickname_forms": len(linker.nick_names),
            "fewshot_file": args.fewshot.as_posix() if shots or pool else None,
            "fixed_shots": [s["cid"] for s in shots] if args.config in ("main", "fast", "nochecker") else None,
            "kbb_pool": len(pool) if args.config == "kbb" else None, "model_file": base.MODEL_FILE,
            "grammar_max_entity_chars": vn.MAX_ENTITY_CHARS, "system_vi_sha256":
            hashlib.sha256(vn.SYSTEM_VI.encode("utf-8")).hexdigest(), "ontology": args.ontology.as_posix(),
            "llm_calls_this_run": pipe.calls, "cache_hits_this_run": pipe.hits, "server_build": build,
            "commit": commit(), "limit": args.limit, "seconds_this_run": time.time() - t_all,
            "think_seed": 0, "chosen_attempt_counts": dict(Counter(r.get("chosen", -1) for r in rows))}
    Path(f"{out}.meta.json").write_bytes((json.dumps(meta, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    print(f"wrote {out}: {len(rows)} predictions ({pipe.hits}/{pipe.calls} calls cached this run)", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--config", choices=vn.ALL_CONFIGS, required=True)
    p.add_argument("--questions", type=Path, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--server", default="http://127.0.0.1:8080")
    p.add_argument("--limit", type=int, default=None, help="first N questions (code tests only)")
    p.add_argument("--fewshot", type=Path, default=base.QA_DIR / "fewshot" / "questions.jsonl")
    p.add_argument("--cache", default=str(base.CACHE))
    p.add_argument("--gold_mentions", action="store_true")
    p.add_argument("--nicknames", type=Path, nargs="*", default=None,
                   help="nickname TSV files (default: checked.tsv and alias_dev.tsv under data/finkg_vn/v1/alias/nicknames "
                        "when they exist); give the option with no file for an empty table")
    p.add_argument("--graph", type=Path, default=base.GRAPH)
    p.add_argument("--official", type=Path, default=base.OFFICIAL)
    p.add_argument("--ontology", type=Path, default=vn.ONTOLOGY_SPEC)
    p.set_defaults(fn=cmd_run)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
