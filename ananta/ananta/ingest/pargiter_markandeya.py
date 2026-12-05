"""F. E. Pargiter, *The Mārkaṇḍeya Purāṇa, translated with notes* (Bibliotheca Indica, Calcutta: Asiatic Society
of Bengal, 1888–1904) from the Internet Archive scan `dli.bengal.10689.924` (ABBYY FineReader OCR). See
docs/ingest/PARGITER_MARKANDEYA.md.

    devi-mahatmya.en.pargiter       cantos LXXXI–XCIII (the Devī Māhātmya), ref "<chapter>.<verse>" with
                                    chapter = canto − 80 (the Devī Māhātmya's own 13-chapter numbering, as in
                                    `devi-mahatmya.sa.dcs`); extra.alt_refs gives the canto.verse ref
    markandeya-purana.en.pargiter   every other canto (I–LXXX, XCIV–CXXXVII), ref "<canto>.<verse>"

Pargiter's translation is prose. Verse numbers stand in the left margin beside the line in which a śloka begins;
the point inside that line where it begins is not marked. Each passage is one śloka-numbered stretch: it starts
at the line's first sentence or clause boundary (or at the line start when the line opens a sentence or has no
boundary), recorded per passage in extra.verse_start ("line" | "clause" | "mid-sentence").

Method (deterministic; no word is changed):
  * layout from `_djvu.xml` (reduced to a compact line list kept as `<ident>_lines.json.gz`; the 17.6 MB XML is
    deleted after extraction); lines are read in top-to-bottom order per page;
  * the scan contains some leaves twice (a re-shot page); duplicates are detected by word overlap with the two
    preceding pages and the copy whose words the reference vocabulary knows best is kept;
  * running heads and page numbers (the top band of the page), binder's signatures and scan specks are dropped;
  * foot-notes are the trailing block of lines set in the smaller type (word height ≤ ~0.9 of the body's) after a
    vertical gap; they become `kind: note` passages `<ref>.n<k>` attached to the verse whose footnote mark they
    follow, in order of the marks on the page (else to the verse in progress at the foot of the page);
  * margin numbers (lines that start left of the text column) are read with the usual OCR digit confusions and
    accepted only as a best increasing chain per canto (ia_ocr.number_chain); they are never part of the text;
  * canto headings, titles, Pargiter's italic argument (kind `summary`, ref `<c>.0`) and the centred speaker
    lines ("Mārkaṇḍeya spoke:", kept in extra.speaker) are separated from the verse text;
  * footnote marks (* † ‡ § ¶ ||) are removed from the verse text; end-of-line hyphenation is joined (ABBYY's
    '¬' always, '-' when the book's vocabulary shows a solid word); OCR errors are left as they are and the
    passage-level quality gate (ananta/ingest/quality_gate.py) flags them.
"""
from __future__ import annotations

import gzip
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import REPO_ROOT, corpus_dir, logs_dir, raw_dir
from ..textutil import quote_words
from . import ia_ocr
from . import pd_scan_common as c

INGESTER = "ananta.ingest.pargiter_markandeya"
IA_ID = "dli.bengal.10689.924"
TXT = "10689.924_djvu.txt"
XML = "10689.924_djvu.xml"
LAYOUT = "10689.924_lines.json.gz"
DM_ED = "devi-mahatmya.en.pargiter"
MP_ED = "markandeya-purana.en.pargiter"
DM_FIRST, DM_LAST = 81, 93
LAST_CANTO = 137
GRETIL_SA = "markandeya-purana.sa.gretil"

ROMAN_FIX = str.maketrans({"Y": "V", "y": "V", "T": "I", "l": "I", "1": "I", "i": "I", "!": "I", "|": "I",
                           "v": "V", "x": "X", "c": "C", "J": "I", "t": "I", "U": "II", "u": "II", "W": "VI",
                           "w": "VI", "r": "I", "f": "I", "H": "II", "n": "II", "m": "III"})
_CANTO = re.compile(r"^\W{0,2}(?:[CGcO][^\s]{2,5}|C\s?A\s?N\s?T\s?O)\s*[.,:]?\s+([IVXLCYUTilvxcyJtrfHnmuWw1!|]{1,10}?)"
                    r"\s*[.,]?\s*[*:;'\"•J«»f+t†‡§7?]{0,3}\s*$")
# a canto heading proper (not a running head set in small capitals): 'Canto LXXXI.', 'Casio XC.', 'Gakto LXXXYI.'
_HEADING_WORD = re.compile(r"^\W{0,2}[CG][a-z«]{2,4}\s")
_SPEAKER = re.compile(r"(?i)\bsp[o0][kh]e\b|\bsaid\b|\bspake\b")
_NUMTOK = re.compile(r"^[0-9IlSOoBgqZzGbJjT|!\]\[s?]{1,3}[.,']?$")
_MARK = re.compile(r"[*†‡§¶]|\|\|")
_MARK_STRIP = re.compile(r"(?<=[\w.,;:!?'’\"”)])(?:[*†‡§¶]|\|\|)+|(?<!\S)(?:[*†‡§¶]|\|\|)+(?=\s|$)")


def roman(s: str) -> int | None:
    s = s.strip(" .,*:;'\"•").translate(ROMAN_FIX).upper()
    return ia_ocr.roman_to_int(s) if s and len(s) <= 10 else None


# ------------------------------------------------------------------------------------------ layout

