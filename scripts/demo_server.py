"""Start the web demo (D64). Inside the `finhrm-demo` container (tier 2 needs torch; see scripts/run_demo.sh):

  python scripts/demo_server.py --port 8000 --llm http://host.docker.internal:8080 \
      -c configs/exp/job03a_gnnqe.yaml --dataset FinReflectKGSubLogicalQuery --data_root /workspace/data/finreflectkg_sub \
      --gpus "[0]" --num_rel 34 --valid_split configs/eval/finreflectkg_sub_v1_valid_split.json --qe_ckpt models/b2_finkg/best.pt

`--no_tier2` starts without the neural reasoner (tier 1 + DSL only; runs in the finkg env too).
D75 (15): Vietnamese questions with the frozen main configuration (--data_vi few-shot; --vi_onto_types /
--vi_onto_check when the main configuration uses the ontology); --no_vi for English only.
D91 (x): default = the new version (merged graph M2 + 2 rules, depth-2 grammar and direction fix for English questions;
Vietnamese keeps the D75 parser on the shared merged graph). `--legacy` = the demo before D91, unchanged.
Session 76: a second graph, FinKG-VN (finhrm.demo.engine_vn: the frozen version-2 parser of D93 (jt), tier 1 only, no
prediction tier); the page shows a graph selector. `--no_finkg_vn` starts FinKG only (the demo before session 76).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "scripts", ROOT / "third_party" / "ultra"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from finhrm.demo.engine import DemoEngine, torch_tier2  # noqa: E402
from finhrm.demo.engine_d91 import GRAMMAR_DEPTH, D91Engine  # noqa: E402
from finhrm.queries.checker import DSLChecker, load_families, ranges_from_counts  # noqa: E402
from finhrm.queries.nl2dsl import GLOSSARY  # noqa: E402
from finhrm.queries.ontology_types import SPEC, type_block, type_ranges, type_words  # noqa: E402
from finhrm.demo.kg import DemoKG  # noqa: E402
from finhrm.demo.kg_merged import LEVEL, RULES, MergedDemoKG  # noqa: E402
from finhrm.demo.server import serve  # noqa: E402

TYPES = ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2u", "up"]
TEST_TYPES = TYPES + ["2in", "3in", "inp", "pin"]     # the 13 types of the FinLogicQA test set on FinKG (D91)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kg", default="data/finreflectkg_sub")
    ap.add_argument("--legacy", action="store_true",
                    help="the demo before D91: train + closure of 3 rules (--closure), grammar without depth bound, no direction fix")
    ap.add_argument("--closure", default="results/rq2/valid_phaseB_closure_a.tsv.gz", help="only with --legacy")
    ap.add_argument("--evidence", default="data/finreflectkg_sub/demo/evidence.parquet")
    ap.add_argument("--data", default="data/finlogicqa/en_v1")
    ap.add_argument("--llm", default="http://host.docker.internal:8080")
    ap.add_argument("--cache", default="data/cache/nl2dsl")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no_tier2", action="store_true")
    ap.add_argument("--no_checker", action="store_true", help="D63 parser alone, without the D67 checker loop")
    ap.add_argument("--ranges", default="data/finreflectkg_sub/demo/relation_ranges_train.json")
    ap.add_argument("--data_vi", default="data/finlogicqa/vi_v1")
    ap.add_argument("--no_vi", action="store_true", help="English questions only")
    ap.add_argument("--vi_onto_types", action="store_true", help="D75 (7) h1 in the Vietnamese prompt")
    ap.add_argument("--vi_onto_check", action="store_true", help="D75 (7) h2 in the Vietnamese checker")
    ap.add_argument("--onto_spec", default=str(SPEC))
    ap.add_argument("--onto_fa", default="results/finlogicqa/vi_v1/type_check_train_false_alarms.json")
    ap.add_argument("--no_finkg_vn", action="store_true", help="FinKG only, no FinKG-VN graph selector")
    ap.add_argument("--finkg_vn_examples", default="results/finkg_vn/qa2/test/questions.jsonl")
    ap.add_argument("--examples_en", default="data/finlogicqa/en_v1/questions_d91_test.jsonl",
                    help="English examples of FinKG: the 156 questions of the FinLogicQA test set (D91). When the file "
                         "is missing, or with --legacy, the 270 template questions of --data are shown instead")
    args, rest = ap.parse_known_args()
    logging.basicConfig(format="%(asctime)s %(message)s", datefmt="%H:%M:%S", level=logging.INFO)
    log = logging.getLogger("finhrm.demo")
    if args.legacy:
        kg = DemoKG.load(Path(args.kg), Path(args.closure), Path(args.evidence))
    else:   # D91 (x): merged graph (level M2, axioms of the ontology spec) + closure of two rules
        kg = MergedDemoKG.load_merged(Path(args.kg), Path(args.onto_spec), Path(args.evidence))
    data = Path(args.data)
    fewshot = [json.loads(x) for x in (data / "fewshot.jsonl").read_text(encoding="utf-8").splitlines()]
    qs = [json.loads(x) for x in (data / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    def groups(rows, types=TYPES, key="qid"):
        out = [{"type": t, "items": [{"qid": q[key], "question": q["question"], "gold_dsl": q["gold_dsl"]}
                                     for q in rows if q["type"] == t]} for t in types]
        return [g for g in out if g["items"]]

    test_file = Path(args.examples_en)
    use_test = not args.legacy and test_file.exists()      # session 79: the examples box shows the measured test set
    if use_test:
        qs = [json.loads(x) for x in test_file.read_text(encoding="utf-8").splitlines() if x.strip()]

    examples = {"en": groups(qs, TEST_TYPES, "cid") if use_test else groups(qs), "vi": []}
    tier2 = None if args.no_tier2 else torch_tier2(rest, log)
    checker = None
    if not args.no_checker:
        fam = load_families(Path(args.kg) / "build" / "nodes.tsv")
        ranges = ranges_from_counts(json.loads(Path(args.ranges).read_text(encoding="utf-8")))
        checker = DSLChecker(kg.rels, lambda s: kg.linker.link(s).ent, lambda i: fam.get(kg.id2ent[int(i)], "?"), ranges)
    vi = None
    if not args.no_vi:
        dv = Path(args.data_vi)
        vi_fewshot = [json.loads(x) for x in (dv / "fewshot.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        vi_checker = None
        if not args.no_checker:
            types = words = None
            if args.vi_onto_check:
                skip = frozenset(json.loads(Path(args.onto_fa).read_text(encoding="utf-8"))["skip"])
                types, words = type_ranges(Path(args.onto_spec), skip), type_words(Path(args.onto_spec))
            vi_checker = DSLChecker(kg.rels, lambda s: kg.linker.link(s).ent,
                                    lambda i: fam.get(kg.id2ent[int(i)], "?"), ranges, False, types, words)
        vi = {"fewshot": vi_fewshot, "checker": vi_checker,
              "types": type_block(list(GLOSSARY), Path(args.onto_spec)) if args.vi_onto_types else None}
        vq = [json.loads(x) for x in (dv / "questions_a.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        examples["vi"] = groups(vq)
    engine_cls = DemoEngine if args.legacy else D91Engine
    engine = engine_cls(kg, fewshot, args.llm, Path(args.cache), tier2, checker, vi=vi)
    info = {"entities": len(kg.id2ent), "train_edges": int(sum(1 for _ in kg.ev)) if kg.ev else None,
            "derived_edges": len(kg.derived) // 2, "relations": len(kg.rels.names),
            "tier2": None if tier2 is None else "QueryNBFNet 6 x 64 (GNN-QE style), single pass",
            "examples_en": "test" if use_test else "dev",
            "llm_model": "Qwen3-8B-Q4_K_M.gguf (llama.cpp b12121)", "checker": checker is not None,
            "vietnamese": None if vi is None else {"onto_types": args.vi_onto_types, "onto_check": args.vi_onto_check},
            "version": "legacy"}
    if not args.legacy:
        c = kg.counts()
        info |= {"version": "d91", "merge_level": LEVEL, "rules": list(RULES), "train_edges": c["train_edges"],
                 "mirror_edges": c["mirror_edges"], "rule_edges": c["rule_edges"], "derived_edges": c["rule_edges"],
                 "direction_fix": {"enabled": True, "langs": ["en"]},
                 "grammar_depth": {"value": GRAMMAR_DEPTH, "langs": ["en"]},
                 "vi_note": "vi_parser_d75_on_merged_graph" if vi is not None else None}
    graphs = None
    if not args.no_finkg_vn:
        from finhrm.demo.engine_vn import VNEngine
        from finhrm.queries.finkg_vn_nl2dsl import QTYPES as VN_TYPES

        vn_engine = VNEngine(args.llm)
        vq = [json.loads(x) for x in Path(args.finkg_vn_examples).read_text(encoding="utf-8").splitlines() if x.strip()]
        vn_groups = [{"type": t, "items": [{"qid": q["cid"], "question": q["question"], "gold_dsl": q["gold_dsl"]}
                                           for q in vq if q["type"] == t]} for t in VN_TYPES]
        graphs = {"finkg_vn": {"engine": vn_engine, "info": vn_engine.info(),
                               "examples": {"vi": [g for g in vn_groups if g["items"]], "en": []}}}
        log.info("FinKG-VN: %s", vn_engine.info())
    serve(engine, examples, info, args.host, args.port, graphs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
