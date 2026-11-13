"""LLM baselines of D66 on FinReflectKG-sub v1, with the same llama-server, model and decoding as the parser (D63):
(i) Qwen closed-book and (ii) Qwen exploring the KG in the manner of Think-on-Graph (Sun et al., ICLR 2024).

Think-on-Graph, as in the paper's code (relation_search_prune -> entity_search -> entity_score -> entity_prune ->
reasoning), translated to the 17 relations of v1:
  - topic entities: the LLM lists the entities named in the question (at most 4); those written verbatim in the
    question are kept (all of them if none is) and each is linked with the D63 linker;
  - per depth (at most 3), for every entity of the beam: its oriented relations on train + closure(a), minus the
    relation it was reached by, read backwards; the LLM keeps 3 with scores (no call when 3 or fewer: equal scores);
  - for every kept (entity, relation): the neighbours; when there are 20 or more, 5 are drawn at random (ToG's
    num_retain_entity = 5, seeded by question, entity and relation); the LLM scores them (no call for one);
    candidate score = entity score x relation score x score of the source entity;
  - the 3 best candidates form the next beam (width 3); the LLM then says whether the triples collected so far
    suffice (Yes / No); Yes stops the search;
  - the LLM answers from the collected triples with at most 10 entity names; a name equal to the label of an
    entity in the triples maps to it, any other name goes through the D63 linker.
At most 40 LLM calls per question (the final answer is always made). Outputs are constrained by GBNF so that
every reply parses (ToG parses free text with regular expressions); the in-context example of each prompt is built
from a train few-shot question (D66 (2)); greedy, thinking off; responses cached by request hash.
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from finhrm.queries.nl2dsl import GLOSSARY, answer_text, call

WIDTH, DEPTH, MAX_CALLS = 3, 3, 40
RETAIN_IF_MANY, MANY = 5, 20
MAX_ANSWERS = 10

GLOSS = "\n".join(f"  {r}(a, b): {d}" for r, d in GLOSSARY.items())
SYSTEM_TOG = ("You answer questions by exploring a financial knowledge graph extracted from 10-K filings.\n"
              "A triple (a, relation, b) means relation(a, b):\n" + GLOSS)
SYSTEM_CB = "You answer questions about companies and the economy from your own knowledge."

P_TOPIC = ("List the named entities (companies, places, authorities, products, events, sectors, markets) that the "
           "question mentions, one per line, written exactly as in the question; write only the names.\nQ: {q}")
P_REL = ("Please retrieve {k} relations that contribute to the question and rate their contribution on a scale from 0 "
         "to 1 (the sum of the scores of {k} relations is 1). A relation r means (topic entity, r, other entity); "
         "r (reverse) means (other entity, r, topic entity).\nQ: {q}\nTopic Entity: {e}\nRelations: {rels}")
P_ENT = ("Please score the entities' contribution to the question on a scale from 0 to 1 (the sum of the scores of "
         "all entities is 1).\nQ: {q}\nRelation: {r}\nEntities: {ents}")
P_EVAL = ("Given a question and the associated retrieved knowledge graph triplets (entity, relation, entity), you are "
          "asked to answer whether it's sufficient for you to answer the question with these triplets and your "
          "knowledge (Yes or No).\nQ: {q}\nKnowledge Triplets: {triples}")
P_ANS = ("Given a question and the associated retrieved knowledge graph triplets (entity, relation, entity), you are "
         "asked to answer the question with these triplets and your knowledge. Give at most 10 answer entities, one "
         "per line, written as in the triplets; write only the names, or None if you cannot answer.\nQ: {q}\n"
         "Knowledge Triplets: {triples}")
P_CB = ("{q}\nAnswer with at most 10 entity names, one per line; write only the names, or None if you cannot answer.")

G_LINES = 'root ::= line{{1,{n}}}\nline ::= [^\\n<]{{1,60}} "\\n"\n'
G_YESNO = 'root ::= "Yes" | "No"\n'
G_SCORE = 'score ::= "0." [0-9] [0-9]? | "1.0"\n'


def g_relations(labels: list[str], k: int) -> str:
    alt = " | ".join(json.dumps(x) for x in labels)
    return f'root ::= item{{{k}}}\nitem ::= rel " (Score: " score ")\\n"\nrel ::= {alt}\n' + G_SCORE


def g_scores(k: int) -> str:
    return f'root ::= "Score: " score (", " score){{{k - 1}}}\n' + G_SCORE


def parse_lines(text: str) -> list[str]:
    """Names, one per line; a line starting with None ends the list."""
    out = []
    for ln in text.splitlines():
        s = ln.strip().lstrip("-*0123456789.) ").strip().strip('"').strip()
        if s.lower().startswith("none"):
            break
        if s and s.lower() not in ("n/a", "unknown") and s not in out:
            out.append(s)
    return out


def topic_names(text: str, question: str) -> list[str]:
    """Topic entities listed by the LLM that occur verbatim (case-insensitive) in the question; all if none does."""
    names = parse_lines(text)[:4]
    inq = [nm for nm in names if nm.lower() in question.lower()]
    return inq or names


def parse_relations(text: str) -> list[tuple[str, float]]:
    best: dict[str, float] = {}
    for ln in text.splitlines():
        if " (Score: " not in ln:
            continue
        lab, sc = ln.rsplit(" (Score: ", 1)
        v = float(sc.rstrip(")"))
        best[lab] = max(best.get(lab, 0.0), v)
    return sorted(best.items(), key=lambda x: -x[1])


def parse_scores(text: str) -> list[float]:
    return [float(x) for x in text.split(":", 1)[1].split(",")]


class LLM:
    """Chat call through llama-server with a hash-keyed response cache (same decoding as finhrm.queries.nl2dsl)."""

    def __init__(self, server: str, cache: Path, max_tokens: int = 256):
        self.server, self.cache, self.max_tokens = server, Path(cache), max_tokens
        self.cache.mkdir(parents=True, exist_ok=True)

    def body(self, messages: list[dict], grammar: str) -> dict:
        return {"messages": messages, "temperature": 0.0, "top_k": 1, "seed": 0, "max_tokens": self.max_tokens,
                "chat_template_kwargs": {"enable_thinking": False}, "grammar": grammar}

    def __call__(self, messages: list[dict], grammar: str) -> tuple[str, dict]:
        body = self.body(messages, grammar)
        key = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        cf = self.cache / f"{key}.json"
        if cf.exists():
            resp = json.loads(cf.read_text(encoding="utf-8"))
            cached = True
        else:
            t0 = time.time()
            resp = call(self.server, body)
            resp["_seconds"] = time.time() - t0
            cf.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
            cached = False
        return answer_text(resp), {"key": key, "cached": cached, "seconds": resp.get("_seconds", 0.0),
                                   "tokens": resp.get("usage", {}).get("completion_tokens")}


def chat(system: str, demos: list[tuple[str, str]] | None, user: str) -> list[dict]:
    msgs = [{"role": "system", "content": system}]
    for d_user, d_assistant in demos or []:
        msgs += [{"role": "user", "content": d_user + " /no_think"}, {"role": "assistant", "content": d_assistant}]
    msgs.append({"role": "user", "content": user + " /no_think"})
    return msgs


# ---------------------------------------------------------------- closed-book
def closed_book(llm: LLM, question: str, link) -> dict:
    text, info = llm(chat(SYSTEM_CB, None, P_CB.format(q=question)), G_LINES.format(n=MAX_ANSWERS))
    names = parse_lines(text)[:MAX_ANSWERS]
    ids = []
    for nm in names:
        i = int(link(nm))
        if i not in ids:
            ids.append(i)
    return {"answers": ids, "names": names, "raw": text, "calls": 1, "seconds": info["seconds"],
            "llm": [info]}


# ---------------------------------------------------------------- Think-on-Graph
@dataclass
class Path_:
    ent: int
    score: float
    triples: list = field(default_factory=list)     # (src, rid, dst) steps
    came_by: int | None = None                      # rid used to reach ent


class ToG:
    def __init__(self, graph, rels, name, family, link, llm: LLM, demos: dict):
        """graph: finhrm.queries.sampler.Graph (train + closure(a), both directions); rels: dsl.Relations;
        name(i) / family(i): entity label / family; link(str) -> id; demos: in-context examples per prompt."""
        self.g, self.rels, self.name, self.family, self.link, self.llm, self.demos = graph, rels, name, family, link, llm, demos

    # labels
    def rel_label(self, rid: int) -> str:
        base, plus = self.rels.split(rid)
        return base if plus else f"{base} (reverse)"

    def triple_text(self, src: int, rid: int, dst: int) -> str:
        base, plus = self.rels.split(rid)
        h, t = (src, dst) if plus else (dst, src)
        return f"{self.name(h)}, {base}, {self.name(t)}"

    def labels(self, ids: list[int]) -> list[str]:
        raw = [self.name(i) for i in ids]
        dup = {x for x in raw if raw.count(x) > 1}
        return [f"{x} [{self.family(i)}]" if x in dup else x for x, i in zip(raw, ids)]

    def relations_of(self, e: int, exclude: int | None) -> list[int]:
        n = self.g.n
        out = []
        for rid in range(self.g.n_rel):
            row = rid * n + e
            if self.g.out_ptr[row + 1] > self.g.out_ptr[row] and rid != exclude:
                out.append(rid)
        return out

    def run(self, qid: str, question: str) -> dict:
        log: list[dict] = []
        calls = 0
        secs = 0.0

        def ask(kind: str, msgs: list[dict], grammar: str) -> str:
            nonlocal calls, secs
            text, info = self.llm(msgs, grammar)
            calls += 1
            secs += info["seconds"] or 0.0
            log.append({"kind": kind, "out": text, **info})
            return text

        # topic entities
        text = ask("topic", chat(SYSTEM_TOG, self.demos["topic"], P_TOPIC.format(q=question)), G_LINES.format(n=4))
        topic: list[int] = []
        for nm in topic_names(text, question):
            i = int(self.link(nm))
            if i not in topic:
                topic.append(i)
        beam = [Path_(e, 1.0) for e in topic]
        collected: list[tuple[int, int, int]] = []
        stop = "depth"
        for depth in range(1, DEPTH + 1):
            cands: list[tuple[Path_, int, float]] = []
            for p in beam:
                rels = self.relations_of(p.ent, None if p.came_by is None else p.came_by ^ 1)
                if not rels:
                    continue
                if len(rels) <= WIDTH:
                    cands += [(p, r, p.score / len(rels)) for r in rels]
                    continue
                if calls >= MAX_CALLS - 1:
                    stop = "calls"
                    break
                labs = [self.rel_label(r) for r in rels]
                lab2rid = dict(zip(labs, rels))
                user = P_REL.format(k=WIDTH, q=question, e=self.name(p.ent), rels="; ".join(labs))
                out = ask("relations", chat(SYSTEM_TOG, self.demos["relations"], user), g_relations(labs, WIDTH))
                cands += [(p, lab2rid[lab], p.score * s) for lab, s in parse_relations(out)]
            if stop == "calls":
                break
            nxt: dict[int, Path_] = {}
            for p, rid, sc in cands:
                tails = self.g.project(np.array([p.ent]), rid).tolist()
                if not tails:
                    continue
                if len(tails) >= MANY:
                    rng = random.Random(f"{qid}|{p.ent}|{rid}")
                    tails = sorted(rng.sample(tails, RETAIN_IF_MANY))
                if len(tails) == 1:
                    scores = [1.0]
                else:
                    if calls >= MAX_CALLS - 1:
                        stop = "calls"
                        break
                    labs = self.labels(tails)
                    user = P_ENT.format(q=question, r=self.rel_label(rid) + f" (from {self.name(p.ent)})",
                                        ents="; ".join(labs))
                    out = ask("entities", chat(SYSTEM_TOG, self.demos["entities"], user), g_scores(len(tails)))
                    scores = parse_scores(out)
                for t, s in zip(tails, scores):
                    path = Path_(t, sc * s, p.triples + [(p.ent, rid, t)], rid)
                    if t not in nxt or nxt[t].score < path.score:
                        nxt[t] = path
            ranked = sorted(nxt.values(), key=lambda x: -x.score)[:WIDTH]
            if not ranked:
                stop = "no_candidates"
                break
            beam = ranked
            for p in beam:
                for tr in p.triples:
                    if tr not in collected:
                        collected.append(tr)
            if stop == "calls" or calls >= MAX_CALLS - 1:
                stop = "calls"
                break
            triples = "\n".join(self.triple_text(*tr) for tr in collected)
            out = ask("evaluate", chat(SYSTEM_TOG, self.demos["evaluate"], P_EVAL.format(q=question, triples=triples)),
                      G_YESNO)
            if out.strip() == "Yes":
                stop = "sufficient"
                break
        triples = "\n".join(self.triple_text(*tr) for tr in collected) or "(none)"
        text = ask("answer", chat(SYSTEM_TOG, self.demos["answer"], P_ANS.format(q=question, triples=triples)),
                   G_LINES.format(n=MAX_ANSWERS))
        names = []
        for nm in parse_lines(text):                       # "X, involved_in, Y" copied from a triple -> "X"
            for r in GLOSSARY:
                nm = nm.split(f", {r}")[0].strip()
            if nm and nm not in names:
                names.append(nm)
        names = names[:MAX_ANSWERS]
        seen = {}
        for tr in collected:
            for i in (tr[0], tr[2]):
                seen.setdefault(self.name(i).lower(), i)
        ids = []
        for nm in names:
            i = seen.get(nm.lower())
            if i is None:
                i = int(self.link(nm))
            if i not in ids:
                ids.append(int(i))
        return {"answers": ids, "names": names, "topic": topic, "triples": [list(map(int, t)) for t in collected],
                "stop": stop, "calls": calls, "seconds": secs, "llm": log}


# ---------------------------------------------------------------- in-context examples from a train question
def build_demos(graph, rels, name, family, question: str, anchor: int, chain: list[int]) -> dict:
    """In-context examples (D66 (2): from train only) for one train few-shot question whose gold query is the chain
    anchor -chain[0]-> ... -chain[-1]-> Y, built deterministically on the train graph; the same examples serve every
    question. Topic: the anchor. Relations (first hop): chain[0] scored 0.8, the first two other relations of the
    anchor (sorted) 0.1 each. Entities (first hop): the anchor's neighbours through chain[0] (5 drawn at random if 20
    or more, as in the search, keeping one that completes the chain), equal scores for those that complete it.
    Evaluate: No after the first hop, Yes after the last. Answer: the end points of up to 3 grounded paths."""
    tog = ToG(graph, rels, name, family, lambda s: 0, None, {})
    q = question
    nl = "\n"

    def paths_from(x: int, rest: list[int]) -> list[list[tuple[int, int, int]]]:
        if not rest:
            return [[]]
        out = []
        for y in graph.project(np.array([x]), rest[0]).tolist():
            if y == anchor:
                continue
            for tail in paths_from(y, rest[1:]):
                out.append([(x, rest[0], y)] + tail)
                if len(out) >= 50:
                    return out
        return out

    demos = {"topic": [(P_TOPIC.format(q=q), name(anchor) + nl)]}
    labs = [tog.rel_label(r) for r in tog.relations_of(anchor, None)]
    others = [lab for lab in sorted(labs) if lab != tog.rel_label(chain[0])][:2]
    if len(others) < 2:
        raise ValueError("the demo anchor needs more than 3 relations")
    demos["relations"] = [(P_REL.format(k=WIDTH, q=q, e=name(anchor), rels="; ".join(labs)),
                           "".join(f"{lab} (Score: {sc}){nl}" for lab, sc in
                                   zip([tog.rel_label(chain[0])] + others, ["0.8", "0.1", "0.1"])))]
    tails = graph.project(np.array([anchor]), chain[0]).tolist()
    cont = [t for t in tails if paths_from(t, chain[1:])]
    if not cont:
        raise ValueError("no grounded path for the demo")
    if len(tails) >= MANY:
        rng = random.Random("demo")
        tails = sorted(set(rng.sample(tails, RETAIN_IF_MANY - 1)) | {cont[0]})
    useful = [t for t in tails if t in cont]
    sc = [round(1.0 / len(useful), 1) if t in useful else 0.0 for t in tails]
    demos["entities"] = [(P_ENT.format(q=q, r=tog.rel_label(chain[0]) + f" (from {name(anchor)})",
                                       ents="; ".join(tog.labels(tails))),
                          "Score: " + ", ".join(f"{v:.1f}" for v in sc))]
    paths, ends = [], set()
    for x in useful:
        for tail in paths_from(x, chain[1:]):
            y = tail[-1][2] if tail else x
            if y not in ends:
                ends.add(y)
                paths.append([(anchor, chain[0], x)] + tail)
            if len(paths) == WIDTH:
                break
        if len(paths) == WIDTH:
            break
    hop1 = nl.join(dict.fromkeys(tog.triple_text(*p[0]) for p in paths))
    full = nl.join(dict.fromkeys(tog.triple_text(*tr) for p in paths for tr in p))
    demos["evaluate"] = [(P_EVAL.format(q=q, triples=hop1), "No"), (P_EVAL.format(q=q, triples=full), "Yes")]
    demos["answer"] = [(P_ANS.format(q=q, triples=full), "".join(name(p[-1][2]) + nl for p in paths))]
    return demos
