"""Rāmānuja's Gītā-bhāṣya in English: A. Govindacharya, *Sri Bhagavad-Gita with Sri Ramanujacharya's
Visishtadvaita-Commentary*, Madras (Vaijayanti Press) 1898. Internet Archive `india.history.resource.74429`
(Asiatic Society of Mumbai copy, Tesseract OCR).

Editions written (refs in the corpus' 701-verse Gītā numbering, aligned with `bhagavad-gita.sa.supersite`):

  bhagavad-gita.en.govindacharya              Govindacharya's English rendering of the verses (kind translation)
  bhagavad-gita.cm.en.ramanuja-govindacharya  his translation of Rāmānuja's bhāṣya (commentary-translation);
                                              '<ch>.0' = Rāmānuja's proem / chapter introduction

Rāmānuja's recension has no Arjuna question at 13.1 ("prakṛtiṃ puruṣaṃ caiva"): the book numbers chapter 13
in the 700-verse way, so the printed 13.n is mapped to 701-verse 13.(n+1) and 13.1 is absent by nature of the
source (exactly as for Mahadeva Sastri's Śaṅkara, `gita_pd_english`).

Alignment (no verse text is ever generated or "fixed"):
  * Every verse in the book opens with the first words of the Sanskrit śloka in Devanagari followed by "&c."
    (the pratīka). The OCR of that Devanagari is garbage, so those lines are dropped (counted), but each
    "... &c." line is a strong *verse-start anchor*.
  * The printed verse number ("47.", "13-14.") is read with OCR alternatives and accepted only in sequence;
    where it is lost, the verse after an anchor takes the next number in sequence.
  * Each attribution is cross-checked with Besant's rendering of that verse and its neighbours
    (`bhagavad-gita.en.besant`, content-word overlap; a check only, never a text source). Attributions that
    clearly fit a neighbour better are dropped and listed.
Cleanup (recorded in meta): running heads/page numbers removed; page-foot footnotes (two-column, interleaved by
the OCR) cut from the first numbered note line to the next running head and kept in `extra.footnotes` of the
passage on that page; Devanagari pratīka lines and lecture-title ornaments dropped; line-end hyphenation joined
by the book's own vocabulary. OCR errors are not corrected; `extra.quality.suspect_tokens` flags them.

    ANANTA_HOME=... PYTHONPATH=. python3 -m ananta.ingest.govindacharya_gita
"""
from __future__ import annotations

import gzip
import json
import re
from collections import Counter
from dataclasses import dataclass, field

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir
from . import ia_ocr
from .gita_pd_english import CANON, REF_SYSTEM, alt_refs, content_keys, overlap

INGESTER = "ananta.ingest.govindacharya_gita"
IDENT = "india.history.resource.74429"
FNAME = "74429_djvu.txt"
VERSE_ED = "bhagavad-gita.en.govindacharya"
CM_ED = "bhagavad-gita.cm.en.ramanuja-govindacharya"

ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH",
       "ELEVENTH", "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH", "EIGHTEENTH"]

LICENSE = ("Public domain: published Madras 1898 (title-page imprint '(A. C.) 1898', OCR'd '7898'; preface dated "
           "'Mysore, 10th December 1898'; IA metadata date 1898) — public domain in the US (published before 1931). India: A. Govindacharya (Alkondavilli "
           "Govindacharya) — death date not verified in this work (reported as 1910s–1930s); if he died in 1965 or "
           "earlier the book is public domain in India too. Scan: Internet Archive india.history.resource.74429 "
           "(Asiatic Society of Mumbai copy).")
ATTRIBUTION = ("A. Govindacharya (tr.), Sri Bhagavad-Gita with Sri Ramanujacharya's Visishtadvaita-Commentary, "
               "Vaijayanti Press, Madras, 1898; OCR text: Internet Archive, "
               f"https://archive.org/download/{IDENT}/{FNAME}")


# Manual spot checks (30 seeded random passages per edition, read against the OCR source; 2026-12-05).
# 'serious' = text a reader would be misled by: verse cut short, a neighbouring verse or commentary merged in,
# page-foot notes interleaved by the two-column OCR, or debris inside a sentence.
SPOT_CHECKS = {
    "verse": ("retrieval=study: spot check of 30 random verse passages: 6 seriously defective (20%: 3 cut short at a "
              "page break, 1 with page-foot notes merged, 2 with OCR debris in the sentence), 6 more with minor OCR "
              "damage (letters, footnote marks); too damaged to quote to a person without checking the scan."),
    "commentary": ("retrieval=study: spot check of 30 random commentary passages: 6 seriously defective (20%: "
                   "two-column page-foot notes interleaved into the text, a verse rendering or its fragment carried "
                   "into the commentary), 6 more with minor debris; readable for study, not quotable as is."),
}


