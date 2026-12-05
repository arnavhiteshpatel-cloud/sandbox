"""Verse-level retrieval units and locus resolution (Phase II retrieval; docs/phase2/changes/retrieval.md).

The library's retrieval chunks are built from consecutive passages: a Besant Gītā chunk holds about six verses, a
Tirukkuṟaḷ chunk eight couplets, and Telang's or Judge's Gītā paragraphs run to forty verses. Long epic chunks
outnumber single verses ~100:1, so whole sections crowd out the one verse a teacher would quote (audit D6). This
module adds, without rebuilding library.db:

  * a small exact vector index over *single verses* of the verse-numbered English conversation editions
    (Gītā/Besant, Kuṟaḷ/Pope and Drew-Lazarus, Yoga-sūtra/Johnston, the Upaniṣads, Brahma-sūtra, Kabīr …),
    each embedded with its work, reference and (for the Kuṟaḷ) chapter title;
  * Gītā verse addressing across all English translations: Arnold's, Telang's and Judge's paragraphs and Ganguli's
    Bhīṣmaparvan 25–42 are aligned to verse numbers (the segment-DP alignment of tools/relevance/locus.py, ported
    here so the app does not depend on the evaluation tools), so a hit in a 40-verse paragraph can be narrowed to
    the two or three verses that answer the query, and a verse card can name the same verse in other translations;
  * `resolve()`: a curated locus (work, ref[, ref_end]) → the passages of one English edition that best serve the
    query (whole verse ranges of ≤ max_verses, otherwise the best contiguous window; for prose sections, the best
    retrieval chunk inside the section), with light context expansion when a verse begins mid-sentence.

Vectors: ANANTA_HOME/vectors/units.<model>.npz (keys = sha1 of the embedded text), built by `build()`.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from ..library import passage_admitted, passage_in_conversation
from ..paths import vectors_dir

# verse-numbered English conversation editions embedded verse by verse (passage refs are verse/sūtra/couplet refs)
UNIT_EDITIONS = (
    "bhagavad-gita.en.besant",
    "tirukkural.en.pope", "tirukkural.en.drew-lazarus",
    "yoga-sutra.en.johnston",
    "katha-upanishad.en.muller", "katha-upanishad.en.paramananda", "isha-upanishad.en.muller",
    "isha-upanishad.en.paramananda", "kena-upanishad.en.muller", "kena-upanishad.en.paramananda",
    "mundaka-upanishad.en.muller", "prashna-upanishad.en.muller", "aitareya-upanishad.en.muller",
    "chandogya-upanishad.en.muller",
    "brahma-sutra.en.thibaut-shankara", "brahma-sutra.en.thibaut-ramanuja",
    "songs-of-kabir.en.tagore", "yajnavalkya-smriti.en.roer-montriou",
)
PARA_GITA = ("bhagavad-gita.en.arnold", "bhagavad-gita.en.telang", "bhagavad-gita.en.judge")
GANGULI = "mahabharata.en.ganguli"
GITA_VERSE_EDITION = "bhagavad-gita.en.besant"
GANGULI_GITA_SECTIONS = range(25, 43)          # Bhīṣmaparvan sections 25..42 = Gītā chapters 1..18
# preferred English edition per work when several serve a locus equally (readability, verse numbering)
EDITION_PREFERENCE = {
    "bhagavad-gita": ["bhagavad-gita.en.besant"],
    "ramayana-valmiki": ["ramayana-valmiki.en.griffith", "ramayana-valmiki.en.dutt"],
    "tirukkural": ["tirukkural.en.drew-lazarus", "tirukkural.en.pope"],
    "katha-upanishad": ["katha-upanishad.en.paramananda", "katha-upanishad.en.muller"],
    "kena-upanishad": ["kena-upanishad.en.paramananda", "kena-upanishad.en.muller"],
    "isha-upanishad": ["isha-upanishad.en.paramananda", "isha-upanishad.en.muller"],
    "brahma-sutra": ["brahma-sutra.en.thibaut-shankara", "brahma-sutra.en.thibaut-ramanuja"],
}
_APPARATUS = re.compile(r"(?:^|\.)(?:n\d+|colophon|c\d+|e\d+|h\d+)$")
_MID_SENTENCE = re.compile(r"^\s*[\"'“‘(]?[a-z]")              # starts in lower case: continues the verse before
_OPEN_END = re.compile(r"[,;:\-–—]\s*[\"'”’)]?\s*$")            # ends without closing its sentence


def is_apparatus(ref: str) -> bool:
    return bool(_APPARATUS.search(ref or ""))


def _key(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def expand_range(ref: str, ref_end: str | None) -> list[str]:
    """('2.62', '2.63') → ['2.62', '2.63']; ('501', '510') → ['501', …, '510']; ('1.28', '1.47'); ('2.47', None)."""
    ref = (ref or "").strip()
    if not ref_end or ref_end == ref:
        m = re.fullmatch(r"(.*?)(\d+)\s*[-–]\s*(\d+)", ref)          # "2.47-50" written in ref itself
        if not m:
            return [ref]
        head, a, b = m.group(1), int(m.group(2)), int(m.group(3))
    else:
        m1 = re.fullmatch(r"(.*?)(\d+)", ref)
        end = str(ref_end).strip()
        if not m1:
            return [ref]
        head, a = m1.group(1), int(m1.group(2))
        if "." in end and head:
            if not end.startswith(head):
                return [ref]                                        # cross-chapter range: keep the start
            end = end[len(head):]
        if not end.isdigit():
            return [ref]
        b = int(end)
    if b < a or b - a > 60:
        return [f"{head}{a}"]
    return [f"{head}{v}" for v in range(a, b + 1)]


# ------------------------------------------------------------------ Gītā alignment (port of tools/relevance/locus.py)
_STOP = set("""a an and are as at be but by for from has have he her his i if in into is it its me my of on or our
she so that the their them they this to was we were what when where which who why will with you your thou thee thy
thine ye o not no all who whom which unto upon these those there then than also even shall should would may might
him himself itself one being doth hath art said says say like such""".split())


def _tf(text: str) -> Counter:
    c = Counter()
    for w in re.findall(r"[a-z]+", text.lower()):
        if len(w) < 3 or w in _STOP:
            continue
        for suf in ("eth", "est", "ing", "ed", "es", "s"):
            if len(w) > len(suf) + 3 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        c[w] += 1
    return c


def _align_chapter(verses: list[tuple[str, str]], paras: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Split a chapter's verses into len(paras) consecutive segments maximising the summed TF-IDF cosine between
    each paragraph and its segment (segment DP)."""
    n, m = len(verses), len(paras)
    if not n or not m:
        return {}
    if m > n:
        return {pid: [v for v, _ in verses] for pid, _ in paras}
    vtf = [_tf(t) for _, t in verses]
    ptf = [_tf(t) for _, t in paras]
    docs = vtf + ptf
    df = Counter(w for d in docs for w in d)
    idf = {w: math.log(1 + len(docs) / c) for w, c in df.items()}
    pvec = [{w: c * idf[w] for w, c in d.items()} for d in ptf]
    pnorm = [math.sqrt(sum(x * x for x in v.values())) or 1.0 for v in pvec]
    cos = [[[0.0] * n for _ in range(n)] for _ in range(m)]
    for a in range(n):
        seg: dict[str, float] = defaultdict(float)
        sq = 0.0
        for b in range(a, n):
            for w, c in vtf[b].items():
                old = seg[w]
                seg[w] = old + c * idf[w]
                sq += seg[w] ** 2 - old ** 2
            sn = math.sqrt(sq) or 1.0
            for i in range(m):
                pv = pvec[i]
                dot = sum(x * pv[w] for w, x in seg.items() if w in pv) if len(seg) < len(pv) else \
                    sum(x * seg[w] for w, x in pv.items() if w in seg)
                cos[i][a][b] = dot / (sn * pnorm[i])
    neg = -1e18
    dp = [[neg] * n for _ in range(m)]
    bk = [[0] * n for _ in range(m)]
    for b in range(n):
        dp[0][b] = cos[0][0][b]
    for i in range(1, m):
        for b in range(i, n):
            best, arg = neg, i
            for a in range(i, b + 1):
                v = dp[i - 1][a - 1] + cos[i][a][b]
                if v > best:
                    best, arg = v, a
            dp[i][b], bk[i][b] = best, arg
    out: dict[str, list[str]] = {}
    b = n - 1
    for i in range(m - 1, -1, -1):
        a = bk[i][b] if i > 0 else 0
        out[paras[i][0]] = [verses[j][0] for j in range(a, b + 1)]
        b = a - 1
    return out


