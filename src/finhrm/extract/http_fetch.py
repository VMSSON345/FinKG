"""Polite, cached HTTP fetching for D73 (Wikipedia API, SEC EDGAR).

Every response body is stored once under a cache directory (path derived from the URL by the caller) and logged
in a JSONL manifest (url, path, retrieved_at, sha256, status, bytes). A second call for the same URL reads the
cache and makes no request, so a long download can be stopped and restarted.

The User-Agent is read from the environment variable FINHRM_HTTP_UA (SEC asks for a contact name and e-mail;
Wikimedia asks for contact information too); there is no default, fetching fails without it.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests


class Fetcher:
    def __init__(self, manifest: Path, rate_per_s: float = 5.0, max_retries: int = 4, timeout: float = 60.0):
        ua = os.environ.get("FINHRM_HTTP_UA", "").strip()
        if not ua:
            raise SystemExit("set FINHRM_HTTP_UA (contact name and e-mail, D73 (1))")
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
        self.min_gap = 1.0 / rate_per_s
        self.max_retries = max_retries
        self.timeout = timeout
        self.manifest = manifest
        manifest.parent.mkdir(parents=True, exist_ok=True)
        self._last = 0.0
        self.n_requests = 0

    def _log(self, rec: dict) -> None:
        with open(self.manifest, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def get(self, url: str, path: Path, params: dict | None = None) -> bytes | None:
        """Return the body (from cache if present). None if the server says 404/410 (logged, cached as a marker)."""
        miss = path.with_name(path.name + ".missing")
        if path.exists():
            return path.read_bytes()
        if miss.exists():
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        err = None
        for attempt in range(self.max_retries + 1):
            wait = self.min_gap - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.n_requests += 1
            try:
                r = self.s.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as e:   # network hiccup: back off and retry
                err = repr(e)
                time.sleep(2 ** attempt)
                continue
            if r.status_code == 200:
                body = r.content
                tmp = path.with_name(path.name + ".part")
                tmp.write_bytes(body)
                tmp.replace(path)
                self._log(dict(url=r.url, path=path.as_posix(), retrieved_at=datetime.now(timezone.utc).isoformat(),
                               sha256=hashlib.sha256(body).hexdigest(), status=200, bytes=len(body)))
                return body
            if r.status_code in (404, 410):
                miss.write_text(str(r.status_code), encoding="utf-8")
                self._log(dict(url=r.url, path=path.as_posix(), retrieved_at=datetime.now(timezone.utc).isoformat(),
                               sha256=None, status=r.status_code, bytes=0))
                return None
            err = f"HTTP {r.status_code}"
            # 403/429 from SEC means "slow down": wait longer before the retry
            time.sleep(10 * (attempt + 1) if r.status_code in (403, 429) else 2 ** attempt)
        raise RuntimeError(f"giving up on {url}: {err}")
