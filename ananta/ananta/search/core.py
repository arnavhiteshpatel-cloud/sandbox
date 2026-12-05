"""Library access + hybrid retrieval + reference resolution.

Retrieval for guidance works on *chunks* (modern-language retrieval units built from consecutive passages).
  1. BM25 over chunks (FTS5, porter stemming)            — exact terms, names, rare words
  2. dense cosine over chunk embeddings (if an index exists) — meaning ("I feel betrayed by my brother")
  3. reciprocal-rank fusion, then diversity (cap per work / per edition) so one text cannot crowd out others
  4. each hit is expanded to its passages, their neighbours, and the aligned original-language verse(s)
Sanskrit/Indic lookup uses the folded trigram index (robust to script, spelling and sandhi).
"""
from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass, field

import numpy as np

from ..library import connect
from ..textutil import fold, fold_nospace

KIND_RANK = {"original": 0, "translation": 1, "commentary-translation": 2, "commentary": 3,
             "word-meanings": 4, "summary": 5}

_FTS_STOP = set("""a an and are as at be but by for from has have he her his i if in into is it its me my of on or
our she so that the their them they this to was we were what when where which who why will with you your""".split())


def fts_query(text: str, mode: str = "or") -> str:
    """Turn free text into a safe FTS5 query (quoted terms, OR-ed), dropping stopwords."""
    words = re.findall(r"\w+", text.lower(), re.UNICODE)
    terms = [w for w in words if w not in _FTS_STOP and len(w) > 1]
    if not terms:
        terms = words[:8]
    terms = list(dict.fromkeys(terms))[:24]
    joiner = " OR " if mode == "or" else " AND "
    return joiner.join(f'"{t}"' for t in terms)


# Library word search for plain English queries: prefer passages a reader of English can read.
_READER_LANGS = ("en",)                      # languages of the interface / of most readers' queries
_ENGLISH_KIND_WEIGHT = {"translation": 1.0, "commentary-translation": 0.95, "commentary": 0.9, "summary": 0.7,
                        "word-meanings": 0.6, "original": 0.5}


def _english_word_query(query: str, folded_key: str) -> bool:
    """True for short plain-ASCII word queries ("karma", "karma yoga", "fruits"). Indic script or IAST diacritics
    mean a Sanskrit lookup, and so does a long run of letters such as "uttishthata jagrata" (an ASCII-spelled verse
    is 12+ letters once folded): those keep the original-first ordering. Longer English phrases rarely match the
    Indic index at all, so their order is decided by the word matches either way."""
    return bool(query.strip()) and query.isascii() and len(folded_key) < 12


@dataclass
class Hit:
    chunk_id: int
    edition_id: str
    work_id: str
    score: float
    sources: dict = field(default_factory=dict)   # {"bm25": rank, "dense": rank}
    text: str = ""
    pids: list[str] = field(default_factory=list)


