"""Build and open the scripture library database (library.db).

Tables
  works(work_id, title, category, tradition, lang, parent_work_id, json)
  editions(edition_id, work_id, title, lang, kind, author, rights_class, license, attribution,
           ref_system, commentary_on, source_id, source_url, completeness, validated, retrieval, json)
  passages(id, pid, edition_id, work_id, ref, ref_label, path, seq, kind, lang, script, text,
           translit, extra)
  chunks(id, edition_id, work_id, first_seq, last_seq, pids, text, words, lang)  -- retrieval units
  fts_chunks    FTS5 over chunks.text (porter, unicode61, diacritics removed) — BM25 ranking
  fts_passages  FTS5 over passages.text/ref_label — library search in any Latin-script text
  fts_indic     FTS5 trigram over folded, space-free keys of Indic/Sanskrit passages (+ DCS lemmas)
  refs          (work_id, ref, alt_system, passage id) — alternative citation forms
  speakers      (work_id, ref, speaker…) — who speaks each verse of listed dialogue texts (ananta/speakers.py)

The builder is incremental-friendly: `build()` rebuilds everything from corpus/ in a temporary file and
atomically swaps it in, so the running app keeps working during a rebuild.
"""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from pathlib import Path

from .corpus import iter_editions, iter_passages
from .paths import REPO_ROOT, library_db_path
from .speakers import build_speakers
from .textutil import fold_nospace, word_count

SCHEMA = """
PRAGMA journal_mode=OFF;
PRAGMA synchronous=OFF;
CREATE TABLE works(work_id TEXT PRIMARY KEY, title TEXT, category TEXT, tradition TEXT, lang TEXT,
                   parent_work_id TEXT, json TEXT);
CREATE TABLE editions(edition_id TEXT PRIMARY KEY, work_id TEXT, title TEXT, lang TEXT, kind TEXT,
                      author TEXT, rights_class TEXT, license TEXT, attribution TEXT, ref_system TEXT,
                      commentary_on TEXT, source_id TEXT, source_url TEXT, completeness TEXT,
                      validated INTEGER, retrieval TEXT, n_passages INTEGER, json TEXT);
CREATE TABLE passages(id INTEGER PRIMARY KEY, pid TEXT UNIQUE, edition_id TEXT, work_id TEXT, ref TEXT,
                      ref_label TEXT, path TEXT, seq INTEGER, kind TEXT, lang TEXT, script TEXT,
                      text TEXT, translit TEXT, extra TEXT);
CREATE TABLE chunks(id INTEGER PRIMARY KEY, edition_id TEXT, work_id TEXT, first_seq INTEGER,
                    last_seq INTEGER, pids TEXT, text TEXT, words INTEGER, lang TEXT);
CREATE TABLE refs(work_id TEXT, ref TEXT, system TEXT, passage_id INTEGER);
CREATE VIRTUAL TABLE fts_chunks USING fts5(text, content='chunks', content_rowid='id',
                      tokenize='porter unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE fts_passages USING fts5(text, ref_label, content='passages', content_rowid='id',
                      tokenize='unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE fts_indic USING fts5(key, tokenize='trigram', detail='none');
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
"""

INDEXES = """
CREATE INDEX ix_p_ed_seq ON passages(edition_id, seq);
CREATE INDEX ix_p_work_ref ON passages(work_id, ref);
CREATE INDEX ix_c_ed ON chunks(edition_id, first_seq);
CREATE INDEX ix_e_work ON editions(work_id);
CREATE INDEX ix_refs ON refs(work_id, ref);
"""

CHUNK_WORDS = 170          # target retrieval-unit size for modern-language prose/verse
CHUNK_MAX_WORDS = 320      # long passages are split into windows of about this size
CHUNK_LANGS = {"en", "hi", "gu", "mr", "ta", "bn", "te", "kn", "ml", "awa"}   # embedded / BM25-ranked
INDIC_KEY_LANGS = {"sa", "hi", "awa", "gu", "mr", "ta", "bn", "te", "kn", "ml", "pi"}