@dataclass
class Line:
    left: int
    top: int
    h: float
    text: str
    num: str | None = None        # margin number token (not part of the text)


def extract_layout(xml_path: Path, out: Path) -> list[list[list]]:
    """Reduce the IA `_djvu.xml` to [[left, top, word height, text], ...] per page (kept; the XML is not)."""
    pages = [[[ln.left, ln.top, round(float(ln.h), 1), ln.text] for ln in pg] for pg in c.djvu_lines(xml_path)]
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        json.dump(pages, fh, ensure_ascii=False)
    return pages


def load_layout(offline: bool = False) -> tuple[list[list[list]], str]:
    """(pages, sha256 of the XML as downloaded). The XML is fetched once, reduced, then deleted (disk)."""
    d = raw_dir() / "archive.org" / "download" / IA_ID
    lay = d / LAYOUT
    shaf = d / (LAYOUT + ".source-sha256")
    if not lay.exists():
        _url, _t, raw = c.ia_text(IA_ID, XML, offline=offline)
        xp = d / XML
        sha = c.sha256(raw)
        extract_layout(xp, lay)
        shaf.write_text(sha + "\n", encoding="utf-8")
        xp.unlink(missing_ok=True)
    with gzip.open(lay, "rt", encoding="utf-8") as fh:
        pages = json.load(fh)
    return pages, (shaf.read_text().strip() if shaf.exists() else "")


def _is_numberish(tok: str) -> bool:
    return bool(_NUMTOK.match(tok)) and (any(ch.isdigit() for ch in tok) or len(tok.strip(".,'")) <= 2)


def _alpha(s: str) -> int:
    return sum(ch.isalpha() for ch in s)


@dataclass
class Page:
    index: int
    head: list[Line] = field(default_factory=list)
    body: list[Line] = field(default_factory=list)
    notes: list[Line] = field(default_factory=list)
    text_left: float = 0.0
    dropped: int = 0


def split_page(index: int, raw: list[list], st: Counter) -> Page:
    """Head band / body / foot-notes of one page, with margin numbers detached from the body lines."""
    pg = Page(index)
    lines = [Line(int(a), int(b), float(h), t.strip()) for a, b, h, t in raw if t.strip()]
    lines.sort(key=lambda ln: ln.top)
    if not lines:
        return pg
    tops = [ln.top for ln in lines if ln.top > 50]
    t0 = min(tops) if tops else 0
    k = 0
    while k < min(3, len(lines)):
        ln = lines[k]
        letters = [ch for ch in ln.text if ch.isalpha()]
        up = sum(ch.isupper() for ch in letters) / max(1, len(letters))
        if (ln.top <= t0 + 40 or ln.top < 50) and len(ln.text) < 75 and (
                up >= 0.5 or len(ln.text) <= 6 or (len(ln.text) < 60 and (up >= 0.25 or re.search(r"\d", ln.text)))):
            pg.head.append(ln)
            k += 1
        else:
            break
    rest = lines[k:]
    long_ = [ln for ln in rest if len(ln.text) >= 25]
    body_h = statistics.median([ln.h for ln in long_]) if long_ else 26.0
    gaps = [b.top - a.top for a, b in zip(long_, long_[1:]) if b.top > a.top]
    pitch = statistics.median(gaps) if gaps else 46.0
    # junk: scan specks, outsized marks, binder's signatures at the foot
    keep = []
    for ln in rest:
        if _alpha(ln.text) < 1 and not _is_numberish(ln.text):
            pg.dropped += 1
            st["specks_removed"] += 1
        elif ln.h > 2.0 * body_h and len(ln.text) < 15:
            pg.dropped += 1
            st["specks_removed"] += 1
        else:
            keep.append(ln)
    rest = keep
    # foot-notes: the topmost gap after which the lines are mostly in the smaller type
    note_at = len(rest)
    for i in range(1, len(rest)):
        if rest[i].top - rest[i - 1].top < 1.25 * pitch:
            continue
        block = [ln for ln in rest[i:] if _alpha(ln.text) >= 3]
        if len(block) < 1:
            continue
        hs = [ln.h for ln in block]
        small = sum(1 for x in hs if x <= 0.93 * body_h) / len(hs)
        marked = bool(re.match(r"^(?:[*•†‡§¶}♦]|[tfJ]\s)", block[0].text)) and block[0].h <= 0.9 * body_h
        if (statistics.median(hs) <= 0.9 * body_h and small >= 0.6) or marked:
            note_at = i
            break
    body, notes = rest[:note_at], rest[note_at:]
    # signatures / stray numbers at the foot of the notes or body
    while notes and (len(notes[-1].text) <= 6 and _alpha(notes[-1].text) <= 2):
        notes.pop()
        st["signatures_removed"] += 1
    plain_lines = [ln for ln in body if len(ln.text) >= 30 and not _is_numberish(ln.text.split()[0])]
    num_lines = [ln for ln in body if len(ln.text.split()) > 1 and _is_numberish(ln.text.split()[0])]
    tl = statistics.median([ln.left for ln in plain_lines]) if plain_lines else (
        statistics.median([ln.left for ln in body]) if body else 0)
    if len(num_lines) >= 3:      # margin numbers stand ~65 px left of the text column
        tl = max(tl, statistics.median([ln.left for ln in num_lines]) + 50)
    pg.text_left = tl
    out: list[Line] = []
    lone: list[Line] = []
    for k, ln in enumerate(body):
        toks = ln.text.split()
        if len(toks) == 1 and _is_numberish(toks[0]):
            lone.append(ln)
            continue
        if len(toks) > 1 and _is_numberish(toks[0]):
            nb = [body[j].left for j in (k - 1, k + 1) if 0 <= j < len(body) and len(body[j].text) >= 20
                  and not _is_numberish(body[j].text.split()[0])]
            if ln.left < pg.text_left - 30 or (nb and ln.left < max(nb) - 35):
                ln.num, ln.text = toks[0], " ".join(toks[1:])
        out.append(ln)
    for ln in lone:     # a margin number the OCR set as a line of its own: give it to the line beside it
        near = min(out, key=lambda x: abs(x.top - ln.top), default=None)
        if near is not None and abs(near.top - ln.top) <= 0.6 * pitch and near.num is None \
                and ln.left < pg.text_left - 30:
            near.num = ln.text
            st["margin_numbers_reattached"] += 1
        else:
            st["signatures_removed"] += 1
    pg.body, pg.notes = out, notes
    st["running_head_lines_removed"] += len(pg.head)
    return pg


