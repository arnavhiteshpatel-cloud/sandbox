"""SQLite storage. One table of entries; everything else is computed."""
from __future__ import annotations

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


def add(con, day: str, stream: str, kind: str, amount: float, label: str = "", note: str = "") -> int:
    date.fromisoformat(day)                     # raises ValueError on a bad date
    if kind in ("income", "expense", "hours", "visit") and amount < 0:
        raise ValueError(f"{kind} amount must be zero or positive (record refunds as an expense)")
    with con:
        cur = con.execute("INSERT INTO entries(day,stream,kind,amount,label,note) VALUES (?,?,?,?,?,?)",
                          (day, stream, kind, float(amount), label, note))
    return cur.lastrowid


def delete(con, entry_id: int) -> bool:
    with con:
        return con.execute("DELETE FROM entries WHERE id=?", (entry_id,)).rowcount > 0


def entries(con, stream: str | None = None):
    q, args = "SELECT * FROM entries", ()
    if stream:
        q, args = q + " WHERE stream=?", (stream,)
    return [dict(r) for r in con.execute(q + " ORDER BY day, id", args)]


def backup(db_path, keep: int = 30, today: str | None = None) -> Path:
    """Consistent copy via SQLite's backup API into backups/ledger_DATE.sqlite; keeps the newest `keep`."""
    db_path = Path(db_path)
    bdir = db_path.parent / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    dest = bdir / f"ledger_{today or date.today().isoformat()}.sqlite"
    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(dest)
    with dst:
        src.backup(dst)
    src.close()
    dst.close()
    for old in sorted(bdir.glob("ledger_*.sqlite"))[:-keep]:
        old.unlink()
    return dest


def restore(db_path, backup_file):
    shutil.copy2(backup_file, db_path)
