"""D79: KB-BINDER(6)-R (Li et al., ACL 2023) on FinReflectKG-sub v1 with the local Qwen3-8B.

Draft -> bind -> execute -> vote, adapted to the FinHRM DSL and the tier-1 graph (train + closure (a)):
  1. exemplars: the 40 pool questions closest to the question by BM25 (Pyserini defaults k1 0.9, b 0.4), most similar
     last; one fixed system line, no relation table, no grammar, no thinking;
  2. 6 drafts (temperature 0.3, top_p 1, seeds 0-5), first non-empty line of each;
  3. each draft is parsed with any relation name; entity strings bind to 1 entity (exact name) or the 3 best rapidfuzz
     WRatio entities; relation names bind to the top 3 of BM25 over the 17 relation names, query = relation tokens +
     question tokens, a real relation name first (D79 note (10)); candidates (Cartesian product) ordered by the sum of ranks, the first 200 executed on tier 1;
  4. a draft contributes its first candidate that compiles to a tree with a non-empty tier-1 answer set; majority vote
     over answer sets, ties -> earlier draft; no contribution -> empty answer.
"""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
import json
import math
import re
import time
from collections import Counter
from pathlib import Path

from rapidfuzz import fuzz, process
from rapidfuzz.utils import default_process

from finhrm.queries import dsl
from finhrm.queries.nl2dsl import answer_text, call

SYSTEM = "Translate each question into a logical form in the same format as the examples. Output only the logical form."
N_SHOTS, N_DRAFTS, TEMPERATURE = 40, 6, 0.3
TOP_ENT, TOP_REL, MAX_CAND = 3, 3, 200
K1, B = 0.9, 0.4
WORD = re.compile(r"\w+")


def tokens(s: str) -> list[str]:
    return WORD.findall(s.lower().replace("_", " "))


class BM25:
    """Okapi BM25 with Lucene idf, as Pyserini's default searcher."""

    def __init__(self, docs: list[list[str]], k1: float = K1, b: float = B):
        self.docs, self.k1, self.b = docs, k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = sum(self.len) / len(docs)
        df = Counter(t for d in docs for t in set(d))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for tf, dl in zip(self.tf, self.len):
            s = 0.0
            for t in query:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg))
            out.append(s)
        return out

    def top(self, query: list[str], k: int) -> list[int]:
        sc = self.scores(query)
        return sorted(range(len(sc)), key=lambda i: (-sc[i], i))[:k]


class _AnyName(set):
    def __contains__(self, item) -> bool:  # the draft may use any relation name
        return True


def parse_draft(text: str) -> dsl.Parsed:
    return dsl._Parser(dsl.tokenize(text), _AnyName()).query()


def first_line(text: str) -> str:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    for ln in text.splitlines():
        ln = ln.strip().strip("`").strip()
        if ln.lower().startswith("logical form:"):
            ln = ln.split(":", 1)[1].strip()
        if ln:
            return ln
    return ""


def atoms(f) -> list[dsl.Atom]:
    return [f] if isinstance(f, dsl.Atom) else [a for i in f.items for a in atoms(i)]


def substitute(f, rel_map: dict[str, str]):
    if isinstance(f, dsl.Atom):
        return dataclasses.replace(f, rel=rel_map[f.rel])
    return dsl.Junction(f.kind, [substitute(i, rel_map) for i in f.items])