# ------------------------------------------------------------------------------------------ line classes

_EVEN_HEAD = re.compile(r"G\s?[IÍ1lF]\s?[TFE]\s?[AÁKR].{0,8}WI\s?TH|COMMENTARY.{0,4}[\[\(\{|]\s*L{1,2}\s?e\s?c|"
                        r"RAMA\S{0,3}UJA.{0,4}\s*COMMENTAR", re.I)
_PRATIKA_TAIL = re.compile(r"(?:^|\s)[a-zA-Z]?(?:&\s?[A-Za-z]?[ceo]{0,2}|[SKk][ce]|ac)[.,;:]?[’'\"”?]?\s*$")
_NUM = re.compile(r"^\W{0,3}([0-9IlitTSOogQBJ|]{1,3})(?:\s*[-–—]\s*([0-9IlitTSOogQBJ|]{1,3}))?\s*([.,:;])\s*(.*)$")
_NUM_ALONE = re.compile(r"^\W{0,2}([0-9IlitTSOogQBJ|]{1,3})(?:\s*[-–—]\s*([0-9IlitTSOogQBJ|]{1,3}))?\s*[.,:;]?\s*\W{0,2}$")
_DIG = str.maketrans({"I": "1", "l": "1", "i": "1", "t": "1", "T": "1", "|": "1", "J": "1", "S": "5", "O": "0",
                      "o": "0", "g": "9", "Q": "9", "B": "8"})
_SPEAKER = re.compile(r"^\W{0,3}((?:Sri\s+)?(?:The\s+)?(?:Blessed\s+Lord|Lord|Sri\s+Bhagavan|Bhagavan|Arjuna|"
                      r"Sa\S{0,3}jaya|Dhrita\S{3,9})\s+(?:said|continued|now\s+said|again\s+said|spoke))\s*[:;.,]?\s*[-—:]*\s*$")
_FN_START = re.compile(r"^\W{0,2}(?:[1IlLi]\s?[.,]\s+\S|I[eé]\s+[A-Z])")   # page notes start at 1
_TERMINAL = re.compile(r"[.!?:;’'\"”)\]—]\s*$")
_VERSE_END = re.compile(r"[.!?’'\"”)\]]\s*$")


def is_head(s: str) -> bool:
    s = s.strip()
    if not s or len(s) > 110:
        return False
    if re.fullmatch(r"(?:Proem[;,.]?\s*)?[\dIlSO][\dIlSO\-–—,. ]{0,9}[\]\)\}]\s*", s):   # odd-page verse range alone
        return True
    if _EVEN_HEAD.search(s) and len(s) < 95:
        return True
    up = sum(c.isupper() for c in s)
    lo = sum(c.islower() for c in s)
    return len(s) < 100 and up > 12 and up > 2 * lo and bool(
        re.search(r"YOGA|DISTINCTION|SALVATION|WISDOM|MELANCHOLY|NATURES|QUALITIES|PARABRAHM|GLORIES|VISION|"
                  r"OPADESA|PRACTICE|KNOWLEDGE|WORKS|RENOUNCAL|DISCRIMINATION", s)) and bool(
        re.search(r"\d\S{0,3}\s*$|^\s*\S{0,8}[\]\)\}]|\]", s))


_WEAK_TAIL = re.compile(r"(?:^|\s)(?:[A-Za-z]{1,2}c[.,]?|[KkB][oce][.,]?)\s*$")


def is_pratika(s: str, vocab: ia_ocr.Vocab, nxt: str = "") -> bool:
    """A line holding the OCR of the Devanagari verse-opening followed by '&c.'. Weaker OCR forms of '&c.'
    ('Bc.', 'ec.', 'Ko') count only when the next line starts with a printed verse number."""
    s = s.strip()
    if not s or len(s) > 45:
        return False
    tail = _PRATIKA_TAIL
    if not tail.search(s):
        if not (_WEAK_TAIL.search(s) and _NUM.match(nxt.strip())):
            return False
        tail = _WEAK_TAIL
    body = tail.sub("", s).strip(" '‘’\"“”.,:;|°*-—")
    if not body:
        return True
    if ":" in body and re.search(r"\b(?:Up|Gi|Br|Bh|Sat|Ch)\b", body):
        return False   # a reference in a footnote ('Chh: Up: ... &c')
    toks = body.split()
    # only the reference vocabulary counts here: OCR garbage repeats inside the book itself
    known = sum(1 for t in toks if (w := ia_ocr.words(t)) and all(x in vocab.ref and len(x) > 3 for x in w)
                and t[:1].islower())
    return known / len(toks) < 0.5


