"""Shared helpers for the Phase II public-domain scan ingesters (team acq-b): polite fetching from the Internet
Archive and the Project Gutenberg PGLAF mirror, title-page date checks, deterministic OCR cleanup and OCR-quality
statistics.

Etiquette (docs/phase2/research/ACQUISITION_PLAN.md): one request at a time, at least `MIN_INTERVAL` seconds
between requests (any host), an honest User-Agent, no retry on 401/403/429 or a bot challenge (those raise
`Blocked`, and the caller stops for that item). Every body is cached under raw/<host>/<path> (same layout as
`ananta.ingest.fetch.cache_path`), so re-runs are offline and the cache is the retained original.

Fidelity: nothing here rewrites words. The cleanup functions only remove page furniture (running heads, page
numbers), join end-of-line hyphenation, unwrap lines and separate foot-of-page notes; each returns counts so the
ingester can record every kind of change in the edition meta. OCR errors are *counted* (`suspect_tokens`), never
corrected.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import re
import time
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

import httpx

from .fetch import cache_path

USER_AGENT = "Ananta-research/0.2 (personal offline library)"
MIN_INTERVAL = 2.5

_last_request = 0.0
_client: httpx.Client | None = None


class Blocked(RuntimeError):
    """The server refused (401/403/429, bot challenge). Never worked around: the item is skipped."""


def _http() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=120, follow_redirects=True)
    return _client


def polite_get(url: str, offline: bool = False) -> bytes:
    """Return the body of url from the raw/ cache, or fetch it once (≥MIN_INTERVAL s after the last request)."""
    global _last_request
    cp = cache_path(url)
    if cp.exists():
        return cp.read_bytes()
    if offline:
        raise FileNotFoundError(f"not cached (offline): {url}")
    wait = _last_request + MIN_INTERVAL - time.time()
    if wait > 0:
        time.sleep(wait)
    _last_request = time.time()
    r = _http().get(url)
    if r.status_code in (401, 403, 429) or r.headers.get("cf-mitigated") == "challenge":
        raise Blocked(f"{url}: HTTP {r.status_code}; not retried")
    r.raise_for_status()
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_bytes(r.content)
    _last_request = time.time()
    return r.content


def sha256(b: bytes | str) -> str:
    if isinstance(b, str):
        b = b.encode("utf-8")
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------------------------------ Internet Archive

def ia_metadata(ident: str, offline: bool = False) -> dict:
    return json.loads(polite_get(f"https://archive.org/metadata/{ident}", offline))


def ia_text(ident: str, fname: str | None = None, offline: bool = False) -> tuple[str, str, bytes]:
    """(url, text, raw bytes) of an item's OCR full text (`<ident>_djvu.txt` unless fname is given)."""
    fname = fname or f"{ident}_djvu.txt"
    url = f"https://archive.org/download/{ident}/{urllib.parse.quote(fname)}"
    raw = polite_get(url, offline)
    return url, raw.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n"), raw


