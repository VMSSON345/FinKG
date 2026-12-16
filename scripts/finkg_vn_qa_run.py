"""Vietnamese question answering on FinKG-VN, run side (D93 (ho)-(hq)): `prepare`, `run`, `checkgold`.

Needs, for `run` with a model, llama-server on port 8080, started as the earlier runs did (scripts/run_demo.sh,
scripts/d71_llm.sh; same model file, same parameters; KB-BINDER needs the 8192 context):

  data/tools/llama.cpp-b12121/llama-server.exe -m data/models/Qwen3-8B-GGUF/Qwen3-8B-Q4_K_M.gguf \
      -ngl 99 -c 8192 -np 1 --host 127.0.0.1 --port 8080 --jinja

  PY="C:/Users/neo/anaconda3/envs/finkg/python.exe -I -X utf8"
  $PY scripts/finkg_vn_qa_run.py prepare --set fewshot --csv <filled CSV> --out results/finkg_vn/qa/fewshot/questions.jsonl
  $PY scripts/finkg_vn_qa_run.py prepare --set dev     --csv <filled CSV> --out results/finkg_vn/qa/dev/questions.jsonl
  $PY scripts/finkg_vn_qa_run.py checkgold --questions results/finkg_vn/qa/dev/questions.jsonl
  $PY scripts/finkg_vn_qa_run.py run --config main --questions results/finkg_vn/qa/dev/questions.jsonl \
      --out results/finkg_vn/qa/dev/pred_main.jsonl

Configurations: main (checker loop + thinking), fast (checker loop, no thinking), nochecker (thinking, no loop), kbb
(KB-BINDER(6)-R, D79 with note (10)), gold (no model: the gold DSL with node names, to test the scoring pipeline).
Model calls are cached by the hash of the request body in data/cache/finkg_vn_qa/; a rerun of a prediction file skips
the questions already in it.
"""

from __future__ import annotations

import argparse
import csv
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

from finhrm.queries import dsl  # noqa: E402
from finhrm.queries import finkg_vn_qa as qa  # noqa: E402
from finhrm.queries import finkg_vn_nl2dsl as vn  # noqa: E402
from finhrm.queries.finkg_vn_linker import VNEntityLinker  # noqa: E402
from m0a_report import commit  # noqa: E402

QA_DIR = Path("results/finkg_vn/qa")
GRAPH = Path("data/finkg_vn/v1/graph")
OFFICIAL = Path("data/finkg_vn/v1/alias/official_names.tsv")
MODEL_FILE = "data/models/Qwen3-8B-GGUF/Qwen3-8B-Q4_K_M.gguf"
CACHE = Path("data/cache/finkg_vn_qa")
FALSY = {"0", "false", "no", "n"}


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").split("\n") if x.strip()]


def read_csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def is_skip(v: str | None) -> bool:
    """A non-empty `skip` cell that is not an explicit "no" (0, false, no, n)."""
    s = (v or "").strip().lower()
    return bool(s) and s not in FALSY


def parse_mentions(s: str) -> dict[str, str]:
    """`node id => string` pairs separated by ` ;; `."""
    out: dict[str, str] = {}
    for part in (s or "").split(" ;; "):
        part = part.strip()
        if not part:
            continue
        if " => " not in part:
            raise ValueError(f"anchor_mentions: no ' => ' in {part!r}")
        k, v = part.split(" => ", 1)
        out[k.strip()] = v.strip()
    return out


