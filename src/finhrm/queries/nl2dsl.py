"""Question -> DSL with a local LLM behind llama.cpp `llama-server` (D63 (2)); shared by scripts/nl2dsl_run.py
(measurement) and the demo (D64), so both send byte-identical requests.

One fixed prompt: a description of the DSL and the 17 relations, then the few-shot pairs as chat turns, then the
question; greedy, thinking off, max 256 tokens, GBNF of `finhrm.queries.dsl.gbnf`. The D67 checker loop
(`finhrm.queries.checker`) appends (previous answer, error message) turns; without them the request is the D63 one.
D70: the few-shot list may end with retrieved pool examples (`finhrm.queries.retrieval`); with none it is the D63
request byte for byte. `think_spec` / `call_think`: the D70 (6) thinking rows (two `/completion` calls, GBNF on the
second one only).
D75: `lang="vi"` swaps the entity-name line of SYSTEM for VI_NAME_LINE (Vietnamese questions, English KG names);
`types` (D75 (7) h1, `ontology_types.type_block`) is appended after the glossary. With the defaults every request is
the English one byte for byte.
"""

from __future__ import annotations

import json
import urllib.request

GLOSSARY = {
    "acquires": "a acquires (or acquired) b",
    "announces": "a announces b (a product, result, plan or event)",
    "causes_shortage_of": "a causes a shortage of b",
    "competes_with": "a competes with b",
    "depends_on": "a depends on b",
    "has_stake_in": "a has an ownership stake in b",
    "impacted_by": "a is impacted by b",
    "impacts": "a impacts b",
    "invests_in": "a invests in b",
    "involved_in": "a is involved in b (an event, transaction or proceeding)",
    "member_of": "a is a member of b",
    "operates_in": "a operates in b (a place, market or sector)",
    "partners_with": "a partners with b",
    "produces": "a produces b",
    "regulates": "a regulates b",
    "subject_to": "a is subject to b (a regulation or authority)",
    "supplies": "a supplies b",
}

SYSTEM = """You translate questions about a financial knowledge graph into a logical query.

Query language:
  ?Y . ∃X, Z : formula          Y is the answer variable; list every other variable after ∃ (omit ∃ if none)
  formula: atoms joined by ∧ (and) and ∨ (or), parentheses allowed, ¬ before an atom for "not"
  atom: relation(a, b) where a and b are variables (capital letters) or entity names in double quotes
Write entity names exactly as they appear in the question.

Relations, relation(a, b) means:
{glossary}

Answer with the query only."""


EN_NAME_LINE = "Write entity names exactly as they appear in the question."
VI_NAME_LINE = ('The question may be in Vietnamese. Write entity names in English as they would appear in a knowledge '
                'graph built from 10-K filings (e.g. "Trung Quốc" → "China"); keep company names, tickers and '
                'abbreviations as written.')


def system_text(lang: str = "en", types: str | None = None) -> str:
    gl = "\n".join(f"  {r}(a, b): {d}" for r, d in GLOSSARY.items())
    s = SYSTEM.format(glossary=gl if types is None else gl + "\n\n" + types)
    if lang == "vi":
        assert s.count(EN_NAME_LINE) == 1
        s = s.replace(EN_NAME_LINE, VI_NAME_LINE)
    elif lang != "en":
        raise ValueError(lang)
    return s


def build_messages(fewshot: list[dict], q: str, history: list[tuple[str, str]] = (),
                   no_think: bool = True, lang: str = "en", types: str | None = None) -> list[dict]:
    """`history`: (previous answer, checker message) turns of the D67 checker loop, appended after the question.
    `no_think=False` (D70 (6) thinking rows) drops the ` /no_think` soft switch from the user turns.
    `lang`, `types`: D75 (see module doc)."""
    tag = " /no_think" if no_think else ""
    msgs = [{"role": "system", "content": system_text(lang, types)}]
    for s in fewshot:
        msgs += [{"role": "user", "content": s["question"]}, {"role": "assistant", "content": s["gold_dsl"]}]
    msgs.append({"role": "user", "content": q + tag})
    for prev, err in history:
        msgs += [{"role": "assistant", "content": prev}, {"role": "user", "content": err + tag}]
    return msgs


def request_body(fewshot: list[dict], q: str, grammar: str | None, history: list[tuple[str, str]] = (),
                 lang: str = "en", types: str | None = None) -> dict:
    body = {"messages": build_messages(fewshot, q, history, lang=lang, types=types), "temperature": 0.0, "top_k": 1, "seed": 0,
            "max_tokens": 256, "chat_template_kwargs": {"enable_thinking": False}}
    if grammar is not None:
        body["grammar"] = grammar
    return body


def call(server: str, body: dict, timeout: float = 300.0) -> dict:
    req = urllib.request.Request(server.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def answer_text(resp: dict) -> str:
    return resp["choices"][0]["message"]["content"].strip()


# ---------------------------------------------------------------- D70 (6): thinking rows
THINK_SAMPLING = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "seed": 0}
THINK_BUDGET = 2048


def think_spec(fewshot: list[dict], q: str, grammar: str | None, history: list[tuple[str, str]] = (),
               lang: str = "en", types: str | None = None) -> dict:
    """Everything that determines a thinking call (also its cache key)."""
    return {"mode": "think-two-call",
            "messages": build_messages(fewshot, q, history, no_think=False, lang=lang, types=types),
            "chat_template_kwargs": {"enable_thinking": True}, "think": dict(THINK_SAMPLING, n_predict=THINK_BUDGET),
            "answer": {"temperature": 0.0, "top_k": 1, "seed": 0, "n_predict": 256}, "grammar": grammar}


def _post(server: str, path: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(server.rstrip("/") + path, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def call_think(server: str, spec: dict, timeout: float = 900.0) -> dict:
    """Call 1: the chat prompt (thinking on) continued freely until `</think>` or the budget (then `</think>` is
    appended). Call 2: prompt + thinking + `</think>`, continued under the GBNF, greedy. Returns a chat-completion-like
    dict (answer_text works on it) with the thinking text and token counts."""
    prompt = _post(server, "/apply-template", {"messages": spec["messages"],
                                               "chat_template_kwargs": spec["chat_template_kwargs"]}, timeout)["prompt"]
    r1 = _post(server, "/completion", dict(spec["think"], prompt=prompt, stop=["</think>"], cache_prompt=True), timeout)
    thinking = r1["content"]
    hit_budget = r1.get("stop_type") != "word"
    body2 = dict(spec["answer"], prompt=prompt + thinking + ("\n" if hit_budget else "") + "</think>\n\n",
                 cache_prompt=True)
    if spec["grammar"] is not None:
        body2["grammar"] = spec["grammar"]
    r2 = _post(server, "/completion", body2, timeout)
    return {"choices": [{"message": {"content": r2["content"]}}], "thinking": thinking, "think_hit_budget": hit_budget,
            "usage": {"completion_tokens": (r1.get("tokens_predicted") or 0) + (r2.get("tokens_predicted") or 0),
                      "think_tokens": r1.get("tokens_predicted")}}