def _words(lines: list[Line]) -> set[str]:
    return {w for ln in lines for w in re.findall(r"[a-z]{4,}", ln.text.lower())}


def dedupe(pages: list[Page], known) -> tuple[list[Page], list[tuple[int, int]]]:
    """Drop re-shot duplicate leaves: a page whose words overlap ≥60% with one of the two pages kept before it.
    The copy with the larger share of known words is kept. Returns (pages, [(kept, dropped)])."""
    out: list[Page] = []
    dropped = []

    def quality(p: Page) -> float:
        ws = re.findall(r"[a-z]+", " ".join(ln.text for ln in p.body).lower())
        return sum(1 for w in ws if known(w)) / max(1, len(ws))

    for p in pages:
        a = _words(p.body)
        dup = None
        for j in range(len(out) - 1, max(-1, len(out) - 3), -1):
            b = _words(out[j].body)
            if a and b and len(a & b) / min(len(a), len(b)) >= 0.6 and min(len(a), len(b)) >= 15:
                dup = j
                break
        if dup is None:
            out.append(p)
        elif quality(p) > quality(out[dup]):
            dropped.append((p.index, out[dup].index))
            out[dup] = p
        else:
            dropped.append((out[dup].index, p.index))
    return out, dropped


# ------------------------------------------------------------------------------------------ cantos and verses

@dataclass
class Seg:
    """One body line in reading order, or an event (canto heading, title, speaker)."""
    kind: str        # line | canto | title | speaker | invocation
    text: str
    page: int
    num: str | None = None
    marks: int = 0
    left_off: float = 0.0     # left edge relative to the text column (margin-set argument lines < 0)


@dataclass
class Canto:
    n: int
    page: int
    titles: list[str] = field(default_factory=list)
    summary: list[str] = field(default_factory=list)
    segs: list[Seg] = field(default_factory=list)
    notes: list[tuple[int, list[str]]] = field(default_factory=list)   # (page, lines of one note)


def _centred(ln: Line, pg: Page) -> bool:
    return ln.left > pg.text_left + 110


def _note_groups(notes: list[Line]) -> list[list[str]]:
    """Split a page's foot-note lines into notes: a new note starts at an indented line or a note mark."""
    if not notes:
        return []
    base = min(ln.left for ln in notes)
    out: list[list[str]] = []
    for ln in notes:
        t = ln.text
        start = (ln.left >= base + 12) or bool(re.match(r"^(?:[*†‡§¶•♦]|\|\||[tfJ}]\s|[IlH1]{2}\s)", t))
        if start or not out:
            out.append([t])
        else:
            out[-1].append(t)
    return out


def _strict(num: str | None) -> int | None:
    tok = (num or "").strip(".,'")
    return int(tok) if tok.isdigit() else None