def num_values(tok: str) -> list[int]:
    t = tok.translate(_DIG)
    return [int(t)] if t.isdigit() and t[0] != "0" else []


@dataclass
class Unit:
    kind: str                 # 'verse' | 'cm' | 'intro'
    text: str
    line: int
    nums: list[int] = field(default_factory=list)   # printed number(s) (first, last)
    anchored: bool = False    # preceded by a pratīka line
    speaker: str | None = None
    notes: list = field(default_factory=list)
    page: int = 0             # count of page breaks / removed zones before this unit
    candidate: bool = False   # was a verse candidate (printed number or anchor)


# ------------------------------------------------------------------------------------------ lectures

def lecture_spans(lines: list[str]) -> list[dict]:
    titles = {}
    for i, l in enumerate(lines):
        m = re.match(r"^\W{0,2}LECTURE\s+([IVXL]+)\s*[.,]?\s*$", l.strip())
        if m and i > 900:
            n = ia_ocr.roman_to_int(m.group(1))
            if n and n not in titles:
                titles[n] = i
    bodies, colophons = {}, {}
    for i, l in enumerate(lines):
        s = l.strip()
        m = re.match(r"^(?:THE\s+)?([A-Z]+)\s+LECTURE\s*[.,]?\s*$", s)
        if m and m.group(1) in ORD and i > 900:
            bodies.setdefault(ORD.index(m.group(1)) + 1, i)
        if s.startswith("Thus closes"):
            colophons[len(colophons) + 1] = i
    # colophons in order; lecture 16 has none in the OCR (the next title ends it)
    col_lines = sorted(colophons.values())
    spans = []
    proem = next(i for i, l in enumerate(lines) if l.strip().startswith("PROEM BY RAMANUJA"))
    for ch in range(1, 19):
        start = proem if ch == 1 else bodies.get(ch)
        if start is None:   # body heading lost in OCR: start after the title page block
            start = titles[ch] + 1
        nxt = titles.get(ch + 1, len(lines))
        end_c = [c for c in col_lines if start < c < nxt]
        spans.append({"ch": ch, "title_line": titles.get(ch), "start": start + 1,
                      "end": end_c[0] if end_c else nxt, "colophon": end_c[0] if end_c else None})
    return spans


def colophon_text(lines: list[str], at: int, vocab) -> str:
    out = []
    for l in lines[at:at + 8]:
        if not l.strip():
            if out:
                break
            continue
        out.append(l)
    return ia_ocr.join_lines(out, vocab)


# ------------------------------------------------------------------------------------------ page cleanup

def clean_span(lines: list[str], a: int, b: int, vocab: ia_ocr.Vocab, stats: Counter):
    """Return (kept, notes): kept = list of (line index, text) with heads, footnote blocks and Devanagari debris
    removed ('' entries mark removed regions so paragraphs can be re-joined across page breaks);
    notes = list of (line index, footnote text)."""
    kept: list[tuple[int, str]] = []
    notes: list[tuple[int, str]] = []
    i = a
    while i < b:
        s = lines[i].strip()
        if is_head(s):
            stats["running_heads"] += 1
            kept.append((i, "\f"))
            i += 1
            continue
        if re.fullmatch(r"\W{0,3}\d{1,3}\W{0,3}|[ivxlc]{1,6}\.?", s):   # bare page number / signature
            stats["page_numbers"] += 1
            i += 1
            continue
        prev = next((lines[k].strip() for k in range(i - 1, a - 1, -1) if lines[k].strip()), "")
        if (_FN_START.match(s) and (i == a or not lines[i - 1].strip() or len(lines[i - 1].strip()) < 6
                                    or ia_ocr.deva_garbage(lines[i - 1], vocab)) and not is_pratika(prev, vocab)
                and not _NUM_ALONE.match(prev) and not _SPEAKER.match(prev) and _fn_zone_ok(lines, i, b, vocab)):
            j = i
            while j < b and j - i < 62 and not is_head(lines[j]):
                nx = next((lines[k] for k in range(j + 1, min(b, j + 6)) if lines[k].strip()), "")
                if j > i + 1 and is_pratika(lines[j], vocab, nx):
                    break
                j += 1
            notes.append((i, ia_ocr.join_lines(lines[i:j], vocab)))
            stats["footnote_blocks"] += 1
            stats["footnote_lines"] += sum(1 for k in range(i, j) if lines[k].strip())
            kept.append((i, "\f"))
            i = j
            continue
        nxt = next((lines[k] for k in range(i + 1, min(b, i + 6)) if lines[k].strip()), "")
        if is_pratika(s, vocab, nxt):
            stats["pratika_lines_dropped"] += 1
            kept.append((i, "\x00PRATIKA"))
            i += 1
            continue
        if s and ia_ocr.deva_garbage(s, vocab) and len(s) < 60 and not _NUM_ALONE.match(s) and not _NUM.match(s):
            stats["debris_lines_dropped"] += 1
            i += 1
            continue
        kept.append((i, lines[i]))
        i += 1
    return kept, notes