def _load_catalog() -> dict[str, dict]:
    works: dict[str, dict] = {}
    for f in sorted((REPO_ROOT / "catalog" / "works").glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                w = json.loads(line)
            except json.JSONDecodeError:
                continue
            wid = w.get("work_id")
            if wid and wid not in works:
                works[wid] = w
    for corpus_wid, cat_wid in load_crosswalk().items():
        if cat_wid in works and corpus_wid not in works:
            works[corpus_wid] = works[cat_wid]
    return works


def load_crosswalk() -> dict[str, str]:
    """catalog/crosswalk.json: corpus work_id -> catalog work_id, for corpus works whose id differs from the
    researched catalog entry (e.g. 'rigveda-shakala' -> 'rigveda-samhita-shakala')."""
    p = REPO_ROOT / "catalog" / "crosswalk.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text(encoding="utf-8"))
    return {k: v for k, v in (d.get("map") or {}).items() if isinstance(v, str) and v}


# Story/nīti/kāvya collections that are not scripture: readable and searchable, never quoted as scripture in guidance.
# (Fallback list; the catalog category "adjacent-literature" has the same effect.)
ADJACENT_WORKS = {"kathasaritsagara", "vetala-panchavimshati", "hitopadesha", "panchatantra-tantrakhyayika",
                  "shukasaptati", "brihatkatha-shlokasangraha", "kumarasambhava", "raghuvamsha", "kiratarjuniya",
                  "natyashastra", "arthashastra"}


# Editions kept out of guidance retrieval for quality reasons (uncorrected OCR with uncertain verse placement);
# still readable in the library. A cleaner edition of the same text is in conversation scope.
# OCR-heavy or unproofread texts: searchable and readable, but kept out of the guide's conversation retrieval
STUDY_EDITIONS = {"bhagavad-gita.en.swarupananda", "bhagavad-gita.en.mahadeva-sastri",
                  "rigveda-shakala.en.griffith"}


# Passage-level gating (docs/ingest/QUALITY_GATE.md). An OCR edition whose meta notes carry "retrieval=passage-gated"
# is in conversation scope passage by passage: only passages whose extra.quality.gate.pass is true go into retrieval
# chunks, and a chunk never spans a rejected passage. Every passage stays readable and searchable in the library.
# The note is written by ananta/ingest/quality_gate.py only for editions whose admitted passages were hand-checked
# at >= 97 % precision; re-running an edition's ingester drops the note and the gate, so the edition falls back to
# study scope until the gate is applied again (safe by default).
PASSAGE_GATED_NOTE = "retrieval=passage-gated"


def passage_gated(meta: dict) -> bool:
    return PASSAGE_GATED_NOTE in (meta.get("notes") or "")


def passage_admitted(passage: dict) -> bool:
    """False only for a passage the quality gate rejected (extra.quality.gate.pass is false); `extra` may be the
    parsed dict or the JSON text stored in library.db."""
    extra = passage.get("extra")
    if isinstance(extra, str):
        try:
            extra = json.loads(extra)
        except json.JSONDecodeError:
            extra = None
    q = (extra or {}).get("quality") if isinstance(extra, dict) else None
    gate = q.get("gate") if isinstance(q, dict) else None
    return not (isinstance(gate, dict) and gate.get("pass") is False)


def passage_in_conversation(edition: dict | None, passage: dict) -> bool:
    """Whether a library passage may be quoted in guidance: its edition is in conversation scope and, for a
    passage-gated edition, the passage itself passed the quality gate. For consumers that pick passages by ref
    rather than through chunks (see QUALITY_GATE.md, 'For the retrieval team')."""
    return (edition or {}).get("retrieval") == "conversation" and passage_admitted(passage)


def _retrieval_scope(meta: dict, work: dict | None = None) -> str:
    """'conversation' editions feed guidance retrieval; 'study' editions are library/search only."""
    notes = meta.get("notes") or ""
    if "retrieval=study" in notes or meta.get("edition_id") in STUDY_EDITIONS:
        return "study"
    if "retrieval=conversation" in notes:
        return "conversation"
    if meta.get("kind") in ("summary", "word-meanings"):
        return "study"
    # Guidance quotes only human translations/commentaries in the reply language. Untranslated originals (Sanskrit,
    # Tamil, Marathi, …) stay fully readable and searchable in the library, but the model is not asked to render
    # them into English itself — that would be an unverified AI translation presented next to scripture.
    if (meta.get("lang") or "") != "en":
        return "study"
    if ((work or {}).get("category") == "adjacent-literature" or "adjacent-literature" in notes
            or meta.get("work_id") in ADJACENT_WORKS):
        return "study"   # secular kāvya/kathā/nīti: in the library, not quoted as scripture in guidance
    return "conversation"


def _chunks_for(rows: list[dict]):
    """Group consecutive passages of one edition into retrieval chunks (same section, ~CHUNK_WORDS)."""
    cur: list[dict] = []
    cur_words = 0

    def section(r):
        p = r["path"]
        return tuple(p[:-1]) if len(p) > 1 else tuple(p)

    def flush():
        nonlocal cur, cur_words
        if cur:
            yield cur
        cur, cur_words = [], 0

    for r in rows:
        if r["kind"] in ("note", "heading", "colophon", "summary"):
            continue
        wc = word_count(r["text"])
        if wc > CHUNK_MAX_WORDS:
            yield from flush()
            words = r["text"].split()
            step = CHUNK_MAX_WORDS - 40
            for i in range(0, len(words), step):
                piece = dict(r)
                piece["text"] = " ".join(words[i:i + CHUNK_MAX_WORDS])
                yield [piece]
            continue
        if cur and (section(r) != section(cur[-1]) or cur_words + wc > CHUNK_WORDS):
            yield from flush()
        cur.append(r)
        cur_words += wc
    yield from flush()


def build(out: Path | None = None, verbose: bool = True) -> Path:
    out = out or library_db_path()
    tmp = out.with_suffix(".building.db")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)
    catalog = _load_catalog()
    t0 = time.time()
    seen_works: dict[str, dict] = {}
    n_pass = n_chunks = 0
    for meta, path in iter_editions():
        eid = meta["edition_id"]
        wid = meta["work_id"]
        scope = _retrieval_scope(meta, catalog.get(wid))
        rows = list(iter_passages(path))
        db.execute("INSERT INTO editions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            eid, wid, meta.get("title"), meta.get("lang"), meta.get("kind"), meta.get("author"),
            meta.get("rights_class"), meta.get("license"), meta.get("attribution"), meta.get("ref_system"),
            meta.get("commentary_on"), meta.get("source_id"), meta.get("source_url"), meta.get("completeness"),
            1 if meta.get("validated") else 0, scope, len(rows), json.dumps(meta, ensure_ascii=False)))
        # title hint for works the catalog does not describe: prefer an original, then a translation
        rank = {"original": 0, "translation": 1}.get(meta.get("kind"), 2)
        if wid not in seen_works or rank < seen_works[wid]["rank"]:
            seen_works[wid] = {"title_hint": meta.get("title") or wid, "lang": meta.get("lang"), "rank": rank}
        pid_to_id = {}
        for r in rows:
            cur = db.execute(
                "INSERT INTO passages(pid,edition_id,work_id,ref,ref_label,path,seq,kind,lang,script,text,translit,extra)"
                " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (r["pid"], eid, wid, r["ref"], r.get("ref_label"), json.dumps(r.get("path", []), ensure_ascii=False),
                 r["seq"], r["kind"], r.get("lang"), r.get("script"), r["text"], r.get("translit"),
                 json.dumps(r["extra"], ensure_ascii=False) if r.get("extra") else None))
            rid = cur.lastrowid
            pid_to_id[r["pid"]] = rid
            n_pass += 1
            alt = (r.get("extra") or {}).get("alt_refs") or {}
            for system, aref in alt.items():
                if aref:
                    db.execute("INSERT INTO refs VALUES(?,?,?,?)", (wid, aref, system, rid))
            lang = r.get("lang") or ""
            if lang in INDIC_KEY_LANGS or (r.get("script") not in (None, "Latn")):
                key = fold_nospace(r.get("translit") or r["text"])
                lem = (r.get("extra") or {}).get("lemmas")
                if lem:
                    key += " " + " ".join(fold_nospace(x) for x in lem.split())
                db.execute("INSERT INTO fts_indic(rowid, key) VALUES(?,?)", (rid, key))
        if meta.get("lang") in CHUNK_LANGS and meta.get("kind") not in ("word-meanings",):
            runs = [rows]
            if passage_gated(meta):      # chunks only from runs of consecutive passages that passed the gate
                runs, run = [], []
                for r in rows:
                    if passage_admitted(r):
                        run.append(r)
                    elif run:
                        runs.append(run)
                        run = []
                if run:
                    runs.append(run)
            for grp in (g for run in runs for g in _chunks_for(run)):
                text = "\n".join(g["text"] for g in grp)
                db.execute("INSERT INTO chunks(edition_id,work_id,first_seq,last_seq,pids,text,words,lang)"
                           " VALUES(?,?,?,?,?,?,?,?)",
                           (eid, wid, grp[0]["seq"], grp[-1]["seq"], json.dumps([g["pid"] for g in grp]),
                            text, word_count(text), meta.get("lang")))
                n_chunks += 1
        if verbose:
            print(f"  {eid}: {len(rows)} passages", flush=True)
    # works: catalog entries for works present in the corpus, plus minimal records for the rest
    for wid, hint in seen_works.items():
        w = catalog.get(wid, {})
        title = w.get("title") or hint["title_hint"].split(" — ")[0]
        db.execute("INSERT INTO works VALUES(?,?,?,?,?,?,?)",
                   (wid, title, w.get("category"), w.get("tradition"), w.get("original_language"),
                    w.get("parent_work_id"), json.dumps(w, ensure_ascii=False) if w else None))
    db.execute("INSERT INTO fts_chunks(fts_chunks) VALUES('rebuild')")
    db.execute("INSERT INTO fts_passages(fts_passages) VALUES('rebuild')")
    db.executescript(INDEXES)
    n_spk = build_speakers(db)
    if verbose:
        print(f"  speaker attributions: {n_spk}", flush=True)
    db.execute("INSERT INTO meta VALUES('built_at', ?)", (time.strftime("%Y-%m-%dT%H:%M:%S"),))
    db.execute("INSERT INTO meta VALUES('build_id', ?)", (uuid.uuid4().hex,))
    db.execute("INSERT INTO meta VALUES('stats', ?)", (json.dumps(
        {"passages": n_pass, "chunks": n_chunks, "works": len(seen_works)}),))
    db.commit()
    db.execute("INSERT INTO fts_chunks(fts_chunks) VALUES('optimize')")
    db.execute("INSERT INTO fts_passages(fts_passages) VALUES('optimize')")
    db.execute("INSERT INTO fts_indic(fts_indic) VALUES('optimize')")
    db.commit()
    db.execute("VACUUM")
    db.close()
    tmp.replace(out)
    if verbose:
        print(f"built {out} in {time.time() - t0:.0f}s: {n_pass} passages, {n_chunks} chunks, "
              f"{len(seen_works)} works", flush=True)
    return out


def connect(path: Path | None = None) -> sqlite3.Connection:
    p = path or library_db_path()
    db = sqlite3.connect(f"file:{p}?mode=ro", uri=True, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


if __name__ == "__main__":
    build()
