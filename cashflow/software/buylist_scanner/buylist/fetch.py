"""Download the two public price files politely, with retries and a loud failure if their shape changes."""
from __future__ import annotations

import gzip
import io
import json
import time
import urllib.error
import urllib.request

from . import core, jsonstream

CK_URL = "https://api.cardkingdom.com/api/v2/pricelist"
# Language-, condition- and finish-specific lowest asks. (The /prices/singles export does not say which language
# its near-mint price is for, which overstated spreads on non-English printings.)
MP_URL = "https://manapool.com/api/v1/prices/variants"
UA = "buylist-scanner/1.1 (personal price research; one request per source per day)"

CK_FIELDS = {"scryfall_id", "name", "edition", "variation", "is_foil", "price_buy", "qty_buying", "url"}
MP_FIELDS = {"scryfall_id", "name", "product_type", "language_id", "condition_id", "finish_id", "low_price",
             "available_quantity", "url"}


class SourceChanged(RuntimeError):
    pass


def get_text(url: str, timeout: int = 600, retries: int = 3, opener=urllib.request.urlopen) -> str:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json",
                                                       "Accept-Encoding": "gzip"})
            with opener(req, timeout=timeout) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
            return raw.decode("utf-8")
        except (urllib.error.URLError, TimeoutError, ConnectionError, UnicodeDecodeError) as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"could not fetch {url}: {last}")


def _missing(sample, required):
    return sorted(f for f in required if not any(f in r for r in sample))


def check_shape(doc, required: set, label: str, min_rows: int = 1000):
    rows = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or len(rows) < max(min_rows, 1):
        raise SourceChanged(f"{label}: expected a 'data' list with many rows, got {type(rows).__name__} "
                            f"of {len(rows) if isinstance(rows, list) else 0}")
    missing = _missing(rows[:200], required)
    if missing:
        raise SourceChanged(f"{label}: fields missing {missing}; the API changed. Update buylist/core.py.")
    return rows


def load_ck(text: str, min_rows: int = 1000):
    try:
        doc = json.loads(text)
    except json.JSONDecodeError as e:
        raise SourceChanged(f"Card Kingdom: not valid JSON ({e})")
    return check_shape(doc, CK_FIELDS, "Card Kingdom", min_rows), (doc.get("meta") or {}).get("created_at")


def load_mp(text: str, min_rows: int = 1000):
    vx = core.VariantIndex()
    try:
        other, found = jsonstream.each_item(text, "data", vx.add)
    except ValueError as e:
        raise SourceChanged(f"Mana Pool: not valid JSON ({e})")
    if not found or vx.rows < max(min_rows, 1):
        raise SourceChanged(f"Mana Pool: expected a 'data' list with many rows, got {vx.rows}")
    missing = _missing(vx.sample, MP_FIELDS)
    if missing:
        raise SourceChanged(f"Mana Pool: fields missing {missing}; the API changed. Update buylist/core.py.")
    return vx, (other.get("meta") or {}).get("as_of")


def fetch_all(opener=urllib.request.urlopen):
    ck_rows, ck_created = load_ck(get_text(CK_URL, opener=opener))
    vx, mp_as_of = load_mp(get_text(MP_URL, opener=opener))
    return ck_rows, vx, {"ck_created": ck_created, "mp_as_of": mp_as_of}
