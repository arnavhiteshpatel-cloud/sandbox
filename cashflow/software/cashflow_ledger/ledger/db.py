"""SQLite storage. One table of entries; everything else is computed."""
from __future__ import annotations

import math
import shutil
import sqlite3
from datetime import date
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  day TEXT NOT NULL,                 -- YYYY-MM-DD
  stream TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('income','expense','hours','count','visit')),
  amount REAL NOT NULL,              -- dollars for income/expense, hours for hours, n for count/visit
  label TEXT DEFAULT '',             -- counter name for kind=count
  note TEXT DEFAULT '',
  created TEXT DEFAULT (datetime('now')));
CREATE INDEX IF NOT EXISTS entries_stream_day ON entries(stream, day);
"""


def connect(path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def check_date(day: str) -> str:
    """Accept only YYYY-MM-DD. (Python 3.11+ also accepts forms like 20270104 or 2027-W02-1, which would break
    month grouping and make the ledger unreadable under the macOS system Python 3.9.)"""
    try:
        ok = date.fromisoformat(day).isoformat() == day
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise ValueError(f"dates must look like 2027-01-04, got {day!r}")
    return day


def _check(day: str, kind: str, amount: float):
    check_date(day)
    if not math.isfinite(amount):
        raise ValueError(f"amount must be a normal number, got {amount}")
    if kind in ("income", "expense", "hours", "visit") and amount < 0:
        raise ValueError(f"{kind} amount must be zero or positive (record refunds as an expense)")


def add(con, day: str, stream: str, kind: str, amount: float, label: str = "", note: str = "") -> int:
    return add_many(con, [(day, stream, kind, amount, label, note)])[0]


def add_many(con, rows):
    """Validate every row first, then insert them all in one transaction (all or nothing)."""
    rows = [(d, s, k, float(a), l, n) for d, s, k, a, l, n in rows]
    for d, s, k, a, _l, _n in rows:
        _check(d, k, a)
    ids = []
    with con:
        for r in rows:
            ids.append(con.execute("INSERT INTO entries(day,stream,kind,amount,label,note) VALUES (?,?,?,?,?,?)", r).lastrowid)
    return ids


def delete(con, entry_id: int) -> bool:
    with con:
        return con.execute("DELETE FROM entries WHERE id=?", (entry_id,)).rowcount > 0


def entries(con, stream: str | None = None):
    q, args = "SELECT * FROM entries", ()
    if stream:
        q, args = q + " WHERE stream=?", (stream,)
    return [dict(r) for r in con.execute(q + " ORDER BY day, id", args)]


def backup(db_path, keep: int = 30, stamp: str | None = None, keep_latest: int = 5) -> Path:
    """Consistent copy via SQLite's backup API into backups/ledger_YYYY-MM-DD_HHMMSS.sqlite (the real time it was
    taken). Keeps the last backup of each of the newest `keep` days, plus the newest `keep_latest` backups, so a
    burst of manual runs can't push out last week's copies."""
    from datetime import datetime
    db_path = Path(db_path)
    bdir = db_path.parent / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    dest = bdir / f"ledger_{stamp or datetime.now().strftime('%Y-%m-%d_%H%M%S')}.sqlite"
    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(dest)
    with dst:
        src.backup(dst)
    src.close()
    dst.close()
    files = sorted(bdir.glob("ledger_*.sqlite"))
    last_of_day = {}
    for f in files:                                   # sorted, so the last file seen for a day is its latest
        last_of_day[f.stem[7:17]] = f
    keepers = {last_of_day[d] for d in sorted(last_of_day)[-keep:]} | set(files[-keep_latest:])
    for f in files:
        if f not in keepers:
            f.unlink()
    return dest


def restore(db_path, backup_file):
    shutil.copy2(backup_file, db_path)