def check_ia_date(meta: dict, max_year: int = 1930) -> str:
    """The item's recorded date (must be ≤ max_year). Returns the date string."""
    m = meta.get("metadata", meta)
    d = str(m.get("date") or m.get("year") or "")
    years = [int(y) for y in re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", d)]
    if not years or min(years) > max_year:
        raise ValueError(f"IA item {m.get('identifier')}: date {d!r} is not ≤ {max_year}")
    return d


def title_page(text: str, chars: int = 6000) -> str:
    return re.sub(r"\s+", " ", text[:chars])


def check_title_page(text: str, patterns: list[str], chars: int = 6000) -> list[str]:
    """Every regex in patterns must occur in the first `chars` characters (whitespace collapsed). Returns the
    matched strings (recorded in the meta as evidence of the printed imprint)."""
    tp = title_page(text, chars)
    found = []
    for p in patterns:
        m = re.search(p, tp)
        if not m:
            raise ValueError(f"title page does not match {p!r}")
        found.append(m.group(0))
    return found


# ------------------------------------------------------------------------------------------ Gutenberg (PGLAF)

PG_MIRROR = "https://gutenberg.pglaf.org/"


def pg_dir(n: int) -> str:
    s = str(n)
    return PG_MIRROR + ("0/" + s if len(s) == 1 else "/".join(s[:-1]) + "/" + s) + "/"


def pg_text(n: int, offline: bool = False) -> tuple[str, str, bytes]:
    """(url, text, raw) of the UTF-8 plain-text file of PG ebook n (`<n>-0.txt`, else `<n>.txt`)."""
    last = None
    for name in (f"{n}-0.txt", f"{n}.txt", f"{n}-8.txt"):
        url = pg_dir(n) + name
        try:
            raw = polite_get(url, offline)
        except (httpx.HTTPStatusError, FileNotFoundError) as ex:
            last = ex
            continue
        try:
            t = raw.decode("utf-8")
        except UnicodeDecodeError:
            t = raw.decode("cp1252", errors="replace")
        return url, t.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n"), raw
    raise FileNotFoundError(f"PG #{n}: no plain-text file ({last})")


# ------------------------------------------------------------------------------------------ OCR cleanup

# characters an OCR engine commonly reads for a printed digit (values: the digits each may stand for)
OCR_DIGIT = {"I": "1", "l": "1", "i": "1", "|": "1", "!": "1", "T": "1", "t": "1", "J": "17", "j": "17", "L": "1",
             "]": "17", "[": "1", "O": "0", "o": "0", "Q": "0", "D": "0", "S": "58", "s": "58", "B": "8",
             "g": "9", "q": "9", "Z": "2", "z": "2", "G": "6", "b": "6", "A": "4", "n": "11", "H": "11",
             "y": "7", "?": "7", "&": "8", "$": "8", "e": "6"}


def num_candidates(tok: str, limit: int = 256) -> set[int]:
    """All integers an OCR'd number token can stand for (I/l/T→1, O/o→0, S→5|8, j→1|7, 'no'→110 …)."""
    tok = tok.replace(" ", "").replace("'", "")
    opts = []
    for ch in tok:
        if ch.isdigit():
            opts.append([ch])
        elif ch in OCR_DIGIT:
            v = OCR_DIGIT[ch]
            opts.append([v] if ch in "nH" else list(v))
        else:
            return set()
    out = set()
    for combo in itertools.islice(itertools.product(*opts), limit):
        s = "".join(combo)
        if s and len(s) <= 3:
            out.add(int(s))
    return out


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def join_lines(lines: list[str], stats: Counter | None = None) -> str:
    """Unwrap a hard-wrapped paragraph. End-of-line hyphenation ('estab-' + 'lished') is joined when the next
    line starts with a lower-case letter; everything else is joined with one space. Counted in stats."""
    out = ""
    for ln in (x.strip() for x in lines):
        if not ln:
            continue
        if not out:
            out = ln
        elif re.search(r"[A-Za-zÀ-ɏḀ-ỿ]-$", out) and re.match(r"[a-zà-ɏḁ-ỿ]", ln):
            out = out[:-1] + ln
            if stats is not None:
                stats["hyphenation_joined"] += 1
        elif out.endswith(("—", "--")):
            out += ln
        else:
            out += " " + ln
    return re.sub(r"[ \t]+", " ", out).strip()


def plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


class Vocabulary:
    """Word list from proofread/keyed English editions already in the corpus (PG / Wikisource), used only to
    *flag* OCR tokens that are probably damaged. Nothing is ever replaced."""

    def __init__(self, words: set[str] | None = None):
        self.words = set(words or ())

    @classmethod
    def from_corpus(cls, corpus: Path, editions: list[str]) -> "Vocabulary":
        import gzip
        words: set[str] = set()
        for eid in editions:
            p = corpus / f"{eid}.jsonl.gz"
            if not p.exists():
                continue
            with gzip.open(p, "rt", encoding="utf-8") as fh:
                for line in fh:
                    words.update(re.findall(r"[a-z]+", plain(json.loads(line)["text"])))
        return cls(words)

    def add_text(self, text: str) -> None:
        self.words.update(re.findall(r"[a-z]+", plain(text)))


# proofread English editions whose vocabulary covers Victorian Indological English and its transliterations
VOCAB_EDITIONS = ["mahabharata.en.ganguli", "ramayana-valmiki.en.griffith", "ramayana-valmiki.en.dutt",
                  "vishnu-purana.en.dutt", "brahma-sutra.en.thibaut-shankara", "brahma-sutra.cm.en.thibaut-shankara",
                  "brahma-sutra.cm.en.thibaut-ramanuja", "sarvadarshana-sangraha.en.cowell-gough",
                  "yajnavalkya-smriti.en.roer-montriou", "chandogya-upanishad.en.muller", "harivamsha.en.dutt",
                  "kathasaritsagara.en.tawney", "rigveda-shakala.en.griffith", "markandeya-purana.en.wortham"]

_OK_TOKEN = re.compile(r"[A-Za-zÀ-ɏḀ-ỿ'’\-]+")


def suspect_tokens(text: str, vocab: Vocabulary) -> list[str]:
    """Tokens that are probably OCR damage: non-word characters inside a word, or (when a vocabulary is
    available) a lower-case word that no proofread edition uses. Capitalised words (names, transliterated
    terms) are only flagged for non-word characters."""
    bad = []
    for tok in text.split():
        core = tok.strip(".,;:!?()[]\"'“”‘’—-*")
        if not core or core.isdigit() or re.fullmatch(r"[\divxlcIVXLC.\-–,]+", core):
            continue
        if not _OK_TOKEN.fullmatch(core):
            bad.append(tok)
            continue
        if core[0].isupper():
            continue
        words = re.findall(r"[a-z]+", plain(core))
        if vocab.words and any(w not in vocab.words and len(w) > 2 for w in words):
            bad.append(tok)
    return bad


def defect_rate(texts: list[str], vocab: Vocabulary) -> dict:
    """Corpus-level OCR statistics: share of tokens flagged and share of passages with ≥1 flagged token."""
    n_tok = n_bad = n_pass_bad = 0
    for t in texts:
        toks = len(t.split())
        bad = len(suspect_tokens(t, vocab))
        n_tok += toks
        n_bad += bad
        n_pass_bad += bad > 0
    return {"tokens": n_tok, "suspect_tokens": n_bad,
            "suspect_token_rate": round(n_bad / n_tok, 5) if n_tok else 0.0,
            "passages_with_suspects": n_pass_bad, "passages": len(texts)}


def sample(items: list, k: int = 30, seed: int = 108) -> list:
    import random
    rnd = random.Random(seed)
    return rnd.sample(items, min(k, len(items)))


def write_spot_check_sheet(path: Path, picks: list[tuple[str, str]]) -> None:
    """Write the random passages that were read by hand for the scope decision (kept with the logs)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for ref, text in picks:
            fh.write(f"=== {ref}\n{text}\n\n")


# ------------------------------------------------------------------------------------------ DjVu XML layout

class DPara:
    """One OCR paragraph of a DjVu XML page with the layout facts used to tell body text from foot-notes:
    median word height `h` and median line pitch `pitch` (0 for a one-line paragraph), in scan pixels."""
    __slots__ = ("page", "idx", "lines", "h", "pitch", "confs", "top", "bottom", "cls", "hmax", "line_hmax")

    def __init__(self, page, idx, lines, h, pitch, confs, top, bottom, hmax=0.0, line_hmax=None):
        self.page, self.idx, self.lines, self.h, self.pitch = page, idx, lines, h, pitch
        self.confs, self.top, self.bottom = confs, top, bottom
        self.hmax = hmax or h     # tall words (90th percentile): ascenders reach the full type size
        self.line_hmax = line_hmax or [self.hmax] * len(lines)
        self.cls = ""          # set by classify_page: head | body | note | junk

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def __repr__(self):
        return f"DPara(p{self.page}#{self.idx} {self.cls} h={self.h:.0f} pitch={self.pitch:.0f} {self.lines[0][:40]!r})"


def djvu_pages(xml: bytes | str | Path) -> list[list[DPara]]:
    """Parse an Internet Archive `_djvu.xml` file into pages of DPara (reading order as in the file)."""
    import io
    import statistics
    from xml.etree import ElementTree as ET
    src = io.BytesIO(xml.encode("utf-8") if isinstance(xml, str) else xml) if not isinstance(xml, Path) else str(xml)
    pages: list[list[DPara]] = []
    for _ev, el in ET.iterparse(src, events=("end",)):
        if el.tag != "OBJECT":
            continue
        page: list[DPara] = []
        for par in el.iter("PARAGRAPH"):
            lines, hs, confs, tops, bots, lmax = [], [], [], [], [], []
            for ln in par.iter("LINE"):
                ws = list(ln.iter("WORD"))
                if not ws:
                    continue
                toks = []
                lt = []
                for w in ws:
                    c = [int(x) for x in (w.get("coords") or "0,0,0,0").split(",")[:4]]
                    l_, b_, r_, t_ = c
                    hs.append(b_ - t_)
                    lt.append(t_)
                    bots.append(b_)
                    try:
                        confs.append(int(w.get("x-confidence") or -1))
                    except ValueError:
                        confs.append(-1)
                    toks.append((w.text or "").strip())
                lines.append(" ".join(t for t in toks if t))
                tops.append(min(lt))
                lh = sorted(hs[len(hs) - len(ws):])
                lmax.append(lh[max(0, int(len(lh) * 0.9) - 1)])
            if not lines:
                continue
            pitch = statistics.median([b - a for a, b in zip(tops, tops[1:])]) if len(tops) > 1 else 0.0
            page.append(DPara(len(pages) + 1, len(page), lines, statistics.median(hs), pitch, confs,
                              min(tops), max(bots), sorted(hs)[max(0, int(len(hs) * 0.9) - 1)], lmax))
        pages.append(page)
        el.clear()
    return pages


def type_vote(p: DPara, body_pitch: float, body_h: float) -> str:
    """'body', 'note' or '?' for one paragraph from its type size. Line pitch over 3+ lines is reliable. For
    one- and two-line paragraphs the tall words decide (`hmax`, the 90th-percentile word height: letters with
    ascenders reach about 1.25× the median word height in body type, about 1.0× in the smaller note type)."""
    n_words = len(p.text.split())
    if p.pitch and len(p.lines) >= 3:
        return "body" if p.pitch >= 0.88 * body_pitch else "note"
    if p.pitch and len(p.lines) == 2:
        if p.pitch < 0.86 * body_pitch:
            return "note"
        if p.hmax <= 1.08 * body_h and p.pitch < 0.95 * body_pitch:
            return "note"
        if p.hmax >= 1.15 * body_h or (p.pitch >= 0.93 * body_pitch and p.hmax >= 1.12 * body_h):
            return "body"
        return "?"
    if n_words <= 3:      # too few letters to judge a size from
        return "body" if p.hmax >= 1.15 * body_h else "?"
    if p.hmax <= 1.08 * body_h:
        return "note"
    if p.hmax >= 1.15 * body_h:
        return "body"
    if p.h < 0.85 * body_h:
        return "note"
    if p.h >= 0.95 * body_h:
        return "body"
    return "?"


def body_evidence(p: DPara, body_pitch: float, body_h: float) -> float:
    """Signed evidence that a paragraph is in body type (>0) rather than note type (<0), weighted by how much
    of it there is: line pitch counts once per line gap, word heights count half."""
    def clip(x):
        return max(-1.0, min(1.0, x))
    ev = 0.0
    if p.pitch and len(p.lines) >= 2:
        ev += clip((p.pitch / body_pitch - 0.885) / 0.06) * (len(p.lines) - 1)
    if len(p.text.split()) >= 4:
        ev += 0.5 * clip((p.hmax / body_h - 1.11) / 0.06)
        ev += 0.5 * clip((p.h / body_h - 0.9) / 0.07)
    return ev


def classify_page(page: list[DPara], body_pitch: float, body_h: float, is_head=None, bias=None) -> None:
    """Mark each paragraph head / body / note / junk.

    A paragraph with fewer than 3 letters is junk (scan specks, stray page-edge characters); the first other
    paragraph is the running head if `is_head(text)` says so. SBE foot-notes are set about 80% of the body size
    and always follow the body text of the page, so the page is split once: the split point is the one that
    best agrees with the type-size evidence of all paragraphs (`body_evidence`, plus an optional caller
    `bias(paragraph)`, e.g. a verse number lower than the verses above it), so that one short paragraph with a
    misleading size cannot flip the rest of the page."""
    rest: list[DPara] = []
    first = True
    for p in page:
        if sum(ch.isalpha() for ch in p.text) < 3:
            p.cls = "junk"
            continue
        if first:
            first = False
            if is_head is not None and len(p.lines) == 1 and is_head(p.lines[0]):
                p.cls = "head"
                continue
        rest.append(p)
    if not rest:
        return
    ev = [body_evidence(p, body_pitch, body_h) + (bias(p) if bias else 0.0) for p in rest]
    best_k, best = 0, None
    total = sum(ev)
    left = 0.0
    for k in range(len(rest) + 1):       # rest[:k] body, rest[k:] notes
        score = left - (total - left)
        if best is None or score > best:
            best, best_k = score, k
        if k < len(rest):
            left += ev[k]
    for i, p in enumerate(rest):
        p.cls = "body" if i < best_k else "note"


def split_lines(p: DPara, starts) -> list[DPara]:
    """Split a paragraph before every line (after the first) for which `starts(line)` is true — OCR sometimes
    runs several numbered verses together in one paragraph. The parts keep the paragraph's layout facts."""
    cuts = [0] + [i for i in range(1, len(p.lines)) if starts(p.lines[i].strip())] + [len(p.lines)]
    if len(cuts) == 2:
        return [p]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        q = DPara(p.page, p.idx, p.lines[a:b], p.h, p.pitch, p.confs if a == 0 else [], p.top, p.bottom, p.hmax,
                  p.line_hmax[a:b])
        q.cls = p.cls
        out.append(q)
    out[0].confs = p.confs
    return out


def split_trailing_lines(p: DPara, is_note_line) -> tuple[DPara, DPara | None]:
    """A body paragraph whose last lines are a foot-note (OCR merged the first note line into the verse, which
    `is_note_line(line)` recognises by content): return (body part, note part)."""
    k = len(p.lines)
    while k > 1 and is_note_line(p.lines[k - 1].strip()):
        k -= 1
    if k == len(p.lines):
        return p, None
    body = DPara(p.page, p.idx, p.lines[:k], p.h, p.pitch, p.confs, p.top, p.bottom, p.hmax, p.line_hmax[:k])
    note = DPara(p.page, p.idx, p.lines[k:], p.h, p.pitch, [], p.top, p.bottom, p.hmax, p.line_hmax[k:])
    body.cls, note.cls = "body", "note"
    return body, note


def body_metrics(pages: list[list[DPara]]) -> tuple[float, float]:
    """The body type's line pitch and word height: the upper mode of multi-line paragraphs."""
    import statistics
    pitches = sorted(p.pitch for pg in pages for p in pg if len(p.lines) >= 3 and p.pitch)
    hs = sorted(p.h for pg in pages for p in pg if len(p.lines) >= 3)
    top_p = pitches[int(len(pitches) * 0.6):]
    top_h = hs[int(len(hs) * 0.6):]
    return statistics.median(top_p), statistics.median(top_h)


class DLine:
    """One OCR line of a `_djvu.xml` page with its box (pixels) and median word height."""
    __slots__ = ("page", "left", "top", "bottom", "h", "text")

    def __init__(self, page, left, top, bottom, h, text):
        self.page, self.left, self.top, self.bottom, self.h, self.text = page, left, top, bottom, h, text

    def __repr__(self):
        return f"DLine(p{self.page} x{self.left} y{self.top} h{self.h} {self.text[:40]!r})"


def djvu_lines(xml: bytes | str | Path) -> list[list[DLine]]:
    """Pages of DLine in file order (for books whose layout is read line by line: indents, hanging indents)."""
    import io
    import statistics
    from xml.etree import ElementTree as ET
    src = io.BytesIO(xml.encode("utf-8") if isinstance(xml, str) else xml) if not isinstance(xml, Path) else str(xml)
    pages: list[list[DLine]] = []
    for _ev, el in ET.iterparse(src, events=("end",)):
        if el.tag != "OBJECT":
            continue
        out = []
        for ln in el.iter("LINE"):
            ws = list(ln.iter("WORD"))
            if not ws:
                continue
            cs = [[int(x) for x in (w.get("coords") or "0,0,0,0").split(",")[:4]] for w in ws]
            text = " ".join((w.text or "").strip() for w in ws if (w.text or "").strip())
            if text:
                out.append(DLine(len(pages) + 1, min(x[0] for x in cs), min(x[3] for x in cs),
                                 max(x[1] for x in cs), statistics.median(x[1] - x[3] for x in cs), text))
        pages.append(out)
        el.clear()
    return pages