def _fn_zone_ok(lines, i, b, vocab) -> bool:
    """A footnote zone runs to the next running head; accept it only if one is found within 62 lines."""
    for j in range(i, min(b, i + 62)):
        if is_head(lines[j]):
            return True
    return False


# ------------------------------------------------------------------------------------------ units

def blocks(kept: list[tuple[int, str]]):
    """Paragraphs (line, [lines]) plus markers: '\\x00PRATIKA' and '\\f' (page break / removed zone)."""
    out = []
    cur: list[str] = []
    at = 0
    for i, t in kept:
        if t in ("\f", "\x00PRATIKA") or not t.strip():
            if cur:
                out.append((at, cur))
                cur = []
            if t in ("\f", "\x00PRATIKA"):
                out.append((i, t))
            continue
        if cur and _VERSE_LINE.match(t.strip()) and (_TERMINAL.search(cur[-1]) or len(cur[-1].strip()) < 20):
            out.append((at, cur))      # a printed verse number starting a line inside an OCR block
            cur = []
        if not cur:
            at = i
        cur.append(t)
    if cur:
        out.append((at, cur))
    return out


_VERSE_LINE = re.compile(r"^\d{1,2}(?:\s*[-–]\s*\d{1,2})?[.,]\s+[‘'\"“A-Z(]")


def units_of(kept, vocab, stats) -> list[Unit]:
    bl = blocks(kept)
    units: list[Unit] = []
    pending_anchor = False
    pending_num: list[int] | None = None
    pending_speaker = None
    after_break = False
    page = 0
    for at, item in bl:
        if item == "\x00PRATIKA":
            pending_anchor = True
            continue
        if item == "\f":
            after_break = True
            page += 1
            continue
        text_lines = [l.strip() for l in item]
        first = text_lines[0]
        sp = _SPEAKER.match(ia_ocr.join_lines(text_lines)) if len(text_lines) <= 2 else None
        if sp:
            pending_speaker = sp.group(1)
            continue
        m_alone = _NUM_ALONE.match(first) if len(text_lines) == 1 else None
        if m_alone:
            vals = num_values(m_alone.group(1))
            if vals:
                pending_num = vals + (num_values(m_alone.group(2)) if m_alone.group(2) else [])
                continue
        m = _NUM.match(first)
        vals = num_values(m.group(1)) if m else []
        starts_verse = bool(vals) and (pending_anchor or pending_num is not None) or (
            bool(vals) and vals[0] <= 78 and m.group(3) in ".," and
            bool(re.match(r"\W{0,2}[A-Z‘'\"“(]", m.group(4) or "")))
        if pending_anchor and not vals and pending_num is None:
            # anchor whose number was lost in OCR
            units.append(Unit("verse", ia_ocr.join_lines(text_lines, vocab, stats), at, [], True, pending_speaker))
            pending_anchor, pending_speaker = False, None
            after_break = False
            continue
        if starts_verse or (pending_num is not None):
            nums = vals + (num_values(m.group(2)) if m and m.group(2) else []) if vals else (pending_num or [])
            body = [m.group(4)] + text_lines[1:] if vals else text_lines
            units.append(Unit("verse", ia_ocr.join_lines(body, vocab, stats), at, nums, pending_anchor,
                              pending_speaker))
            pending_anchor, pending_num, pending_speaker = False, None, None
            after_break = False
            continue
        txt = ia_ocr.join_lines(text_lines, vocab, stats)
        # continuation of the previous paragraph across a page break / OCR blank line
        if units and units[-1].text and (
                (not _TERMINAL.search(units[-1].text) and (re.match(r"[a-z(\[]", txt) or after_break)) or
                (units[-1].kind == "verse" and not _VERSE_END.search(re.sub(r"[*®\d]+\s*$", "", units[-1].text))
                 and not re.search(r"[.!?][*®\d]+\s*$", units[-1].text)
                 and len(units[-1].text) < 600 and not re.match(r"\W{0,2}\d", txt)
                 and (after_break or re.match(r"[a-z(\[]|I\s", txt)))):
            sep = "" if units[-1].text.endswith("-") and False else " "
            units[-1].text = units[-1].text + sep + txt
            stats["paragraph_rejoins"] += 1
        else:
            units.append(Unit("cm", txt, at))
        after_break = False
    _tag_pages(units, bl)
    return units


