"""Polite, cached HTTP fetching for authorized acquisition.

* Generic client identity (no personal information).
* robots.txt is honoured.
* At least `min_interval` seconds between requests to the same host.
* Every response body is cached under raw_dir()/<host>/<path> so ingestion is reproducible
  and never re-downloads; the cache doubles as the retained original source files.
"""
from __future__ import annotations

import hashlib
import time
import urllib.parse
import urllib.robotparser
from pathlib import Path

import httpx

from ..paths import raw_dir

USER_AGENT = "AnantaLibrary/0.1 (personal non-commercial scripture study; polite crawler)"

class BlockedError(RuntimeError):
    """The site actively refuses automated access (e.g. a bot challenge). Do not work around it."""


_last: dict[str, float] = {}
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}
_client: httpx.Client | None = None


def client() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=60, follow_redirects=True)
    return _client


def cache_path(url: str) -> Path:
    u = urllib.parse.urlsplit(url)
    path = u.path.lstrip("/") or "index"
    if path.endswith("/"):
        path += "index"
    if u.query:
        path += "__" + hashlib.sha1(u.query.encode()).hexdigest()[:12]
    p = raw_dir() / u.netloc / path
    return p


def allowed(url: str) -> bool:
    u = urllib.parse.urlsplit(url)
    host = f"{u.scheme}://{u.netloc}"
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = client().get(host + "/robots.txt")
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
            elif 500 <= r.status_code < 600:
                # RFC 9309 §2.3.1.4: an unreachable robots.txt (server error) means "assume disallow"
                rp.parse(["User-agent: *", "Disallow: /"])
            else:
                rp.parse([])  # 4xx: no robots.txt -> allowed
            _robots[host] = rp
        except Exception:
            _robots[host] = None
    rp = _robots[host]
    return True if rp is None else rp.can_fetch(USER_AGENT, url)


def get(url: str, min_interval: float = 1.0, binary: bool = False, retries: int = 3):
    """Return text (or bytes) for url, from cache if present."""
    cp = cache_path(url)
    if cp.exists():
        return cp.read_bytes() if binary else cp.read_bytes().decode("utf-8", errors="replace")
    if not allowed(url):
        raise PermissionError(f"robots.txt disallows {url}")
    host = urllib.parse.urlsplit(url).netloc
    for attempt in range(retries):
        wait = _last.get(host, 0) + min_interval - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.time()
        try:
            r = client().get(url)
        except httpx.HTTPError:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** (attempt + 1))
            continue
        if r.headers.get("cf-mitigated") == "challenge" or (
                r.status_code == 403 and "challenge-platform" in r.text[:5000]):
            raise BlockedError(f"{url}: the site serves a bot challenge; not authorized for automated access")
        if r.status_code in (429, 503):
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_bytes(r.content)
        if binary:
            return r.content
        # honour declared encoding, fall back to utf-8
        try:
            return r.content.decode(r.encoding or "utf-8")
        except (LookupError, UnicodeDecodeError):
            return r.content.decode("utf-8", errors="replace")
    raise RuntimeError(f"failed to fetch {url}")
