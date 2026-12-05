"""Entity resolution: map a (name, state, zip, ids) observation onto one business entity.

Rules, in order (deterministic, explainable):
 1. Same strong identifier (USDOT number, UEI, license account) -> same entity (indexed table entity_ids).
 2. Same normalised name + same state -> same entity (zip may differ: HQ vs. job site).
 3. Fuzzy name (difflib ratio >= 0.93) + same state + same zip5 -> same entity.
 4. Same 10-digit phone + same state + name similarity >= 0.6 -> same entity.
Rules 2-4 never merge two observations whose strong identifiers CONFLICT (e.g. two carriers with the same name
but different USDOT numbers stay separate - audit SE-02). Otherwise a new entity is created.
Names that normalise to fewer than 3 characters are never fuzzy-matched.
"""
from __future__ import annotations

import difflib
import json
import re

from .db import now_iso
from .normalize import clean, norm_name, zip5

FUZZY_THRESHOLD = 0.93


def _find_by_ids(con, ids: dict) -> int | None:
    for k, v in ids.items():
        if not v:
            continue
        row = con.execute("SELECT entity_id FROM entity_ids WHERE id_key=? AND id_value=?", (k, str(v))).fetchone()
        if row:
            return row["entity_id"]
    return None


def _conflicts(con, eid: int, ids: dict) -> bool:
    """True if the candidate entity already holds a DIFFERENT value for any identifier type we carry."""
    if not ids:
        return False
    have = json.loads(con.execute("SELECT ids_json FROM entities WHERE id=?", (eid,)).fetchone()["ids_json"] or "{}")
    return any(k in have and str(have[k]) != str(v) for k, v in ids.items())


def _digits(phone: str) -> str:
    d = re.sub(r"\D", "", phone or "")
    return d[-10:] if len(d) >= 10 else ""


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
        for row in con.execute("SELECT id FROM entities WHERE norm_name=? AND IFNULL(state,'')=?", (nn, state)).fetchall():
            if not _conflicts(con, row["id"], ids):
                eid = row["id"]
                break
    if eid is None and len(nn) >= 3 and z:
        first = nn.split()[0]
        cands = con.execute(
            "SELECT id, norm_name FROM entities WHERE IFNULL(state,'')=? AND zip=? AND norm_name LIKE ?",
            (state, z, first + "%")).fetchall()
        cands = sorted(cands, key=lambda r: -difflib.SequenceMatcher(None, nn, r["norm_name"]).ratio())
        for c in cands:
            if difflib.SequenceMatcher(None, nn, c["norm_name"]).ratio() < FUZZY_THRESHOLD:
                break
            if not _conflicts(con, c["id"], ids):
                eid = c["id"]
                break
    ph = _digits(phone)
    if eid is None and ph and len(nn) >= 3:
        for c in con.execute("SELECT id, norm_name, phone FROM entities WHERE IFNULL(state,'')=? AND phone LIKE ?",
                             (state, "%" + ph[-4:])).fetchall():
            if _digits(c["phone"]) == ph and difflib.SequenceMatcher(None, nn, c["norm_name"]).ratio() >= 0.6 \
                    and not _conflicts(con, c["id"], ids):
                eid = c["id"]
                break
    ts = now_iso()
    if eid is None:
        cur = con.execute(
            "INSERT INTO entities(norm_name, display_name, state, city, zip, email, phone, website, first_seen, last_seen, ids_json)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (nn or clean(name).upper(), clean(name), state, clean(city).upper(), z, clean(email).lower(),
             clean(phone), clean(website), ts, ts, json.dumps(ids, sort_keys=True)))
        eid = cur.lastrowid
    else:
        row = con.execute("SELECT ids_json FROM entities WHERE id=?", (eid,)).fetchone()
        merged = json.loads(row["ids_json"] or "{}")
        for k, v in ids.items():
            merged.setdefault(k, v)          # never overwrite an identifier already held
        con.execute(
            "UPDATE entities SET last_seen=?, ids_json=?, email=COALESCE(NULLIF(email,''), ?), "
            "phone=COALESCE(NULLIF(phone,''), ?), website=COALESCE(NULLIF(website,''), ?), "
            "city=COALESCE(NULLIF(city,''), ?), zip=COALESCE(NULLIF(zip,''), ?) WHERE id=?",
            (ts, json.dumps(merged, sort_keys=True), clean(email).lower(), clean(phone), clean(website),
             clean(city).upper(), z, eid))
    for k, v in ids.items():
        con.execute("INSERT OR IGNORE INTO entity_ids(id_key, id_value, entity_id) VALUES (?,?,?)", (k, v, eid))
    return eid


