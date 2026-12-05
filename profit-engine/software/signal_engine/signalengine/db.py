"""SQLite storage. One file, no server. Schema is created on first use and migrations are additive."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY, source_id TEXT NOT NULL, started_at TEXT NOT NULL, finished_at TEXT,
  status TEXT, fetched INTEGER DEFAULT 0, new_records INTEGER DEFAULT 0, error TEXT);
CREATE TABLE IF NOT EXISTS records (
  id INTEGER PRIMARY KEY, source_id TEXT NOT NULL, source_record_id TEXT NOT NULL,
  fetched_at TEXT NOT NULL, record_date TEXT, source_url TEXT, raw_json TEXT NOT NULL,
  UNIQUE(source_id, source_record_id));
CREATE TABLE IF NOT EXISTS entities (
  id INTEGER PRIMARY KEY, norm_name TEXT NOT NULL, display_name TEXT NOT NULL, state TEXT, city TEXT,
  zip TEXT, email TEXT, phone TEXT, website TEXT, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL,
  ids_json TEXT DEFAULT '{}');
CREATE INDEX IF NOT EXISTS ix_entities_name ON entities(norm_name, state);
CREATE TABLE IF NOT EXISTS signals (
  id INTEGER PRIMARY KEY, entity_id INTEGER NOT NULL REFERENCES entities(id), record_id INTEGER REFERENCES records(id),
  source_id TEXT NOT NULL, signal_type TEXT NOT NULL, signal_date TEXT NOT NULL, state TEXT, city TEXT, zip TEXT,
  amount REAL, category TEXT, title TEXT, details_json TEXT DEFAULT '{}', source_url TEXT, created_at TEXT NOT NULL,
  UNIQUE(source_id, record_id, signal_type, entity_id));
CREATE INDEX IF NOT EXISTS ix_signals_entity ON signals(entity_id);
CREATE INDEX IF NOT EXISTS ix_signals_type_date ON signals(signal_type, signal_date);
CREATE TABLE IF NOT EXISTS snapshots (
  source_id TEXT NOT NULL, key TEXT NOT NULL, snapshot_date TEXT NOT NULL, value_json TEXT NOT NULL,
  PRIMARY KEY(source_id, key, snapshot_date));
CREATE TABLE IF NOT EXISTS scores (
  entity_id INTEGER NOT NULL, need TEXT NOT NULL, score REAL NOT NULL, tier TEXT NOT NULL,
  explanation_json TEXT NOT NULL, computed_at TEXT NOT NULL, PRIMARY KEY(entity_id, need));
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS entity_ids (
  id_key TEXT NOT NULL, id_value TEXT NOT NULL, entity_id INTEGER NOT NULL REFERENCES entities(id),
  PRIMARY KEY(id_key, id_value));
CREATE TABLE IF NOT EXISTS lead_status (
  entity_id INTEGER NOT NULL, need TEXT NOT NULL, status TEXT NOT NULL, note TEXT, updated_at TEXT NOT NULL,
  PRIMARY KEY(entity_id, need));
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect(path: str | Path) -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path), timeout=120)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    _migrate(con)
    return con


def _migrate(con):
    """In-place upgrades for databases created by older versions (idempotent)."""
    sql = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='signals'").fetchone()[0]
    if "signal_type, entity_id)" not in sql.replace("\n", " "):
        # audit SE-01: one signal per (record, type) silently dropped every contact after the first on a permit
        con.executescript("""
        BEGIN;
        ALTER TABLE signals RENAME TO signals_old;
        CREATE TABLE signals (
          id INTEGER PRIMARY KEY, entity_id INTEGER NOT NULL REFERENCES entities(id), record_id INTEGER REFERENCES records(id),
          source_id TEXT NOT NULL, signal_type TEXT NOT NULL, signal_date TEXT NOT NULL, state TEXT, city TEXT, zip TEXT,
          amount REAL, category TEXT, title TEXT, details_json TEXT DEFAULT '{}', source_url TEXT, created_at TEXT NOT NULL,
          UNIQUE(source_id, record_id, signal_type, entity_id));
        INSERT INTO signals SELECT * FROM signals_old;
        DROP TABLE signals_old;
        CREATE INDEX IF NOT EXISTS ix_signals_entity ON signals(entity_id);
        CREATE INDEX IF NOT EXISTS ix_signals_type_date ON signals(signal_type, signal_date);
        COMMIT;""")
    if not con.execute("SELECT 1 FROM entity_ids LIMIT 1").fetchone() and \
            con.execute("SELECT 1 FROM entities WHERE ids_json NOT IN ('{}', '') LIMIT 1").fetchone():
        # audit SE-11: indexed identifier lookup instead of a JSON scan of every entity
        for e in con.execute("SELECT id, ids_json FROM entities").fetchall():
            for k, v in json.loads(e["ids_json"] or "{}").items():
                con.execute("INSERT OR IGNORE INTO entity_ids(id_key, id_value, entity_id) VALUES (?,?,?)", (k, str(v), e["id"]))
        con.commit()


def insert_record(con, source_id: str, source_record_id: str, record_date: str | None,
                  source_url: str | None, raw: dict) -> tuple[int, bool]:
    """Returns (record_id, is_new). Existing records are refreshed (raw updated) but keep their id."""
    cur = con.execute("SELECT id, raw_json FROM records WHERE source_id=? AND source_record_id=?",
                      (source_id, source_record_id))
    row = cur.fetchone()
    raw_json = json.dumps(raw, sort_keys=True)
    if row:
        if row["raw_json"] != raw_json:
            con.execute("UPDATE records SET raw_json=?, fetched_at=?, record_date=? WHERE id=?",
                        (raw_json, now_iso(), record_date, row["id"]))
        if source_url:
            con.execute("UPDATE records SET source_url=? WHERE id=? AND IFNULL(source_url,'') != ?",
                        (source_url, row["id"], source_url))
        return row["id"], False
    cur = con.execute(
        "INSERT INTO records(source_id, source_record_id, fetched_at, record_date, source_url, raw_json) "
        "VALUES (?,?,?,?,?,?)", (source_id, source_record_id, now_iso(), record_date, source_url, raw_json))
    return cur.lastrowid, True
