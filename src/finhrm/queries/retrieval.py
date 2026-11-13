"""Per-question few-shot retrieval for the question -> DSL parser (D70 (1)-(3)).

Pool: train queries with natural questions written once (results/finlogicqa/en_v1/d70/pool.csv). Similarity: cosine of
Qwen3-Embedding-0.6B vectors from a llama.cpp `llama-server --embedding --pooling last` (CPU); the incoming question
gets the instruction prefix recommended by Qwen, the pool questions none. Optional name masking on both sides.
The k most similar pool examples go after the 9 fixed few-shot pairs, in increasing similarity (most similar last).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import urllib.request
from pathlib import Path

import numpy as np

TASK = ("Given a question about a financial knowledge graph, retrieve questions that ask for the same kind of "
        "relations and logical structure")

_QUOTED = re.compile(r'"[^"]*"')
_TOKEN = re.compile(r"\S+")


def mask_names(text: str) -> str:
    """D70 (2): each quoted string and each run of consecutive words starting with a capital letter or a digit
    (the first word of the question excepted) becomes `X`. Leading/trailing punctuation of a word stays."""
    text = _QUOTED.sub("X", text)
    out: list[str] = []
    in_run = False
    for i, m in enumerate(_TOKEN.finditer(text)):
        w = m.group(0)
        core = w.lstrip("(\"'“‘[")
        named = i > 0 and bool(core) and (core[0].isupper() or core[0].isdigit())
        if named:
            tail = re.search(r"[?.,;:!)\]”’]+$", w)
            if not in_run:
                out.append("X" + (tail.group(0) if tail else ""))
            elif tail:
                out[-1] = "X" + tail.group(0)
            in_run = not tail          # punctuation after a name ends the run
        else:
            out.append(w)
            in_run = False
    return " ".join(out)


def query_text(question: str) -> str:
    return f"Instruct: {TASK}\nQuery:{question}"


class EmbeddingClient:
    """`/v1/embeddings` of a llama-server, cached per text (sha256) as JSON under `cache`."""

    def __init__(self, server: str, cache: Path, timeout: float = 600.0):
        self.server, self.cache, self.timeout = server.rstrip("/"), Path(cache), timeout
        self.cache.mkdir(parents=True, exist_ok=True)

    def _path(self, text: str) -> Path:
        return self.cache / f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}.json"

    def embed(self, texts: list[str]) -> np.ndarray:
        missing = [t for t in dict.fromkeys(texts) if not self._path(t).exists()]
        for i in range(0, len(missing), 32):
            batch = missing[i: i + 32]
            req = urllib.request.Request(self.server + "/v1/embeddings",
                                         data=json.dumps({"input": batch}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                data = json.loads(r.read().decode("utf-8"))["data"]
            for t, d in zip(batch, sorted(data, key=lambda x: x["index"])):
                self._path(t).write_text(json.dumps(d["embedding"]), encoding="utf-8")
        vecs = np.array([json.loads(self._path(t).read_text(encoding="utf-8")) for t in texts], dtype=np.float64)
        return vecs / np.linalg.norm(vecs, axis=1, keepdims=True)


def load_pool(path: Path) -> list[dict]:
    """pool.csv -> few-shot records with the keys used by `nl2dsl.build_messages` (question, gold_dsl)."""
    with open(path, encoding="utf-8", newline="") as f:
        return [{"qid": r["qid"], "type": r["type"], "question": r["natural_question"], "gold_dsl": r["gold_dsl"]}
                for r in csv.DictReader(f)]


class Retriever:
    def __init__(self, pool: list[dict], client: EmbeddingClient, k: int, mask: bool):
        self.pool, self.client, self.k, self.mask = pool, client, k, mask
        self.pool_vecs = client.embed([self._prep(p["question"]) for p in pool])

    def _prep(self, text: str) -> str:
        return mask_names(text) if self.mask else text

    def select(self, question: str) -> list[dict]:
        """k pool examples, least similar first (the most similar sits right before the question)."""
        if self.k <= 0:
            return []
        q = self.client.embed([query_text(self._prep(question))])[0]
        sims = self.pool_vecs @ q
        order = sorted(range(len(self.pool)), key=lambda i: (-sims[i], i))[: self.k]
        return [dict(self.pool[i], sim=float(sims[i])) for i in reversed(order)]
