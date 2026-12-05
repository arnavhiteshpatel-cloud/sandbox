"""Download the two public price files politely, with retries and a loud failure if their shape changes.

Downloads are streamed to temporary files and parsed from disk in chunks, so peak memory stays well below the size
of the files (Mana Pool's is about 300 MB)."""
from __future__ import annotations

import gzip
import http.client
import shutil
import tempfile
import time
import zlib
import urllib.error
import urllib.request
from pathlib import Path

from . import core, jsonstream

CK_URL = "https://api.cardkingdom.com/api/v2/pricelist"
# Language-, condition- and finish-specific lowest asks. (The /prices/singles export does not say which language
# its near-mint price is for, which overstated spreads on non-English printings.)
MP_URL = "https://manapool.com/api/v1/prices/variants"
UA = "buylist-scanner/1.2 (personal price research; one request per source per day)"

CK_FIELDS = {"scryfall_id", "name", "edition", "variation", "is_foil", "price_buy", "qty_buying", "url"}
MP_FIELDS = {"scryfall_id", "name", "product_type", "language_id", "condition_id", "finish_id", "low_price",
             "available_quantity", "url"}
# Everything that can go wrong while downloading: network, TLS, truncated body or gzip, bad status.
DOWNLOAD_ERRORS = (OSError, http.client.HTTPException, EOFError, ValueError, zlib.error)


class SourceChanged(RuntimeError):
    pass


def download(url: str, dest: Path, timeout: int = 600, retries: int = 3, opener=urllib.request.urlopen,
             sleep=time.sleep) -> Path:
    """Stream url to dest (decompressing gzip). Raises RuntimeError after `retries` failed attempts."""
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json",
                                                       "Accept-Encoding": "gzip"})
            with opener(req, timeout=timeout) as r:
                src = gzip.GzipFile(fileobj=r) if (r.headers.get("Content-Encoding") or "") == "gzip" else r
                with open(dest, "wb") as f:
                    shutil.copyfileobj(src, f, 1 << 20)
            return dest
        except DOWNLOAD_ERRORS as e:
            last = e
            if attempt < retries - 1:
                sleep(10 * (attempt + 1))
    raise RuntimeError(f"could not fetch {url}: {type(last).__name__}: {last}")


def _missing(sample, required):
    return sorted(f for f in required if not any(f in r for r in sample))


def check_shape(doc, required: set, label: str, min_rows: int = 1000):
    """Shape check for an in-memory document (kept for callers that already hold the JSON)."""
    rows = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or len(rows) < max(min_rows, 1):
        raise SourceChanged(f"{label}: expected a 'data' list with many rows, got {type(rows).__name__} "
                            f"of {len(rows) if isinstance(rows, list) else 0}")
    missing = _missing(rows[:200], required)
    if missing:
        raise SourceChanged(f"{label}: fields missing {missing}; the API changed. Update buylist/core.py.")
    return rows


def _load(fp, sink, label, required, min_rows, meta_key):
    try:
        other, found = jsonstream.each_item_file(fp, "data", sink.add)
    except (ValueError, UnicodeDecodeError) as e:
        raise SourceChanged(f"{label}: not valid JSON ({e})")
    n = sink.total if hasattr(sink, "total") else sink.rows
    if not found or n < max(min_rows, 1):
        raise SourceChanged(f"{label}: expected a 'data' list with many rows, got {n}")
    missing = _missing(sink.sample, required)
    if missing:
        raise SourceChanged(f"{label}: fields missing {missing}; the API changed. Update buylist/core.py.")
    return (other.get("meta") or {}).get(meta_key)


def load_ck_file(fp, min_rows: int = 1000):
    ckl = core.CardKingdomList()
    return ckl, _load(fp, ckl, "Card Kingdom", CK_FIELDS, min_rows, "created_at")


def load_mp_file(fp, min_rows: int = 1000):
    vx = core.VariantIndex()
    return vx, _load(fp, vx, "Mana Pool", MP_FIELDS, min_rows, "as_of")


def _text(path):
    return open(path, encoding="utf-8")


def load_ck_path(path, min_rows: int = 1000):
    with _text(path) as f:
        return load_ck_file(f, min_rows)


def load_mp_path(path, min_rows: int = 1000):
    with _text(path) as f:
        return load_mp_file(f, min_rows)


def load_ck(text: str, min_rows: int = 1000):
    import io
    return load_ck_file(io.StringIO(text), min_rows)


def load_mp(text: str, min_rows: int = 1000):
    import io
    return load_mp_file(io.StringIO(text), min_rows)


def fetch_all(work_dir=None, opener=urllib.request.urlopen, sleep=time.sleep):
    """Download both files into a temporary folder inside work_dir, parse them, delete the downloads."""
    work_dir = Path(work_dir or tempfile.gettempdir())
    work_dir.mkdir(parents=True, exist_ok=True)
    # A run killed mid-download (logout, shutdown, kill -9) skips the cleanup below; remove its leftovers.
    for old in work_dir.glob("download_*"):
        try:
            if old.is_dir() and time.time() - old.stat().st_mtime > 6 * 3600:
                shutil.rmtree(old, ignore_errors=True)
        except OSError:
            pass
    tmp = Path(tempfile.mkdtemp(prefix="download_", dir=work_dir))
    try:
        ck_path = download(CK_URL, tmp / "ck.json", opener=opener, sleep=sleep)
        mp_path = download(MP_URL, tmp / "mp.json", opener=opener, sleep=sleep)
        ckl, ck_created = load_ck_path(ck_path)
        vx, mp_as_of = load_mp_path(mp_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ckl, vx, {"ck_created": ck_created, "mp_as_of": mp_as_of}