def stream(pages: list[Page], st: Counter, issues_out: list[str] | None = None) -> tuple[list[Canto], list[str]]:
    """Cantos with their body segments, titles, arguments and notes. Also returns the opening invocation.

    A canto starts at its heading line ('Canto LXXXI.'). Where the OCR lost the heading, the canto is still
    started when a centred title line is followed, after Pargiter's argument and a speaker line, by a margin
    number 1 or 2 that restarts the verse count (recorded in the issues)."""
    cantos: list[Canto] = []
    invocation: list[str] = []
    issues_out = issues_out if issues_out is not None else []
    cur: Canto | None = None
    state = "before"
    pend: dict | None = None      # a centred title line inside a canto body: a canto whose heading was lost?
    dropped_centred: list[str] = []
    maxnum = 0

    def add_line(t, pgi, num, left_off=0.0):
        nonlocal maxnum
        cur.segs.append(Seg("line", t, pgi, num, len(_MARK.findall(t)), left_off))
        v = _strict(num)
        if v is not None and v <= 400:
            maxnum = max(maxnum, v)

    for pg in pages:
        for ln in pg.body:
            t = ln.text
            m = _CANTO.match(t)
            val = roman(m.group(1)) if m else None
            nxt = (cur.n + 1) if cur else 1
            heading = bool(m and _HEADING_WORD.match(t) and _centred(ln, pg) and len(t) < 22
                           and (val == nxt or sum(ch.isupper() for ch in m.group(1)) >= 0.5 * len(m.group(1))))
            if heading and (cur is None or val != cur.n) and nxt <= LAST_CANTO:
                n_new = nxt
                if val is not None and cur is not None and cur.n + 2 <= val <= min(cur.n + 3, LAST_CANTO):
                    n_new = val                                 # a heading was not recognised
                    st["canto_heading_skipped"] += val - nxt
                    issues_out.append(f"canto(s) {list(range(nxt, val))}: not found (the next heading reads {val})")
                elif val != nxt:
                    st["canto_number_by_sequence"] += 1
                cur = Canto(n_new, pg.index)
                cantos.append(cur)
                state, pend, maxnum = "head", None, 0
                continue
            if m and val is not None and cur is not None and (val == cur.n or nxt > LAST_CANTO):
                st["canto_running_heads_in_body"] += 1     # a running head the head band missed
                continue
            if cur is None:
                if state == "before" and _alpha(t) >= 3 and not re.search(r"MARKANDEYA|REVERENCE", t):
                    invocation.append(t)
                continue
            if state == "head":
                if _SPEAKER.search(t) and _centred(ln, pg) and len(t) < 70:
                    cur.segs.append(Seg("speaker", t, pg.index))
                    state = "body"
                elif ln.num is not None:
                    state = "body"
                    add_line(t, pg.index, ln.num)
                elif _centred(ln, pg) or (not cur.summary and len(t) < 60 and not cur.titles) or \
                        re.match(r"(?i)^om\b", t):
                    cur.titles.append(t)
                else:
                    cur.summary.append(t)
                continue
            if _SPEAKER.search(t) and _centred(ln, pg) and len(t) < 70:
                cur.segs.append(Seg("speaker", t, pg.index))
                continue
            if _centred(ln, pg) and ln.num is None and len(t) < 70:
                if pend is None:
                    pend = {"titles": [t], "at": len(cur.segs), "page": pg.index}
                else:
                    pend["titles"].append(t)
                continue
            v = _strict(ln.num)
            after_speaker = bool(cur.segs) and cur.segs[-1].kind == "speaker" and len(cur.segs) >= 3 and all(
                sg.kind == "line" and sg.num is None and sg.left_off < -30 for sg in cur.segs[-3:-1])
            if ln.num is not None and v is not None and v <= 2 and maxnum > 5 and cur.n < LAST_CANTO and \
                    (pend is not None or (after_speaker and maxnum > 10)):
                at = pend["at"] if pend is not None else len(cur.segs) - 1
                if pend is None:     # no title line: Pargiter's argument is the run of margin-set lines before
                    while at > 0 and cur.segs[at - 1].kind == "line" and cur.segs[at - 1].num is None \
                            and cur.segs[at - 1].left_off < -30:
                        at -= 1
                moved = cur.segs[at:]
                last_sp = max((k for k, sg in enumerate(moved) if sg.kind == "speaker"), default=-1)
                new = Canto(cur.n + 1, pend["page"] if pend else pg.index, titles=pend["titles"] if pend else [])
                new.summary = [sg.text for sg in moved[:max(0, last_sp)] if sg.kind == "line"]
                new.segs = moved[max(0, last_sp):]
                del cur.segs[at:]
                st["canto_started_by_verse_reset"] += 1
                issues_out.append(f"canto {new.n}: heading not in the OCR; started where the verse count "
                                  f"restarts (leaf {pg.index})")
                cur = new
                cantos.append(cur)
                maxnum = 0
                pend = None
            elif pend is not None and ((ln.num is not None and v is not None and maxnum - 3 <= v <= maxnum + 4)
                                       or len(cur.segs) - pend["at"] > 40):
                # the count goes on: the centred line was page furniture the head band missed (a running head)
                st["stray_centred_lines_dropped"] += len(pend["titles"])
                dropped_centred.extend(pend["titles"])
                pend = None
            add_line(t, pg.index, ln.num, ln.left - pg.text_left)
        if cur is not None:
            for g in _note_groups(pg.notes):
                cur.notes.append((pg.index, g))
    if dropped_centred:
        issues_out.append("stray centred lines dropped (examples): " + " | ".join(dropped_centred[:12]))
    return cantos, invocation


@dataclass
class Verse:
    canto: int
    n: int
    lines: list[str] = field(default_factory=list)
    pages: list[int] = field(default_factory=list)
    start: str = "line"
    speaker: str | None = None
    notes: list[list[str]] = field(default_factory=list)
    note_anchor: list[str] = field(default_factory=list)
    may_include: list[int] = field(default_factory=list)
    covers: list[int] = field(default_factory=list)      # later śloka numbers that begin inside this passage


_SENT_END = re.compile(r"[.!?]['’\"”)]*\s*$")
_SENT_SPLIT = re.compile(r"[.!?]['’\"”)]*\s+(?=[\"“‘'(]?[A-Z0-9])")


def split_point(prev_text: str, line: str, new_para: bool = False) -> int | None:
    """Where inside a margin-numbered line the śloka begins: 0 when the line opens a sentence, else after the
    line's first sentence end; None when the line has no sentence boundary (the śloka begins inside a sentence:
    it then shares the passage of the śloka before, see extra.covers)."""
    if new_para or not prev_text.strip() or (_SENT_END.search(prev_text) and re.match(r"^\W{0,2}[A-Z0-9“\"‘']", line)):
        return 0
    m = _SENT_SPLIT.search(line)
    if m and m.end() < len(line):
        return m.end()
    return None


