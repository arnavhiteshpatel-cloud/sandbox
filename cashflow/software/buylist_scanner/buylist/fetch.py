"""Download the two public price files politely, with retries and a loud failure if their shape changes."""
from __future__ import annotations

import gzip
import io
import json
import time
import urllib.error
import urllib.request

CK_URL = "https://api.cardkingdom.com/api/v2/pricelist"
MP_URL = "https://manapool.com/api/v1/prices/singles"
UA = "buylist-scanner/1.0 (personal price research; one request per source per day)"

CK_FIELDS = {"scryfall_id", "name", "edition", "variation", "is_foil", "price_buy", "qty_buying", "url"}
MP_FIELDS = {"scryfall_id", "name", "available_quantity", "price_cents_nm", "price_cents_nm_foil", "url"}


class SourceChanged(RuntimeError):
    pass


def get_json(url: str, timeout: int = 300, retries: int = 3, opener=urllib.request.urlopen):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json",
                                                       "Accept-Encoding": "gzip"})
            with opener(req, timeout=timeout) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
            return json.loads(raw)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"could not fetch {url}: {last}")


def check_shape(doc, required: set, label: str):
    rows = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or len(rows) < 1000:
        raise SourceChanged(f"{label}: expected a 'data' list with many rows, got {type(rows).__name__} "
                            f"of {len(rows) if isinstance(rows, list) else 0}")
    sample = rows[: min(200, len(rows))]
    missing = sorted(f for f in required if not any(f in r for r in sample))
    if missing:
        raise SourceChanged(f"{label}: fields missing {missing}; the API changed. Update buylist/core.py.")
    return rows


def fetch_all(opener=urllib.request.urlopen):
    ck = get_json(CK_URL, opener=opener)
    mp = get_json(MP_URL, opener=opener)
    ck_rows = check_shape(ck, CK_FIELDS, "Card Kingdom")
    mp_rows = check_shape(mp, MP_FIELDS, "Mana Pool")
    meta = {"ck_created": (ck.get("meta") or {}).get("created_at"), "mp_as_of": (mp.get("meta") or {}).get("as_of")}
    return ck_rows, mp_rows, meta
