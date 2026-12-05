"""SQLite history of daily scans, used to measure how long gaps last and how many new ones appear."""
from __future__ import annotations

import datetime as dt
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
  scan_date TEXT PRIMARY KEY, ck_created TEXT, mp_as_of TEXT, ck_rows INTEGER, mp_rows INTEGER,
  matched INTEGER, ambiguous INTEGER, qualifying INTEGER, costs_json TEXT, rules_json TEXT);
CREATE TABLE IF NOT EXISTS sightings (
  scan_date TEXT, key TEXT, name TEXT, edition TEXT, finish TEXT, ck_buy REAL, ck_qty INTEGER,
  ask_nm REAL, ask_qty INTEGER, net REAL, qualifies INTEGER DEFAULT 1, PRIMARY KEY (scan_date, key));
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
    cols = {r[1] for r in con.execute("PRAGMA table_info(sightings)")}
    if "qualifies" not in cols:                       # databases created by version 1.0/1.1
        con.execute("ALTER TABLE sightings ADD COLUMN qualifies INTEGER DEFAULT 1")
    return con


def record_scan(con, scan_date, meta, stats, opps, costs_json, rules_json):
    """Store one scan day (replacing any earlier run of the same day). `opps` may include non-qualifying
    'watch' rows (o.qualifies False); duplicate keys are stored once."""
    uniq = {}
    for o in opps:
        uniq.setdefault(o.key, o)
    with con:
        con.execute("DELETE FROM sightings WHERE scan_date=?", (scan_date,))
        con.execute("INSERT OR REPLACE INTO scans VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (scan_date, meta.get("ck_created"), meta.get("mp_as_of"), stats["ck_rows"], stats["mp_rows"],
                     stats["matched"], stats["ambiguous"], stats["qualifying"], costs_json, rules_json))
        con.executemany("INSERT INTO sightings VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                        [(scan_date, o.key, o.name, o.edition, o.finish, o.ck_buy, o.ck_qty, o.ask_nm, o.ask_qty, o.net,
                          1 if getattr(o, "qualifies", True) else 0) for o in uniq.values()])


def last_scan(con, before: str | None = None):
    q = "SELECT * FROM scans" + (" WHERE scan_date < ?" if before else "") + " ORDER BY scan_date DESC LIMIT 1"
    r = con.execute(q, (before,) if before else ()).fetchone()
    return dict(r) if r else None


def persistence(con):
    """Per scan day: qualifying count, how many are new (not qualifying on the previous scan day), and the duration of
    every completed run of consecutive scan days a key qualified."""
    days = [r[0] for r in con.execute("SELECT scan_date FROM scans ORDER BY scan_date")]
    seen = {d: {r[0] for r in con.execute("SELECT key FROM sightings WHERE scan_date=? AND qualifies=1", (d,))}
            for d in days}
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
            min_retained_48h: float = 0.5, lookback_days: int = 14, hysteresis: float = 0.10,
            end: str | None = None):
    """Red-team (RT1) Stage A test over the 7 days ending on `end` (default: the latest scan).

    - new: distinct printings that reach `min_net` per card on a scan day inside the window and had not reached it on
      any scan in the `lookback_days` before that day. A price wobbling around the line counts once at most.
    - retained_48h: of the new printings whose scan two days later exists, the share still at min_net - hysteresis.
    - PASS: new >= min_new_per_week and retained_48h >= min_retained_48h. KILL: new < kill_below. Else BORDERLINE.
    - A verdict needs at least 6 scans inside the 7-day window and at least `lookback_days` - 2 scans in the
      look-back period before it, so "new" is judged against a real history. On a fresh install the first verdict
      therefore comes on about day 19-21; before that the status reads "collecting history". After the Mac has
      been off for a while it reads "insufficient recent scans" until the history fills in again."""
    D = dt.date.fromisoformat
    days = [r[0] for r in con.execute("SELECT scan_date FROM scans ORDER BY scan_date")]
    if end:
        days = [d for d in days if d <= end]
    if not days:
        return {"scan_days": 0, "window_scans": 0, "new_last_7_days": 0, "retained_48h": None, "status": "no data"}
    last = D(days[-1])
    lo = last - dt.timedelta(days=6)
    first_needed = lo - dt.timedelta(days=lookback_days)
    span = [d for d in days if D(d) >= first_needed]
    at = {d: {r[0]: r[1] for r in con.execute("SELECT key, net FROM sightings WHERE scan_date=?", (d,))} for d in span}
    good = {d: {k for k, n in at[d].items() if n >= min_net} for d in span}
    window = [d for d in span if D(d) >= lo]
    new_keys, kept, checked = set(), 0, 0
    for d in window:
        recent = set()
        for e in span:
            if D(d) - dt.timedelta(days=lookback_days) <= D(e) < D(d):
                recent |= good[e]
        fresh = good[d] - recent - new_keys
        new_keys |= fresh
        later = (D(d) + dt.timedelta(days=2)).isoformat()
        if later in at:
            checked += len(fresh)
            kept += sum(1 for k in fresh if at[later].get(k, -1e9) >= min_net - hysteresis)
    retained = round(kept / checked, 3) if checked else None
    look = [d for d in span if D(d) < lo]
    need_look = max(1, lookback_days - 2)
    if len(window) < 6:
        status = f"insufficient recent scans ({len(window)} of 7 days scanned in the window; 6 needed)"
    elif len(look) < need_look:
        status = (f"collecting history ({len(look)} of {need_look} look-back scans; "
                  f"a verdict needs {lookback_days} days of history before the 7-day window)")
    elif len(new_keys) < kill_below:
        status = "KILL"
    elif len(new_keys) >= min_new_per_week and retained is not None and retained >= min_retained_48h:
        status = "PASS"
    else:
        status = "BORDERLINE"
    return {"scan_days": len(days), "window_scans": len(window), "lookback_scans": len(look),
            "new_last_7_days": len(new_keys),
            "retained_48h": retained, "min_net": min_net, "needed": min_new_per_week, "kill_below": kill_below,
            "status": status}


def trade_summary(con):
    rows = con.execute("SELECT * FROM trades").fetchall()
    sold = [r for r in rows if r["sold_date"]]
    cost = sum((r["unit_cost"] or 0) * r["qty"] + (r["shipping_in"] or 0) for r in sold)
    pay = sum((r["unit_payout"] or 0) * r["qty"] - (r["shipping_out"] or 0) for r in sold)
    cards = sum(r["qty"] for r in sold)
    return {"lines": len(rows), "open_lines": len(rows) - len(sold), "cards_sold": cards,
            "realised_net": round(pay - cost, 2), "net_per_card": round((pay - cost) / cards, 2) if cards else None,
            "downgraded_cards": sum(r["qty"] for r in sold if r["downgraded"])}

