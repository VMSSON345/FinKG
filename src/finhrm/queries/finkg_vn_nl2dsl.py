"""Question -> DSL on FinKG-VN with a local LLM (D93 (ho)-(hq)); the Vietnamese counterpart of the FinKG parser.

Everything that does not depend on the graph is reused by import from the frozen modules: `nl2dsl.build_messages`,
`request_body`, `think_spec`, `call`, `call_think` (the sampling parameters are those functions' own; only the system
message is replaced by `SYSTEM_VI`), `checker.DSLChecker` and `run_loop`, `dsl.gbnf` and the compiler, `kbbinder.KBBinder`.

What is written here because the frozen version is tied to FinKG:
  * `SYSTEM_VI` (10 relations of FinKG-VN) and `GLOSSARY_VN` (meaning of each relation, cut mechanically from it);
  * `VNChecker`: `DSLChecker` whose direction check uses the ranges of the intended ontology (`ontology_ranges`) and the
    eight node families of the QA graph. `checker.check` reads two module globals (`ALL`, the family set, and
    `GLOSSARY`); `VNChecker.check` swaps them for the FinKG-VN ones during the call and restores them afterwards;
  * `QAGraph`: the object `KBBinder` expects (`rels`, `linker`, `tier1`, `name`) on top of the QA graph;
  * `VNKBBinder`: `KBBinder` with the entity candidates of the FinKG-VN linker; the nested form of the executed
    candidate is kept in each draft so that the scorer does not have to link the DSL text again;
  * `Pipeline`: one question under one of the five configurations, with the request cache.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from contextlib import contextmanager
from pathlib import Path

import yaml

from finhrm.queries import checker as checker_mod
from finhrm.queries import dsl, nl2dsl, sampler
from finhrm.queries.checker import DSLChecker, run_loop
from finhrm.queries.finkg_vn_linker import quoted_strings
from finhrm.queries.kbbinder import KBBinder, TOP_ENT

SYSTEM_VI = """Bạn chuyển câu hỏi về một đồ thị tri thức tài chính của các công ty niêm yết Việt Nam (dữ liệu cuối năm 2024) thành một truy vấn logic.

Ngôn ngữ truy vấn:
  ?Y . ∃X, Z : công_thức        Y là biến đáp án; liệt kê mọi biến khác sau ∃ (không có biến khác thì bỏ ∃)
  công thức: các nguyên tử nối bằng ∧ (và), ∨ (hoặc), được dùng ngoặc đơn, ¬ đứng trước một nguyên tử nghĩa là "không"
  nguyên tử: quan_hệ(a, b), trong đó a và b là biến (chữ in hoa) hoặc tên thực thể trong ngoặc kép
Viết tên thực thể đúng như trong câu hỏi.

Các quan hệ, quan_hệ(a, b) nghĩa là (trong ngoặc: loại của a; loại của b):
  subsidiary_of(a, b): a là công ty con của b (công ty; công ty niêm yết)
  associate_of(a, b): a là công ty liên kết hoặc liên doanh của b (công ty; công ty niêm yết)
  controls(a, b): a kiểm soát b, trực tiếp hoặc gián tiếp qua nhiều tầng (công ty niêm yết; công ty)
  in_group(a, b): a thuộc nhóm công ty của b, b là công ty đứng đầu nhóm (công ty; công ty niêm yết)
  chairman_of(a, b): a là chủ tịch hội đồng quản trị của b (người; công ty niêm yết)
  ceo_of(a, b): a là người đứng đầu điều hành (tổng giám đốc hoặc giám đốc) của b (người; công ty niêm yết)
  audited_by(a, b): báo cáo tài chính của a do hãng kiểm toán b kiểm toán (công ty niêm yết; hãng kiểm toán)
  headquartered_in(a, b): trụ sở chính của a ở tỉnh, thành phố b (công ty niêm yết; tỉnh, thành phố)
  listed_on(a, b): a niêm yết trên sàn b (công ty niêm yết; sàn HOSE hoặc HNX)
  in_sector(a, b): a thuộc ngành b (công ty niêm yết; ngành theo chỉ số ngành VNAllshare hoặc nhóm ngành của HNX)