def renormalize(con) -> dict:
    """After a change to norm_name: recompute every entity's normalised name and merge entities that now share
    name + state and hold no conflicting identifiers. Signals, scores and lead status move to the survivor
    (lowest id). Idempotent."""
    stats = {"renamed": 0, "merged": 0}
    for e in con.execute("SELECT id, display_name, norm_name FROM entities").fetchall():
        nn = norm_name(e["display_name"]) or e["norm_name"]
        if nn != e["norm_name"]:
            con.execute("UPDATE entities SET norm_name=? WHERE id=?", (nn, e["id"]))
            stats["renamed"] += 1
    groups = con.execute("SELECT norm_name, IFNULL(state,'') st, GROUP_CONCAT(id) ids FROM entities "
                         "GROUP BY 1, 2 HAVING COUNT(*) > 1").fetchall()
    for g in groups:
        members = sorted(int(i) for i in g["ids"].split(","))
        keep = []
        for m in members:
            ids_m = json.loads(con.execute("SELECT ids_json FROM entities WHERE id=?", (m,)).fetchone()["ids_json"] or "{}")
            target = next((k for k in keep if not _conflicts(con, k, ids_m)), None)
            if target is None:
                keep.append(m)
                continue
            _merge_into(con, target, m, ids_m)
            stats["merged"] += 1
    con.commit()
    return stats


_STATUS_RANK = {"new": 0, "contacted": 1, "replied": 2, "qualified": 3, "lost": 4, "won": 5, "ignore": 6,
                "do_not_contact": 9}


def _merge_into(con, target: int, victim: int, ids_victim: dict):
    t = json.loads(con.execute("SELECT ids_json FROM entities WHERE id=?", (target,)).fetchone()["ids_json"] or "{}")
    for k, v in ids_victim.items():
        t.setdefault(k, v)
    v = con.execute("SELECT * FROM entities WHERE id=?", (victim,)).fetchone()
    con.execute("UPDATE entities SET ids_json=?, email=COALESCE(NULLIF(email,''), ?), phone=COALESCE(NULLIF(phone,''), ?), "
                "first_seen=MIN(first_seen, ?), last_seen=MAX(last_seen, ?) WHERE id=?",
                (json.dumps(t, sort_keys=True), v["email"], v["phone"], v["first_seen"], v["last_seen"], target))
    con.execute("UPDATE OR IGNORE signals SET entity_id=? WHERE entity_id=?", (target, victim))
    # what remains are signals for an event the survivor already has (same record + type): after the merge both
    # names are one business, so one signal per event is correct; the survivor's copy keeps the evidence link
    con.execute("DELETE FROM signals WHERE entity_id=?", (victim,))
    # audit N-1: when both entities carry a status for the same need, keep the most restrictive / most advanced one,
    # so an opt-out (do_not_contact) can never be lost by a merge
    for ls in con.execute("SELECT * FROM lead_status WHERE entity_id=?", (victim,)).fetchall():
        cur = con.execute("SELECT status, note FROM lead_status WHERE entity_id=? AND need=?", (target, ls["need"])).fetchone()
        if cur is None or _STATUS_RANK.get(ls["status"], 0) > _STATUS_RANK.get(cur["status"], 0):
            note = "; ".join(x for x in (ls["note"], cur["note"] if cur else "") if x)
            con.execute("INSERT OR REPLACE INTO lead_status(entity_id, need, status, note, updated_at) VALUES (?,?,?,?,?)",
                        (target, ls["need"], ls["status"], note, ls["updated_at"]))
    con.execute("DELETE FROM lead_status WHERE entity_id=?", (victim,))
    con.execute("DELETE FROM scores WHERE entity_id=?", (victim,))
    con.execute("UPDATE OR IGNORE entity_ids SET entity_id=? WHERE entity_id=?", (target, victim))
    con.execute("DELETE FROM entity_ids WHERE entity_id=?", (victim,))
    con.execute("DELETE FROM entities WHERE id=?", (victim,))


def add_signal(con, *, entity_id: int, record_id: int | None, source_id: str, signal_type: str,
               signal_date: str, state: str = "", city: str = "", zip_code: str = "", amount: float | None = None,
               category: str = "", title: str = "", details: dict | None = None, source_url: str = "") -> bool:
    cur = con.execute(
        "INSERT OR IGNORE INTO signals(entity_id, record_id, source_id, signal_type, signal_date, state, city, zip, amount,"
        " category, title, details_json, source_url, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (entity_id, record_id, source_id, signal_type, signal_date[:10], clean(state).upper()[:2], clean(city).upper(),
         zip5(zip_code), amount, category, clean(title)[:300], json.dumps(details or {}, sort_keys=True),
         source_url, now_iso()))
    if cur.rowcount == 0 and source_url:
        # audit SE-06 follow-up: a re-processed record may carry a corrected link; keep the signal's evidence current
        con.execute("UPDATE signals SET source_url=? WHERE source_id=? AND record_id IS ? AND signal_type=? AND entity_id=? "
                    "AND IFNULL(source_url,'') != ?", (source_url, source_id, record_id, signal_type, entity_id, source_url))
    return cur.rowcount > 0
