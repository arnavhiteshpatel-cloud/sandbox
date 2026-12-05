"""SQLite history of daily scans, used to measure how long gaps last and how many new ones appear."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
  scan_date TEXT PRIMARY KEY, ck_created TEXT, mp_as_of TEXT, ck_rows INTEGER, mp_rows INTEGER,
  matched INTEGER, ambiguous INTEGER, qualifying INTEGER, costs_json TEXT, rules_json TEXT);
CREATE TABLE IF NOT EXISTS sightings (
  scan_date TEXT, key TEXT, name TEXT, edition TEXT, finish TEXT, ck_buy REAL, ck_qty INTEGER,
  ask_nm REAL, ask_qty INTEGER, net REAL, PRIMARY KEY (scan_date, key));
CREATE INDEX IF NOT EXISTS sightings_key ON sightings(key, scan_date);
CREATE TABLE IF NOT EXISTS trades (
  id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT, name TEXT, qty INTEGER, bought_date TEXT, unit_cost REAL,
  shipping_in REAL, sold_date TEXT, unit_payout REAL, downgraded INTEGER DEFAULT 0, shipping_out REAL, note TEXT);
"""


def connect(path: str | Path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def record_scan(con, scan_date, meta, stats, opps, costs_json, rules_json):
    with con:
        con.execute("DELETE FROM sightings WHERE scan_date=?", (scan_date,))
        con.execute("INSERT OR REPLACE INTO scans VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (scan_date, meta.get("ck_created"), meta.get("mp_as_of"), stats["ck_rows"], stats["mp_rows"],
                     stats["matched"], stats["ambiguous"], stats["qualifying"], costs_json, rules_json))
        con.executemany("INSERT INTO sightings VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [(scan_date, o.key, o.name, o.edition, o.finish, o.ck_buy, o.ck_qty, o.ask_nm, o.ask_qty, o.net)
                         for o in opps])


def persistence(con):
    """Per scan day: qualifying count, how many are new (not seen on the previous scan day), and the duration of
    every completed run of consecutive scan days a key qualified."""
    days = [r[0] for r in con.execute("SELECT scan_date FROM scans ORDER BY scan_date")]
    seen = {d: {r[0] for r in con.execute("SELECT key FROM sightings WHERE scan_date=?", (d,))} for d in days}
    per_day, runs, open_runs = [], [], {}
    prev = set()
    for i, d in enumerate(days):
        cur = seen[d]
        per_day.append({"date": d, "qualifying": len(cur), "new": len(cur - prev) if i else None,
                        "persisting": len(cur & prev) if i else None})
        for k in cur:
            open_runs[k] = open_runs.get(k, 0) + 1
        for k in list(open_runs):
            if k not in cur:
                runs.append(open_runs.pop(k))
        prev = cur
    runs.sort()
    med = runs[len(runs) // 2] if runs else None
    return {"scan_days": len(days), "per_day": per_day, "closed_runs": len(runs), "median_run_scans": med,
            "share_runs_ge_2": round(sum(1 for r in runs if r >= 2) / len(runs), 3) if runs else None,
            "open_runs": len(open_runs)}


def stage_a(con, min_net: float = 1.60, min_new_per_week: int = 40, kill_below: int = 25,
            min_retained_48h: float = 0.5, end: str | None = None):
    """Red-team (RT1) Stage A test over the 7 days ending on `end` (default: the latest scan).

    - new: printings that clear `min_net` per card on a scan day but did not on the previous scan day;
    - retained_48h: of the new ones whose scan two days later exists, the share still clearing min_net then;
    - PASS: new >= min_new_per_week and retained_48h >= min_retained_48h;
    - KILL: new < kill_below;
    - otherwise BORDERLINE (run another week).
    Needs 8 scan days (a baseline day plus 7) before it gives a verdict."""
    import datetime as _dt
    days = [r[0] for r in con.execute("SELECT scan_date FROM scans ORDER BY scan_date")]
    if end:
        days = [d for d in days if d <= end]
    if not days:
        return {"scan_days": 0, "new_last_7_days": 0, "retained_48h": None, "status": "no data"}
    good = {d: {r[0] for r in con.execute("SELECT key FROM sightings WHERE scan_date=? AND net>=?", (d, min_net))}
            for d in days}
    allgood = {d: good[d] for d in days}
    for r in con.execute("SELECT DISTINCT scan_date FROM scans WHERE scan_date > ?", (days[-1],)):
        allgood[r[0]] = {x[0] for x in con.execute("SELECT key FROM sightings WHERE scan_date=? AND net>=?", (r[0], min_net))}
    last = days[-1]
    lo = (_dt.date.fromisoformat(last) - _dt.timedelta(days=6)).isoformat()
    new, kept, checked = 0, 0, 0
    for i, d in enumerate(days):
        if not i or d < lo:
            continue
        fresh = good[d] - good[days[i - 1]]
        new += len(fresh)
        later = (_dt.date.fromisoformat(d) + _dt.timedelta(days=2)).isoformat()
        if later in allgood and later <= last:
            checked += len(fresh)
            kept += len(fresh & allgood[later])
    retained = round(kept / checked, 3) if checked else None
    if len(days) < 8:
        status = f"collecting ({len(days)} of 8 scan days)"
    elif new < kill_below:
        status = "KILL"
    elif new >= min_new_per_week and retained is not None and retained >= min_retained_48h:
        status = "PASS"
    else:
        status = "BORDERLINE"
    return {"scan_days": len(days), "new_last_7_days": new, "retained_48h": retained, "min_net": min_net,
            "needed": min_new_per_week, "kill_below": kill_below, "status": status}


def trade_summary(con):
    rows = con.execute("SELECT * FROM trades").fetchall()
    sold = [r for r in rows if r["sold_date"]]
    cost = sum((r["unit_cost"] or 0) * r["qty"] + (r["shipping_in"] or 0) for r in sold)
    pay = sum((r["unit_payout"] or 0) * r["qty"] - (r["shipping_out"] or 0) for r in sold)
    cards = sum(r["qty"] for r in sold)
    return {"lines": len(rows), "open_lines": len(rows) - len(sold), "cards_sold": cards,
            "realised_net": round(pay - cost, 2), "net_per_card": round((pay - cost) / cards, 2) if cards else None,
            "downgraded_cards": sum(r["qty"] for r in sold if r["downgraded"])}