class Library:
    def __init__(self, db: sqlite3.Connection | None = None):
        self.db = db or connect()
        self._editions = {r["edition_id"]: dict(r) for r in self.db.execute("SELECT * FROM editions")}
        self._works = {r["work_id"]: dict(r) for r in self.db.execute("SELECT * FROM works")}
        self._aliases = self._build_aliases()
        from ..speakers import SpeakerIndex
        self.speakers = SpeakerIndex(self.db)

    # ---------------------------------------------------------------- metadata
    def edition(self, eid: str) -> dict | None:
        return self._editions.get(eid)

    def work(self, wid: str) -> dict | None:
        return self._works.get(wid)

    def editions_of(self, wid: str) -> list[dict]:
        eds = [e for e in self._editions.values() if e["work_id"] == wid]
        return sorted(eds, key=lambda e: (KIND_RANK.get(e["kind"], 9), e["lang"] != "sa", e["edition_id"]))

    def works(self) -> list[dict]:
        return list(self._works.values())

    def build_id(self) -> str | None:
        if not hasattr(self, "_build_id"):
            row = self.db.execute("SELECT value FROM meta WHERE key='build_id'").fetchone()
            self._build_id = row[0] if row else None
        return self._build_id

    def stats(self) -> dict:
        row = self.db.execute("SELECT value FROM meta WHERE key='stats'").fetchone()
        return json.loads(row[0]) if row else {}

    # ---------------------------------------------------------------- passages
    @staticmethod
    def _row(r: sqlite3.Row) -> dict:
        d = dict(r)
        d["path"] = json.loads(d["path"]) if d.get("path") else []
        d["extra"] = json.loads(d["extra"]) if d.get("extra") else {}
        return d

    def passage(self, pid: str) -> dict | None:
        r = self.db.execute("SELECT * FROM passages WHERE pid=?", (pid,)).fetchone()
        return self._row(r) if r else None

    def passage_by_id(self, rid: int) -> dict | None:
        r = self.db.execute("SELECT * FROM passages WHERE id=?", (rid,)).fetchone()
        return self._row(r) if r else None

    def neighbours(self, pid: str, before: int = 1, after: int = 1) -> list[dict]:
        p = self.passage(pid)
        if not p:
            return []
        rows = self.db.execute("SELECT * FROM passages WHERE edition_id=? AND seq BETWEEN ? AND ? ORDER BY seq",
                               (p["edition_id"], p["seq"] - before, p["seq"] + after)).fetchall()
        return [self._row(r) for r in rows]

    def section(self, edition_id: str, seq: int, limit: int = 400) -> list[dict]:
        """All passages sharing the section (path minus last element) of the passage at seq."""
        p = self.db.execute("SELECT path FROM passages WHERE edition_id=? AND seq=?", (edition_id, seq)).fetchone()
        if not p:
            return []
        path = json.loads(p[0])
        sec = json.dumps(path[:-1], ensure_ascii=False)[:-1]  # prefix match on JSON array
        rows = self.db.execute(
            "SELECT * FROM passages WHERE edition_id=? AND seq BETWEEN ? AND ? ORDER BY seq",
            (edition_id, seq - limit, seq + limit)).fetchall()
        return [self._row(r) for r in rows if r["path"].startswith(sec)]

    def aligned(self, work_id: str, ref: str) -> list[dict]:
        """All passages of a work with this ref across editions (original, translations, commentaries)."""
        rows = self.db.execute("SELECT * FROM passages WHERE work_id=? AND ref=?", (work_id, ref)).fetchall()
        out = [self._row(r) for r in rows]
        return sorted(out, key=lambda p: (KIND_RANK.get(self._editions[p["edition_id"]]["kind"], 9),
                                          p["edition_id"]))

    def by_ref(self, work_id: str, ref: str, system: str | None = None) -> list[dict]:
        """Resolve a citation: native refs first, then alternative numbering systems (refs table)."""
        out = self.aligned(work_id, ref)
        rows = self.db.execute("SELECT passage_id, system FROM refs WHERE work_id=? AND ref=?" +
                               (" AND system=?" if system else ""),
                               (work_id, ref, system) if system else (work_id, ref)).fetchall()
        for rid, sysname in rows:
            p = self.passage_by_id(rid)
            if p:
                p["matched_alt_system"] = sysname
                for q in self.aligned(work_id, p["ref"]):
                    if q["pid"] not in {x["pid"] for x in out}:
                        q["matched_alt_system"] = sysname
                        out.append(q)
        return out

    # ---------------------------------------------------------------- search
    def bm25_chunks(self, query: str, k: int = 50, scope: str = "conversation") -> list[tuple[int, float]]:
        q = fts_query(query)
        if not q:
            return []
        sql = ("SELECT c.id, bm25(fts_chunks) AS s FROM fts_chunks JOIN chunks c ON c.id=fts_chunks.rowid "
               "JOIN editions e ON e.edition_id=c.edition_id WHERE fts_chunks MATCH ? "
               + ("AND e.retrieval='conversation' " if scope == "conversation" else "") +
               "ORDER BY s LIMIT ?")
        try:
            return [(r[0], -r[1]) for r in self.db.execute(sql, (q, k)).fetchall()]
        except sqlite3.OperationalError:
            return []

    def chunk(self, cid: int) -> dict | None:
        r = self.db.execute("SELECT * FROM chunks WHERE id=?", (cid,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["pids"] = json.loads(d["pids"])
        return d

    def search_passages(self, query: str, k: int = 30, work_id: str | None = None,
                        lang: str | None = None, kinds: tuple[str, ...] | None = None) -> list[dict]:
        """Library search: English/Latin full text + Indic/Sanskrit folded lookup, merged.

        Short plain-English queries ("karma", "fruits") lead with translations and commentaries in English, since
        Sanskrit originals in IAST match the same letters and, being short, would otherwise win on BM25. Indic-script,
        IAST and long ASCII-spelled Sanskrit queries keep the original-text-first ordering."""
        results: dict[int, float] = {}
        q = fts_query(query, mode="and")
        key = fold_nospace(query)
        english = _english_word_query(query, key)
        filt, args = "", []
        if work_id:
            filt += " AND p.work_id=?"
            args.append(work_id)
        if lang:
            filt += " AND p.lang=?"
            args.append(lang)
        fts_sql = ("SELECT p.id, bm25(fts_passages) FROM fts_passages JOIN passages p ON p.id=fts_passages.rowid "
                   "WHERE fts_passages MATCH ? {filt} ORDER BY bm25(fts_passages) LIMIT ?")
        if q:
            passes = [(filt, args)]
            if english and not lang:      # make sure English passages are among the candidates at all
                passes.append((filt + f" AND p.lang IN ({','.join('?' * len(_READER_LANGS))})",
                               [*args, *_READER_LANGS]))
            for f, a in passes:
                try:
                    for rid, s in self.db.execute(fts_sql.format(filt=f), (q, *a, k)):
                        results[rid] = -s
                except sqlite3.OperationalError:
                    pass
        if len(key) >= 4:
            for (rid,) in self.db.execute(
                    f"SELECT p.id FROM fts_indic f JOIN passages p ON p.id=f.rowid WHERE f.key LIKE ? {filt} LIMIT ?",
                    (f"%{key}%", *args, k * 4)):
                results.setdefault(rid, 50.0)
        out = []
        for rid, s in results.items():
            p = self.passage_by_id(rid)
            if not p:
                continue
            ed = self._editions[p["edition_id"]]
            if kinds and ed["kind"] not in kinds:
                continue
            p["score"] = s
            p["edition_kind"] = ed["kind"]
            out.append(p)
        if english:
            # word matches in passages the reader can read first (BM25 weighted by kind: translations, then
            # commentaries), then other word matches, then Sanskrit/Indic matches of the same letters
            out.sort(key=lambda p: (p["score"] == 50.0, p["lang"] not in _READER_LANGS,
                                    -p["score"] * _ENGLISH_KIND_WEIGHT.get(p["edition_kind"], 0.6),
                                    KIND_RANK.get(p["edition_kind"], 9)))
            return out[:k]
        out.sort(key=lambda p: (-p["score"] if p["score"] != 50.0 else 0, KIND_RANK.get(p["edition_kind"], 9)))
        # originals first for Indic matches
        out.sort(key=lambda p: (0 if p["score"] == 50.0 and p["edition_kind"] == "original" else 1))
        return out[:k]

    # ---------------------------------------------------------------- reference resolution
    def _build_aliases(self) -> dict[str, str]:
        al: dict[str, str] = {}
        for wid, w in self._works.items():
            al[fold(wid.replace("-", " "))] = wid
            if w.get("title"):
                al[fold(w["title"])] = wid
        manual = {
            "gita": "bhagavad-gita", "bhagavad gita": "bhagavad-gita", "bhagavadgita": "bhagavad-gita", "bg": "bhagavad-gita",
            "gītā": "bhagavad-gita", "srimad bhagavad gita": "bhagavad-gita", "bhagwad gita": "bhagavad-gita",
            "mahabharata": "mahabharata", "mbh": "mahabharata", "mahabharat": "mahabharata",
            "ramayana": "ramayana-valmiki", "valmiki ramayana": "ramayana-valmiki", "ramayan": "ramayana-valmiki",
            "rigveda": "rigveda-shakala", "rig veda": "rigveda-shakala", "rv": "rigveda-shakala", "rgveda": "rigveda-shakala",
            "atharvaveda": "atharvaveda-shaunaka", "atharva veda": "atharvaveda-shaunaka",
            "yajurveda": "vajasaneyi-samhita-madhyandina", "samaveda": "samaveda-kauthuma",
            "isha upanishad": "isha-upanishad", "isa upanishad": "isha-upanishad", "ishavasya upanishad": "isha-upanishad",
            "isopanisad": "isha-upanishad", "kena upanishad": "kena-upanishad", "katha upanishad": "katha-upanishad",
            "kathopanishad": "katha-upanishad", "prashna upanishad": "prashna-upanishad", "mundaka upanishad": "mundaka-upanishad",
            "mandukya upanishad": "mandukya-upanishad", "taittiriya upanishad": "taittiriya-upanishad",
            "aitareya upanishad": "aitareya-upanishad", "chandogya upanishad": "chandogya-upanishad",
            "brihadaranyaka upanishad": "brihadaranyaka-upanishad", "brhadaranyaka upanishad": "brihadaranyaka-upanishad",
            "shvetashvatara upanishad": "shvetashvatara-upanishad", "svetasvatara upanishad": "shvetashvatara-upanishad",
            "yoga sutra": "yoga-sutra", "yoga sutras": "yoga-sutra", "ys": "yoga-sutra", "patanjali yoga sutra": "yoga-sutra",
            "brahma sutra": "brahma-sutra", "brahma sutras": "brahma-sutra", "vedanta sutra": "brahma-sutra", "bs": "brahma-sutra",
            "manusmriti": "manusmriti", "manu smriti": "manusmriti", "laws of manu": "manusmriti", "manu": "manusmriti",
            "bhagavata purana": "bhagavata-purana", "srimad bhagavatam": "bhagavata-purana", "bhagavatam": "bhagavata-purana",
            "sb": "bhagavata-purana", "vishnu purana": "vishnu-purana", "shiva purana": "shiva-purana", "siva purana": "shiva-purana",
            "devi mahatmya": "devi-mahatmya", "durga saptashati": "devi-mahatmya", "ashtavakra gita": "ashtavakra-gita",
            "harivamsha": "harivamsha", "harivamsa": "harivamsha", "yoga vasistha": "yoga-vasistha",
            "ramcharitmanas": "ramcharitmanas", "ramacharitamanasa": "ramcharitmanas", "narada bhakti sutra": "narada-bhakti-sutra",
        }
        for k, v in manual.items():
            al[fold(k)] = v
        return al

    _NAME = r"(?P<name>(?:[A-Z][\w'’āīūṛṝḷṅñṭḍṇśṣṃḥĀĪŪṚṢŚ\-]*\.?\s?){1,4}?)"
    # lower-case only (except Chapter/Verse/Book): "Sutra" or "Kanda" capitalised is part of a title
    _UNIT = r"(?:[Cc]hapter|[Cc]h\.|adhy[aā]ya|[Cc]anto|[Bb]ook|ma[nṇ][dḍ]ala|k[aā][nṇ][dḍ]a|sarga|skandha|parva)"
    _VERSE = r"(?:[Vv]erses?|vv?\.|[sś]h?lokas?|s[uū]tras?|mantras?|stanzas?)"
    _NUM = r"(?:\d+|[IVXL]{1,6})"
    _REF_RE = re.compile(
        _NAME + r",?\s*(?:\(\w+\)\s*)?(?:"
        + _UNIT + r"\s*(?P<c1>" + _NUM + r")\s*,?\s*" + _VERSE + r"\s*(?P<v1>\d+)"        # chapter 2, verse 47
        + r"|" + _UNIT + r"\s*(?P<c2>" + _NUM + r")(?![.:]?\d)"                         # chapter 2
        + r"|" + _VERSE + r"\s*(?P<r3>\d+(?:[.:]\d+){0,3})"                             # verse 2.47
        + r"|(?P<ref>(?:\d+|[IVXL]{1,6}(?=[.:]\d))(?:[.:]\d+){0,3})"                    # 2.47, II.47, 18:66
        + r")(?![\w.:]?\d)")
    _MORE_RE = re.compile(r"\s*(?:,|;|&|and)\s*(\d+(?:[.:]\d+){1,3})(?![\w.:]?\d)")
    # words that make an unknown capitalised name look like a scripture title (only these are labelled as
    # unverifiable references; "Python 3.11" or "Step 2.1" are left alone)
    _SCRIPTURE_WORD = re.compile(
        r"(?i)\b(?:n[iī]ti|s[uū]tras?|upani[sṣ]h?ad|pur[aā][nṇ]a|g[iī]t[aā]|sm[rṛ]i?ti|sa[mṃ]hit[aā]|veda|"
        r"[sś]h?[aā]stra|[sś]atak(?:a|am)|br[aā]hma[nṇ]a|[aā]ra[nṇ]yaka|r[aā]m[aā]ya[nṇ]a|mah[aā]bh[aā]rata|bh[aā][sṣ]ya|"
        r"k[aā]rik[aā]|parva|stotra|s[uū]kta|[aā]gama|tantra|kural|tirumantiram|prabandham|dasbodh|"
        r"j[nñ]?[aā]ne[sś]hwari|vachana|granth|v[aā][nṇ]i|bani|dohe?|ramcharitmanas|bhagavatam?|mahatmya|"
        r"m[aā]h[aā]tmya|yoga\s+v[aā]si[sṣ]h?tha|mantra|kanda|k[aā][nṇ][dḍ]a)\b")
    _ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}
    # forms the main pattern misses (final review F6): lower case and bracketed numbers ("gita 2.47",
    # "Gita (2.47)", "Bhagavad Gita [2.47]") and the Gītā named in Devanagari or Gujarati script, with Indic digits
    _LOOSE_RE = re.compile(
        r"(?i)(?<![\w])(?P<name>(?:(?:sh?r[iī]mad\s+)?bhagava[dt][\s-]?g[iī]t[aā]|g[iī]t[aā]|bg|"
        r"[a-zāīūṛṣśṇ]+\s+upani[sṣ]h?ad|yoga\s+s[uū]tras?|brahma\s+s[uū]tras?))"
        r"\s*[(\[]?\s*(?P<ref>\d+(?:[.:]\d+){1,3})\s*[)\]]?(?![\w.:]?\d)")
    _IND_DIGITS = str.maketrans("०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯", "01234567890123456789")
    _INDIC_REF_RE = re.compile(
        r"(?P<name>(?:श्रीमद्)?भगवद्\s?गीता|गीता|(?:શ્રીમદ્)?ભગવદ્\s?ગીતા|ગીતા)"
        r"(?:\s*(?:के|का|की|ના|નો|ની|માં|में))?\s*(?:"
        r"(?:अध्याय|અધ્યાય)\s*(?P<c>[0-9०-९૦-૯]+)\s*,?\s*(?:(?:के|का|ના|નો)\s+)?(?:श्लोक|શ્લોક)\s*(?P<v>[0-9०-९૦-૯]+)"
        r"|(?P<ref>[0-9०-९૦-૯]+[.:][0-9०-९૦-૯]+))")
    _RANGE_RE = re.compile(r"\s*[-–]\s*(\d+)(?![\w.:]?\d)")

    @classmethod
    def _roman(cls, s: str) -> str:
        if s.isdigit():
            return s
        vals = [cls._ROMAN[c] for c in s.upper()]
        return str(sum(-v if i + 1 < len(vals) and v < vals[i + 1] else v for i, v in enumerate(vals)))

    def works_named(self, text: str, min_len: int = 4) -> set[str]:
        """Works the text names by title or a known alias ("the Kaṭha Upaniṣad", "Gita", "Manusmriti"), counting
        aliases of at least min_len letters."""
        cache = self.__dict__.setdefault("_alias_res", {})
        if min_len not in cache:
            keys = sorted((k for k in self._aliases if len(k) >= min_len), key=len, reverse=True)
            cache[min_len] = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, keys)) + r")(?!\w)")
        return {self._aliases[m.group(0)] for m in cache[min_len].finditer(fold(text or ""))}

    def resolve_work(self, name: str) -> str | None:
        key = fold(name.strip(" .,:;()"))
        if key in self._aliases:
            return self._aliases[key]
        # tolerate trailing words like "says"
        parts = key.split()
        for n in range(len(parts), 0, -1):
            k = " ".join(parts[:n])
            if k in self._aliases:
                return self._aliases[k]
            k2 = " ".join(parts[-n:])
            if k2 in self._aliases:
                return self._aliases[k2]
        return None

    def find_references(self, text: str) -> list[dict]:
        """Find citation-like strings ('Gita 2.47', 'Katha Upanishad 1.2.23', 'BG 18:66', 'Gita II.47',
        'Bhagavad Gita, chapter 2, verse 47', 'Gita 2.47, 3.19') in free text and check each against the corpus.
        Returns [{span, text, name, work_id, ref, exists, in_corpus, passages}]. A reference to a scripture-like
        title the library cannot resolve is returned with work_id None, so callers can label it as unchecked."""
        out = []
        for m in self._REF_RE.finditer(text):
            name = m.group("name").strip()
            if m.group("c1"):
                ref = f"{self._roman(m.group('c1'))}.{m.group('v1')}"
            elif m.group("c2"):
                ref = self._roman(m.group("c2"))
            else:
                raw = m.group("r3") or m.group("ref")
                head, _, rest = re.sub(r":", ".", raw).partition(".")
                ref = self._roman(head) + ("." + rest if rest else "")
                if not (m.group("r3") or "." in ref) and self._bare_number_is_not_a_ref(name, text, m.end()):
                    continue
            wid = self.resolve_work(name)
            m_start, m_text = m.start(), m.group(0)
            words = name.split()
            if wid:
                # trim leading words that are not part of the work's name ("See Gita 2.47" → "Gita 2.47")
                for i in range(len(words)):
                    if fold(" ".join(words[i:]).strip(" .,:;()")) in self._aliases:
                        if i:
                            cut = m.group(0).find(words[i])
                            name = " ".join(words[i:])
                            m_start, m_text = m.start() + cut, m.group(0)[cut:]
                        break
            else:
                if not self._SCRIPTURE_WORD.search(name) or "." not in ref:
                    continue
                while words and words[0].lower() in ("as", "see", "in", "the", "according", "to", "per", "cf.", "cf",
                                                     "also", "and", "from", "then", "this", "that", "both", "his",
                                                     "her", "their", "our", "my", "your", "a", "an", "of"):
                    words = words[1:]
                if not words:
                    continue
                cut = m.group(0).find(words[0])
                name = " ".join(words)
                m_start, m_text = m.start() + cut, m.group(0)[cut:]
            spans = [(m_start, m.end(), m_text.strip(), ref)]
            # a list continuing the same work: "Gita 2.47, 3.19 and 18.66"
            pos = m.end()
            while wid:
                mm = self._MORE_RE.match(text, pos)
                if not mm:
                    break
                spans.append((mm.start(1), mm.end(1), f"{name} {mm.group(1)}", re.sub(":", ".", mm.group(1))))
                pos = mm.end()
            # a range "Gita 2.70-80": its last verse must exist too
            rg = self._RANGE_RE.match(text, spans[-1][1]) if wid and "." in spans[-1][3] else None
            if rg:
                last = spans[-1][3].rsplit(".", 1)[0] + "." + rg.group(1)
                spans.append((spans[-1][0], rg.end(), f"{name} {last}", last))
            for a, b, t, r in spans:
                if not wid:
                    out.append({"span": (a, b), "text": t, "name": name, "work_id": None, "ref": r, "exists": False,
                                "in_corpus": False, "passages": []})
                    continue
                passages = self.by_ref(wid, r)
                out.append({"span": (a, b), "text": t, "name": name, "work_id": wid, "ref": r,
                            "exists": bool(passages) or self._ref_prefix_exists(wid, r),
                            "in_corpus": wid in self._works, "passages": passages[:3]})
        taken = [r["span"] for r in out]
        for rx in (self._LOOSE_RE, self._INDIC_REF_RE):
            for m in rx.finditer(text):
                if any(a < m.end() and m.start() < b for a, b in taken):
                    continue
                if rx is self._INDIC_REF_RE:
                    wid = "bhagavad-gita"
                    ref = (f"{m.group('c')}.{m.group('v')}" if m.group("c") else m.group("ref"))
                    ref = ref.translate(self._IND_DIGITS).replace(":", ".")
                else:
                    wid = self.resolve_work(m.group("name"))
                    ref = m.group("ref").replace(":", ".")
                    if not wid:
                        continue
                taken.append((m.start(), m.end()))
                spans = [(m.start(), m.end(), m.group(0).strip(), ref)]
                rg = self._RANGE_RE.match(text, m.end())
                if rg:
                    last = ref.rsplit(".", 1)[0] + "." + rg.group(1)
                    spans.append((m.start(), rg.end(), f"{m.group('name')} {last}", last))
                for a, b, t, r in spans:
                    passages = self.by_ref(wid, r)
                    out.append({"span": (a, b), "text": t, "name": m.group("name"), "work_id": wid, "ref": r,
                                "exists": bool(passages) or self._ref_prefix_exists(wid, r),
                                "in_corpus": wid in self._works, "passages": passages[:3]})
        out.sort(key=lambda r: r["span"])
        return out

    _NOT_A_REF_AFTER = re.compile(r"\s*(?:-|–)?\s*(?:verses?|chapters?|[sś]h?lokas?|s[uū]tras?|mantras?|years?|times|"
                                  r"days?|hours?|teachings?|names?|forms?|people|million|thousand|hundred|percent|%)\b",
                                  re.I)

    def _bare_number_is_not_a_ref(self, name: str, text: str, end: int) -> bool:
        """'the Gita's 700 verses' or 'Gita 18 chapters' is a count, not a citation."""
        return bool(re.search(r"['’]s$", name.strip())) or bool(self._NOT_A_REF_AFTER.match(text, end))

    def _ref_prefix_exists(self, wid: str, ref: str) -> bool:
        """A chapter-level citation ('Gita 2') exists if any passage ref starts with it."""
        r = self.db.execute("SELECT 1 FROM passages WHERE work_id=? AND (ref=? OR ref LIKE ?) LIMIT 1",
                            (wid, ref, ref + ".%")).fetchone()
        return bool(r)


