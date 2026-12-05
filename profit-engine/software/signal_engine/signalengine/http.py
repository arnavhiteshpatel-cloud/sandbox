"""Small HTTP client: retries with backoff, polite rate limit, identifiable user agent. Standard library only."""
from __future__ import annotations

import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "signalengine/0.1 (public-records research tool)"
_last_call: dict[str, float] = {}


class FetchError(RuntimeError):
    pass


def _throttle(host: str, min_interval: float) -> None:
    now = time.monotonic()
    wait = _last_call.get(host, 0.0) + min_interval - now
    if wait > 0:
        time.sleep(wait)
    _last_call[host] = time.monotonic()


def request_json(url: str, *, params: dict | None = None, body: dict | None = None,
                 headers: dict | None = None, retries: int = 4, timeout: float = 60.0,
                 min_interval: float = 1.0):
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    host = urllib.parse.urlparse(url).netloc
    data = None
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    last_err: Exception | None = None
    for attempt in range(retries):
        _throttle(host, min_interval)
        req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if data else "GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:  # 4xx other than 429 are not retried
            last_err = e
            if e.code not in (429, 500, 502, 503, 504):
                detail = e.read()[:300].decode("utf-8", "replace")
                raise FetchError(f"HTTP {e.code} for {url}: {detail}") from e
        except (urllib.error.URLError, http.client.HTTPException, OSError, json.JSONDecodeError) as e:
            last_err = e
        time.sleep(min(60, 2 ** attempt * 2))
    raise FetchError(f"giving up on {url}: {last_err}")