def _tag_pages(units: list[Unit], bl) -> None:
    breaks = [at for at, item in bl if item == "\f"]
    for u in units:
        u.page = sum(1 for b in breaks if b < u.line)
        u.candidate = u.kind == "verse"


def _looks_like_next(units: list[Unit], n: int) -> bool:
    last = [u for u in units if u.kind == "verse" and u.nums]
    if not last:
        return n == 1
    return n == last[-1].nums[-1] + 1


# ------------------------------------------------------------------------------------------ numbering

def besant_verses() -> dict[tuple[int, int], set]:
    p = corpus_dir() / "bhagavad-gita.en.besant.jsonl.gz"
    out = {}
    if not p.exists():
        return out
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            c, v = (int(x) for x in r["ref"].split("~")[0].split(".")[:2])
            out[(c, v)] = content_keys(r["text"])
    return out


def assign(ch: int, units: list[Unit], bes: dict, issues: list[str]) -> list[tuple[Unit, int, int]]:
    """Place verse candidates on the book's verse numbers 1..N of this chapter (ch. 13: 700-verse count) by a
    monotone dynamic programme. Evidence per candidate: the printed number (strong), the pratīka anchor, and the
    content-word overlap with Besant's rendering of the candidate number (a check, never a text source).
    Unplaced candidates become commentary paragraphs; skipped numbers cost a little (verses can be lost)."""
    n_book = CANON[ch - 1] - (1 if ch == 13 else 0)
    cands = [u for u in units if u.kind == "verse"]
    NEG = -1e9
    GAP, SKIP_ANCH = 0.6, 2.5

    def span(u: Unit, w: int) -> int:
        if len(u.nums) > 1 and u.nums[0] == w and 0 < u.nums[1] - u.nums[0] <= 6:
            return min(n_book, u.nums[1])
        return w

    def score(u: Unit, w: int) -> float:
        s = 0.0
        if u.nums:
            s += 6.0 if u.nums[0] == w else -3.0
        if u.anchored:
            s += 2.0
        k = content_keys(u.text)
        s += 5.0 * overlap(k, bes.get((ch, _to701(ch, w)), set())) if bes else 0.0
        return s

    m = len(cands)
    g = [[NEG] * (n_book + 1) for _ in range(m + 1)]
    back: list[list] = [[None] * (n_book + 1) for _ in range(m + 1)]
    g[0][0] = 0.0
    for i, u in enumerate(cands):
        # skip
        pen = SKIP_ANCH if u.anchored else (1.0 if u.nums else 0.0)
        for v in range(n_book + 1):
            if g[i][v] > NEG and g[i][v] - pen > g[i + 1][v]:
                g[i + 1][v] = g[i][v] - pen
                back[i + 1][v] = ("skip", v)
        # assign to w (> last v): best over v < w of g[i][v] - GAP*(w-v-1)
        best, arg = NEG, None
        for w in range(1, n_book + 1):
            v = w - 1
            if g[i][v] > NEG and g[i][v] + GAP * v > best:
                best, arg = g[i][v] + GAP * v, v
            if arg is None:
                continue
            val = best - GAP * (w - 1) + score(u, w)
            e = span(u, w)
            if val > g[i + 1][e]:
                g[i + 1][e] = val
                back[i + 1][e] = ("take", arg, w)
    # end: remaining numbers after the last placed verse cost GAP each
    end_v = max(range(n_book + 1), key=lambda v: g[m][v] - GAP * (n_book - v))
    out = []
    v = end_v
    for i in range(m, 0, -1):
        b = back[i][v]
        u = cands[i - 1]
        if b is None:
            break
        if b[0] == "skip":
            issues.append(f"{ch}: verse-like paragraph at line {u.line} (printed {u.nums or '-'}, "
                          f"anchored {u.anchored}) not placed; kept as commentary")
            u.kind = "cm"
            continue
        _, prev, w = b
        out.append((u, w, v))
        if u.nums and u.nums[0] != w:
            issues.append(f"{ch}: printed number {u.nums[0]} at line {u.line} read as {w} (sequence/Besant)")
        v = prev
    out.reverse()
    return out


def _besant_prefers(ch: int, v: int, text: str, bes: dict) -> bool:
    k = content_keys(text)
    own = overlap(k, bes.get((ch, _to701(ch, v)), set()))
    return own >= 0.3