def rrf(rankings: list[list[int]], k: int = 60) -> dict[int, float]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank + 1)
    return scores


class Retriever:
    def __init__(self, lib: Library, embedder=None, index=None, reranker=None):
        self.lib = lib
        self.embedder = embedder
        self.index = index
        self.reranker = reranker
        self._chunk_edition: np.ndarray | None = None

    @property
    def dense_ready(self) -> bool:
        """Dense search only with an index built for exactly this library build (chunk ids must line up)."""
        return (self.embedder is not None and self.index is not None
                and self.index.matches(self.lib.build_id()))

    def search(self, query: str, k: int = 12, per_work: int = 3, per_edition: int = 2,
               exclude_works: set[str] | None = None, only_works: set[str] | None = None,
               modes: tuple[str, ...] = ("bm25", "dense"), rerank: bool = False,
               rerank_pool: int = 30, qvec=None) -> list[Hit]:
        """Hybrid search. With rerank=True (and a reranker configured), the top `rerank_pool` fused candidates are
        re-scored by the cross-encoder before the diversity rules pick the final k. `qvec`: the query's embedding when
        the caller has already computed it."""
        rankings = []
        bm = self.lib.bm25_chunks(query, k=60) if "bm25" in modes else []
        rankings.append([c for c, _ in bm])
        dense_rank: list[int] = []
        if self.dense_ready and "dense" in modes:
            try:
                qv = qvec if qvec is not None else self.embedder.embed_query(query)
                dense_rank = [c for c, _ in self.index.search(qv, k=60)]
                rankings.append(dense_rank)
            except Exception:
                pass
        fused = rrf(rankings)
        ordered = sorted(fused, key=lambda c: -fused[c])
        if rerank and self.reranker is not None and ordered:
            pool = ordered[:rerank_pool]
            texts = [(self.lib.chunk(c) or {}).get("text", "") for c in pool]
            try:
                sc = self.reranker.scores(query, texts)
                order = sorted(range(len(pool)), key=lambda i: -sc[i])
                ordered = [pool[i] for i in order] + ordered[rerank_pool:]
                fused = {**fused, **{pool[i]: sc[i] for i in range(len(pool))}}
            except Exception:
                pass
        hits: list[Hit] = []
        per_w: dict[str, int] = {}
        per_e: dict[str, int] = {}
        seen_refs: set[tuple[str, str]] = set()   # same verse via several translations counts once
        for cid in ordered:
            ch = self.lib.chunk(cid)
            if not ch:
                continue
            ed = self.lib.edition(ch["edition_id"])
            if not ed or ed["retrieval"] != "conversation":
                continue
            if exclude_works and ch["work_id"] in exclude_works:
                continue
            if only_works and ch["work_id"] not in only_works:
                continue
            if per_w.get(ch["work_id"], 0) >= per_work or per_e.get(ch["edition_id"], 0) >= per_edition:
                continue
            refs = {(ch["work_id"], pid.split(":", 1)[1]) for pid in ch["pids"]}
            if refs & seen_refs:
                continue
            seen_refs |= refs
            per_w[ch["work_id"]] = per_w.get(ch["work_id"], 0) + 1
            per_e[ch["edition_id"]] = per_e.get(ch["edition_id"], 0) + 1
            src = {}
            if cid in rankings[0]:
                src["bm25"] = rankings[0].index(cid)
            if dense_rank and cid in dense_rank:
                src["dense"] = dense_rank.index(cid)
            hits.append(Hit(cid, ch["edition_id"], ch["work_id"], fused[cid], src, ch["text"], ch["pids"]))
            if len(hits) >= k:
                break
        return hits
