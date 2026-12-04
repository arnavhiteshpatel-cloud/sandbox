"""Private user data (user/user.db). Never leaves the machine unless the user exports it.

Private sessions are held only in memory (see server) and never written here.
Memory items are only stored when the user explicitly approves them; they can be reviewed, edited and deleted.
Deleted rows are overwritten (PRAGMA secure_delete) and the write-ahead log is emptied after each deletion, so
deleted text does not linger in free pages or in user.db-wal.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
import uuid

from .paths import user_db_path

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY, title TEXT, created REAL, updated REAL,
    case_file TEXT, archived INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, conversation_id TEXT, role TEXT, content TEXT,
    created REAL, meta TEXT);
CREATE INDEX IF NOT EXISTS ix_msg_conv ON messages(conversation_id, id);
CREATE TABLE IF NOT EXISTS memory(id TEXT PRIMARY KEY, text TEXT, kind TEXT, created REAL, updated REAL,
    source_conversation TEXT, enabled INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS bookmarks(id TEXT PRIMARY KEY, pid TEXT, label TEXT, note TEXT, collection TEXT,
    created REAL);
CREATE TABLE IF NOT EXISTS notes(id TEXT PRIMARY KEY, pid TEXT, text TEXT, created REAL, updated REAL);
CREATE TABLE IF NOT EXISTS journal(id TEXT PRIMARY KEY, title TEXT, text TEXT, created REAL, updated REAL,
    linked TEXT);
CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, pid TEXT, edition_id TEXT, opened REAL);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS devices(id TEXT PRIMARY KEY, token_hash TEXT UNIQUE, label TEXT, created REAL);
CREATE TABLE IF NOT EXISTS study_progress(path_id TEXT, step INTEGER, read_at REAL, PRIMARY KEY(path_id, step));
"""

# Settings that are secrets: never exported, never returned by the API.
SECRET_SETTINGS = ("external_api_key",)


def _id() -> str:
    return uuid.uuid4().hex[:16]


def merge_dicts(base: dict, patch: dict) -> dict:
    """Nested dicts merge key by key (so two devices changing different preferences don't overwrite each other);
    a value of None removes the key; anything else replaces."""
    out = dict(base)
    for k, v in patch.items():
        if v is None:
            out.pop(k, None)
        elif isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge_dicts(out[k], v)
        else:
            out[k] = v
    return out