def _to701(ch: int, v: int) -> int:
    return v + 1 if ch == 13 else v


# ------------------------------------------------------------------------------------------ parse

@dataclass
class Parsed:
    verses: dict = field(default_factory=dict)       # (ch, v701) -> dict
    comments: dict = field(default_factory=dict)     # (ch, v701 or 0) -> dict
    colophons: dict = field(default_factory=dict)
    issues: list = field(default_factory=list)
    stats: Counter = field(default_factory=Counter)
    dropped: list = field(default_factory=list)


def parse(text: str, bes: dict, ref_vocab: set | None = None) -> Parsed:
    lines = [ia_ocr.nfc(l) for l in text.split("\n")]
    vocab = ia_ocr.Vocab(lines, ref_vocab)
    P = Parsed()
    for sp in lecture_spans(lines):
        ch = sp["ch"]
        kept, notes = clean_span(lines, sp["start"], sp["end"], vocab, P.stats)
        units = units_of(kept, vocab, P.stats)
        placed = assign(ch, units, bes, P.issues)
        verse_at = {id(u): (a, b) for u, a, b in placed}
        cur_key = (ch, 0)
        intro_buf: list[str] = []
        for u in units:
            if u.kind == "verse" and id(u) in verse_at:
                a, b = verse_at[id(u)]
                v1, v2 = _to701(ch, a), _to701(ch, b)
                key = (ch, v1)
                # Besant cross-check (never changes text)
                k = content_keys(u.text)
                own = overlap(k, bes.get(key, set()))
                nb = max(overlap(k, bes.get((ch, v1 - 1), set())), overlap(k, bes.get((ch, v2 + 1), set())))
                rec = {"text": u.text, "line": u.line, "printed": u.nums, "anchored": u.anchored,
                       "covers": list(range(v1, v2 + 1)) if v2 > v1 else None, "speaker": u.speaker,
                       "besant": [round(own, 2), round(nb, 2)], "footnotes": []}
                if bes and own < 0.12 and nb >= 0.35 and nb > own + 0.2:
                    P.dropped.append(f"{ch}.{v1} (closer to a neighbour in Besant: own {own:.2f}, neighbour {nb:.2f})")
                    P.issues.append(f"{ch}.{v1}: dropped (Besant cross-check)")
                else:
                    if key in P.verses:
                        P.issues.append(f"{ch}.{v1}: duplicate placement at line {u.line}; second kept as commentary")
                    else:
                        P.verses[key] = rec
                cur_key = key
                if intro_buf:
                    P.comments.setdefault(key, {"paras": [], "line": u.line, "intro": 0})
                    P.comments[key]["paras"].extend(intro_buf)
                    P.comments[key]["intro"] += len(intro_buf)
                    intro_buf = []
                continue
            # commentary paragraph
            P.comments.setdefault(cur_key, {"paras": [], "line": u.line, "intro": 0})
            P.comments[cur_key]["paras"].append(u.text)
        # a trailing short paragraph that introduces the next verse ('The reply is :—') moves forward
        _move_intros(P, ch)
        # footnotes -> the passage on whose page they are printed (nearest preceding verse/commentary start)
        anchors = sorted([(r["line"], ("v", key)) for key, r in P.verses.items() if key[0] == ch] +
                         [(r["line"], ("c", key)) for key, r in P.comments.items() if key[0] == ch])
        for ln, note in notes:
            prev = [a for a in anchors if a[0] <= ln]
            tgt = prev[-1][1] if prev else ("c", (ch, 0))
            (P.verses if tgt[0] == "v" else P.comments).setdefault(tgt[1], {"paras": [], "line": ln, "intro": 0})
            (P.verses if tgt[0] == "v" else P.comments)[tgt[1]].setdefault("footnotes", []).append(note)
        if sp["colophon"] is not None:
            P.colophons[ch] = colophon_text(lines, sp["colophon"], vocab)
    P.vocab = vocab
    return P


def _late_footnotes(units: list[Unit], verse_at: dict, notes: list, stats: Counter) -> list[Unit]:
    """A numbered paragraph that the verse placement rejected (not after a pratīka) is a page-foot note whose
    block the page cleanup missed (no running head found). It and the following unplaced paragraphs on the same
    page (at most 40 lines) go to the notes."""
    out: list[Unit] = []
    run_page, run_start = None, 0
    for u in units:
        if id(u) in verse_at:
            run_page = None
            out.append(u)
            continue
        if u.candidate and u.nums and not u.anchored:
            run_page, run_start = u.page, u.line
            notes.append((u.line, " ".join(str(x) for x in u.nums[:1]) + ". " + u.text))
            stats["footnote_paragraphs_late"] += 1
            continue
        if run_page is not None and u.page == run_page and u.line - run_start < 40:
            notes.append((u.line, u.text))
            stats["footnote_paragraphs_late"] += 1
            continue
        run_page = None
        out.append(u)
    notes.sort()
    return out