def verses_of(ct: Canto, st: Counter, issues: list[str]) -> list[Verse]:
    lines = [s for s in ct.segs if s.kind == "line"]
    cands = []
    for s in lines:
        if s.num is None:
            continue
        tok = s.num.strip(".,'")
        vals = {v for v in c.num_candidates(tok) if 0 < v <= 400}
        cands.append((s, vals, tok.isdigit()))
    chain = ia_ocr.number_chain([(v, strict) for _s, v, strict in cands])
    starts: dict[int, int] = {}
    for (s, _v, _st), (val, how) in zip(cands, chain):
        if val is not None:
            starts[id(s)] = val
            if how == "misread digit":
                st["verse_numbers_misread_digit"] += 1
        else:
            st["margin_numbers_unused"] += 1
    out: list[Verse] = []
    cur: Verse | None = None
    speaker = None
    first_num = min(starts.values()) if starts else None
    new_para = False
    pending_marks: list[tuple[Verse, int]] = []   # (verse, page) per footnote mark, in reading order
    for s in ct.segs:
        if s.kind == "speaker":
            speaker = s.text.rstrip(" :;.,•")
            new_para = True
            continue
        if s.kind != "line":
            continue
        v = starts.get(id(s))
        text = s.text
        if v is not None and cur is not None and v <= cur.n:
            v = None                                      # a repeated number cannot start a passage
        if v is not None:
            prev = " ".join(cur.lines) if cur else ""
            off = split_point(prev, text, new_para) if cur else 0
            if off is None:
                cur.covers.append(v)                      # the śloka begins mid-sentence: same passage
                st["verse_start_mid_sentence_merged"] += 1
                v = None
            else:
                if cur is not None and off:
                    head_part = text[:off].rstrip()
                    cur.lines.append(head_part)
                    cur.pages.append(s.page)
                    pending_marks += [(cur, s.page)] * len(_MARK.findall(head_part))
                    text = text[off:]
                last = cur.covers[-1] if cur and cur.covers else (cur.n if cur else 0)
                if cur is not None and v > last + 1:
                    cur.may_include = list(range(last + 1, v))
                cur = Verse(ct.n, v, start=("sentence" if off else "line") if cur else "line", speaker=speaker)
                st[f"verse_start_{cur.start}"] += 1
                out.append(cur)
        elif cur is None:
            n1 = 1
            if first_num is not None and first_num <= 1:
                issues.append(f"{ct.n}: text before verse 1")
            cur = Verse(ct.n, n1, start="line", speaker=speaker)
            st["verse_1_unnumbered"] += 1
            out.append(cur)
        new_para = False
        cur.lines.append(text)
        cur.pages.append(s.page)
        pending_marks += [(cur, s.page)] * len(_MARK.findall(text))
    # notes: in order of the marks on their page; otherwise the verse in progress at the foot of that page
    by_page: dict[int, list[Verse]] = {}
    for vv, pgi in pending_marks:
        by_page.setdefault(pgi, []).append(vv)
    last_on_page: dict[int, Verse] = {}
    for vv in out:
        for pgi in vv.pages:
            last_on_page[pgi] = vv
    used: Counter = Counter()
    for pgi, g in ct.notes:
        marks = by_page.get(pgi, [])
        if used[pgi] < len(marks):
            vv = marks[used[pgi]]
            anchor = "mark"
        else:
            vv = last_on_page.get(pgi) or (out[-1] if out else None)
            anchor = "page"
        used[pgi] += 1
        if vv is None:
            st["notes_unattached"] += 1
            continue
        vv.notes.append(g)
        vv.note_anchor.append(anchor)
        st[f"notes_anchor_{anchor}"] += 1
    return out


# ------------------------------------------------------------------------------------------ text

def join(lines: list[str], vocab: ia_ocr.Vocab, st: Counter) -> str:
    out = ""
    for ln in (x.strip() for x in lines):
        if not ln:
            continue
        if not out:
            out = ln
        elif out.endswith("¬"):
            out = out[:-1] + ln
            st["hyphen_joined_abbyy_soft"] += 1
        elif re.search(r"[A-Za-zÀ-ɏḀ-ỿ]-$", out) and re.match(r"[a-zà-ɏḁ-ỿ]", ln):
            out, kept = vocab.join_hyphen(out, ln)
            st["hyphen_kept" if kept else "hyphen_joined"] += 1
        elif out.endswith(("—", "--")):
            out += ln
        else:
            out += " " + ln
    n_marks = len(_MARK_STRIP.findall(out))
    if n_marks:
        st["footnote_marks_removed"] += n_marks
        out = _MARK_STRIP.sub("", out)
    return unicodedata.normalize("NFC", re.sub(r"[ \t]+", " ", out).strip())


# ------------------------------------------------------------------------------------------ build

@dataclass
class Parsed:
    cantos: list[Canto]
    verses: dict[int, list[Verse]]
    invocation: list[str]
    stats: Counter
    issues: list[str]
    duplicates: list[tuple[int, int]]


