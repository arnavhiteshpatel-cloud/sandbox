"""Ananta local server (FastAPI).

Binds to 127.0.0.1 by default. When started with --lan, other devices (the user's iPhone) may connect, but every
non-loopback request must carry the pairing token (cookie set by visiting /pair?token=…, shown on the Mac).
Nothing here calls the internet except: the optional external LLM provider (only after explicit consent), and
model downloads the user starts from Settings.
"""
from __future__ import annotations

import json
import secrets
import threading
import time
import traceback
from pathlib import Path

from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from ..catalog import Catalog
from ..config import VERSION, Settings, chip, ram_gb, recommended_llm
from ..guide.knowledge import Knowledge
from ..guide.pipeline import Guide, GuideOptions
from ..guide.safety import resources_for
from ..library import connect
from ..llm.client import LLM, LLMConfig
from ..paths import REPO_ROOT, ananta_home, library_db_path
from ..search.core import Library, Retriever
from ..search.embed import EmbedConfig, Embedder, VectorIndex
from ..userdata import UserData, merge_dicts

WEB = REPO_ROOT / "web"
DEFAULT_EXTERNAL_MODEL = "claude-sonnet-5-5"
EXTRA_MAX_BYTES = 32 * 1024          # UI preferences only; not a general-purpose store


class State:
    def __init__(self):
        self.user = UserData()
        self.settings = Settings.load(self.user.get_settings())
        self.lock = threading.Lock()
        self.private: dict[str, dict] = {}      # private sessions: memory only
        self.lib: Library | None = None
        self.retriever: Retriever | None = None
        self.knowledge = Knowledge()
        self.catalog = Catalog()
        self.stt = None
        self.tts = None
        self.lib_mtime = 0.0
        self.token = self._token()
        self.load_library()

    def _token(self) -> str:
        p = ananta_home() / "pairing-token"
        if not p.exists():
            p.write_text(secrets.token_urlsafe(18))
            p.chmod(0o600)
        return p.read_text().strip()

    def load_library(self):
        p = library_db_path()
        if not p.exists():
            self.lib, self.retriever = None, None
            return
        m = p.stat().st_mtime
        if self.lib is not None and m == self.lib_mtime:
            return
        self.lib = Library(connect(p))
        self.lib_mtime = m
        s = self.settings
        emb, idx = None, None
        if s.embed_backend != "none":
            emb = Embedder(EmbedConfig(backend=s.embed_backend, model=s.embed_model))
            idx = VectorIndex(emb.slug)
            if not idx.exists():
                idx = None
        self.retriever = Retriever(self.lib, emb, idx)

    def external_model(self) -> str:
        """The external (Anthropic) model. Kept apart from llm_model, which is only ever the local model."""
        return str(self.user.get_settings().get("external_model") or "") or DEFAULT_EXTERNAL_MODEL

    def model_in_use(self) -> str:
        return self.external_model() if self.settings.llm_provider == "anthropic" else self.settings.effective_model()

    def public_settings(self) -> dict:
        d = self.settings.public()
        d["external_model"] = str(self.user.get_settings().get("external_model") or "")
        d["effective_external_model"] = self.external_model()
        return d

    def llm(self) -> LLM:
        s = self.settings
        if s.llm_provider == "anthropic":
            if not (s.external_consent and s.external_api_key):
                raise HTTPException(400, "External model not enabled (consent and API key required).")
            return LLM(LLMConfig(provider="anthropic", model=self.external_model(), api_key=s.external_api_key))
        return LLM(LLMConfig(provider=s.llm_provider, model=s.effective_model(), host=s.llm_host,
                             num_ctx=s.llm_num_ctx))

    def guide(self) -> Guide:
        self.load_library()
        if not self.lib:
            raise HTTPException(503, "The scripture library is not installed yet.")
        return Guide(self.lib, self.retriever, self.llm(), self.knowledge)

    def voice_stt(self):
        if self.stt is None:
            from ..voice.stt import STT
            self.stt = STT(backend=self.settings.stt_backend, model=self.settings.stt_model or None)
        return self.stt

    def voice_tts(self):
        if self.tts is None:
            from ..voice.tts import TTS
            self.tts = TTS(backend=self.settings.tts_backend)
        return self.tts


