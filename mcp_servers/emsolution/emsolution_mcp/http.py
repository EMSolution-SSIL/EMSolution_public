"""Bounded HTTP GET access to the published Docs site, with optional public-page cache."""
from dataclasses import dataclass, replace
import hashlib
import json
import math
from pathlib import Path
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://emsolution-ssil.github.io/EMSolutionDocs/"
MAX_BYTES = 4 * 1024 * 1024

class DocsUnavailable(RuntimeError):
    pass

def check_public_url(url):
    parts = urllib.parse.urlsplit(url)
    base = urllib.parse.urlsplit(BASE)
    decoded = urllib.parse.unquote(parts.path)
    if (parts.scheme != base.scheme or parts.netloc != base.netloc
            or not decoded.startswith(base.path) or "\\" in decoded
            or any(p in {".", ".."} for p in decoded.split("/"))
            or parts.username or parts.password or parts.query or parts.fragment):
        raise ValueError("Only pages beneath the published EMSolutionDocs HTTPS root are allowed")
    return url

class PublicRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        check_public_url(newurl)
        return super().redirect_request(request, fp, code, message, headers, newurl)

@dataclass(frozen=True)
class Document:
    url: str
    text: str
    fetched_at: float
    sha256: str
    cache_status: str = "network"

class PublicClient:
    def __init__(self, *, cache_dir=None, ttl=3600, timeout=20, offline=False, opener=None):
        if not 1 <= ttl <= 86400 or not 1 <= timeout <= 60:
            raise ValueError("Cache TTL must be 1..86400 s and timeout 1..60 s")
        self.cache_dir = Path(cache_dir).expanduser().resolve() if cache_dir else None
        self.ttl, self.timeout, self.offline = ttl, timeout, offline
        self.opener = opener or urllib.request.build_opener(PublicRedirects())
        self.memory = {}
        self.lock = threading.RLock()

    def _path(self, url):
        return self.cache_dir / (hashlib.sha256(url.encode()).hexdigest() + ".json")

    def _cached(self, url):
        with self.lock:
            if url in self.memory:
                return self.memory[url]
        if self.cache_dir:
            path = self._path(url)
            try:
                if path.stat().st_size > MAX_BYTES * 7:
                    return None
                value = json.loads(path.read_text(encoding="utf-8"))
                text = value["text"]
                if (value["url"] != url or not isinstance(text, str)
                        or len(text.encode("utf-8")) > MAX_BYTES
                        or hashlib.sha256(text.encode("utf-8")).hexdigest() != value["sha256"]):
                    return None
                fetched_at = float(value["fetched_at"])
                if not math.isfinite(fetched_at) or fetched_at < 0:
                    return None
                document = Document(url, text, fetched_at, value["sha256"])
                with self.lock:
                    self.memory[url] = document
                return document
            except (OSError, ValueError, TypeError, KeyError):
                return None
        return None

    def _save(self, document):
        with self.lock:
            self.memory[document.url] = document
            if self.cache_dir:
                try:
                    self.cache_dir.mkdir(parents=True, exist_ok=True)
                    path = self._path(document.url)
                    temporary = path.with_suffix(".tmp")
                    temporary.write_bytes((json.dumps({
                        "url": document.url, "text": document.text, "fetched_at": document.fetched_at,
                        "sha256": document.sha256}, ensure_ascii=False) + "\n").encode("utf-8"))
                    temporary.replace(path)
                except OSError:
                    return replace(document, cache_status="network-memory-only")
        return document

    def get(self, url, *, allow_stale=False):
        check_public_url(url)
        cached = self._cached(url)
        if cached and 0 <= time.time() - cached.fetched_at <= self.ttl:
            return replace(cached, cache_status="fresh-cache")
        if self.offline:
            if cached and allow_stale:
                return replace(cached, cache_status="stale-cache")
            raise DocsUnavailable("Offline mode: no fresh cached public document")
        request = urllib.request.Request(url, headers={"User-Agent": "EMSolution-public-docs-mcp/0.1"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                check_public_url(response.url)
                data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise DocsUnavailable("Published document exceeds the response-size limit")
            text = data.decode("utf-8")
            document = Document(url, text, time.time(), hashlib.sha256(text.encode("utf-8")).hexdigest())
            return self._save(document)
        except (OSError, ValueError, UnicodeError, DocsUnavailable) as exc:
            if cached and allow_stale:
                return replace(cached, cache_status="stale-cache")
            if isinstance(exc, urllib.error.HTTPError):
                raise DocsUnavailable(f"Published document returned HTTP {exc.code}") from None
            raise DocsUnavailable("Could not retrieve the published document: " + str(exc)) from None
