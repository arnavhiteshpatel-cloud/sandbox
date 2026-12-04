"""Speaker attribution for dialogue texts (knowledge/speakers.json).

`build_speakers(db)` fills the `speakers` table of library.db:
    speakers(work_id, ref, speaker_id, speaker, addressee, also, note)
from the explicit "X uvāca" markers in the listed source edition, carried forward until the next marker, with
manual overrides for speech reported inside narration. Nothing is guessed for works that are not listed.

`SpeakerIndex` answers "who speaks Gītā 11.41?" and "which speaker does the word 'Krishna' name?" — used by the
source cards and by the misattribution check in guide/verify.py.
"""
from __future__ import annotations

import json
import re
import sqlite3

from .paths import REPO_ROOT
from .textutil import fold

RULES_PATH = REPO_ROOT / "knowledge" / "speakers.json"


def load_rules() -> dict:
    if not RULES_PATH.exists():
        return {}
    d = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


def _ref_key(ref: str) -> tuple:
    return tuple(int(x) if x.isdigit() else x for x in re.split(r"[.]", ref))


def build_speakers(db: sqlite3.Connection, rules: dict | None = None) -> int:
    rules = rules if rules is not None else load_rules()
    db.execute("DROP TABLE IF EXISTS speakers")
    db.execute("CREATE TABLE speakers(work_id TEXT, ref TEXT, speaker_id TEXT, speaker TEXT, addressee TEXT, "
               "also TEXT, note TEXT, PRIMARY KEY(work_id, ref))")
    n = 0
    for wid, r in rules.items():
        markers = r.get("markers", {})
        spk = r.get("speakers", {})
        rows = db.execute("SELECT ref, text FROM passages WHERE edition_id=? ORDER BY seq",
                          (r["source_edition"],)).fetchall()
        if not rows:
            continue
        overrides = []
        for o in r.get("overrides", []):
            overrides.append((_ref_key(o["from"]), _ref_key(o["to"]), o))
        cur = None
        for ref, text in rows:
            head = text.strip()[:40]
            for m, sid in markers.items():
                if head.startswith(m):
                    cur = sid
                    break
            sid, also, note = cur, [], None
            k = _ref_key(ref)
            for a, b, o in overrides:
                if a <= k <= b:
                    sid, also, note = o["speaker"], o.get("also", []), o.get("note")
            if not sid:
                continue
            info = spk.get(sid, {})
            db.execute("INSERT OR REPLACE INTO speakers VALUES(?,?,?,?,?,?,?)",
                       (wid, ref, sid, info.get("name", sid), info.get("addressee"), json.dumps(also), note))
            n += 1
    db.commit()
    return n


class SpeakerIndex:
    """Read side. `db` is a read-only library connection (may lack the table on old builds)."""

    def __init__(self, db: sqlite3.Connection, rules: dict | None = None):
        self.db = db
        self.rules = rules if rules is not None else load_rules()
        self.ok = bool(db.execute("SELECT 1 FROM sqlite_master WHERE name='speakers'").fetchone())
        # folded alias -> (work_id, speaker_id); longest aliases first for matching
        self.alias: dict[str, dict[str, str]] = {}
        for wid, r in self.rules.items():
            for sid, info in r.get("speakers", {}).items():
                for a in info.get("aliases", []) + [info.get("name", "")]:
                    if a:
                        self.alias.setdefault(fold(a), {})[wid] = sid

    def works(self) -> set[str]:
        return set(self.rules)

    def name(self, wid: str, sid: str) -> str:
        return self.rules.get(wid, {}).get("speakers", {}).get(sid, {}).get("name", sid)

    def for_refs(self, wid: str, refs: list[str]) -> list[dict]:
        """Distinct speakers (in order) for a run of refs, each {id, name, addressee, also, note}."""
        if not self.ok or wid not in self.rules:
            return []
        out, seen = [], set()
        for ref in refs:
            row = self.db.execute("SELECT speaker_id, speaker, addressee, also, note FROM speakers "
                                  "WHERE work_id=? AND ref=?", (wid, ref)).fetchone()
            if not row:
                continue
            sid = row[0]
            if sid in seen:
                continue
            seen.add(sid)
            out.append({"id": sid, "name": row[1], "addressee": row[2], "also": json.loads(row[3] or "[]"),
                        "note": row[4]})
        return out

    def resolve_alias(self, surface: str, wid: str) -> str | None:
        m = self.alias.get(fold(surface))
        return m.get(wid) if m else None