def _loopback(request: Request) -> bool:
    """A request made on this computer itself ("testclient" is Starlette's TestClient, as in the guard)."""
    return bool(request.client) and request.client.host in ("127.0.0.1", "::1", "testclient")


def _qr_svg(text: str) -> Response:
    try:
        import io

        import segno
    except ImportError:
        raise HTTPException(404, "QR support not installed")
    buf = io.BytesIO()
    segno.make(text, error="m").save(buf, kind="svg", scale=6, border=2, dark="#1d1b16")
    return Response(buf.getvalue(), media_type="image/svg+xml")


def _expand_original(L: Library, card: dict) -> dict:
    """The guide attaches the original-language text of the first verse of a citation only. For a citation that
    spans several verses (pids), replace it with the original of every verse in the range, from the same original
    edition, and list the refs covered in `original_refs`. Idempotent; leaves single-verse cards untouched."""
    if not isinstance(card, dict) or "original_refs" in card or not card.get("original_text"):
        return card
    pids = card.get("pids") or []
    if len(pids) < 2:
        return card
    ed = L.edition(card.get("edition_id") or "") or {}
    first = L.passage(pids[0])
    if not first:
        return card
    orig_eid = None
    for a in L.aligned(first["work_id"], first["ref"]):      # same choice as the guide: first matching original
        ae = L.edition(a["edition_id"]) or {}
        if ae.get("kind") == "original" and ae.get("ref_system") == ed.get("ref_system"):
            orig_eid = a["edition_id"]
            break
    if not orig_eid:
        return card
    texts, translits, refs, seen = [], [], [], set()
    for pid in pids:
        p = first if pid == pids[0] else L.passage(pid)
        if not p:
            continue
        for r in L.db.execute("SELECT * FROM passages WHERE edition_id=? AND ref=? ORDER BY seq",
                              (orig_eid, p["ref"])).fetchall():
            o = L._row(r)
            if o["pid"] in seen:
                continue
            seen.add(o["pid"])
            texts.append(o["text"])
            translits.append(o.get("translit"))
            refs.append(o["ref"])
    if len(texts) > 1:
        card["original_text"] = "\n\n".join(texts)
        card["original_translit"] = "\n\n".join(t for t in translits if t) or None
    if refs:
        card["original_refs"] = refs
    return card