def parse(raw_pages: list[list[list]], known=None, start_marker: str = "REVERENCE TO THE ADORABLE",
          end_marker: str = r"^\W{0,2}(?:I\s?N\s?D\s?E\s?X|C\s?O\s?N\s?T\s?E\s?N\s?T\s?S)\W{0,2}$") -> Parsed:
    st: Counter = Counter()
    issues: list[str] = []
    known = known or (lambda w: True)
    pages = [split_page(i + 1, p, st) for i, p in enumerate(raw_pages)]
    # the book proper: from the opening invocation to the Index
    s_idx = next((k for k, p in enumerate(pages) if any(start_marker in ln.text.upper() for ln in p.head + p.body)),
                 0)
    e_idx = next((k for k, p in enumerate(pages) if k > s_idx and any(re.match(end_marker, ln.text)
                                                                       for ln in p.head + p.body[:2])), len(pages))
    pages = pages[s_idx:e_idx]
    pages, dups = dedupe(pages, known)
    st["duplicate_pages_dropped"] = len(dups)
    cantos, invocation = stream(pages, st, issues)
    verses = {ct.n: verses_of(ct, st, issues) for ct in cantos}
    return Parsed(cantos, verses, invocation, st, issues, dups)


def gretil_counts(corpus: Path) -> dict[int, int]:
    p = corpus / f"{GRETIL_SA}.jsonl.gz"
    out: Counter = Counter()
    if p.exists():
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                parts = r["ref"].split(".")
                if len(parts) == 2 and parts[1].isdigit():
                    out[int(parts[0])] = max(out[int(parts[0])], int(parts[1]))
    return dict(out)