class KBBinder:
    def __init__(self, kg, pool: list[dict], server: str, cache: Path, seed_offset: int = 0):
        """`kg`: finhrm.demo.kg.DemoKG; `pool`: dicts with `question` and `gold_dsl` (train only).
        `seed_offset` (D84): drafts use seeds seed_offset .. seed_offset + N_DRAFTS - 1 (0 = the D79 run)."""
        self.kg, self.pool, self.server, self.cache = kg, pool, server, Path(cache)
        self.seed_offset = seed_offset
        self.cache.mkdir(parents=True, exist_ok=True)
        self.q_bm25 = BM25([tokens(p["question"]) for p in pool])
        self.rel_names = list(kg.rels.names)
        self.r_bm25 = BM25([tokens(r) for r in self.rel_names])
        lk = kg.linker
        self.linker = lk

    # ------------------------------------------------------------ 1-2: drafts
    def shots(self, question: str) -> list[dict]:
        idx = self.q_bm25.top(tokens(question), N_SHOTS)
        return [self.pool[i] for i in reversed(idx)]   # most similar last, next to the question

    def messages(self, question: str) -> list[dict]:
        msgs = [{"role": "system", "content": SYSTEM}]
        for s in self.shots(question):
            msgs += [{"role": "user", "content": s["question"] + " /no_think"},
                     {"role": "assistant", "content": s["gold_dsl"]}]
        msgs.append({"role": "user", "content": question + " /no_think"})
        return msgs

    def draft(self, msgs: list[dict], seed: int) -> tuple[str, dict]:
        body = {"messages": msgs, "temperature": TEMPERATURE, "top_p": 1.0, "seed": seed, "max_tokens": 256,
                "chat_template_kwargs": {"enable_thinking": False}}
        key = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        cf = self.cache / f"{key}.json"
        cached = cf.exists()
        if cached:
            resp = json.loads(cf.read_text(encoding="utf-8"))
        else:
            t0 = time.time()
            resp = call(self.server, body)
            resp["_seconds"] = time.time() - t0
            cf.write_bytes(json.dumps(resp, ensure_ascii=False).encode("utf-8"))
        return answer_text(resp), {"key": key, "cached": cached, "seconds": resp.get("_seconds", 0.0)}

    # ------------------------------------------------------------ 3: binding
    def entity_candidates(self, s: str) -> list[tuple[int, float]]:
        lk = self.linker
        q = default_process(s)
        for v in (q, q[4:] if q.startswith("the ") else None):
            if v and v in lk.exact:
                return [(lk.exact[v], 100.0)]
        out, seen = [], set()
        for _, score, k in process.extract(q, lk.fuzzy_names, scorer=fuzz.WRatio, processor=None, limit=50):
            e = lk.ids[lk.fuzzy_idx[k]]
            if e not in seen:
                seen.add(e)
                out.append((e, float(score)))
            if len(out) == TOP_ENT:
                break
        return out

    def relation_candidates(self, rel: str, question: str) -> list[str]:
        """D79 note (10): a draft relation that is a real relation name is rank 0, then the best other BM25 hits."""
        ranked = [self.rel_names[i] for i in self.r_bm25.top(tokens(rel) + tokens(question), len(self.rel_names))]
        if rel in self.rel_names:
            ranked = [rel] + [r for r in ranked if r != rel]
        return ranked[:TOP_REL]

    def candidates(self, p: dsl.Parsed, question: str) -> list[tuple[dict, dict, int]]:
        ats = atoms(p.formula)
        ents = sorted({t[1] for a in ats for t in (a.a, a.b) if t[0] == "ent"})
        rels = sorted({a.rel for a in ats})
        e_opts = [self.entity_candidates(e) for e in ents]
        r_opts = [self.relation_candidates(r, question) for r in rels]
        combos = []
        for n, pick in enumerate(itertools.product(*[range(len(o)) for o in e_opts + r_opts])):
            ep, rp = pick[:len(ents)], pick[len(ents):]
            combos.append((sum(pick), n, {e: e_opts[i][j][0] for i, (e, j) in enumerate(zip(ents, ep))},
                           {r: r_opts[i][j] for i, (r, j) in enumerate(zip(rels, rp))}))
        combos.sort(key=lambda c: (c[0], c[1]))
        return [(e, r, rank) for rank, _, e, r in combos[:MAX_CAND]]

    def bind(self, text: str, question: str) -> dict:
        """First candidate of a draft with a non-empty tier-1 answer set (or the reason there is none)."""
        try:
            p = parse_draft(text)
        except dsl.DSLError as e:
            return {"status": "parse_error", "error": str(e), "executed": 0}
        cands = self.candidates(p, question)
        executed = 0
        for e_map, r_map, rank in cands:
            q2 = dsl.Parsed(p.answer, p.exists, substitute(p.formula, r_map))
            try:
                expr = dsl.compile_query(q2, self.kg.rels, lambda s: e_map[s])
            except (dsl.DSLError, KeyError):
                continue
            executed += 1
            ans = self.kg.tier1(expr).answers
            if len(ans):
                return {"status": "ok", "expr": expr, "dsl": dsl.to_text(expr, self.kg.rels, self.kg.name),
                        "answers": sorted(int(a) for a in ans), "rank_sum": rank, "executed": executed,
                        "n_candidates": len(cands)}
        return {"status": "no_answer", "executed": executed, "n_candidates": len(cands)}

    # ------------------------------------------------------------ 4: vote
    def run(self, question: str) -> dict:
        msgs = self.messages(question)
        drafts, t0 = [], time.time()
        for seed in range(self.seed_offset, self.seed_offset + N_DRAFTS):
            text, info = self.draft(msgs, seed)
            line = first_line(text)
            b = self.bind(line, question)
            b.pop("expr", None)
            drafts.append({"seed": seed, "raw": text, "draft": line, **info, **b})
        votes = Counter(tuple(d["answers"]) for d in drafts if d["status"] == "ok")
        if votes:
            best = max(votes.values())
            win = next(d for d in drafts if d["status"] == "ok" and votes[tuple(d["answers"])] == best)
            pred, answers = win["dsl"], win["answers"]
        else:
            win, pred, answers = None, "", []
        return {"pred_dsl": pred, "answers": answers, "winner_seed": None if win is None else win["seed"],
                "votes": None if win is None else votes[tuple(answers)], "drafts": drafts,
                "shots": [s["qid"] for s in self.shots(question)], "calls": N_DRAFTS,
                "llm_seconds": sum(d["seconds"] for d in drafts), "seconds": time.time() - t0}