class _NullDB:
    """Stands in for library.db when the library has none (test stubs, a missing build): every query finds nothing."""

    class _Rows(list):
        def fetchone(self):
            return None

        def fetchall(self):
            return []

    def execute(self, *a, **k):
        return self._Rows()


def _build_id(db) -> str:
    r = db.execute("SELECT value FROM meta WHERE key='build_id'").fetchone()
    return r[0] if r else "unknown"


def gita_alignment(db, cache_dir: Path | None = None) -> dict[str, list[str]]:
    """{pid of an Arnold/Telang/Judge/Ganguli-Gītā paragraph: [Gītā verse refs, Besant numbering]}, cached per
    library build. Accuracy ±1–2 verses at paragraph edges (PROTOCOL.md §6)."""
    if isinstance(db, _NullDB):
        return {}
    bid = _build_id(db)
    cp = (cache_dir or vectors_dir()) / f"gita_alignment.{bid}.json"
    if cp.exists():
        try:
            return json.loads(cp.read_text())
        except Exception:
            pass
    verses_by_ch: dict[int, list[tuple[str, str]]] = defaultdict(list)
    for ref, text in db.execute("SELECT ref, text FROM passages WHERE edition_id=? ORDER BY seq",
                                (GITA_VERSE_EDITION,)):
        if re.match(r"^\d+\.\d+$", ref):
            verses_by_ch[int(ref.split(".")[0])].append((ref, text))
    out: dict[str, list[str]] = {}
    for eid in PARA_GITA:
        paras: dict[int, list[tuple[str, str]]] = defaultdict(list)
        for pid, ref, text in db.execute("SELECT pid, ref, text FROM passages WHERE edition_id=? ORDER BY seq",
                                         (eid,)):
            m = re.match(r"^(\d+)\.p\d+$", ref)
            if m:
                paras[int(m.group(1))].append((pid, text))
        for ch, ps in paras.items():
            out.update(_align_chapter(verses_by_ch.get(ch, []), ps))
    for sec in GANGULI_GITA_SECTIONS:
        ps = [(pid, text) for pid, ref, text in db.execute(
            "SELECT pid, ref, text FROM passages WHERE edition_id=? AND ref LIKE ? ORDER BY seq",
            (GANGULI, f"6.{sec}.p%")) if re.match(r"^6\.\d+\.p\d+$", ref)]
        out.update(_align_chapter(verses_by_ch.get(sec - 24, []), ps))
    try:
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_text(json.dumps(out, sort_keys=True))
    except OSError:
        pass
    return out


