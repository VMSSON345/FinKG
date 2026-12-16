"""HTTP server of the demo (D64 (1)): Python standard library only. Serves the static page and a JSON API:

  GET  /                      the page (static/index.html)
  GET  /static/<file>         page assets
  GET  /api/status            {"llm": bool, "tier2": bool, "kg": {...}}
  GET  /api/examples          {"en": [...], "vi": [...]}: FinLogicQA questions grouped by type, per language (D75)
  GET  /api/evidence?h=&r=&t= 10-K chunk of a train edge
  POST /api/ask   {"question", "lang", "think"}  question -> DSL -> both tiers + trace; lang auto / vi / en (D75 (15));
                  think true (default, our method, D71) / false (fast mode)
  POST /api/dsl   {"dsl"}       DSL typed or edited by the user -> both tiers + trace
  POST /api/ask_stream, /api/dsl_stream   same bodies; the response is NDJSON, one progress event per line as each
                  stage starts or ends (engine `progress` callback), then {"stage": "result", "result": <the same
                  dict as /api/ask or /api/dsl>} or {"stage": "error", "error": {...}}. {"stage": "queued"} when
                  another request holds the engine, {"stage": "memo"} when the answer is already in memory.

Engine calls are serialised with a lock (one GPU model). Results of /api/ask(_stream) are cached in memory per
question.

Session 76: optional extra graphs (`graphs={"finkg_vn": {"engine", "examples", "info"}}`). A request picks one with
`"kg"` in the POST body or `?kg=` on GET /api/examples and /api/evidence; no `kg` (or an unknown one) is the default
FinKG engine, so every FinKG request and response is unchanged. /api/status adds `graphs: {name: info}`.
"""

from __future__ import annotations

import json
import mimetypes
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

STATIC = Path(__file__).resolve().parent / "static"


def make_handler(engine, examples: list[dict], kg_info: dict, graphs: dict | None = None):
    lock = threading.Lock()
    memo: dict[str, dict] = {}
    graphs = graphs or {}
    default_engine = engine

    def pick(name) -> tuple[object, str]:
        """(engine, memo-key prefix) of the graph `name`; the default FinKG engine keeps the old (empty) prefix."""
        g = graphs.get(str(name or ""))
        return (g["engine"], f"{name}\t") if g else (default_engine, "")

    class Handler(BaseHTTPRequestHandler):
        server_version = "FinHRM-demo/0.1"

        def log_message(self, fmt, *args):  # quieter console
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):  # noqa: N802
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                return self._file(STATIC / "index.html")
            if u.path.startswith("/static/"):
                f = (STATIC / u.path[len("/static/"):]).resolve()
                if STATIC not in f.parents or not f.is_file():
                    return self._json({"error": "not found"}, 404)
                return self._file(f)
            if u.path == "/api/status":
                st = {"llm": engine.llm_status(), "tier2": engine.tier2 is not None, "kg": kg_info}
                if graphs:
                    st["graphs"] = {n: g["info"] for n, g in graphs.items()}
                return self._json(st)
            q = parse_qs(u.query)
            g = graphs.get(q.get("kg", [""])[0])
            if u.path == "/api/examples":
                return self._json(g["examples"] if g else examples)
            if u.path == "/api/evidence":
                if g:                    # FinKG-VN keeps no passage: the source (file, page) is in each edge
                    return self._json({"error": "no passage for this graph"}, 404)
                ev = engine.kg.evidence(q.get("h", [""])[0], q.get("r", [""])[0], q.get("t", [""])[0])
                return self._json(ev if ev else {"error": "no evidence for this edge"}, 200 if ev else 404)
            return self._json({"error": "not found"}, 404)

        def do_POST(self):  # noqa: N802
            u = urlparse(self.path)
            try:
                n = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            except (ValueError, json.JSONDecodeError):
                return self._json({"error": "bad request"}, 400)
            if u.path in ("/api/ask_stream", "/api/dsl_stream"):
                return self._stream(u.path, body)
            engine, prefix = pick(body.get("kg"))
            try:
                if u.path == "/api/ask":
                    q = str(body.get("question", "")).strip()
                    if not q:
                        return self._json({"error": "empty question"}, 400)
                    lang = engine.resolve_lang(q, str(body.get("lang", "auto")))
                    think = bool(body.get("think", True))
                    key = f"{prefix}{lang}\t{int(think)}\t{q}"
                    if key not in memo:
                        with lock:
                            memo[key] = engine.ask(q, lang, think)
                    return self._json(memo[key])
                if u.path == "/api/dsl":
                    text = str(body.get("dsl", "")).strip()
                    if not text:
                        return self._json({"error": "empty DSL"}, 400)
                    with lock:
                        res = engine.run_dsl(text)
                    res["question"] = body.get("question")
                    return self._json(res)
            except Exception as e:  # noqa: BLE001  (shown in the page, logged here)
                traceback.print_exc()
                return self._json({"error": {"stage": "server", "kind": type(e).__name__, "message": str(e)}}, 500)
            return self._json({"error": "not found"}, 404)

        def _stream(self, path: str, body: dict) -> None:
            ask = path == "/api/ask_stream"
            engine, prefix = pick(body.get("kg"))
            if ask:
                q = str(body.get("question", "")).strip()
                if not q:
                    return self._json({"error": "empty question"}, 400)
                lang = engine.resolve_lang(q, str(body.get("lang", "auto")))
                think = bool(body.get("think", True))
                key = f"{prefix}{lang}\t{int(think)}\t{q}"
            else:
                text = str(body.get("dsl", "")).strip()
                if not text:
                    return self._json({"error": "empty DSL"}, 400)
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            alive = [True]

            def emit(event: dict) -> None:
                if not alive[0]:
                    return
                try:
                    self.wfile.write((json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8"))
                    self.wfile.flush()
                except OSError:          # the page went away: keep computing (fills the memo), stop writing
                    alive[0] = False

            try:
                if ask and key in memo:
                    emit({"stage": "memo"})
                    return emit({"stage": "result", "result": memo[key]})
                if not lock.acquire(blocking=False):
                    emit({"stage": "queued"})
                    lock.acquire()
                try:
                    if ask:
                        if key not in memo:
                            memo[key] = engine.ask(q, lang, think, progress=emit)
                        res = memo[key]
                    else:
                        res = engine.run_dsl(text, progress=emit)
                        res["question"] = body.get("question")
                finally:
                    lock.release()
                emit({"stage": "result", "result": res})
            except Exception as e:  # noqa: BLE001  (shown in the page, logged here)
                traceback.print_exc()
                emit({"stage": "error", "error": {"stage": "server", "kind": type(e).__name__, "message": str(e)}})

        def _file(self, f: Path) -> None:
            ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript",):
                ctype += "; charset=utf-8"
            self._send(200, f.read_bytes(), ctype)

    return Handler


def serve(engine, examples: list[dict], kg_info: dict, host: str = "0.0.0.0", port: int = 8000,
          graphs: dict | None = None) -> None:
    httpd = ThreadingHTTPServer((host, port), make_handler(engine, examples, kg_info, graphs))
    print(f"FinHRM-KG demo on http://{host}:{port}", flush=True)
    httpd.serve_forever()