# ---------------------------------------------------------------- prepare
def _written_row(qrow: dict, crow: dict, kg: qa.KG, require_mentions: bool, errors: list[str], warnings: list[str]) -> dict:
    cid = qrow["cid"]
    question = (crow.get("vi_question") or "").strip()
    if not question:
        errors.append(f"{cid}: empty vi_question")
        return {}
    out = dict(qrow, question=question)
    note = (crow.get("note") or "").strip()
    if note:
        out["note"] = note
    anchors = [a["id"] for a in qrow["anchors"]]
    raw = crow.get("anchor_mentions") or ""
    if not raw.strip():
        if require_mentions:
            errors.append(f"{cid}: empty anchor_mentions")
        return out
    try:
        mentions = parse_mentions(raw)
    except ValueError as e:
        errors.append(f"{cid}: {e}")
        return out
    extra = sorted(set(mentions) - set(anchors))
    missing = [a for a in anchors if a not in mentions]
    if extra:
        errors.append(f"{cid}: anchor_mentions for nodes that are not anchors: {extra}")
    if missing:
        (errors if require_mentions else warnings).append(f"{cid}: no mention for anchors {missing}")
    bad = [k for k, v in mentions.items() if '"' in v or "\n" in v]
    if bad:
        errors.append(f"{cid}: a mention contains a double quote or a newline: {bad}")
    absent = [v for v in mentions.values() if v not in question]
    if absent:
        (errors if require_mentions else warnings).append(f"{cid}: mention not verbatim in the question: {absent}")
    out["anchor_mentions"] = mentions
    if not extra and not missing and not bad:
        out["mention_dsl"] = dsl.to_text(dsl.from_nested(qa.to_tuple(qrow["query"])), kg.rels,
                                         lambda i: mentions[kg.ids[i]])
    return out


def prepare_rows(set_name: str, csv_rows: list[dict], queries: list[dict], kg: qa.KG) -> tuple[list[dict], list[list], list[str]]:
    """Written rows of one set (see module doc of the brief), the per-type table and the warnings. Raises ValueError
    with every problem found."""
    by_cid = {r["cid"]: r for r in csv_rows}
    if len(by_cid) != len(csv_rows):
        raise ValueError("duplicate cid in the CSV")
    unknown = sorted(set(by_cid) - {q["cid"] for q in queries})
    if unknown:
        raise ValueError(f"CSV rows that are not queries of the set: {unknown[:5]}")
    errors: list[str] = []
    warnings: list[str] = []
    rows: list[dict] = []
    table: list[list] = []
    types = [t for t in vn.QTYPES if any(q["type"] == t for q in queries)]
    if set_name in ("fewshot", "dev"):
        for q in queries:
            if q["cid"] not in by_cid:
                errors.append(f"{q['cid']}: not in the CSV")
                continue
            if is_skip(by_cid[q["cid"]].get("skip")):
                warnings.append(f"{q['cid']}: skip mark ignored in {set_name}")
            r = _written_row(q, by_cid[q["cid"]], kg, set_name == "fewshot", errors, warnings)
            if r:
                rows.append(r)
        for t in types:
            table.append([t, sum(1 for r in rows if r["type"] == t)])
    elif set_name == "test":
        for t in types:
            qs = sorted((q for q in queries if q["type"] == t), key=lambda q: q["order"])
            mains = [q for q in qs if q["role"] == "main"]
            spares = [q for q in qs if q["role"] != "main"]
            for q in qs:
                if q["cid"] not in by_cid:
                    errors.append(f"{q['cid']}: not in the CSV")
            if any(q["cid"] not in by_cid for q in qs):
                continue
            spare_iter = iter([s for s in spares if not is_skip(by_cid[s["cid"]].get("skip"))])
            n_skipped = n_replaced = 0
            chosen: list[tuple[dict, str | None]] = []
            for m in mains:
                if not is_skip(by_cid[m["cid"]].get("skip")):
                    chosen.append((m, None))
                    continue
                n_skipped += 1
                s = next(spare_iter, None)
                if s is not None:
                    n_replaced += 1
                    chosen.append((s, m["cid"]))
            for q, replaces in chosen:
                r = _written_row(q, by_cid[q["cid"]], kg, False, errors, warnings)
                if r:
                    if replaces:
                        r["replaces"] = replaces
                    rows.append(r)
            table.append([t, len(chosen), n_skipped, n_replaced])
    else:
        raise ValueError(set_name)
    if errors:
        raise ValueError("\n".join(errors))
    return rows, table, warnings