def _roman(n: int) -> str:
    vals = [(100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in vals:
        while n >= v:
            s += r
            n -= v
    return s


LICENSE = ("Public domain: F. E. Pargiter (1852–1927), The Mārkaṇḍeya Purāṇa translated with notes, Bibliotheca "
           "Indica, Asiatic Society of Bengal, Calcutta 1888–1904 (title page dated 1904) — public domain in the US "
           "(published before 1931) and in India (author died 1927; life + 60) and in life + 70 countries. "
           "Scan: Internet Archive dli.bengal.10689.924 (Digital Library of India), a later Indological Book House "
           "reprint bound with the 1904 title page; the reprint's own leaf ('All rights reserved') adds no "
           "original matter and is not ingested.")


def verbatim_check(texts: list[str], raw_text: str, k: int = 40) -> tuple[int, int, list[str]]:
    """k seeded random passages: three 8-word windows of each must occur in the raw OCR text. The raw text is
    keyed twice (line-end hyphens, ABBYY '¬' included, joined and kept), and bare numbers (the margin verse
    numbers, which the passages carry in their refs) are ignored on both sides."""
    def words(s: str) -> list[str]:
        return [w for w in quote_words(s).split() if not w.isdigit()]
    key = " ".join(words(re.sub(r"[-¬]\s*\n\s*(?=[a-z])", "", raw_text))) + " | " + \
        " ".join(words(re.sub(r"¬\s*\n\s*", "", raw_text)))
    picks = c.sample(list(enumerate(texts)), k, seed=25)
    ok, fails = 0, []
    for i, t in picks:
        q = words(t)
        wins = [" ".join(q[j:j + 8]) for j in (0, max(0, len(q) // 2 - 4), max(0, len(q) - 8))] if len(q) >= 8 \
            else [" ".join(q)]
        if all(w in key for w in wins):
            ok += 1
        else:
            fails.append(str(i))
    return ok, len(picks), fails


def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    meta = c.ia_metadata(IA_ID, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(IA_ID, TXT, offline=offline)
    imprint = c.check_title_page(text, [r"MARKANDEYA\s+PUR\s?ANA", r"PARGITER", r"BAPTIST MISSION P\S{3,4}",
                                        r"1904"], chars=4000)
    pages, xml_sha = load_layout(offline)
    from .quality_gate import RefVocab, VALIDATION, unit_of  # noqa: F401
    rv = RefVocab.from_corpus(corpus_dir())
    P = parse(pages, known=rv.known)
    st = P.stats
    book_lines = [ln[3] for pg in pages for ln in pg]
    vocab = ia_ocr.Vocab(book_lines, {w for w, n in rv.freq.items() if n >= 2})
    gc = gretil_counts(corpus_dir())

    found = [ct.n for ct in P.cantos]
    missing_cantos = [n for n in range(1, LAST_CANTO + 1) if n not in found]
    per_canto = {n: (len(P.verses.get(n, [])), max((v.n for v in P.verses.get(n, [])), default=0), gc.get(n))
                 for n in found}

    def rows(lo: int, hi: int, dm: bool):
        out = []
        for ct in P.cantos:
            if not (lo <= ct.n <= hi) or (not dm and DM_FIRST <= ct.n <= DM_LAST):
                continue
            ch = ct.n - 80 if dm else ct.n
            label = (f"Devī Māhātmya (Pargiter) {ch}" if dm else f"Mārkaṇḍeya Purāṇa (Pargiter) {ct.n}")
            cpath = (f"Devī Māhātmya chapter {ch} (Mārkaṇḍeya Purāṇa canto {_roman(ct.n)})" if dm
                     else f"Canto {_roman(ct.n)}")
            if ct.titles or ct.summary:
                if ct.titles:
                    out.append(Passage(ref=f"{ch}.h", text=join([" ".join(ct.titles)], vocab, st), path=[cpath],
                                       kind="heading", ref_label=f"{label}, heading",
                                       extra={"leaf": ct.page, **({"alt_refs": {"markandeya-purana canto": str(ct.n)}}
                                                                 if dm else {})}))
                if ct.summary:
                    out.append(Passage(ref=f"{ch}.0", text=join(ct.summary, vocab, st), path=[cpath, "Argument"],
                                       kind="summary", ref_label=f"{label}, argument",
                                       extra={"leaf": ct.page, "note": "Pargiter's argument of the canto"}))
            seen: Counter = Counter()
            for v in P.verses.get(ct.n, []):
                t = join(v.lines, vocab, st)
                if not t:
                    st["empty_verses_skipped"] += 1
                    continue
                seen[v.n] += 1
                ref = f"{ch}.{v.n}" + (f"~{seen[v.n]}" if seen[v.n] > 1 else "")
                extra = {"leaf": v.pages[0] if v.pages else ct.page, "verse_start": v.start}
                if v.speaker:
                    extra["speaker"] = v.speaker
                if dm:
                    extra["alt_refs"] = {"markandeya-purana canto.verse (Pargiter)": f"{ct.n}.{v.n}"}
                if v.covers:
                    extra["covers"] = [f"{ch}.{k}" for k in [v.n] + v.covers]
                if v.may_include:
                    extra["quality"] = {"may_include_text_of": [f"{ch}.{k}" for k in v.may_include]}
                last_v = v.covers[-1] if v.covers else None
                rng = f"–{last_v}" if last_v else ""
                out.append(Passage(ref=ref, text=t, path=[cpath, f"Verse {v.n}{rng}"],
                                   kind="prose", ref_label=f"{label}.{v.n}{rng}",
                                   extra=extra))
                for k, (g, anc) in enumerate(zip(v.notes, v.note_anchor), 1):
                    nt = join(g, vocab, st)
                    if nt:
                        out.append(Passage(ref=f"{ref}.n{k}", text=nt, path=[cpath, f"Verse {v.n}", f"Note {k}"],
                                           kind="note", ref_label=f"{label}.{v.n}, note {k}",
                                           extra={"note_on": ref, "anchor": anc}))
        return out

    dm_rows = rows(DM_FIRST, DM_LAST, True)
    mp_rows = rows(1, LAST_CANTO, False)
    if P.invocation:
        mp_rows.insert(0, Passage(ref="0.1", text=join(P.invocation, vocab, st), path=["Invocation"], kind="verse",
                                  ref_label="Mārkaṇḍeya Purāṇa (Pargiter), invocation",
                                  extra={"note": "Pargiter's verse rendering of the opening benediction"}))
    raw_sha = c.sha256(raw)

    def count_line(lo, hi, dm):
        parts = []
        for n in range(lo, hi + 1):
            if not dm and DM_FIRST <= n <= DM_LAST:
                continue
            if n not in per_canto:
                parts.append(f"{n}: missing")
                continue
            nv, mx, g = per_canto[n]
            parts.append(f"{n}: {nv}/{mx}" + (f" (GRETIL {g})" if g else ""))
        return "; ".join(parts)

    common_notes = (
        "retrieval=study — uncorrected ABBYY OCR of a Digital Library of India scan (frequent misreadings such as "
        "'tho', 'aud', 'nnd', garbled names); conversation scope is decided passage by passage by the quality gate "
        "(docs/ingest/QUALITY_GATE.md) once a hand check of its admitted passages reaches the target. | "
        f"Source and method: Internet Archive item {IA_ID} (IA date {date}; title page read: "
        + "; ".join(imprint) + f"). Raw files: {url} (sha256 {raw_sha}); layout from {IA_ID}/{XML} (sha256 "
        f"{xml_sha or 'n/a'}; reduced to {LAYOUT}, XML deleted). Deterministic cleanup only: running heads and page "
        f"numbers removed ({st['running_head_lines_removed']} lines), scan specks ({st['specks_removed']}) and "
        f"signatures ({st['signatures_removed']}) removed, {st['duplicate_pages_dropped']} re-shot duplicate leaves "
        "dropped (the better-read copy kept), margin verse numbers moved into the ref "
        f"({st['verse_numbers_misread_digit']} read through a one-digit OCR misreading by sequence; "
        f"{st['margin_numbers_unused']} margin tokens not part of the verse sequence were dropped), centred speaker "
        "lines moved to extra.speaker, canto titles and Pargiter's arguments kept as heading/summary passages, "
        f"footnote marks removed from the text ({st['footnote_marks_removed']}), end-of-line hyphenation joined "
        f"({st['hyphen_joined_abbyy_soft'] + st['hyphen_joined']}; {st['hyphen_kept']} hyphens kept as compounds), "
        "lines unwrapped. Foot-notes are kind 'note' passages '<ref>.n<k>' (anchored to the footnote mark on the "
        f"page: {st['notes_anchor_mark']}; to the verse at the page foot: {st['notes_anchor_page']}). Pargiter's "
        "verse numbers mark the line in which a śloka begins, not the word; a passage starts at that line when the "
        f"line opens a sentence (extra.verse_start 'line': {st['verse_start_line']}), else after the line's first "
        f"sentence end ('sentence': {st['verse_start_sentence']}); where the line has no sentence end the śloka "
        f"begins mid-sentence and shares the passage of the śloka before ({st['verse_start_mid_sentence_merged']} "
        "ślokas; the passage's ref is its first śloka and extra.covers lists all), so every passage is whole "
        "sentences and a śloka boundary can be off by part of a sentence. OCR errors "
        "(e.g. 'tho' for 'the', 'aud', garbled diacritic names such as 'C'apdika') are left as printed by the OCR; "
        "the passage-level quality gate flags them. Pargiter's Index and the reprint's front leaf are not "
        "ingested.")
    ed_common = dict(lang="en", kind="translation", source_id="internet-archive",
                     source_url=f"https://archive.org/details/{IA_ID}", license=LICENSE,
                     rights_class="redistributable", author="F. Eden Pargiter (1852–1927)", year="1904",
                     ingester=INGESTER, validated=False)
    vok, vn, vfails = verbatim_check([p.text for p in dm_rows + mp_rows if p.kind == "prose"], text, k=40)
    verbatim = (f" Verbatim check: {vok}/{vn} seeded random passages found word-for-word (three 8-word windows "
                f"each, margin numbers ignored) in the raw OCR text" +
                (f" (not found: passage indexes {vfails}; a window there spans a hyphen joined across a page "
                 "break or a misread margin number)" if vfails else "") + ".")
    dm_gaps = [(p.ref, p.extra["quality"]["may_include_text_of"]) for p in dm_rows
               if (p.extra.get("quality") or {}).get("may_include_text_of")]
    if dm_gaps:
        verbatim += (f" {len(dm_gaps)} Devī Māhātmya passages are followed by a verse number the OCR did not give "
                     f"(text presumed inside the passage, extra.quality.may_include_text_of): "
                     + "; ".join(f"{r} → {', '.join(v)}" for r, v in dm_gaps) + ".")
    dm_found = [n for n in range(DM_FIRST, DM_LAST + 1) if n in per_canto]
    e_dm = Edition(
        edition_id=DM_ED, work_id="devi-mahatmya",
        title="The Devī Māhātmya (Mārkaṇḍeya Purāṇa cantos LXXXI–XCIII) — tr. F. E. Pargiter (1904)",
        attribution=("F. E. Pargiter (tr.), The Mārkaṇḍeya Purāṇa, Bibliotheca Indica, Calcutta 1904, cantos "
                     f"LXXXI–XCIII; OCR text: Internet Archive, {url}"),
        ref_system=("Devī Māhātmya chapter.verse (chapter 1–13 = Mārkaṇḍeya Purāṇa canto 81–93; verse = Pargiter's "
                    "printed verse numbers, Calcutta Bibliotheca Indica text)"),
        completeness="complete" if len(dm_found) == 13 else "partial", **ed_common)
    e_dm.validation_notes = (
        f"Cantos found: {len(dm_found)}/13. Verses per canto (passages/highest number) vs the GRETIL Sanskrit "
        f"(highest śloka number): {count_line(DM_FIRST, DM_LAST, True)}. Refs follow Pargiter's numbering; they are "
        "not claimed to align verse-by-verse with GRETIL (Venkateshvara numbering) or with devi-mahatmya.sa.dcs "
        "(DCS sentence counter, chapter 1 only)." + verbatim)
    e_dm.notes = common_notes
    e_mp = Edition(
        edition_id=MP_ED, work_id="markandeya-purana",
        title="The Mārkaṇḍeya Purāṇa — tr. F. E. Pargiter (1904), cantos I–LXXX and XCIV–CXXXVII",
        attribution=f"F. E. Pargiter (tr.), The Mārkaṇḍeya Purāṇa, Bibliotheca Indica, Calcutta 1904; OCR text: {url}",
        ref_system="canto.verse (Pargiter's cantos and printed verse numbers, Calcutta Bibliotheca Indica text)",
        completeness="partial", **ed_common)
    e_mp.validation_notes = (
        f"Cantos found: {len([n for n in found if not DM_FIRST <= n <= DM_LAST])}/{LAST_CANTO - 13}"
        + (f"; missing {missing_cantos}" if missing_cantos else "") + ". The Devī Māhātmya (cantos 81–93) is the "
        f"separate edition {DM_ED}, hence 'partial'. Verses per canto (passages/highest number) vs GRETIL (cantos "
        f"1–93 only): {count_line(1, LAST_CANTO, False)}. Refs follow Pargiter's cantos, not claimed to align with "
        f"{GRETIL_SA}." + verbatim + (" Issues: " + "; ".join(P.issues[:12]) if P.issues else ""))
    e_mp.notes = common_notes
    od = out_dir or corpus_dir()
    for e, rws in ((e_dm, dm_rows), (e_mp, mp_rows)):
        with EditionWriter(e, od) as w:
            for p in rws:
                w.add(p)
    rep = {"stats": dict(st), "issues": P.issues, "duplicates": P.duplicates, "missing_cantos": missing_cantos,
           "per_canto": per_canto, "passages": {DM_ED: len(dm_rows), MP_ED: len(mp_rows)},
           "verbatim": [vok, vn, vfails]}
    return rep


def copy_to_repo(eids=(DM_ED, MP_ED)) -> None:
    import shutil
    for e in eids:
        for suf in (".jsonl.gz", ".meta.json"):
            shutil.copyfile(corpus_dir() / f"{e}{suf}", REPO_ROOT / "corpus" / f"{e}{suf}")


def run(offline: bool = False) -> list[str]:
    rep = build(offline)
    d = logs_dir() / "acq_d"
    d.mkdir(parents=True, exist_ok=True)
    (d / "pargiter.report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str),
                                            encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("passages", "missing_cantos", "stats")}, ensure_ascii=False))
    return [DM_ED, MP_ED]


if __name__ == "__main__":
    run(offline="--offline" in sys.argv)