def _move_intros(P: Parsed, ch: int) -> None:
    keys = sorted(k for k in P.comments if k[0] == ch)
    for k, nxt in zip(keys, keys[1:]):
        paras = P.comments[k]["paras"]
        moved = 0
        while len(paras) > 1 and len(paras[-1]) < 260 and re.search(r"(?::\s*[-—–]*|[-—–]{1,2})\s*$", paras[-1]):
            P.comments[nxt]["paras"].insert(0, paras.pop())
            P.comments[nxt]["intro"] = P.comments[nxt].get("intro", 0) + 1
            moved += 1
        P.stats["intro_paragraphs_moved"] += moved


# ------------------------------------------------------------------------------------------ write

def counts(keys) -> dict[int, int]:
    c = Counter(k[0] for k in keys)
    return {ch: c.get(ch, 0) for ch in range(1, 19)}


def _edition(eid: str, kind: str, title: str, notes: str, vnotes: str, complete: bool, validated: bool,
             url: str) -> Edition:
    return Edition(
        edition_id=eid, work_id="bhagavad-gita", title=title, lang="en", kind=kind, source_id="internet-archive",
        source_url=url, license=LICENSE, rights_class="redistributable", attribution=ATTRIBUTION,
        ref_system=REF_SYSTEM, author="A. Govindacharya" if kind == "translation" else "Rāmānuja, tr. A. Govindacharya",
        year="1898", commentary_on="bhagavad-gita" if kind != "translation" else None, script="Latn",
        completeness="complete" if complete else "partial", validated=validated, validation_notes=vnotes,
        notes=notes, ingester=INGESTER)