def create_app(lan: bool = False, lan_info: dict | None = None) -> FastAPI:
    app = FastAPI(title="Ananta", version=VERSION, docs_url=None, redoc_url=None)
    st = State()
    app.state.ananta = st

    @app.middleware("http")
    async def guard(request: Request, call_next):
        host = request.client.host if request.client else ""
        local = host in ("127.0.0.1", "::1", "localhost", "testclient")
        if not local:
            if not lan:
                return JSONResponse({"error": "forbidden"}, status_code=403)
            if request.url.path == "/pair":
                pass
            elif request.cookies.get("ananta_token") != st.token:
                return JSONResponse({"error": "This device is not paired. Open the pairing link shown on your Mac."},
                                    status_code=401)
        resp = await call_next(request)
        resp.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api") else resp.headers.get(
            "Cache-Control", "no-cache")
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    @app.get("/pair")
    def pair(token: str, request: Request):
        if not secrets.compare_digest(token, st.token):
            raise HTTPException(401, "invalid token")
        r = RedirectResponse("/")
        r.set_cookie("ananta_token", st.token, httponly=True, samesite="strict", max_age=3600 * 24 * 365,
                     secure=request.url.scheme == "https")
        return r

    # ------------------------------------------------------------------ status & settings
    @app.get("/api/status")
    def status():
        st.load_library()
        llm_h = {}
        try:
            llm_h = st.llm().health()
        except HTTPException as ex:
            llm_h = {"ok": False, "error": ex.detail}
        emb = None
        if st.retriever:
            emb = {"dense": st.retriever.dense_ready,
                   "model": st.settings.embed_model if st.retriever.dense_ready else None}
        return {"version": VERSION, "ram_gb": round(ram_gb(), 1), "chip": chip(),
                "library": st.lib.stats() if st.lib else None, "embeddings": emb,
                "llm": {"provider": st.settings.llm_provider, "model": st.model_in_use(), **llm_h},
                "recommended_llm": recommended_llm(), "lan": lan,
                "pair_url_path": f"/pair?token={st.token}" if lan else None,
                "lan_urls": ({**lan_info, "pair_url": f"{lan_info['app_url']}/pair?token={st.token}"}
                             if lan and lan_info else None),
                "catalog": st.catalog.summary()}

    @app.post("/api/lan")
    def set_lan(request: Request, body: dict = Body(...)):
        """Turn iPhone access on/off. Only from this computer. The server restarts itself to open or close the
        network listeners (under the login service, launchd starts it again within a few seconds)."""
        if not _loopback(request):
            raise HTTPException(403, "Only from this computer")
        enabled = bool(body.get("enabled"))
        st.settings = Settings.load(st.user.set_settings({"lan_enabled": enabled}))
        if enabled == lan:
            return {"lan": lan, "restarting": False}
        import os
        threading.Timer(1.0, lambda: os._exit(75)).start()
        return {"lan": enabled, "restarting": True,
                "note": "Ananta is restarting to apply this; reload the page in a few seconds."}

    @app.get("/api/pair-qr.svg")
    def pair_qr(request: Request):
        """QR code of the pairing link, for the iPhone camera. Only shown on this computer itself."""
        if not (lan and lan_info) or not _loopback(request):
            raise HTTPException(404)
        return _qr_svg(f"{lan_info['app_url']}/pair?token={st.token}")

    @app.get("/api/ca-qr.svg")
    def ca_qr(request: Request):
        """QR code of the certificate download page (step 1 on the iPhone). Only shown on this computer itself."""
        if not (lan and lan_info and lan_info.get("ca_url")) or not _loopback(request):
            raise HTTPException(404)
        return _qr_svg(lan_info["ca_url"])

    @app.get("/api/settings")
    def get_settings():
        return st.public_settings()

    @app.put("/api/settings")
    def put_settings(values: dict = Body(...)):
        """Update settings. Unknown keys are ignored. `extra` (UI preferences shared by the user's devices) is
        merged key by key rather than replaced; a null value removes a key. `external_model` names the external
        (Anthropic) model; `llm_model` is the local one."""
        allowed = (set(Settings().__dict__) - {"extra"}) | {"external_model"}
        clean = {k: v for k, v in values.items() if k in allowed}
        if clean.get("external_api_key") == "set":
            clean.pop("external_api_key")
        lm = clean.get("llm_model")
        if isinstance(lm, str) and lm.strip().lower().startswith(("claude", "anthropic")):
            clean["external_model"] = clean.pop("llm_model")   # older clients sent the external model here
        if "external_model" in clean:
            clean["external_model"] = str(clean["external_model"] or "").strip()
        extra = values.get("extra")
        if extra is not None:
            if not isinstance(extra, dict):
                raise HTTPException(400, "extra must be an object")
            try:
                size = len(json.dumps(merge_dicts(st.user.extra(), extra), allow_nan=False))
            except (TypeError, ValueError):
                raise HTTPException(400, "extra must be plain JSON")
            if size > EXTRA_MAX_BYTES:
                raise HTTPException(413, "extra is too large")
        stored = st.user.set_settings(clean)
        if extra:
            stored = st.user.update_extra(extra)
        st.settings = Settings.load(stored)
        if any(k.startswith("embed") for k in clean):
            st.lib_mtime = 0
            st.load_library()
        if any(k.startswith("stt") for k in clean):
            st.stt = None
        if any(k.startswith("tts") for k in clean):
            st.tts = None
        return st.public_settings()

    # ------------------------------------------------------------------ conversations
    @app.get("/api/conversations")
    def conversations():
        return st.user.conversations()

    @app.post("/api/conversations")
    def new_conversation(body: dict = Body(default={})):
        if body.get("private"):
            cid = "p_" + secrets.token_hex(8)
            st.private[cid] = {"id": cid, "title": "Private conversation", "private": True, "messages": [],
                               "case_file": None, "created": time.time()}
            return {"id": cid, "private": True, "title": "Private conversation"}
        return st.user.create_conversation()

    def _conv(cid: str) -> dict:
        if cid in st.private:
            return st.private[cid]
        c = st.user.conversation(cid)
        if not c:
            raise HTTPException(404, "conversation not found")
        return c

    @app.get("/api/conversations/{cid}")
    def get_conversation(cid: str):
        c = dict(_conv(cid))
        c.pop("case_file", None) if not c.get("private") else None
        if st.lib:                       # replies saved before full-range originals: fill them in on the way out
            msgs = []
            for m in c.get("messages", []):
                cits = (m.get("meta") or {}).get("citations")
                if cits:
                    m = {**m, "meta": {**m["meta"], "citations": [_expand_original(st.lib, dict(x)) for x in cits]}}
                msgs.append(m)
            c["messages"] = msgs
        return c

    @app.patch("/api/conversations/{cid}")
    def rename_conversation(cid: str, body: dict = Body(...)):
        if cid in st.private:
            st.private[cid]["title"] = body.get("title", "")
        else:
            st.user.rename_conversation(cid, body.get("title", ""))
        return {"ok": True}

    @app.delete("/api/conversations/{cid}")
    def delete_conversation(cid: str):
        if cid in st.private:
            st.private.pop(cid, None)
        else:
            st.user.delete_conversation(cid)
        return {"ok": True}

    @app.post("/api/conversations/{cid}/messages")
    def send_message(cid: str, body: dict = Body(...)):
        content = (body.get("content") or "").strip()
        if not content:
            raise HTTPException(400, "empty message")
        conv = _conv(cid)
        private = conv.get("private", False)
        history = [{"role": m["role"], "content": m["content"]} for m in conv["messages"]]
        history.append({"role": "user", "content": content})
        if private:
            conv["messages"].append({"role": "user", "content": content, "created": time.time(), "meta": {}})
        else:
            st.user.add_message(cid, "user", content, {"via": body.get("via", "text")})
            if len(history) == 1:
                st.user.rename_conversation(cid, content[:60] + ("…" if len(content) > 60 else ""))
        s = st.settings
        memory = [m["text"] for m in st.user.memory(enabled_only=True)] if (s.memory_enabled and not private) else []
        opts = GuideOptions(depth=body.get("depth") or s.depth, max_sources=s.max_sources, region=s.region or None,
                            tradition=s.tradition or None, memory=memory)
        guide = st.guide()

        def events():
            final = None
            try:
                for ev in guide.respond(history, prior_case=conv.get("case_file"), opts=opts):
                    if ev["type"] in ("sources", "final"):
                        for card in ev.get("items" if ev["type"] == "sources" else "citations") or []:
                            _expand_original(guide.lib, card)
                    if ev["type"] == "final":
                        final = ev
                        out = {k: v for k, v in ev.items() if k not in ("analysis",)}
                        yield f"data: {json.dumps(out, ensure_ascii=False)}\n\n"
                    else:
                        yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
            except Exception as ex:  # surface errors to the UI instead of a dead stream
                traceback.print_exc()
                yield f"data: {json.dumps({'type': 'error', 'message': str(ex)})}\n\n"
                return
            if final:
                meta = {"citations": final["citations"], "notes": final["notes"],
                        "verification": final["verification"], "crisis": final["crisis"],
                        "resources": final["resources"], "timing": final["timing"],
                        "model": st.model_in_use(),
                        "external": st.settings.llm_provider == "anthropic"}
                case = {k: v for k, v in final["analysis"].items() if not k.startswith("_")}
                if private:
                    conv["messages"].append({"role": "assistant", "content": final["text"], "meta": meta,
                                             "created": time.time()})
                    conv["case_file"] = case
                else:
                    st.user.add_message(cid, "assistant", final["text"], meta)
                    st.user.set_case_file(cid, case)
            yield "data: {\"type\": \"done\"}\n\n"

        return StreamingResponse(events(), media_type="text/event-stream",
                                 headers={"X-Accel-Buffering": "no", "Cache-Control": "no-store"})

    @app.post("/api/conversations/{cid}/suggest-memory")
    def suggest_memory(cid: str):
        """Propose memory items from a conversation for the user to approve. Nothing is saved here."""
        conv = _conv(cid)
        case = conv.get("case_file") or {}
        if not case:
            return {"suggestions": []}
        llm = st.llm()
        schema = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "string"}}},
                  "required": ["items"]}
        prompt = ("From this case file, propose at most 4 short, factual items the person might want Ananta to "
                  "remember in future conversations (ongoing situations, values they expressed, decisions they are "
                  "weighing, unresolved questions). Phrase each in the third person ('Is deciding whether to …'). "
                  "Exclude anything highly sensitive unless it is central. JSON only.\n\n" +
                  json.dumps(case, ensure_ascii=False))
        try:
            out = llm.chat_json([{"role": "user", "content": prompt}], schema, max_tokens=500)
        except Exception as ex:
            raise HTTPException(502, str(ex))
        return {"suggestions": out.get("items", [])[:4]}

    # ------------------------------------------------------------------ memory
    @app.get("/api/memory")
    def memory():
        return {"enabled": st.settings.memory_enabled, "items": st.user.memory()}

    @app.post("/api/memory")
    def add_memory(body: dict = Body(...)):
        return st.user.add_memory(body["text"], body.get("kind", "note"), body.get("source_conversation"))

    @app.patch("/api/memory/{mid}")
    def edit_memory(mid: str, body: dict = Body(...)):
        st.user.update_memory(mid, body.get("text"), body.get("enabled"))
        return {"ok": True}

    @app.delete("/api/memory/{mid}")
    def del_memory(mid: str):
        st.user.delete_memory(mid)
        return {"ok": True}

    # ------------------------------------------------------------------ library
    def lib() -> Library:
        st.load_library()
        if not st.lib:
            raise HTTPException(503, "library not installed")
        return st.lib

    @app.get("/api/library/works")
    def works():
        L = lib()
        rows = L.db.execute(
            "SELECT w.work_id, w.title, w.category, w.tradition, count(e.edition_id) AS editions, "
            "sum(e.n_passages) AS passages, group_concat(DISTINCT e.lang) AS langs "
            "FROM works w JOIN editions e ON e.work_id=w.work_id GROUP BY w.work_id ORDER BY w.title").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            cat = st.catalog.get(d["work_id"]) or {}
            d["category"] = d["category"] or cat.get("category") or _guess_category(L, d["work_id"])
            d["tradition"] = d["tradition"] or cat.get("tradition")
            out.append(d)
        return out

    @app.get("/api/library/works/{work_id}")
    def work(work_id: str):
        L = lib()
        w = L.work(work_id)
        if not w:
            raise HTTPException(404)
        eds = L.editions_of(work_id)
        main = eds[0]
        toc = []
        seen = set()
        for r in L.db.execute("SELECT path, seq FROM passages WHERE edition_id=? ORDER BY seq", (main["edition_id"],)):
            path = json.loads(r[0])
            key = tuple(path[:-1]) if len(path) > 1 else tuple(path)
            if key not in seen:
                seen.add(key)
                toc.append({"label": " › ".join(key) if key else "", "seq": r[1]})
        return {"work": {k: v for k, v in w.items() if k != "json"}, "catalog": st.catalog.get(work_id),
                "editions": [{k: v for k, v in e.items() if k != "json"} for e in eds], "toc": toc[:3000]}

    @app.get("/api/library/editions/{edition_id}/passages")
    def passages(edition_id: str, start: int = 0, limit: int = 60):
        L = lib()
        ed = L.edition(edition_id)
        if not ed:
            raise HTTPException(404)
        rows = L.db.execute("SELECT * FROM passages WHERE edition_id=? AND seq>=? ORDER BY seq LIMIT ?",
                            (edition_id, start, min(limit, 300))).fetchall()
        return {"edition": {k: v for k, v in ed.items() if k != "json"}, "passages": [L._row(r) for r in rows]}

    @app.get("/api/library/passage/{pid:path}")
    def passage(pid: str):
        L = lib()
        p = L.passage(pid)
        if not p:
            raise HTTPException(404)
        ed = L.edition(p["edition_id"]) or {}
        aligned = [a for a in L.aligned(p["work_id"], p["ref"]) if a["pid"] != pid
                   and (L.edition(a["edition_id"]) or {}).get("ref_system") == ed.get("ref_system")]
        for a in aligned:
            ae = L.edition(a["edition_id"]) or {}
            a["edition"] = {k: ae.get(k) for k in ("edition_id", "title", "kind", "author", "lang", "rights_class",
                                                   "attribution")}
        st.user.log_open(pid, p["edition_id"])
        return {"passage": p, "edition": {k: v for k, v in ed.items() if k != "json"},
                "work": {k: v for k, v in (L.work(p["work_id"]) or {}).items() if k != "json"},
                "aligned": aligned, "context": L.neighbours(pid, 2, 2)}

    @app.get("/api/library/search")
    def search(q: str, work: str | None = None, lang: str | None = None, mode: str = "text", k: int = 30):
        L = lib()
        if mode == "meaning" and st.retriever:
            hits = st.retriever.search(q, k=min(k, 30), per_work=6, per_edition=4)
            out = []
            for h in hits:
                if work and h.work_id != work:
                    continue
                p = L.passage(h.pids[0])
                if p:
                    ed = L.edition(h.edition_id) or {}
                    p["chunk_text"] = h.text
                    p["edition_title"] = ed.get("title")
                    p["edition_kind"] = ed.get("kind")
                    out.append(p)
            return {"mode": "meaning", "dense": st.retriever.dense_ready, "results": out}
        res = L.search_passages(q, k=min(k, 100), work_id=work, lang=lang)
        for p in res:
            p["edition_title"] = (L.edition(p["edition_id"]) or {}).get("title")
        refs = [{"text": r["text"], "work_id": r["work_id"], "ref": r["ref"], "exists": r["exists"],
                 "pid": r["passages"][0]["pid"] if r["passages"] else None} for r in L.find_references(q)]
        return {"mode": "text", "results": res, "references": refs}

    # ------------------------------------------------------------------ catalog
    @app.get("/api/catalog/summary")
    def catalog_summary():
        return st.catalog.summary()

    @app.get("/api/catalog/works")
    def catalog_works(q: str = "", category: str = "", status: str = "", limit: int = 200, offset: int = 0):
        return st.catalog.query(q=q, category=category, status=status, limit=limit, offset=offset)

    # ------------------------------------------------------------------ study
    @app.get("/api/bookmarks")
    def bookmarks():
        L = st.lib
        out = st.user.bookmarks()
        for b in out:
            p = L.passage(b["pid"]) if L else None
            b["passage"] = {k: p[k] for k in ("ref_label", "text", "edition_id")} if p else None
        return out

    @app.post("/api/bookmarks")
    def add_bookmark(body: dict = Body(...)):
        return st.user.add_bookmark(body["pid"], body.get("label", ""), body.get("note", ""), body.get("collection", ""))

    @app.delete("/api/bookmarks/{bid}")
    def del_bookmark(bid: str):
        st.user.delete_bookmark(bid)
        return {"ok": True}

    @app.get("/api/notes")
    def notes(pid: str | None = None):
        return st.user.notes(pid)

    @app.post("/api/notes")
    def save_note(body: dict = Body(...)):
        return st.user.save_note(body["pid"], body["text"], body.get("id"))

    @app.delete("/api/notes/{nid}")
    def del_note(nid: str):
        st.user.delete_note(nid)
        return {"ok": True}

    @app.get("/api/journal")
    def journal():
        return st.user.journal()

    @app.post("/api/journal")
    def save_journal(body: dict = Body(...)):
        return st.user.save_journal(body.get("title", ""), body.get("text", ""), body.get("id"))

    @app.delete("/api/journal/{jid}")
    def del_journal(jid: str):
        st.user.delete_journal(jid)
        return {"ok": True}

    @app.get("/api/history")
    def history():
        L = st.lib
        out = st.user.reading_history()
        for h in out:
            p = L.passage(h["pid"]) if L else None
            h["ref_label"] = p["ref_label"] if p else h["pid"]
        return out

    @app.delete("/api/history")
    def clear_history():
        """Forget the whole reading history."""
        return {"ok": True, "removed": st.user.delete_history()}

    @app.delete("/api/history/{pid:path}")
    def forget_history_item(pid: str):
        """Forget one passage from the reading history."""
        return {"ok": True, "removed": st.user.delete_history(pid)}

    @app.get("/api/export")
    def export():
        data = st.user.export_all()
        return Response(json.dumps(data, ensure_ascii=False, indent=1), media_type="application/json",
                        headers={"Content-Disposition": "attachment; filename=ananta-export.json"})

    @app.post("/api/erase")
    def erase(body: dict = Body(...)):
        if body.get("confirm") != "ERASE":
            raise HTTPException(400, "confirmation required")
        st.user.erase_all()
        st.private.clear()
        return {"ok": True}

    @app.get("/api/resources")
    def resources(region: str | None = None):
        return resources_for(region or st.settings.region or None)

    # ------------------------------------------------------------------ voice
    @app.get("/api/voice/status")
    def voice_status():
        out = {}
        try:
            out["stt"] = st.voice_stt().available()
        except Exception as ex:
            out["stt"] = {"ok": False, "error": str(ex)}
        try:
            t = st.voice_tts()
            out["tts"] = t.available()
            out["voices"] = t.voices()
        except Exception as ex:
            out["tts"] = {"ok": False, "error": str(ex)}
            out["voices"] = []
        return out

    @app.post("/api/stt")
    async def stt(audio: UploadFile = File(...), language: str = Form(default="")):
        data = await audio.read()
        if len(data) > 60 * 1024 * 1024:
            raise HTTPException(413, "audio too long")
        try:
            return st.voice_stt().transcribe(data, mime=audio.content_type or "audio/webm",
                                             language=language or None)
        except Exception as ex:
            traceback.print_exc()
            raise HTTPException(500, f"transcription failed: {ex}")

    @app.post("/api/tts")
    def tts(body: dict = Body(...)):
        text = (body.get("text") or "").strip()
        if not text:
            raise HTTPException(400, "empty")
        try:
            audio, mime = st.voice_tts().synthesize(text[:4000], voice=body.get("voice") or st.settings.tts_voice or None,
                                                    speed=float(body.get("speed") or st.settings.tts_speed or 1.0))
        except Exception as ex:
            traceback.print_exc()
            raise HTTPException(500, f"speech synthesis failed: {ex}")
        return Response(audio, media_type=mime)

    @app.post("/api/tts/split")
    def tts_split(body: dict = Body(...)):
        try:
            from ..voice.tts import split_for_speech
            return {"chunks": split_for_speech(body.get("text", ""))}
        except Exception:
            import re
            t = re.sub(r"\[(?:N|C)?\d+\]", "", body.get("text", ""))
            return {"chunks": [s.strip() for s in re.split(r"(?<=[.!?।])\s+", t) if s.strip()]}

    # ------------------------------------------------------------------ static UI
    if WEB.exists():
        app.mount("/assets", StaticFiles(directory=WEB / "assets"), name="assets")

        @app.get("/manifest.webmanifest")
        def manifest():
            return FileResponse(WEB / "manifest.webmanifest", media_type="application/manifest+json")

        @app.get("/sw.js")
        def sw():
            return FileResponse(WEB / "sw.js", media_type="text/javascript")

        @app.get("/{full_path:path}")
        def index(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(404)
            return FileResponse(WEB / "index.html")

    return app


def _guess_category(L: Library, work_id: str) -> str | None:
    for e in L.editions_of(work_id):
        n = e.get("json") and json.loads(e["json"]).get("notes", "")
        if n and "category=" in n:
            return n.split("category=")[1].split(";")[0]
    if work_id == "bhagavad-gita":
        return "gita"
    return None
