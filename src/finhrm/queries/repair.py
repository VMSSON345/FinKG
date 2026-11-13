"""D77: execution feedback for the DSL parser (tier-1-empty regeneration and gated self-consistency).

`query_type(nested)` names the BetaE structure of a query in ULTRA nested form (None outside STRUCTURES); it gates
the tier-1-empty signal per type (D77 (2)). The repair loop itself is in `repair`, used by scripts/d77_run.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from finhrm.queries.sampler import NEG, STRUCTURES, UNION

EMPTY_MESSAGE = ("Your query is well-formed but returns no entity in the knowledge graph. Check the relation names, "
                 "the argument order and how the variables connect, then write the corrected query. If you are sure "
                 "the query is right, write it again unchanged.")          # D77 (3), fixed before any run
SC_SEEDS = (1, 2)                                                             # D77 (4)
_BY_SHAPE = {v: k for k, v in STRUCTURES.items()}


def shape(q):
    """Structure of a nested query: entities -> 'e', relations -> 'r', negation -> 'n', union marker -> 'u'."""
    if isinstance(q, int):
        return "u" if q == UNION else "n" if q == NEG else "e"
    if len(q) == 2 and isinstance(q[1], tuple) and q[1] and all(isinstance(r, int) for r in q[1]):
        head = "e" if isinstance(q[0], int) else shape(q[0])
        return (head, tuple("n" if r == NEG else "u" if r == UNION else "r" for r in q[1]))
    return tuple(shape(c) for c in q)


def query_type(nested) -> str | None:
    return _BY_SHAPE.get(shape(nested))


@dataclass
class Repair:
    """What D77 did to one question (for the prediction record)."""
    dsl: str                                   # final DSL
    base_dsl: str                              # DSL of the D71 loop
    qtype: str | None = None                   # type of the base DSL (None: did not compile / outside the table)
    base_empty: bool | None = None
    empty_retry: dict | None = None            # {"dsl", "ok", "nonempty", "accepted", "cache"}
    sc: dict | None = None                     # {"trigger", "samples": [...], "votes", "changed"}
    calls: list = field(default_factory=list)  # extra LLM responses (for time and token counts)


def majority(cands: list[tuple[str, object]]) -> str | None:
    """cands: (dsl text, canonical key) of the candidates passing the checker; the first is the current DSL.
    Returns the text of the canonical form with >= 2 votes (the earliest candidate of that form), else None."""
    counts: dict = {}
    for _, key in cands:
        counts[key] = counts.get(key, 0) + 1
    best = [k for k, c in counts.items() if c >= 2]
    if not best:
        return None
    assert len(best) == 1 or len(cands) > 3
    k = max(best, key=lambda x: counts[x])
    return next(t for t, key in cands if key == k)


def repair(base_dsl: str, base_ok: bool, history: list[tuple[str, str]], ask: Callable, ask_seed: Callable,
           check: Callable, tier1_empty: Callable, canon: Callable, active: set, use_empty: bool,
           use_sc: bool) -> Repair:
    """D77 (3)-(4) on top of the D67 loop result.

    ask(history) -> (text, resp): thinking call (seed 0) with the D67 conversation; ask_seed(seed) -> (text, resp):
    thinking call from the initial prompt with that thinking seed; check(text) -> CheckResult; tier1_empty(text) ->
    (qtype, empty) or (None, None) when it does not compile; canon(text) -> canonical key."""
    rep = Repair(dsl=base_dsl, base_dsl=base_dsl)
    qtype, empty = tier1_empty(base_dsl) if base_ok else (None, None)
    rep.qtype, rep.base_empty = qtype, empty
    gated = base_ok and empty and (qtype is None or qtype in active)
    cur, cur_ok = base_dsl, base_ok
    if use_empty and gated:
        text, resp = ask(list(history) + [(base_dsl, EMPTY_MESSAGE)])
        rep.calls.append(resp)
        res = check(text)
        nonempty = False
        if res.ok:
            _, e2 = tier1_empty(text)
            nonempty = e2 is False
        acc = bool(res.ok and nonempty)
        rep.empty_retry = {"dsl": text, "ok": bool(res.ok), "nonempty": nonempty, "accepted": acc,
                           "cache": resp.get("_key")}
        if acc:
            cur = text
    if use_sc:
        still_empty = False
        if cur_ok:
            q3, e3 = tier1_empty(cur)
            still_empty = bool(e3) and (q3 is None or q3 in active)
        trigger = "checker_failed" if not base_ok else ("tier1_empty" if still_empty else None)
        if trigger:
            samples, cands = [], ([(cur, canon(cur))] if cur_ok else [])
            for s in SC_SEEDS:
                text, resp = ask_seed(s)
                rep.calls.append(resp)
                res = check(text)
                samples.append({"seed": s, "dsl": text, "ok": bool(res.ok), "cache": resp.get("_key")})
                if res.ok:
                    cands.append((text, canon(text)))
            win = majority(cands)
            changed = win is not None and win != cur
            rep.sc = {"trigger": trigger, "samples": samples, "n_candidates": len(cands), "changed": changed}
            if changed:
                cur = win
    rep.dsl = cur
    return rep