def build(text: str, url: str, sha: str, imprint: str, out_dir=None, ref_vocab: set | None = None,
          bes: dict | None = None) -> dict:
    bes = besant_verses() if bes is None else bes
    P = parse(text, bes, ref_vocab)
    vocab = P.vocab
    covered = set()
    for (c, v), r in P.verses.items():
        covered.update((c, x) for x in (r.get("covers") or [v]))
    cov = counts(covered)
    expected = {ch: CANON[ch - 1] for ch in range(1, 19)}
    missing = [f"{c}.{v}" for c in range(1, 19) for v in range(1, CANON[c - 1] + 1) if (c, v) not in covered]
    common = (f"Uncorrected OCR of the 1898 Madras edition ({IDENT}; raw text sha256 {sha}); title-page imprint read "
              f"as {imprint!r}. Mechanical cleanup only: running heads {P.stats['running_heads']} and page numbers "
              f"{P.stats['page_numbers']} removed; {P.stats['footnote_blocks']} page-foot footnote blocks "
              f"({P.stats['footnote_lines']} lines; the two printed columns are interleaved by the OCR) moved to "
              f"extra.footnotes; {P.stats['pratika_lines_dropped']} Devanagari verse-opening (pratīka) lines and "
              f"{P.stats['debris_lines_dropped']} other OCR-debris lines dropped (garbled Devanagari, not "
              f"recoverable); hyphenation joined {P.stats['hyphen_joined']}, compound hyphens kept "
              f"{P.stats['hyphen_kept']}; paragraphs re-joined across page breaks {P.stats['paragraph_rejoins']}. "
              "Inline footnote marks (superscripts OCR'd as ', ?, *, digits) are left as printed by the OCR. "
              "Rāmānuja's recension has no Arjuna question at 13.1: the book's chapter 13 is numbered 700-verse "
              "style and mapped to 701-verse refs (book 13.n = 13.(n+1)); 13.1 is absent by nature of the source.")
    made = {}
    scope = {VERSE_ED: SPOT_CHECKS["verse"], CM_ED: SPOT_CHECKS["commentary"]}
    vnotes = (f"verses per chapter found {[cov[c] for c in range(1, 19)]} vs expected "
              f"{[expected[c] for c in range(1, 19)]}; covered {len(covered)}/701; missing ({len(missing)}): "
              f"{', '.join(missing[:80])}{' …' if len(missing) > 80 else ''}; dropped by the Besant cross-check: "
              f"{P.dropped or 'none'}; numbering issues: {len(P.issues)}")
    # ---------------- verse edition
    with EditionWriter(_edition(VERSE_ED, "translation",
                                "Bhagavad Gītā — English rendering by A. Govindacharya (with Rāmānuja's commentary, 1898)",
                                common + " " + scope[VERSE_ED], vnotes, False, False, url), out_dir) as w:
        for (c, v) in sorted(P.verses):
            r = P.verses[(c, v)]
            if not r.get("text"):
                continue
            ex = {"alt_refs": alt_refs(c, v), "source_line": r["line"] + 1,
                  "alignment": ("printed number" if r["printed"] else "anchor (pratīka) + sequence")
                  + (" + pratīka anchor" if r["printed"] and r["anchored"] else ""),
                  "besant_overlap_own_vs_neighbour": r["besant"]}
            if r["printed"]:
                ex["printed_number"] = "-".join(str(x) for x in r["printed"])
            if r.get("covers"):
                ex["covers"] = [f"{c}.{x}" for x in r["covers"]]
            if r.get("speaker"):
                ex["speaker"] = r["speaker"]
            if r.get("footnotes"):
                ex["footnotes"] = r["footnotes"]
            q = ia_ocr.suspect_tokens(r["text"], vocab)
            ex["quality"] = {"ocr": "uncorrected OCR (IA scan of the 1898 edition)", **({"suspect_tokens": q} if q else {})}
            lab = f"Bhagavad Gītā {c}.{v}" + (f"–{r['covers'][-1]}" if r.get("covers") else "") + " (Govindacharya)"
            w.add(Passage(ref=f"{c}.{v}", text=r["text"], path=[f"Chapter {c}", f"Verse {v}"], kind="verse",
                          ref_label=lab, extra=ex))
    made[VERSE_ED] = len(P.verses)
    # ---------------- commentary edition
    n_cm = 0
    with EditionWriter(_edition(CM_ED, "commentary-translation",
                                "Rāmānuja's Gītā-bhāṣya — English translation by A. Govindacharya (1898)",
                                common + " '<chapter>.0' = Rāmānuja's proem (ch. 1) or his introduction to a chapter, "
                                "with any matter before the first verse. " + scope[CM_ED],
                                f"commentary passages per chapter {[sum(1 for k in P.comments if k[0] == c and P.comments[k]['paras']) for c in range(1, 19)]}; "
                                f"introductory remarks moved to the next verse: {P.stats['intro_paragraphs_moved']}",
                                False, False, url), out_dir) as w:
        for (c, v) in sorted(P.comments):
            r = P.comments[(c, v)]
            txt = "\n\n".join(p for p in r["paras"] if p.strip())
            if not txt:
                continue
            ex = {"alt_refs": alt_refs(c, v) if v else {}, "source_line": r["line"] + 1}
            if r.get("intro"):
                ex["introduction_paragraphs"] = r["intro"]
            if r.get("footnotes"):
                ex["footnotes"] = r["footnotes"]
            q = ia_ocr.suspect_tokens(txt, vocab)
            ex["quality"] = {"ocr": "uncorrected OCR (IA scan of the 1898 edition)", **({"suspect_tokens": q} if q else {})}
            if v == 0:
                path, lab = [f"Chapter {c}", "Introduction"], f"Bhagavad Gītā {c}, Rāmānuja's introduction (Govindacharya)"
            else:
                path, lab = [f"Chapter {c}", f"Verse {v}"], f"Bhagavad Gītā {c}.{v} (Rāmānuja, tr. Govindacharya)"
            w.add(Passage(ref=f"{c}.{v}", text=txt, path=path, kind="commentary", ref_label=lab, extra=ex))
            n_cm += 1
        for c, t in sorted(P.colophons.items()):
            w.add(Passage(ref=f"{c}.colophon", text=t, path=[f"Chapter {c}", "Colophon"], kind="colophon",
                          ref_label=f"Bhagavad Gītā {c}, colophon (Govindacharya)"))
    made[CM_ED] = n_cm
    made["_parsed"] = P
    made["_missing"] = missing
    return made


def run() -> list[str]:
    meta = ia_ocr.ia_metadata(IDENT)["metadata"]
    if "1898" not in str(meta.get("date", "")):
        raise ValueError(f"{IDENT}: metadata date {meta.get('date')!r} is not 1898")
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    imprint = ia_ocr.check_imprint(text, r"\(A\.\s*C\.\)\s*[17]898")
    ia_ocr.check_imprint(text, r"r?[o1]th December 1898")
    made = build(text, url, sha, imprint, ref_vocab=ia_ocr.reference_vocab())
    return [k for k in made if not k.startswith("_")]


if __name__ == "__main__":
    print(run())