# ------------------------------------------------------------------ the unit index
class UnitIndex:
    """Verse units + locus resolution. `lib` is ananta.search.core.Library; `embedder` an Embedder (optional: without
    it, resolution falls back to word overlap and verse search is off); `chunk_index` the VectorIndex of the chunks
    (used to pick the best chunk inside a long prose section)."""

    def __init__(self, lib, embedder=None, chunk_index=None):
        self.lib = lib
        db = getattr(lib, "db", None)
        self.db = db if hasattr(db, "execute") else _NullDB()
        self.embedder = embedder
        self.chunk_index = chunk_index
        self._units: list[dict] | None = None
        self._mat: np.ndarray | None = None
        self._row_of: dict[str, int] = {}
        self._align: dict[str, list[str]] | None = None
        self._verse_paras: dict[str, list[str]] | None = None
        self._pid_chunks: dict[str, dict[str, list[int]]] = {}
        self._chunk_row: dict[int, int] | None = None

    # ---------------------------------------------------------------- units
    def units(self) -> list[dict]:
        if self._units is None:
            eds = [e for e in UNIT_EDITIONS if self.lib.edition(e) and
                   (self.lib.edition(e) or {}).get("retrieval") == "conversation"]
            out = []
            for eid in eds:
                ed = self.lib.edition(eid)
                work = (self.lib.work(ed["work_id"]) or {}).get("title") or ed["work_id"]
                for pid, ref, path, text, extra in self.db.execute(
                        "SELECT pid, ref, path, text, extra FROM passages WHERE edition_id=? ORDER BY seq", (eid,)):
                    # a passage the OCR quality gate rejected is never a unit (QUALITY_GATE.md, issue Q1)
                    if is_apparatus(ref) or not (text or "").strip() or not passage_admitted({"extra": extra}):
                        continue
                    head = ""
                    if ed["work_id"] == "tirukkural":
                        try:
                            head = " — " + re.sub(r"^[\d.\s]+", "", json.loads(path)[-1]).strip()
                        except Exception:
                            head = ""
                    doc = f"{work} {ref}{head}: {text.strip()}"[:1500]
                    out.append({"pid": pid, "edition_id": eid, "work_id": ed["work_id"], "ref": ref, "doc": doc})
            self._units = out
        return self._units

    def _path(self) -> Path:
        slug = getattr(self.embedder, "slug", "emb")
        return vectors_dir() / f"units.{slug}.npz"

    def build(self, progress=None, batch: int = 32) -> bool:
        """Embed every unit not yet in the cache (idempotent; re-uses vectors by text key)."""
        if self.embedder is None:
            return False
        units = self.units()
        cache = self._read_cache()
        keys = [_key(u["doc"]) for u in units]
        todo = [i for i, k in enumerate(keys) if k not in cache]
        for b in range(0, len(todo), batch):
            idx = todo[b:b + batch]
            vecs = self.embedder.embed_docs([units[i]["doc"] for i in idx])
            for i, v in zip(idx, vecs):
                cache[keys[i]] = np.asarray(v, dtype=np.float16)
            if progress and (b // batch) % 10 == 0:
                progress(f"units embedded {min(b + batch, len(todo))}/{len(todo)}")
        if todo or not self._path().exists():
            p = self._path()
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".tmp.npz")
            np.savez(tmp, keys=np.asarray(keys, dtype="S16"), vecs=np.stack([cache[k] for k in keys]))
            tmp.replace(p)
        self._mat = None
        return self.ready()

    def _read_cache(self) -> dict[str, np.ndarray]:
        p = self._path()
        if not p.exists():
            return {}
        try:
            z = np.load(p)
            return {(k.decode() if isinstance(k, bytes) else str(k)): v for k, v in zip(z["keys"], z["vecs"])}
        except Exception:
            return {}

    def ready(self) -> bool:
        if self._mat is not None:
            return True
        if self.embedder is None:
            return False
        cache = self._read_cache()
        units = self.units()
        if not units or not cache:
            return False
        rows, mat = [], []
        for i, u in enumerate(units):
            v = cache.get(_key(u["doc"]))
            if v is not None:
                self._row_of[u["pid"]] = len(mat)
                rows.append(i)
                mat.append(v)
        if len(mat) < 0.9 * len(units):
            return False                   # stale cache: run build()
        self._mat = np.stack(mat).astype(np.float32)
        self._unit_rows = rows
        return True

    def search(self, qvec, k: int = 20, works: set[str] | None = None) -> list[tuple[dict, float]]:
        if qvec is None or not self.ready():
            return []
        sims = self._mat @ np.asarray(qvec, dtype=np.float32)
        if works:
            mask = np.array([self.units()[i]["work_id"] in works for i in self._unit_rows])
            sims = np.where(mask, sims, -1.0)
        k = min(k, len(sims))
        top = np.argpartition(-sims, k - 1)[:k]
        top = top[np.argsort(-sims[top])]
        units = self.units()
        return [(units[self._unit_rows[i]], float(sims[i])) for i in top]

    def unit_vec(self, pid: str) -> np.ndarray | None:
        if not self.ready():
            return None
        r = self._row_of.get(pid)
        return None if r is None else self._mat[r]

    # ---------------------------------------------------------------- chunks (prose sections)
    def _chunks_of_edition(self, eid: str) -> dict[str, list[int]]:
        if eid not in self._pid_chunks:
            m: dict[str, list[int]] = defaultdict(list)
            for cid, pids in self.db.execute("SELECT id, pids FROM chunks WHERE edition_id=?", (eid,)):
                for p in json.loads(pids):
                    m[p].append(cid)
            self._pid_chunks[eid] = m
        return self._pid_chunks[eid]

    def chunk_vec(self, cid: int) -> np.ndarray | None:
        ci = self.chunk_index
        if ci is None or not getattr(ci, "exists", lambda: False)():
            return None
        try:
            if ci.mat is None:
                ci.load()
            if self._chunk_row is None:
                self._chunk_row = {int(c): i for i, c in enumerate(ci.ids)}
            r = self._chunk_row.get(int(cid))
            return None if r is None else np.asarray(ci.mat[r], dtype=np.float32)
        except Exception:
            return None

    # ---------------------------------------------------------------- Gītā verse addressing
    def alignment(self) -> dict[str, list[str]]:
        if self._align is None:
            try:
                self._align = gita_alignment(self.db)
            except Exception:
                self._align = {}
        return self._align

    def gita_verses_of(self, pids: list[str]) -> list[str]:
        """Besant verse refs covered by passages of a paragraph-numbered Gītā edition (or Ganguli 6.25–42)."""
        al = self.alignment()
        out: list[str] = []
        for p in pids:
            for v in al.get(p, []):
                if v not in out:
                    out.append(v)
        return out

    def other_translations(self, verse_ref: str) -> list[str]:
        """pids of the paragraphs of Arnold, Telang, Judge and Ganguli that contain this Gītā verse."""
        if self._verse_paras is None:
            vp: dict[str, list[str]] = defaultdict(list)
            for pid, vs in self.alignment().items():
                for v in vs:
                    vp[v].append(pid)
            self._verse_paras = vp
        return list(self._verse_paras.get(verse_ref, []))

    # ---------------------------------------------------------------- resolution
    def _english_passages(self, work_id: str, refs: list[str]) -> dict[str, list[dict]]:
        """{edition_id: [passage rows in ref order]} for English conversation translations holding these refs (a
        section ref also yields its paragraphs)."""
        out: dict[str, list[dict]] = defaultdict(list)
        seen = set()
        for r in refs:
            for pid, eid, ref, seq, text, extra in self.db.execute(
                    "SELECT pid, edition_id, ref, seq, text, extra FROM passages WHERE work_id=? AND (ref=? OR ref LIKE ?) "
                    "ORDER BY edition_id, seq", (work_id, r, r + ".%")):
                if pid in seen or is_apparatus(ref):
                    continue
                ed = self.lib.edition(eid) or {}
                if not passage_in_conversation(ed, {"extra": extra}) or ed.get("lang") != "en" or \
                        (ed.get("kind") or "").startswith("commentary"):
                    continue
                seen.add(pid)
                out[eid].append({"pid": pid, "edition_id": eid, "ref": ref, "seq": seq, "text": text})
        for eid in out:
            out[eid].sort(key=lambda p: p["seq"])
        return out

    def _sim(self, qvec, text_or_pid: str, is_pid: bool = True) -> float | None:
        if qvec is None:
            return None
        v = self.unit_vec(text_or_pid) if is_pid else None
        return None if v is None else float(v @ np.asarray(qvec, dtype=np.float32))

    @staticmethod
    def _overlap(query_words: set[str], text: str) -> float:
        if not query_words:
            return 0.0
        w = {x[:6] for x in re.findall(r"[a-z]{4,}", text.lower())}
        return len(query_words & w) / (1 + math.sqrt(len(w)))

    def resolve(self, work_id: str, ref: str, ref_end: str | None = None, qvec=None, query: str = "",
                max_verses: int = 3, expand_context: bool = True) -> dict | None:
        """The passages of one English edition that present this locus to the reader, chosen for the query.
        Returns {"pids", "edition_id", "text" (None = the passages' own text), "sim", "refs"} or None."""
        refs = expand_range(ref, ref_end)
        by_ed = self._english_passages(work_id, refs)
        if not by_ed:
            return None
        qw = {w[:6] for w in re.findall(r"[a-z]{4,}", (query or "").lower())}
        pref = EDITION_PREFERENCE.get(work_id, [])
        best = None
        for eid, ps in by_ed.items():
            unit_mode = eid in UNIT_EDITIONS
            if unit_mode or len(ps) <= max_verses:
                cand = self._best_window(ps, qvec, qw, max_verses if unit_mode else max(1, min(2, len(ps))))
            else:
                cand = self._best_chunk(eid, ps, qvec, qw)
            if cand is None:
                continue
            bonus = 0.004 * (len(pref) - pref.index(eid)) if eid in pref else 0.0
            cand["rank_score"] = (cand["sim"] if cand["sim"] is not None else cand.get("overlap", 0)) + bonus
            if best is None or cand["rank_score"] > best["rank_score"]:
                best = cand
        if best and expand_context and best["edition_id"] in UNIT_EDITIONS and len(best["pids"]) < max_verses + 1:
            best = self._expand_context(best)
        return best

    def _best_window(self, ps: list[dict], qvec, qw: set[str], size: int) -> dict | None:
        if not ps:
            return None
        sims = [self._sim(qvec, p["pid"]) for p in ps]
        if any(s is None for s in sims):
            sims = None
        scores = sims if sims is not None else [self._overlap(qw, p["text"]) for p in ps]
        if len(ps) <= size:
            win = ps
            sc = max(scores)
        else:
            # best contiguous window: its best verse counts most, its average a little
            best_i, best_s = 0, -1e9
            for i in range(0, len(ps) - size + 1):
                w = scores[i:i + size]
                s = max(w) + 0.25 * (sum(w) / len(w))
                if s > best_s:
                    best_i, best_s = i, s
            win = ps[best_i:best_i + size]
            sc = max(scores[best_i:best_i + size])
        return {"pids": [p["pid"] for p in win], "edition_id": win[0]["edition_id"], "text": None,
                "sim": sc if sims is not None else None, "overlap": sc if sims is None else 0.0,
                "refs": [p["ref"] for p in win]}

    def _best_chunk(self, eid: str, ps: list[dict], qvec, qw: set[str]) -> dict | None:
        """A long prose section: the retrieval chunk inside it that best matches the query."""
        pc = self._chunks_of_edition(eid)
        cids: list[int] = []
        for p in ps:
            for c in pc.get(p["pid"], []):
                if c not in cids:
                    cids.append(c)
        if not cids:
            return None
        allowed = {p["pid"] for p in ps}
        best, best_s, best_sim = None, -1e9, None
        for cid in cids[:400]:
            ch = self.lib.chunk(cid)
            if not ch:
                continue
            pids = [p for p in ch["pids"] if p in allowed and not is_apparatus(p.partition(":")[2])]
            if not pids:
                continue
            v = self.chunk_vec(cid)
            sim = float(v @ np.asarray(qvec, dtype=np.float32)) if (v is not None and qvec is not None) else None
            s = sim if sim is not None else self._overlap(qw, ch["text"])
            if s > best_s:
                best, best_s, best_sim = (cid, pids, ch["text"]), s, sim
        if best is None:
            return None
        cid, pids, text = best
        return {"pids": pids, "edition_id": eid, "text": text, "chunk_id": cid, "sim": best_sim,
                "overlap": best_s if best_sim is None else 0.0,
                "refs": [p.partition(":")[2] for p in pids]}

    def _expand_context(self, cand: dict) -> dict:
        """Context for a verse that is mid-sentence: when the first verse starts in lower case or the verse before it
        ends on a comma/semicolon, the verse before is added; when the last verse ends that way, the next one (same
        chapter only; at most one verse each side)."""
        first = self.lib.passage(cand["pids"][0])
        last = self.lib.passage(cand["pids"][-1])
        if not first or not last:
            return cand

        def neighbour(p: dict, step: int):
            r = self.db.execute("SELECT pid, ref, text FROM passages WHERE edition_id=? AND seq=?",
                                (p["edition_id"], p["seq"] + step)).fetchone()
            if not r or is_apparatus(r[1]) or r[1].rsplit(".", 1)[0] != p["ref"].rsplit(".", 1)[0]:
                return None
            return r
        out = dict(cand, pids=list(cand["pids"]), refs=list(cand["refs"]))
        prev = neighbour(first, -1)
        if prev and (_MID_SENTENCE.match(first.get("text") or "") or _OPEN_END.search(prev[2] or "")):
            out["pids"].insert(0, prev[0])
            out["refs"].insert(0, prev[1])
            out["context_expanded"] = True
        nxt = neighbour(last, +1)
        if nxt and (_OPEN_END.search(last.get("text") or "") or _MID_SENTENCE.match(nxt[2] or "")):
            out["pids"].append(nxt[0])
            out["refs"].append(nxt[1])
            out["context_expanded"] = True
        return out

    def narrow_gita_chunk(self, pids: list[str], qvec, query: str = "", max_verses: int = 3) -> dict | None:
        """A hit in a paragraph-numbered Gītā translation (or Ganguli's Gītā): the Besant verses it covers that best
        match the query (verse-level unit instead of a 40-verse paragraph)."""
        verses = self.gita_verses_of(pids)
        if not verses:
            return None
        ch = verses[0].split(".")[0]
        same = [v for v in verses if v.split(".")[0] == ch]
        ps = []
        for v in same:
            r = self.db.execute("SELECT pid, edition_id, ref, seq, text FROM passages WHERE edition_id=? AND ref=?",
                                (GITA_VERSE_EDITION, v)).fetchone()
            if r:
                ps.append({"pid": r[0], "edition_id": r[1], "ref": r[2], "seq": r[3], "text": r[4]})
        qw = {w[:6] for w in re.findall(r"[a-z]{4,}", (query or "").lower())}
        return self._best_window(ps, qvec, qw, max_verses)