class UserData:
    def __init__(self, path=None):
        self.path = path or user_db_path()
        self.lock = threading.Lock()
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA secure_delete=ON")          # deleted content is overwritten, not just unlinked
        self.db.executescript(SCHEMA)
        self.db.commit()
        self._migrate_settings()

    def _q(self, sql, args=()):
        with self.lock:
            cur = self.db.execute(sql, args)
            self.db.commit()
            return cur

    def _all(self, sql, args=()):
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, args).fetchall()]

    def _scrub(self) -> None:
        """After deleting personal data: copy the zeroed pages into user.db and empty the write-ahead log, which
        still holds the earlier versions of those pages."""
        with self.lock:
            try:
                self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
            except sqlite3.Error:
                pass

    # -------------------------------------------------------------- settings
    def get_settings(self) -> dict:
        return {r["key"]: json.loads(r["value"]) for r in self._all("SELECT * FROM settings")}

    def set_settings(self, values: dict) -> dict:
        for k, v in values.items():
            self._q("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (k, json.dumps(v)))
        return self.get_settings()

    def extra(self) -> dict:
        cur = self.get_settings().get("extra")
        return cur if isinstance(cur, dict) else {}

    def update_extra(self, patch: dict) -> dict:
        """Merge `patch` into the free-form `extra` settings (UI preferences shared by the user's devices)."""
        return self.set_settings({"extra": merge_dicts(self.extra(), patch)})

    def _migrate_settings(self) -> None:
        """v2: the external (Anthropic) model gets its own `external_model` setting; `llm_model` is only ever the
        local model. Older versions kept a Claude model id in `llm_model` while the external provider was on (and
        sometimes left it there after it was turned off), which would then be sent to Ollama."""
        cur = self.get_settings()
        if "external_model" in cur:
            return
        llm_model = str(cur.get("llm_model") or "")
        looks_external = llm_model.lower().startswith(("claude", "anthropic"))
        upd = {"external_model": llm_model if (looks_external or cur.get("llm_provider") == "anthropic") else ""}
        if upd["external_model"]:
            upd["llm_model"] = ""          # the local model falls back to the hardware recommendation
        self.set_settings(upd)

    # -------------------------------------------------------------- conversations
    def create_conversation(self, title: str = "New conversation") -> dict:
        cid, now = _id(), time.time()
        self._q("INSERT INTO conversations(id,title,created,updated) VALUES(?,?,?,?)", (cid, title, now, now))
        return {"id": cid, "title": title, "created": now, "updated": now}

    def conversations(self) -> list[dict]:
        return self._all("SELECT c.id, c.title, c.created, c.updated, "
                         "(SELECT count(*) FROM messages m WHERE m.conversation_id=c.id) AS n "
                         "FROM conversations c WHERE archived=0 ORDER BY updated DESC")

    def conversation(self, cid: str) -> dict | None:
        rows = self._all("SELECT * FROM conversations WHERE id=?", (cid,))
        if not rows:
            return None
        c = rows[0]
        c["case_file"] = json.loads(c["case_file"]) if c.get("case_file") else None
        c["messages"] = []
        for m in self._all("SELECT * FROM messages WHERE conversation_id=? ORDER BY id", (cid,)):
            m["meta"] = json.loads(m["meta"]) if m.get("meta") else {}
            c["messages"].append(m)
        return c

    def add_message(self, cid: str, role: str, content: str, meta: dict | None = None) -> int:
        now = time.time()
        cur = self._q("INSERT INTO messages(conversation_id,role,content,created,meta) VALUES(?,?,?,?,?)",
                      (cid, role, content, now, json.dumps(meta, ensure_ascii=False) if meta else None))
        self._q("UPDATE conversations SET updated=? WHERE id=?", (now, cid))
        return cur.lastrowid

    def set_case_file(self, cid: str, case: dict) -> None:
        self._q("UPDATE conversations SET case_file=? WHERE id=?", (json.dumps(case, ensure_ascii=False), cid))

    def rename_conversation(self, cid: str, title: str) -> None:
        self._q("UPDATE conversations SET title=? WHERE id=?", (title, cid))

    def delete_conversation(self, cid: str) -> None:
        with self.lock:
            self.db.execute("DELETE FROM messages WHERE conversation_id=?", (cid,))
            self.db.execute("DELETE FROM conversations WHERE id=?", (cid,))
            self.db.commit()
        self._scrub()

    # -------------------------------------------------------------- memory (opt-in)
    def memory(self, enabled_only: bool = False) -> list[dict]:
        return self._all("SELECT * FROM memory" + (" WHERE enabled=1" if enabled_only else "") +
                         " ORDER BY updated DESC")

    def add_memory(self, text: str, kind: str = "note", source_conversation: str | None = None) -> dict:
        mid, now = _id(), time.time()
        self._q("INSERT INTO memory(id,text,kind,created,updated,source_conversation) VALUES(?,?,?,?,?,?)",
                (mid, text, kind, now, now, source_conversation))
        return {"id": mid, "text": text, "kind": kind}

    def update_memory(self, mid: str, text: str | None = None, enabled: bool | None = None) -> None:
        if text is not None:
            self._q("UPDATE memory SET text=?, updated=? WHERE id=?", (text, time.time(), mid))
        if enabled is not None:
            self._q("UPDATE memory SET enabled=? WHERE id=?", (1 if enabled else 0, mid))

    def delete_memory(self, mid: str) -> None:
        self._q("DELETE FROM memory WHERE id=?", (mid,))
        self._scrub()

    # -------------------------------------------------------------- study
    def bookmarks(self) -> list[dict]:
        return self._all("SELECT * FROM bookmarks ORDER BY created DESC")

    def add_bookmark(self, pid: str, label: str = "", note: str = "", collection: str = "") -> dict:
        bid = _id()
        self._q("INSERT INTO bookmarks VALUES(?,?,?,?,?,?)", (bid, pid, label, note, collection, time.time()))
        return {"id": bid}

    def delete_bookmark(self, bid: str) -> None:
        self._q("DELETE FROM bookmarks WHERE id=?", (bid,))
        self._scrub()

    def notes(self, pid: str | None = None) -> list[dict]:
        if pid:
            return self._all("SELECT * FROM notes WHERE pid=? ORDER BY updated DESC", (pid,))
        return self._all("SELECT * FROM notes ORDER BY updated DESC")

    def save_note(self, pid: str, text: str, nid: str | None = None) -> dict:
        now = time.time()
        if nid:
            self._q("UPDATE notes SET text=?, updated=? WHERE id=?", (text, now, nid))
            return {"id": nid}
        nid = _id()
        self._q("INSERT INTO notes VALUES(?,?,?,?,?)", (nid, pid, text, now, now))
        return {"id": nid}

    def delete_note(self, nid: str) -> None:
        self._q("DELETE FROM notes WHERE id=?", (nid,))
        self._scrub()

    def journal(self) -> list[dict]:
        return self._all("SELECT * FROM journal ORDER BY updated DESC")

    def save_journal(self, title: str, text: str, jid: str | None = None) -> dict:
        now = time.time()
        if jid:
            self._q("UPDATE journal SET title=?, text=?, updated=? WHERE id=?", (title, text, now, jid))
            return {"id": jid}
        jid = _id()
        self._q("INSERT INTO journal(id,title,text,created,updated) VALUES(?,?,?,?,?)", (jid, title, text, now, now))
        return {"id": jid}

    def delete_journal(self, jid: str) -> None:
        self._q("DELETE FROM journal WHERE id=?", (jid,))
        self._scrub()

    def log_open(self, pid: str, edition_id: str) -> None:
        self._q("INSERT INTO history(pid,edition_id,opened) VALUES(?,?,?)", (pid, edition_id, time.time()))

    def reading_history(self, limit: int = 50) -> list[dict]:
        return self._all("SELECT pid, edition_id, max(opened) AS opened FROM history GROUP BY pid "
                         "ORDER BY opened DESC LIMIT ?", (limit,))

    def delete_history(self, pid: str | None = None) -> int:
        """Forget one passage from the reading history (every time it was opened), or all of it."""
        cur = self._q("DELETE FROM history WHERE pid=?", (pid,)) if pid else self._q("DELETE FROM history")
        self._scrub()
        return cur.rowcount

    # -------------------------------------------------------------- study paths: steps marked read (nothing else)
    def study_progress(self, path_id: str | None = None) -> dict[str, list[int]]:
        rows = (self._all("SELECT path_id, step FROM study_progress WHERE path_id=? ORDER BY step", (path_id,))
                if path_id else self._all("SELECT path_id, step FROM study_progress ORDER BY path_id, step"))
        out: dict[str, list[int]] = {}
        for r in rows:
            out.setdefault(r["path_id"], []).append(r["step"])
        return out

    def set_step_read(self, path_id: str, step: int, read: bool = True) -> list[int]:
        if read:
            self._q("INSERT INTO study_progress(path_id,step,read_at) VALUES(?,?,?) ON CONFLICT(path_id,step) DO NOTHING",
                    (path_id, int(step), time.time()))
        else:
            self._q("DELETE FROM study_progress WHERE path_id=? AND step=?", (path_id, int(step)))
        return self.study_progress(path_id).get(path_id, [])

    # -------------------------------------------------------------- paired devices (LAN mode)
    # Only a hash of each device's cookie token is stored, so reading user.db does not let anyone pose as a device.
    @staticmethod
    def _token_hash(token: str) -> str:
        return hashlib.sha256(str(token).encode()).hexdigest()

    def add_device(self, token: str, label: str = "") -> dict:
        did, now = _id(), time.time()
        self._q("INSERT INTO devices(id,token_hash,label,created) VALUES(?,?,?,?)",
                (did, self._token_hash(token), label, now))
        return {"id": did, "label": label, "created": now}

    def device_for_token(self, token: str | None) -> dict | None:
        if not token:
            return None
        rows = self._all("SELECT id, label, created FROM devices WHERE token_hash=?", (self._token_hash(token),))
        return rows[0] if rows else None

    def devices(self) -> list[dict]:
        return self._all("SELECT id, label, created FROM devices ORDER BY created DESC")

    def delete_devices(self, did: str | None = None) -> int:
        """Unpair one device, or every device."""
        cur = self._q("DELETE FROM devices WHERE id=?", (did,)) if did else self._q("DELETE FROM devices")
        return cur.rowcount

    # -------------------------------------------------------------- export / erase
    def export_all(self) -> dict:
        """Everything the person wrote or kept, for them to take away. Secrets (the external API key) are masked."""
        out = {"exported_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "conversations": []}
        for c in self.conversations():
            out["conversations"].append(self.conversation(c["id"]))
        for t in ("memory", "bookmarks", "notes", "journal", "history", "study_progress"):
            out[t] = self._all(f"SELECT * FROM {t} ORDER BY rowid")
        settings = []
        for r in self._all("SELECT * FROM settings ORDER BY key"):
            if r["key"] in SECRET_SETTINGS:
                r["value"] = json.dumps("set" if json.loads(r["value"] or "null") else "")
            settings.append(r)
        out["settings"] = settings
        return out

    def erase_all(self) -> None:
        for t in ("messages", "conversations", "memory", "bookmarks", "notes", "journal", "history", "study_progress"):
            self._q(f"DELETE FROM {t}")
        with self.lock:
            self.db.execute("VACUUM")
        self._scrub()
