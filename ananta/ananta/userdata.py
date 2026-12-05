"""Private user data (user/user.db). Never leaves the machine unless the user exports it.

Private sessions are held only in memory (see server) and never written here.
Memory items are only stored when the user explicitly approves them; they can be reviewed, edited and deleted.
Deleted rows are overwritten (PRAGMA secure_delete) and the write-ahead log is emptied after each deletion, so
deleted text does not linger in free pages or in user.db-wal.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import time
import uuid
from pathlib import Path

from . import keychain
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
CREATE TABLE IF NOT EXISTS conversation_summaries(conversation_id TEXT PRIMARY KEY, title TEXT, text TEXT,
    created REAL, updated REAL, enabled INTEGER DEFAULT 1, edited INTEGER DEFAULT 0, forgotten INTEGER DEFAULT 0);
"""
# Columns added after a table was first created (added on open when missing).
_ADDED_COLUMNS = {"conversations": [("memory_state", "TEXT")], "devices": [("last_used", "REAL")]}

# Settings that are secrets: never exported, never returned by the API. On macOS they live in the Keychain and
# user.db only holds KEYCHAIN_MARK in their place (see keychain.py).
SECRET_SETTINGS = ("external_api_key",)
KEYCHAIN_MARK = "<in macOS Keychain>"
# Settings that describe this computer rather than the person; "erase everything" keeps them so that Ananta still
# starts with the model that is actually installed. Everything else (region, tradition, external model, API key,
# consent, UI preferences, memory switch, onboarding) is reset.
MACHINE_SETTINGS = ("llm_model", "llm_num_ctx", "embed_backend", "embed_model", "stt_backend", "stt_model",
                    "tts_backend", "lan_enabled")
# Tables that are not the person's writing: kept by a content-only erase.
_KEEP_ON_CONTENT_ERASE = ("settings", "devices")


