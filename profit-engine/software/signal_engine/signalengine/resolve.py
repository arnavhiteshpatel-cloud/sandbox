"""Entity resolution: map a (name, state, zip, ids) observation onto one business entity.

Rules, in order (deterministic, explainable):
 1. Same strong identifier (USDOT number, UEI, license account) -> same entity.
 2. Same normalised name + same state -> same entity (zip may differ: HQ vs. job site).
 3. Fuzzy name (difflib ratio >= 0.93) + same state + same zip5 -> same entity.
Otherwise a new entity is created. Names that normalise to fewer than 3 characters are never fuzzy-matched.
"""
from __future__ import annotations

import difflib
import json

from .db import now_iso
from .normalize import clean, norm_name, zip5

FUZZY_THRESHOLD = 0.93


def _find_by_ids(con, ids: dict) -> int | None:
    for k, v in ids.items():
        if not v:
            continue
        row = con.execute("SELECT id FROM entities WHERE json_extract(ids_json, ?) = ?",
                          (f"$.{k}", str(v))).fetchone()
        if row:
            return row["id"]
    return None


def resolve(con, name: str, state: str = "", city: str = "", zip_code: str = "",
            ids: dict | None = None, email: str = "", phone: str = "", website: str = "") -> int:
    ids = {k: str(v) for k, v in (ids or {}).items() if v}
    nn = norm_name(name)
    if not nn and not ids:
        raise ValueError("refusing to create an entity with no name and no identifier")
    state = clean(state).upper()[:2]
    z = zip5(zip_code)
    eid = _find_by_ids(con, ids) if ids else None
    if eid is None and nn:
        row = con.execute("SELECT id FROM entities WHERE norm_name=? AND IFNULL(state,'')=?", (nn, state)).fetchone()
        eid = row["id"] if row else None
    if eid is None and len(nn) >= 3 and z:
        first = nn.split()[0]
        cands = con.execute(
            "SELECT id, norm_name FROM entities WHERE IFNULL(state,'')=? AND zip=? AND norm_name LIKE ?",
            (state, z, first + "%")).fetchall()
        best = max(cands, key=lambda r: difflib.SequenceMatcher(None, nn, r["norm_name"]).ratio(), default=None)
        if best and difflib.SequenceMatcher(None, nn, best["norm_name"]).ratio() >= FUZZY_THRESHOLD:
            eid = best["id"]
    ts = now_iso()
    if eid is None:
        cur = con.execute(
            "INSERT INTO entities(norm_name, display_name, state, city, zip, email, phone, website, first_seen, last_seen, ids_json)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (nn or clean(name).upper(), clean(name), state, clean(city).upper(), z, clean(email).lower(),
             clean(phone), clean(website), ts, ts, json.dumps(ids, sort_keys=True)))
        return cur.lastrowid
    row = con.execute("SELECT ids_json, email, phone, website, city, zip FROM entities WHERE id=?", (eid,)).fetchone()
    merged = json.loads(row["ids_json"] or "{}")
    merged.update(ids)
    con.execute(
        "UPDATE entities SET last_seen=?, ids_json=?, email=COALESCE(NULLIF(email,''), ?), "
        "phone=COALESCE(NULLIF(phone,''), ?), website=COALESCE(NULLIF(website,''), ?), "
        "city=COALESCE(NULLIF(city,''), ?), zip=COALESCE(NULLIF(zip,''), ?) WHERE id=?",
        (ts, json.dumps(merged, sort_keys=True), clean(email).lower(), clean(phone), clean(website),
         clean(city).upper(), z, eid))
    return eid


def add_signal(con, *, entity_id: int, record_id: int | None, source_id: str, signal_type: str,
               signal_date: str, state: str = "", city: str = "", zip_code: str = "", amount: float | None = None,
               category: str = "", title: str = "", details: dict | None = None, source_url: str = "") -> bool:
    cur = con.execute(
        "INSERT OR IGNORE INTO signals(entity_id, record_id, source_id, signal_type, signal_date, state, city, zip, amount,"
        " category, title, details_json, source_url, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (entity_id, record_id, source_id, signal_type, signal_date[:10], clean(state).upper()[:2], clean(city).upper(),
         zip5(zip_code), amount, category, clean(title)[:300], json.dumps(details or {}, sort_keys=True),
         source_url, now_iso()))
    return cur.rowcount > 0