Lưu ý:
- Mỗi điều kiện trong câu hỏi ứng với đúng một nguyên tử; không thêm nguyên tử hay biến mà câu hỏi không nói tới.
- "Công ty liên kết hoặc liên doanh" (hay "liên kết, liên doanh") là một quan hệ duy nhất associate_of; không viết thành hai nguyên tử nối bằng ∨.
- controls(a, b): a là bên kiểm soát, b là bên bị kiểm soát, và đã gồm cả kiểm soát gián tiếp. "Các công ty mà A kiểm soát (trực tiếp hoặc gián tiếp)" là controls("A", X); "các công ty kiểm soát A" là controls(X, "A"). Không thêm subsidiary_of cho ý "gián tiếp".
- in_group(a, b): b là công ty đứng đầu nhóm. "Các công ty thuộc nhóm công ty của A" là in_group(X, "A"); "công ty đứng đầu nhóm mà A thuộc về" là in_group("A", X).

Chỉ trả lời bằng truy vấn."""

RELATIONS = ("subsidiary_of", "associate_of", "controls", "in_group", "chairman_of", "ceo_of", "audited_by",
             "headquartered_in", "listed_on", "in_sector")
MAX_ENTITY_CHARS = 120
QTYPES = ["1p", "2p", "3p", "2i", "3i", "ip", "pi", "2u", "up", "2in", "3in", "inp", "pin"]
VN_FAMILIES = frozenset(("listed", "other_company", "person", "auditor", "province", "exchange", "vnallshare_sector",
                         "hnx_sector"))
ONTOLOGY_SPEC = Path("configs/data/finkg_vn_ontology.yaml")
CONFIGS = {"main": dict(think=True, checker=True), "fast": dict(think=False, checker=True),
           "nochecker": dict(think=True, checker=False)}
ALL_CONFIGS = ("main", "fast", "nochecker", "kbb", "gold")


def relation_glosses(system: str = SYSTEM_VI) -> dict[str, str]:
    """relation -> its meaning, cut from the relation lines of the system message (the parenthesis of types dropped)."""
    out = {m.group(1): m.group(2) for m in re.finditer(r"^  (\w+)\(a, b\): (.*?) \([^()]*;[^()]*\)$", system, re.M)}
    if set(out) != set(RELATIONS):
        raise ValueError(f"relation lines of the system message: {sorted(out)}")
    return out


GLOSSARY_VN = relation_glosses()


def ontology_ranges(spec: Path = ONTOLOGY_SPEC) -> dict[str, tuple[frozenset, frozenset]]:
    """relation -> (H, T): the node families allowed by the intended `domain` / `range` of the ontology file
    (the `company` group expands to `listed` and `other_company`)."""
    y = yaml.safe_load(Path(spec).read_text(encoding="utf-8"))
    groups = y.get("groups", {})

    def fams(entries: list[str]) -> frozenset:
        out: set[str] = set()
        for e in entries:
            out |= set(groups.get(e, [e]))
        bad = out - VN_FAMILIES
        if bad:
            raise ValueError(f"unknown family {sorted(bad)}")
        return frozenset(out)

    ranges = {r: (fams(v["domain"]), fams(v["range"])) for r, v in y["relations"].items() if r in RELATIONS}
    missing = set(RELATIONS) - set(ranges)
    if missing:
        raise ValueError(f"no ontology range for {sorted(missing)}")
    return ranges


@contextmanager
def _vn_checker_globals():
    old = (checker_mod.ALL, checker_mod.GLOSSARY)
    checker_mod.ALL, checker_mod.GLOSSARY = VN_FAMILIES, GLOSSARY_VN
    try:
        yield
    finally:
        checker_mod.ALL, checker_mod.GLOSSARY = old


# Kind check (D93 (hp) "chiều/kiểu", added in dev round 1, D93 (ic)). The frozen direction check only fires when
# swapping the two arguments would fit; this one fires whenever the source of a projection cannot be of the kind the
# relation needs (e.g. a sector where a parent company is expected), or a variable is forced to be two kinds at once.
KIND_WORDS = {"listed": "a listed company", "other_company": "a company", "person": "a person",
              "auditor": "an audit firm", "province": "a province or city", "exchange": "an exchange (HOSE or HNX)",
              "vnallshare_sector": "a sector", "hnx_sector": "a sector"}
KIND_MESSAGE = ("The relation {rel} is used with the wrong kind of argument: {rel}(a, b) needs a to be {dom} and b "
                "to be {rng}, but here {side} is {found}. Write the corrected query.")
CLASH_MESSAGE = ("A variable of your query is required to be two different kinds of thing at once ({kinds}). "
                 "Write the corrected query.")


def kind_words(fams) -> str:
    return " or ".join(dict.fromkeys(KIND_WORDS[f] for f in sorted(fams)))


def kind_flags(expr: tuple, fam_of, ranges: dict, rels: dsl.Relations) -> list[str]:
    """Messages for every projection whose source cannot have the kind the relation needs, and for every
    intersection whose positive branches share no kind; in postfix order. Empty for a well-typed query."""
    out: list[str] = []

    def go(x: tuple) -> frozenset:
        k = x[0]
        if k == "e":
            return frozenset({fam_of(x[1])})
        if k == "p":
            src = go(x[2])
            base, plus = rels.split(x[1])
            h, t = ranges[base]
            need, res = (h, t) if plus else (t, h)
            if not (src & need):
                out.append(KIND_MESSAGE.format(rel=base, dom=kind_words(h), rng=kind_words(t),
                                               side="a" if plus else "b", found=kind_words(src)))
            return res
        if k == "n":
            go(x[1])
            return VN_FAMILIES
        kids = [go(c) for c in x[1]]
        if k == "i":
            pos = [f for c, f in zip(x[1], kids) if c[0] != "n"]
            inter = frozenset.intersection(*pos) if pos else VN_FAMILIES
            if not inter:
                out.append(CLASH_MESSAGE.format(kinds="; ".join(kind_words(f) for f in pos)))
            return inter or VN_FAMILIES
        return frozenset().union(*kids)

    go(expr)
    return out


class VNChecker(DSLChecker):
    """`DSLChecker` with the family set and relation glosses of FinKG-VN (see the module doc), followed by the kind
    check above when `kind_check` is on (error kind "type")."""

    kind_check = True

    def check(self, text: str):
        with _vn_checker_globals():
            res = super().check(text)
        if res.ok and self.kind_check:
            flags = kind_flags(res.expr, self.fam_of, self.ranges, self.rels)
            if flags:
                return checker_mod.CheckResult(False, True, "type", flags[0], res.expr)
        return res


def build_checker(kg, linker, spec: Path = ONTOLOGY_SPEC) -> VNChecker:
    return VNChecker(kg.rels, lambda s: linker.link(s).ent, lambda i: kg.family[i], ontology_ranges(spec))


def check_gold(rows: list[dict], checker: DSLChecker) -> list[dict]:
    """Rows whose gold DSL (node names) the checker flags; the loop is never allowed to see a flag on a gold query."""
    flagged = []
    for r in rows:
        res = checker.check(r["gold_dsl"])
        if not res.ok:
            flagged.append({"cid": r["cid"], "type": r["type"], "kind": res.kind, "message": res.message,
                            "gold_dsl": r["gold_dsl"]})
    return flagged


# ---------------------------------------------------------------- requests (frozen builders, Vietnamese system message)
def _with_system(msgs: list[dict]) -> list[dict]:
    assert msgs[0]["role"] == "system"
    return [{"role": "system", "content": SYSTEM_VI}] + msgs[1:]


def build_messages(shots: list[dict], q: str, history: list[tuple[str, str]] = (), no_think: bool = True) -> list[dict]:
    return _with_system(nl2dsl.build_messages(shots, q, history, no_think=no_think))


def request_body(shots: list[dict], q: str, grammar: str | None, history: list[tuple[str, str]] = ()) -> dict:
    body = nl2dsl.request_body(shots, q, grammar, history)
    body["messages"] = _with_system(body["messages"])
    return body


def think_spec(shots: list[dict], q: str, grammar: str | None, history: list[tuple[str, str]] = ()) -> dict:
    spec = nl2dsl.think_spec(shots, q, grammar, history)
    spec["messages"] = _with_system(spec["messages"])
    return spec


def fixed_shots(fewshot: list[dict]) -> list[dict]:
    """One example per type, the row with the smallest `order`, in the order of QTYPES (types absent from the file are
    skipped). Question = the written question; DSL = the gold DSL with the strings the writer used (`mention_dsl`)."""
    out = []
    for t in QTYPES:
        rows = [r for r in fewshot if r["type"] == t]
        if not rows:
            continue
        r = min(rows, key=lambda x: x["order"])
        if not r.get("mention_dsl"):
            raise ValueError(f"{r['cid']}: no mention_dsl")
        out.append({"cid": r["cid"], "type": t, "question": r["question"], "gold_dsl": r["mention_dsl"]})
    return out


def kbb_pool(fewshot: list[dict]) -> list[dict]:
    """KB-BINDER pool = every written example (question, DSL with the strings of the question)."""
    pool = []
    for r in fewshot:
        if not r.get("mention_dsl"):
            raise ValueError(f"{r['cid']}: no mention_dsl")
        pool.append({"qid": r["cid"], "type": r["type"], "question": r["question"], "gold_dsl": r["mention_dsl"]})
    return pool


# ---------------------------------------------------------------- KB-BINDER on the QA graph
class QAGraph:
    """What `KBBinder` needs from a graph: `rels`, `linker`, `tier1(expr).answers`, `name(i)`."""

    def __init__(self, kg, linker):
        self.kg, self.rels, self.linker = kg, kg.rels, linker

    def name(self, i: int) -> str:
        return self.kg.rows[i]["name"]

    def answers(self, expr: tuple):
        return sampler.execute(dsl.to_nested(expr), self.kg.graph)

    def tier1(self, expr: tuple):
        class _R:
            pass

        r = _R()
        r.answers = self.answers(expr)
        return r


class VNKBBinder(KBBinder):
    def entity_candidates(self, s: str) -> list[tuple[int, float]]:
        return [(c.ent, c.score) for c in self.linker.candidates(s, TOP_ENT)]

    def bind(self, text: str, question: str) -> dict:
        b = super().bind(text, question)
        if b.get("status") == "ok":
            b["nested"] = json.loads(json.dumps(dsl.to_nested(b["expr"])))
        return b


# ---------------------------------------------------------------- one question under one configuration
class Pipeline:
    def __init__(self, kg, linker, shots: list[dict], pool: list[dict], server: str, cache: Path, checker: DSLChecker,
                 grammar: str, call=None, call_think=None):
        self.kg, self.linker, self.shots, self.server, self.checker, self.grammar = kg, linker, shots, server, checker, grammar
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self._call, self._call_think = call, call_think
        self.calls = self.hits = 0
        self.kbb = VNKBBinder(QAGraph(kg, linker), pool, server, self.cache) if pool else None

    # -- model calls (cached by the hash of the request body, as scripts/nl2dsl_run.py)
    def ask(self, question: str, history: list[tuple[str, str]], think: bool) -> tuple[str, dict]:
        body = think_spec(self.shots, question, self.grammar, history) if think \
            else request_body(self.shots, question, self.grammar, history)
        key = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        cf = self.cache / f"{key}.json"
        self.calls += 1
        if cf.exists():
            resp = json.loads(cf.read_text(encoding="utf-8"))
            self.hits += 1
        else:
            t0 = time.time()
            fn = (self._call_think or nl2dsl.call_think) if think else (self._call or nl2dsl.call)
            resp = fn(self.server, body)
            resp["_seconds"] = time.time() - t0
            cf.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
        resp["_key"] = key
        return nl2dsl.answer_text(resp), resp

    def entities(self, text: str) -> dict:
        out = {}
        for s in quoted_strings(text):
            if s not in out:
                lk = self.linker.link(s)
                out[s] = {"node": self.kg.ids[lk.ent], "score": round(lk.score, 2), "kind": lk.kind}
        return out

    @staticmethod
    def _attempt(a) -> dict:
        u = a.resp.get("usage", {})
        return {"dsl": a.dsl, "ok": a.result.ok, "compiled": a.result.compiled, "kind": a.result.kind,
                "message": a.result.message, "seconds": a.resp.get("_seconds"), "tokens": u.get("completion_tokens"),
                "think_tokens": u.get("think_tokens"), "cache": a.resp.get("_key")}

    def run_question(self, config: str, row: dict, gold_mentions: bool = False) -> dict:
        base = {"cid": row["cid"], "type": row["type"], "question": row.get("question", ""), "config": config}
        if config == "gold":
            text = row["mention_dsl"] if gold_mentions else row["gold_dsl"]
            return {**base, "pred_dsl": text, "n_calls": 0, "seconds": 0.0, "tokens": 0, "think_tokens": 0,
                    "attempts": [], "entities": self.entities(text)}
        if config == "kbb":
            if self.kbb is None:
                raise ValueError("kbb needs a pool")
            res = self.kbb.run(row["question"])
            win = next((d for d in res["drafts"] if d["seed"] == res["winner_seed"]), None)
            nested = win.get("nested") if win else None
            drafts = [{"seed": d["seed"], "raw": d["raw"], "draft": d["draft"], "status": d["status"],
                       "executed": d.get("executed"), "n_candidates": d.get("n_candidates"), "dsl": d.get("dsl"),
                       "rank_sum": d.get("rank_sum"), "n_answers": len(d["answers"]) if "answers" in d else None,
                       "nested": d.get("nested"), "cached": d["cached"], "seconds": d["seconds"]} for d in res["drafts"]]
            return {**base, "pred_dsl": res["pred_dsl"], "pred_nested": nested, "answers": res["answers"],
                    "winner_seed": res["winner_seed"], "votes": res["votes"], "drafts": drafts,
                    "n_executed": sum(d["executed"] or 0 for d in res["drafts"]), "n_calls": res["calls"],
                    "seconds": res["llm_seconds"], "wall_seconds": res["seconds"],
                    "shots": res["shots"]}
        spec = CONFIGS[config]
        think = spec["think"]
        if spec["checker"]:
            attempts, k = run_loop(lambda h: self.ask(row["question"], h, think), self.checker, 2)
            chosen = attempts[k]
            att = [self._attempt(a) for a in attempts]
        else:
            text, resp = self.ask(row["question"], [], think)
            u = resp.get("usage", {})
            attempts, k, chosen = None, 0, None
            att = [{"dsl": text, "ok": None, "compiled": None, "kind": None, "message": None,
                    "seconds": resp.get("_seconds"), "tokens": u.get("completion_tokens"),
                    "think_tokens": u.get("think_tokens"), "cache": resp.get("_key")}]
        pred = chosen.dsl if chosen is not None else att[0]["dsl"]
        return {**base, "pred_dsl": pred, "chosen": k, "n_calls": len(att),
                "seconds": sum(a["seconds"] or 0.0 for a in att), "tokens": sum(a["tokens"] or 0 for a in att),
                "think_tokens": sum(a["think_tokens"] or 0 for a in att), "attempts": att,
                "entities": self.entities(pred)}