def secure_file(path: Path, mode: int = 0o600) -> None:
    """Owner-only permissions (best effort: never fails the caller)."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def neutral_title(when: float | None = None) -> str:
    """A conversation title that says nothing about what was said ("Conversation · 5 Dec, 14:32"). Titles are shown
    in lists, on the home screen and in exports; the first words of a message can be the most private ones (D11)."""
    t = time.localtime(when if when is not None else time.time())
    return f"Conversation · {t.tm_mday} {time.strftime('%b, %H:%M', t)}"


def _auto_title(first_message: str) -> str:
    """The title older versions derived from the first message (to recognise and replace it)."""
    return first_message[:60] + ("…" if len(first_message) > 60 else "")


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
        self.path = Path(path or user_db_path())
        self.lock = threading.Lock()
        self._secrets: dict[str, str] = {}          # secrets read from the Keychain, cached for this process
        self._prepare_files()
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA secure_delete=ON")          # deleted content is overwritten, not just unlinked
        self.db.executescript(SCHEMA)
        self._migrate_columns()
        self.db.commit()
        self.secure_files()
        self._migrate_settings()
        self._migrate_secrets()
        self._migrate_titles()

    def _migrate_columns(self) -> None:
        for table, cols in _ADDED_COLUMNS.items():
            have = {r[1] for r in self.db.execute(f'PRAGMA table_info("{table}")').fetchall()}
            for name, typ in cols:
                if name not in have:
                    self.db.execute(f'ALTER TABLE "{table}" ADD COLUMN {name} {typ}')

    # -------------------------------------------------------------- files at rest (D11)
    def _prepare_files(self) -> None:
        """user/ is 0700 and user.db is created 0600 before SQLite opens it (SQLite gives its -wal and -shm files
        the database file's permissions), so no other account on this computer can read conversations."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        secure_file(self.path.parent, 0o700)
        if not self.path.exists():
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600))
            except FileExistsError:
                pass
            except OSError:
                pass

    def secure_files(self) -> None:
        for suffix in ("", "-wal", "-shm", "-journal"):
            p = self.path.with_name(self.path.name + suffix)
            if p.exists():
                secure_file(p)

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
    def _stored_settings(self) -> dict:
        """Settings as stored in user.db (secrets kept in the Keychain appear as KEYCHAIN_MARK)."""
        return {r["key"]: json.loads(r["value"]) for r in self._all("SELECT * FROM settings")}

    def get_settings(self) -> dict:
        out = self._stored_settings()
        for k in SECRET_SETTINGS:
            if out.get(k) == KEYCHAIN_MARK:
                if k not in self._secrets:
                    self._secrets[k] = keychain.get(keychain.SERVICE if k == "external_api_key" else k) or ""
                out[k] = self._secrets[k]
        return out

    def _put(self, k: str, v) -> None:
        self._q("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (k, json.dumps(v)))

    def set_settings(self, values: dict) -> dict:
        for k, v in values.items():
            if k in SECRET_SETTINGS:
                self._set_secret(k, v)
            else:
                self._put(k, v)
        return self.get_settings()

    def _set_secret(self, k: str, v) -> None:
        """A secret goes to the Keychain when there is one (user.db keeps only a marker); otherwise into user.db,
        which only this account can read. An empty value removes it from both."""
        v = str(v or "").strip()
        had_plain = self._stored_settings().get(k) not in (None, "", KEYCHAIN_MARK)
        self._secrets.pop(k, None)
        if not v:
            keychain.delete()
            self._put(k, "")
        elif keychain.available() and keychain.valid_secret(v):
            try:
                keychain.set(v)
                self._put(k, KEYCHAIN_MARK)
                self._secrets[k] = v
            except keychain.KeychainError:
                self._put(k, v)
        else:
            self._put(k, v)
        if had_plain:
            self._scrub()                    # the old plaintext value must not linger in free pages or the WAL

    def secret_storage(self, k: str = "external_api_key") -> str:
        """Where a secret is kept: 'keychain', 'user.db' or 'none' (for `ananta doctor`)."""
        v = self._stored_settings().get(k)
        return "keychain" if v == KEYCHAIN_MARK else ("user.db" if v else "none")

    def _migrate_secrets(self) -> None:
        """Move an API key stored in plain text by an older version into the Keychain (macOS only)."""
        if not keychain.available():
            return
        stored = self._stored_settings()
        for k in SECRET_SETTINGS:
            v = stored.get(k)
            if v and v != KEYCHAIN_MARK and keychain.valid_secret(str(v)):
                self._set_secret(k, v)

    def _migrate_titles(self) -> None:
        """Older versions titled a conversation with the first 60 characters of its first message. Replace those
        automatic titles (not ones the person chose) with neutral ones, once."""
        if self._stored_settings().get("_titles_neutral"):
            return
        rows = self._all("SELECT c.id, c.title, c.created, (SELECT m.content FROM messages m WHERE "
                         "m.conversation_id=c.id AND m.role='user' ORDER BY m.id LIMIT 1) AS first "
                         "FROM conversations c")
        changed = False
        for r in rows:
            if r["first"] and r["title"] == _auto_title(r["first"]):
                self._q("UPDATE conversations SET title=? WHERE id=?", (neutral_title(r["created"]), r["id"]))
                changed = True
        self._put("_titles_neutral", True)
        if changed:
            self._scrub()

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
        cur = self._stored_settings()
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
        try:
            c["memory_state"] = json.loads(c["memory_state"]) if c.get("memory_state") else None
        except ValueError:
            c["memory_state"] = None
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

    # Updates that replace personal text are scrubbed like deletions (audit PS6): the earlier wording (a corrected
    # fact, an edited journal entry, an old title) must not stay readable in user.db-wal until the next deletion.
    def set_case_file(self, cid: str, case: dict) -> None:
        self._q("UPDATE conversations SET case_file=? WHERE id=?", (json.dumps(case, ensure_ascii=False), cid))
        self._scrub()

    def set_memory_state(self, cid: str, state: dict) -> None:
        """The conversation's memory (facts ledger, summaries, citations, disclosures: guide/memory.py)."""
        self._q("UPDATE conversations SET memory_state=? WHERE id=?", (json.dumps(state, ensure_ascii=False), cid))
        self._scrub()

    def rename_conversation(self, cid: str, title: str) -> None:
        self._q("UPDATE conversations SET title=? WHERE id=?", (title, cid))
        self._scrub()

    def delete_conversation(self, cid: str) -> None:
        with self.lock:
            self.db.execute("DELETE FROM messages WHERE conversation_id=?", (cid,))
            self.db.execute("DELETE FROM conversations WHERE id=?", (cid,))
            self.db.execute("DELETE FROM conversation_summaries WHERE conversation_id=?", (cid,))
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

    def memory_item(self, mid: str) -> dict | None:
        rows = self._all("SELECT * FROM memory WHERE id=?", (mid,))
        return rows[0] if rows else None

    def update_memory(self, mid: str, text: str | None = None, enabled: bool | None = None,
                      kind: str | None = None) -> None:
        if text is not None:
            self._q("UPDATE memory SET text=?, updated=? WHERE id=?", (text, time.time(), mid))
            self._scrub()                    # the earlier wording must not linger in free pages or the WAL
        if enabled is not None:
            self._q("UPDATE memory SET enabled=? WHERE id=?", (1 if enabled else 0, mid))
        if kind is not None:
            self._q("UPDATE memory SET kind=? WHERE id=?", (kind, mid))

    def delete_memory(self, mid: str | None = None) -> int:
        """Forget one remembered item, or (mid None) all of them."""
        cur = self._q("DELETE FROM memory WHERE id=?", (mid,)) if mid else self._q("DELETE FROM memory")
        self._scrub()
        return cur.rowcount

    # -------------------------------------------------------------- summaries of earlier conversations (opt-in)
    # Written only while memory is on (server), from the conversation's case file without crisis or third-party
    # sensitive details (guide/memory.py: conversation_digest). A summary the person edited is not overwritten; one
    # they deleted is not written again ("forgotten") unless they ask; deleting the conversation deletes it.
    def conversation_summaries(self, enabled_only: bool = False) -> list[dict]:
        return self._all("SELECT conversation_id, title, text, created, updated, enabled, edited "
                         "FROM conversation_summaries WHERE forgotten=0" + (" AND enabled=1" if enabled_only else "") +
                         " ORDER BY updated DESC")

    def conversation_summary(self, cid: str) -> dict | None:
        rows = self._all("SELECT * FROM conversation_summaries WHERE conversation_id=?", (cid,))
        return rows[0] if rows else None

    def upsert_conversation_summary(self, cid: str, title: str, text: str) -> bool:
        """Store or refresh the automatic summary of a conversation; False when the person edited or forgot it."""
        cur = self.conversation_summary(cid)
        now = time.time()
        if cur is None:
            self._q("INSERT INTO conversation_summaries(conversation_id,title,text,created,updated) VALUES(?,?,?,?,?)",
                    (cid, title, text, now, now))
            return True
        if cur.get("forgotten") or cur.get("edited"):
            return False
        if cur.get("text") != text or cur.get("title") != title:
            self._q("UPDATE conversation_summaries SET title=?, text=?, updated=? WHERE conversation_id=?",
                    (title, text, now, cid))
        return True

    def update_conversation_summary(self, cid: str, text: str | None = None, enabled: bool | None = None) -> bool:
        if self.conversation_summary(cid) is None:
            return False
        if text is not None:
            self._q("UPDATE conversation_summaries SET text=?, edited=1, forgotten=0, updated=? WHERE conversation_id=?",
                    (text, time.time(), cid))
            self._scrub()
        if enabled is not None:
            self._q("UPDATE conversation_summaries SET enabled=? WHERE conversation_id=?", (1 if enabled else 0, cid))
        return True

    def forget_conversation_summary(self, cid: str | None = None) -> int:
        """Delete the summary of one conversation (or of all): its text is erased and it is not written again."""
        if cid:
            cur = self._q("UPDATE conversation_summaries SET text='', title='', enabled=0, forgotten=1 "
                          "WHERE conversation_id=?", (cid,))
        else:
            cur = self._q("UPDATE conversation_summaries SET text='', title='', enabled=0, forgotten=1")
        self._scrub()
        return cur.rowcount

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
            self._scrub()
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
            self._scrub()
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
        self._q("INSERT INTO devices(id,token_hash,label,created,last_used) VALUES(?,?,?,?,?)",
                (did, self._token_hash(token), label, now, now))
        return {"id": did, "label": label, "created": now, "last_used": now}

    def device_for_token(self, token: str | None, max_idle: float | None = None) -> dict | None:
        """The paired device with this cookie token. A device unused for longer than `max_idle` seconds is unpaired
        (audit PS5: a phone lost unnoticed does not stay authorised indefinitely)."""
        if not token:
            return None
        rows = self._all("SELECT id, label, created, last_used FROM devices WHERE token_hash=?",
                         (self._token_hash(token),))
        if not rows:
            return None
        d = rows[0]
        if max_idle is not None and time.time() - float(d.get("last_used") or d.get("created") or 0) > max_idle:
            self.delete_devices(d["id"])
            return None
        return d

    def touch_device(self, did: str) -> None:
        self._q("UPDATE devices SET last_used=? WHERE id=?", (time.time(), did))

    def devices(self) -> list[dict]:
        return self._all("SELECT id, label, created, last_used FROM devices ORDER BY created DESC")

    def delete_devices(self, did: str | None = None) -> int:
        """Unpair one device, or every device."""
        cur = self._q("DELETE FROM devices WHERE id=?", (did,)) if did else self._q("DELETE FROM devices")
        return cur.rowcount

    # -------------------------------------------------------------- export / erase
    def _tables(self) -> list[str]:
        """Every ordinary table and every virtual table (not the virtual tables' own shadow tables)."""
        rows = self._all("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        virtual = [r["name"] for r in rows if (r["sql"] or "").upper().startswith("CREATE VIRTUAL TABLE")]
        return [r["name"] for r in rows
                if r["name"] in virtual or not any(r["name"].startswith(v + "_") for v in virtual)]

    def export_all(self) -> dict:
        """Everything the person wrote or kept, for them to take away. Secrets (the external API key) are masked;
        paired devices are not included (they are this computer's configuration, not the person's writing)."""
        out = {"exported_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "conversations": []}
        for c in self.conversations():
            out["conversations"].append(self.conversation(c["id"]))
        for t in ("memory", "bookmarks", "notes", "journal", "history", "study_progress"):
            out[t] = self._all(f"SELECT * FROM {t} ORDER BY rowid")
        for t in self._tables():          # tables added later (e.g. conversation memory) are exported too
            if t not in out and t not in ("conversations", "messages", "settings", "devices"):
                try:
                    out[t] = self._all(f'SELECT * FROM "{t}"')
                except sqlite3.Error:
                    pass
        settings = []
        for r in self._all("SELECT * FROM settings ORDER BY key"):
            if r["key"] in SECRET_SETTINGS:
                r["value"] = json.dumps("set" if json.loads(r["value"] or "null") else "")
            settings.append(r)
        out["settings"] = settings
        return out

    def erase_all(self, everything: bool = False) -> dict:
        """Erase the person's content: conversations, memory, bookmarks, notes, journal, reading history, study
        progress, and any table added later. With `everything`, also every paired device, the external API key
        (in the Keychain too), the consent record and all personal settings (MACHINE_SETTINGS are kept).
        Deleted pages are overwritten, the database is rebuilt (VACUUM) and the write-ahead log emptied."""
        keep = ("settings",) if everything else _KEEP_ON_CONTENT_ERASE
        tables = [t for t in self._tables() if t not in keep]
        removed_key = False
        with self.lock:
            for t in tables:
                self.db.execute(f'DELETE FROM "{t}"')
            if everything:
                machine = {r["key"]: r["value"] for r in self.db.execute("SELECT key, value FROM settings")
                           if r["key"] in MACHINE_SETTINGS}
                self.db.execute("DELETE FROM settings")
                for k, v in machine.items():
                    self.db.execute("INSERT INTO settings(key,value) VALUES(?,?)", (k, v))
                self.db.execute("INSERT INTO settings(key,value) VALUES('_titles_neutral', 'true')")
                # the old migration must not run again and move a Claude model id into external_model
                self.db.execute("INSERT INTO settings(key,value) VALUES('external_model', '\"\"')")
            self.db.commit()
            self.db.execute("VACUUM")
        if everything:
            self._secrets.clear()
            removed_key = keychain.delete()
        self._scrub()
        self.secure_files()
        return {"tables": tables, "keychain_key_removed": removed_key}