def cmd_prepare(args) -> int:
    kg = qa.load_kg(args.graph)
    queries = read_jsonl(args.queries or QA_DIR / f"queries_{args.set}.jsonl")
    csv_path = Path(args.csv)
    try:
        rows, table, warnings = prepare_rows(args.set, read_csv(csv_path), queries, kg)
    except ValueError as e:
        print(f"prepare: {args.set} failed:\n{e}", file=sys.stderr)
        return 1
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"))
    meta = {"set": args.set, "csv": csv_path.as_posix(), "csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
            "queries": str(args.queries or QA_DIR / f"queries_{args.set}.jsonl"), "n": len(rows),
            "per_type": {r[0]: r[1] for r in table}, "warnings": warnings, "commit": commit()}
    if args.set == "test":
        meta["skipped_mains"] = {r[0]: r[2] for r in table}
        meta["replaced"] = {r[0]: r[3] for r in table}
    Path(f"{out}.meta.json").write_bytes((json.dumps(meta, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    if args.set == "test":
        print("type  questions  skipped_mains  replaced_by_spare")
        for r in table:
            print(f"{r[0]:<5} {r[1]:>9} {r[2]:>14} {r[3]:>18}")
    else:
        print("type  questions")
        for r in table:
            print(f"{r[0]:<5} {r[1]:>9}")
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    print(f"wrote {out}: {len(rows)} questions", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- run / checkgold
def load_runtime(args):
    kg = qa.load_kg(args.graph)
    linker = VNEntityLinker.from_kg(kg, Path(args.official))
    return kg, linker


def cmd_checkgold(args) -> int:
    kg, linker = load_runtime(args)
    checker = vn.build_checker(kg, linker, Path(args.ontology))
    n_all = n_flag = 0
    for p in args.questions:
        rows = read_jsonl(p)
        flagged = vn.check_gold(rows, checker)
        n_all += len(rows)
        n_flag += len(flagged)
        print(f"{p}: {len(rows)} rows, {len(flagged)} flagged")
        for f in flagged:
            print(f"  {f['cid']} ({f['type']}): {f['kind']}: {f['gold_dsl']}")
    return 1 if n_flag else 0


def cmd_run(args) -> int:
    kg, linker = load_runtime(args)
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
    pipe = vn.Pipeline(kg, linker, shots, pool, args.server, Path(args.cache), checker, grammar)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["cid"] for r in read_jsonl(out)} if out.exists() else set()
    todo = [q for q in qs if q["cid"] not in done]
    print(f"{args.config}: {len(qs)} questions, {len(done)} already in {out.name}", file=sys.stderr)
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
    meta = {"decision": "D93 (ho)-(hq)", "config": args.config, "n": len(rows), "questions": args.questions.as_posix(),
            "questions_sha256": hashlib.sha256(args.questions.read_bytes()).hexdigest(),
            "fewshot_file": args.fewshot.as_posix() if shots or pool else None,
            "fixed_shots": [s["cid"] for s in shots] if args.config in ("main", "fast", "nochecker") else None,
            "kbb_pool": len(pool) if args.config == "kbb" else None, "model_file": MODEL_FILE,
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

    def common(p):
        p.add_argument("--graph", type=Path, default=GRAPH)
        p.add_argument("--official", type=Path, default=OFFICIAL)
        p.add_argument("--ontology", type=Path, default=vn.ONTOLOGY_SPEC)

    p = sub.add_parser("prepare")
    p.add_argument("--set", choices=["fewshot", "dev", "test"], required=True)
    p.add_argument("--csv", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--queries", type=Path, default=None)
    p.add_argument("--graph", type=Path, default=GRAPH)
    p.set_defaults(fn=cmd_prepare)

    p = sub.add_parser("checkgold")
    p.add_argument("--questions", type=Path, nargs="+", required=True)
    common(p)
    p.set_defaults(fn=cmd_checkgold)

    p = sub.add_parser("run")
    p.add_argument("--config", choices=vn.ALL_CONFIGS, required=True)
    p.add_argument("--questions", type=Path, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--server", default="http://127.0.0.1:8080")
    p.add_argument("--limit", type=int, default=None, help="first N questions (code tests only)")
    p.add_argument("--fewshot", type=Path, default=QA_DIR / "fewshot" / "questions.jsonl")
    p.add_argument("--cache", default=str(CACHE))
    p.add_argument("--gold_mentions", action="store_true",
                   help="config gold only: write the gold DSL with the strings of the writer (dev, few-shot rows)")
    common(p)
    p.set_defaults(fn=cmd_run)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
