"""Vihari-Lala Mitra, *The Yoga-Vásishtha Mahárámáyana of Válmíki* (Calcutta, 1891–1899), from the seven
Project Gutenberg e-texts (PGLAF mirror). See docs/ingest/YOGA_VASISHTHA_MITRA.md.

    yoga-vasishtha.en.mitra    one passage per numbered verse paragraph of Mitra's translation,
                               ref "<book>.<chapter>.<verse>" for Books I–V and "6.1.<ch>.<v>" / "6.2.<ch>.<v>"
                               for the two halves of the Nirvāṇa-prakaraṇa (pūrvārdha / uttarārdha), the usual
                               citation form of the vulgate Yogavāsiṣṭha. Mitra prints verse 1 of a chapter
                               without a number; a range "12-13." is one passage under its first number with
                               extra.covers.

The vulgate (Yogavāsiṣṭha) chapter/verse numbering is not that of the Mokṣopāya critical text held as
`mokshopaya.sa.gretil`, so the edition has its own ref_system and no alignment is claimed.

The PG e-texts are proofread transcriptions (Distributed Proofreaders) of the 1999 Low Price Publications
photographic reprint of Mitra's edition, completed from the 1978 Bharatiya Publishing House reprint where the
scan was poor. Their transcribers' notes say that obvious misprints were corrected, Sanskrit accents
normalised to some extent and missing words inserted in angle brackets <...>; those edits are theirs, are kept
as they are, and are recorded in the meta. This ingester changes no word: it removes PG boilerplate, italics
underscores and footnote marks (the notes go to extra.footnotes), joins hard-wrapped lines, and moves chapter
titles, section headings and Mitra's chapter "Argument" summaries out of the verse text into path / extra.
Mitra's parenthetical glosses inside verses are part of his printed translation and stay.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir, logs_dir
from ..textutil import quote_words
from . import pd_scan_common as c
from .gutenberg_common import PG_LICENSE_NOTE, roman_to_int, strip_italics

INGESTER = "ananta.ingest.yoga_vasishtha_mitra"
EDITION_ID = "yoga-vasishtha.en.mitra"
WORK = "yoga-vasishtha"
SANSKRIT = "mokshopaya.sa.gretil"

# (PG ebook, book key at the start of its body, contents)
VOLUMES = [
    (71326, "1", "Vol. I: Vairāgya and Mumukṣu prakaraṇas, Utpatti to ch. 50"),
    (71063, "3", "Vol. II part 1: Utpatti ch. 51–122"),
    (71064, "4", "Vol. II part 2: Sthiti, Upaśama ch. 1–53"),
    (71095, "5", "Vol. III part 1: Upaśama ch. 54–93"),
    (46531, "6.1", "Vol. III part 2: Nirvāṇa, pūrvārdha"),
    (71248, "6.2", "Vol. IV part 1: Nirvāṇa, uttarārdha ch. 1–105"),
    (71249, "6.2", "Vol. IV part 2: Nirvāṇa, uttarārdha ch. 106–216"),
]
BOOK_NAMES = {
    "1": "Book I: Vairāgya-prakaraṇa (On Moral Apathy)",
    "2": "Book II: Mumukṣu-prakaraṇa",
    "3": "Book III: Utpatti-prakaraṇa",
    "4": "Book IV: Sthiti-prakaraṇa",
    "5": "Book V: Upaśama-prakaraṇa",
    "6.1": "Book VI: Nirvāṇa-prakaraṇa, pūrvārdha",
    "6.2": "Book VI: Nirvāṇa-prakaraṇa, uttarārdha",
}
REF_SYSTEM = ("<book>.<chapter>.<verse> in V. L. Mitra's numbering of the vulgate Yogavāsiṣṭha (Books 1–5; "
              "Book 6 as 6.1.<ch>.<v> pūrvārdha and 6.2.<ch>.<v> uttarārdha) — not the Mokṣopāya numbering")
# Conversation scope: hand check of the 30 seeded passages in logs/acq_b/yoga-vasishtha.en.mitra.spotcheck.txt
SCOPE_NOTE = ""
SPOT_CHECK = {"checked": 30, "defective": 0,
              "note": "no transcription defects; Mitra's 1890s English is archaic and dense, with his own "
                      "parenthetical glosses inside verses, but it is accurately transcribed and quotable"}

_START = re.compile(r"^\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG.*?$(?:\n.*?\*\*\*)?", re.M)
_END = re.compile(r"^\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG", re.M)
_CHAPTER = re.compile(r"^\s*(?:CHAPTER|Chapter)\.?\s+([IVXLC]+)\.?\s*(?:\[(\w{1,3})\])?(?:\s+PAGE\.?)?\s*$")
_BOOK = re.compile(r"^\s*BOOK\s+([IVX]+)\.?\s*$")
_VERSE = re.compile(r"^(<?)(\d{1,3})(?:\s?[-–—]\s?(\d{1,3}))?\.>?\s")     # '<21.>' = number supplied by PG
_NOTE_DEF = re.compile(r"^\[([A-Z]|\d{1,3})\]\s")
_NOTE_MARK = re.compile(r"\[([A-Z]|\d{1,3})\]")
_ARGUMENT = re.compile(r"^Argument\s*[.:]")
_LEAD_MARK = re.compile(r"^(\[(?:[A-Z]|\d{1,3})\])(?=<?\d)")
_VERSE_LOOSE = re.compile(r"^()(\d{1,3})(?:\s?(?:&|and|-)\s?(\d{1,3}))?\.?\s+(?=[A-Z(\u2018\u201c'\"])")
_BACK = re.compile(r"^(CONCLUSION|END OF|FINIS|THE END|APPENDIX|INDEX|GENEALOGY)\b")
_GLOSS = re.compile(r"^(?:\(?_?Gloss_?\)?\s*[.:—-]|The gloss says|Commentary\s*:|i\.\s?e\.\s|See\s)")
_EMBEDDED = re.compile("(?<=[.;:!?'\"\u201d\u2019)\\]])\\s+(\\d{1,3})\\.\\s+(?=[A-Z\u2018\u201c'\"(])")
# Mitra's own notes between or after the verses ('NOTES:—', 'Note.—', 'NOTE TO CHAPTER X.', 'NOTES ON ...')
_NOTES_PARA = re.compile(r"^\s*(?:NOTES?|Notes?)\b\s*(?:TO\b|ON\b|[.:—-])")


def body_of(text: str) -> str:
    m = _START.search(text)
    e = _END.search(text)
    return text[m.end() if m else 0: e.start() if e else len(text)]


def split_paragraphs(text: str) -> list[tuple[int, list[str]]]:
    out, buf, start = [], [], 0
    for i, ln in enumerate(text.split("\n")):
        if ln.strip():
            if not buf:
                start = i
            buf.append(ln)
        elif buf:
            out.append((start, buf))
            buf = []
    if buf:
        out.append((start, buf))
    return out


def is_heading(lines: list[str]) -> bool:
    """All-capitals short paragraph (chapter titles, 'SECTION II.', 'YOGA VASISHTHA.', 'FINIS.')."""
    t = " ".join(ln.strip() for ln in lines)
    return (len(t) <= 160 and len(re.findall(r"[A-Z]", t)) >= 3
            and not re.search(r"[a-zß-öø-ÿ]", strip_italics(t).replace("Argument", "")))


def _balanced_outer(t: str) -> bool:
    """True if the opening '(' of t closes only at its end (the paragraph is one bracketed remark)."""
    depth = 0
    for i, ch in enumerate(t):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0:
            return t[i + 1:].strip(" .") == ""
    return False


def upper_ratio(t: str) -> float:
    letters = [ch for ch in t if ch.isalpha() and ch.isascii()]
    return sum(ch.isupper() for ch in letters) / len(letters) if letters else 0.0


def unwrap(lines: list[str]) -> str:
    out = ""
    for ln in (x.strip() for x in lines):
        if not out:
            out = ln
        elif out.endswith(("--", "—")):
            out += ln
        else:
            out += " " + ln
    return out


def body_start(paras: list[tuple[int, list[str]]]) -> int:
    """Index of the first paragraph of the translation proper: the first chapter heading after which the next
    two chapter headings are each more than 12 paragraphs away (contents lists have them a few lines apart)."""
    heads = [i for i, (_l, p) in enumerate(paras) if _CHAPTER.match(p[0])]

    def contents_entry(k: int) -> bool:
        i = heads[k]
        if k + 1 < len(heads) and heads[k + 1] - i <= 2:
            return True
        if _CHAPTER.match(paras[i][1][0]) and re.search(r"\s\d{1,4}\s*$", paras[i][1][0]):
            return True
        return any(re.search(r"\S\s{2,}\d{1,4}\s*$", ln) for _l, q in paras[i: i + 3] for ln in q)

    entries = [k for k in range(len(heads)) if contents_entry(k)]
    k = entries[-1] + 1 if entries else 0
    if k >= len(heads):
        raise ValueError("no chapter body found")
    i = heads[k]
    # include the book/half headings just before it
    j = i
    while j > 0 and i - j < 12 and is_heading(paras[j - 1][1]):
        j -= 1
    return j


_FOOTNOTE_HEAD = re.compile(r"^Footnote\s+([A-Z]|\d{1,3})\s*:\s*")


def collect_footnotes(paras: list[tuple[int, list[str]]]) -> dict[str, list[str]]:
    """Footnote texts by label, in order of appearance. Two layouts occur: '[1] text…' paragraphs, and
    'Footnote 1:' followed by indented text paragraph(s) in the FOOTNOTES section."""
    defs: dict[str, list[str]] = {}
    cur = None
    for _l, p in paras:
        first = p[0].strip()
        m = _NOTE_DEF.match(first)
        mf = _FOOTNOTE_HEAD.match(first)
        if m:
            defs.setdefault(m.group(1), []).append(unwrap(p)[m.end():].strip())
            cur = None
        elif mf:
            rest = unwrap(p)[mf.end():].strip()
            defs.setdefault(mf.group(1), []).append(rest)
            cur = (mf.group(1), len(defs[mf.group(1)]) - 1)
        elif cur is not None and p[0].startswith("  "):
            lab, k = cur
            defs[lab][k] = (defs[lab][k] + "\n" + unwrap(p)).strip()
        else:
            cur = None
    return defs


class Verse:
    __slots__ = ("book", "ch", "v", "end", "paras", "notes", "section", "argument", "title", "vol", "line",
                 "printed_chapter", "numbered", "number_supplied")

    def __init__(self, book, ch, v, end, vol, line, numbered=True):
        self.book, self.ch, self.v, self.end, self.vol, self.line = book, ch, v, end, vol, line
        self.paras: list[str] = []
        self.notes: list[dict] = []
        self.section = None
        self.argument = None
        self.title = None
        self.printed_chapter = None
        self.numbered = numbered
        self.number_supplied = False


class YVParse:
    def __init__(self):
        self.verses: list[Verse] = []
        self.stats = Counter()
        self.issues: list[str] = []
        self.chapters: dict[str, list[int]] = {}


def parse_volume(text: str, vol: int, book0: str, out: YVParse) -> None:
    st = out.stats
    m0 = _START.search(text)
    off = text[:m0.end()].count("\n") if m0 else 0        # so that issue line numbers are file line numbers
    paras = [(ln + off, q) for ln, q in split_paragraphs(body_of(text))]
    # footnote definitions anywhere in the volume (front matter included), matched to marks in order
    defs = collect_footnotes(paras)
    mark_seen: Counter = Counter()

    def take_note(label: str) -> str | None:
        k = mark_seen[label]
        mark_seen[label] += 1
        lst = defs.get(label, [])
        return lst[k] if k < len(lst) else None

    start = body_start(paras)
    # marks in the front matter consume their notes
    for _l, p in paras[:start]:
        for m in _NOTE_MARK.finditer("\n".join(p)):
            if not _NOTE_DEF.match(p[0].strip()):
                mark_seen[m.group(1)] += 1
    book = book0
    ch = 0
    cur: Verse | None = None
    chapter_title: str | None = None
    section: str | None = None
    argument: str | None = None
    expect_title = False
    in_footnotes = False
    pending_printed = None
    chapter_notes: list[dict] = []
    in_notes = False
    in_back = False
    title_or = False
    vol_chapters = out.chapters.setdefault(book, [])
    heads = [(i, _CHAPTER.match(p[0]).group(1)) for i, (_l, p) in enumerate(paras)
             if i >= start and _CHAPTER.match(p[0])]
    head_value = {}
    for k, (i, rom) in enumerate(heads):
        try:
            head_value[i] = roman_to_int(rom)
        except ValueError:
            head_value[i] = None
    for i in range(start, len(paras)):
        line, p = paras[i]
        first = p[0].strip()
        if first.rstrip(":") == "FOOTNOTES":
            in_footnotes = True
            continue
        if in_footnotes or _NOTE_DEF.match(first):
            st["footnote_definitions_seen"] += 1
            continue
        if first.startswith("[Illustration"):
            st["illustrations_dropped"] += 1
            continue
        mb = _BOOK.match(first) if len(p) == 1 else None
        if mb:
            n = roman_to_int(mb.group(1))
            book = (book0 if book0.startswith("6") else "6.1") if n == 6 else str(n)
            vol_chapters = out.chapters.setdefault(book, [])
            ch = 0
            cur = None
            continue
        if re.match(r"^\s*UTTAR[AÁ]R?DHA", first):
            book = "6.2"
            vol_chapters = out.chapters.setdefault(book, [])
            ch = 0
            cur = None
            continue
        mc = _CHAPTER.match(first)
        if mc:
            # chapter number: the printed numeral when it continues the sequence (or the next heading confirms
            # a jump); otherwise the next number in sequence, with the printed numeral recorded
            prev = vol_chapters[-1] if vol_chapters else (ch if ch else 0)
            v = head_value.get(i)
            nxt_i = next((j for j, _r in heads if j > i), None)
            nv = head_value.get(nxt_i) if nxt_i is not None else None
            if v == prev + 1 or (v is not None and v > prev and nv == v + 1):
                if v != prev + 1:
                    out.issues.append(f"{book}: chapter {prev} followed by printed chapter {mc.group(1)} ({v})")
                ch = v
                pending_printed = None
            else:
                ch = prev + 1
                pending_printed = mc.group(1)
                out.issues.append(f"{book}: printed 'CHAPTER {mc.group(1)}' read as chapter {ch} (sequence)")
                st["chapter_numbers_from_sequence"] += 1
            vol_chapters.append(ch)
            st["chapters"] += 1
            cur = None
            chapter_title, section, argument = None, None, None
            chapter_notes = []
            in_notes = False
            in_back = False
            title_or = False
            if mc.group(2):                       # a footnote mark on the chapter heading
                note = take_note(mc.group(2))
                if note is not None:
                    chapter_notes.append({"mark": mc.group(2), "after": "(chapter heading)", "text": note})
                    st["footnotes_attached"] += 1
            if len(p) > 1:                        # title on the line under the heading
                chapter_title = unwrap(p[1:]).strip()
            expect_title = chapter_title is None
            continue
        if ch == 0:
            st["paragraphs_before_first_chapter"] += 1
            continue
        if in_back:
            st["back_matter_paragraphs_dropped"] += 1
            continue
        t = unwrap(p).strip()
        if re.fullmatch(r"[*\s]+", t):
            st["separators_dropped"] += 1
            continue
        if (is_heading(p) and _BACK.match(t)) or first.startswith("Transcriber"):
            in_back = True                 # Mitra's 'CONCLUSION' essay, 'END OF THE THIRD VOLUME', PG notes
            st["back_matter_paragraphs_dropped"] += 1
            continue
        if _NOTES_PARA.match(first):
            in_notes = True
        if in_notes:
            mv = _VERSE.match(unwrap(p))
            if not (mv and cur is not None and int(mv.group(2)) == cur.end + 1):
                if cur is not None:
                    cur.notes.append({"mark": None, "after": "(end of passage)", "text": strip_italics(unwrap(p))})
                st["translator_note_paragraphs"] += 1
                continue
            in_notes = False
        if expect_title and len(p) <= 3 and len(t) <= 160 and ":" not in t and not _VERSE.match(t) \
                and not _ARGUMENT.match(first) and not re.match(r"^(SECTION|PART)\b", t) \
                and (is_heading(p) or upper_ratio(t) >= 0.6 or t.lower().strip(".") == "or" or title_or):
            chapter_title = t if chapter_title is None else f"{chapter_title} {t}"
            title_or = t.lower().strip(".") == "or"
            st["chapter_title_paragraphs"] += 1
            continue
        if is_heading(p):
            expect_title = False
            section = t if section is None or cur is not None else section + " " + t
            st["headings"] += 1
            continue
        if re.search("[\u0900-\u097f]", t) and not re.search(r"[A-Za-z]{2,}", t):
            if cur is not None:          # a Sanskrit line printed between the verses: kept with the passage
                cur.notes.append({"mark": None, "after": "(Sanskrit printed in the text)", "text": t})
            st["devanagari_paragraphs_to_notes"] += 1
            continue
        if re.fullmatch(r"[-—_=\s]{10,}", t):
            st["rules_dropped"] += 1
            continue
        if cur is not None and sum("|" in ln for ln in p) >= 3 and not _VERSE.match(t) and "[Sanskrit" not in t:
            cur.notes.append({"mark": None, "after": "(table)", "text": "\n".join(ln.rstrip() for ln in p)})
            st["tables_to_notes"] += 1
            continue
        if cur is not None and (_GLOSS.match(t) or (t.startswith("(") and t.endswith((")", ").", ")."))
                                                    and _balanced_outer(t))):
            # a paragraph that is wholly Mitra's bracketed explanation, or headed 'Gloss'/'Commentary', is his
            # note on the verse before it (inline parentheses inside a verse stay in the verse)
            cur.notes.append({"mark": None, "after": "(gloss)", "text": strip_italics(t)})
            st["gloss_paragraphs_to_notes"] += 1
            continue
        if re.fullmatch(r"_[^_]{1,80}_", unwrap(p).strip()):         # italic epigraph line under a section
            section = (section + " — " if section else "") + strip_italics(unwrap(p).strip())
            st["headings"] += 1
            continue
        if _ARGUMENT.match(first):
            argument = strip_italics(unwrap(p))
            st["arguments"] += 1
            continue
        expect_title = False
        if re.match(r"^ {4,}\d{1,3}\.\s", p[0]) and cur is not None:
            # an indented numbered table/list under a verse (e.g. 'FORMULÆ OF THE PRANAVA YOGA') is not a verse
            cur.notes.append({"mark": None, "after": "(end of passage)", "text": strip_italics(unwrap(p))})
            st["indented_tables_to_notes"] += 1
            continue
        queue = [unwrap(p)]
        while queue:
            raw = queue.pop(0)
            lead = _LEAD_MARK.match(raw)            # '[4]54. He is ...': a footnote mark printed before the number
            if lead:
                raw = raw[lead.end():]
            mv = _VERSE.match(raw)
            if not mv and cur is not None:
                ml = _VERSE_LOOSE.match(raw)        # '18 The Mátres', '5 & 6. The fourth': only in sequence
                if ml and int(ml.group(2)) == cur.end + 1:
                    mv = ml
                    st["verse_numbers_loose_form"] += 1
            if mv:
                n = int(mv.group(2))
                e = int(mv.group(3)) if mv.group(3) else n
                prev_end = cur.end if cur and cur.ch == ch and cur.book == book else 0
                if n != prev_end + 1:
                    out.issues.append(f"{book}.{ch}: verse {n} after {prev_end} (PG #{vol} line {line + 1})")
                    st["verse_number_irregular"] += 1
                cur = Verse(book, ch, n, max(e, n), vol, line)
                if mv.group(1):
                    cur.number_supplied = True
                    st["verse_numbers_supplied_by_transcriber"] += 1
                raw = raw[mv.end():]
                st["verse_paragraphs"] += 1
            elif cur is None or cur.ch != ch or cur.book != book:
                cur = Verse(book, ch, 1, 1, vol, line, numbered=False)   # Mitra prints verse 1 without a number
                st["unnumbered_first_verses"] += 1
            else:
                st["continuation_paragraphs"] += 1
            if lead:
                raw = lead.group(1) + raw
            # the next verse number printed inside this paragraph ('... the earth. 41. Thus they ...'): split
            for ms in _EMBEDDED.finditer(raw):
                if int(ms.group(1)) == cur.end + 1:
                    queue.insert(0, raw[ms.start(1):])
                    raw = raw[:ms.start()]
                    st["embedded_verse_numbers_split"] += 1
                    break
            if not cur.paras:
                cur.section, cur.argument, cur.title = section, argument, chapter_title
                cur.printed_chapter = pending_printed
                cur.notes.extend(chapter_notes)
                chapter_notes = []
                argument = None
                out.verses.append(cur)

            def repl(m, raw=raw, cur=cur):            # footnote marks → notes
                note = take_note(m.group(1))
                if note is not None:
                    before = raw[:m.start()].split()
                    cur.notes.append({"mark": m.group(1), "after": before[-1] if before else "", "text": note})
                    st["footnotes_attached"] += 1
                    return ""
                st["footnote_marks_without_note"] += 1
                return m.group(0)
            raw = _NOTE_MARK.sub(repl, raw)
            if "_" in raw:
                st["italics_markup_removed"] += raw.count("_") // 2
            cur.paras.append(strip_italics(raw).strip())


def verse_text(v: Verse) -> str:
    return c.nfc("\n".join(x for x in v.paras if x))


def verbatim_check(rows: list[tuple[str, str]], raw_text: str, k: int = 40, seed: int = 71) -> tuple[int, int, list]:
    norm = " ".join(quote_words(strip_italics(re.sub(r"\[(?:[A-Z]|\d{1,3})\]", "", raw_text))))
    picks = c.sample(rows, k, seed)
    ok, fails = 0, []
    for ref, t in picks:
        ws = quote_words(t)
        if len(ws) < 6:
            ok += 1
            continue
        wins = [ws[i:i + 8] for i in (0, max(0, len(ws) // 2 - 4), max(0, len(ws) - 8))]
        if all(" ".join(w) in norm for w in wins):
            ok += 1
        else:
            fails.append(ref)
    return ok, len(picks), fails


def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    res = YVParse()
    sources = []
    all_text = []
    for n, book0, desc in VOLUMES:
        url, text, raw = c.pg_text(n, offline)
        sources.append({"ebook": n, "url": url, "sha256": c.sha256(raw), "contents": desc})
        all_text.append(text)
        before = len(res.verses)
        parse_volume(text, n, book0, res)
        sources[-1]["verses"] = len(res.verses) - before
    st = res.stats
    vocab = c.Vocabulary.from_corpus(corpus_dir(), c.VOCAB_EDITIONS)

    rows = []
    for v in res.verses:
        t = verse_text(v)
        if not t:
            continue
        ref = f"{v.book}.{v.ch}.{v.v}"
        extra: dict = {"pg_ebook": v.vol}
        if v.end > v.v:
            extra["covers"] = [f"{v.book}.{v.ch}.{k}" for k in range(v.v, v.end + 1)]
        if not v.numbered:
            extra["number_printed"] = False
        if v.number_supplied:
            extra["number_supplied_by_transcriber"] = True
        if v.notes:
            extra["footnotes"] = v.notes
        if v.section:
            extra["section"] = v.section
        if v.argument:
            extra["chapter_argument"] = v.argument
        if v.title:
            extra["chapter_title"] = v.title
        if v.printed_chapter:
            extra["printed_chapter"] = v.printed_chapter
        sus = c.suspect_tokens(t, vocab)
        if sus:
            extra["quality"] = {"suspect_tokens": sus[:30]}
        rows.append((ref, t, v, extra))

    # coverage: chapters per book and verse gaps
    chap = {b: sorted(set(x)) for b, x in res.chapters.items()}
    chap_txt = "; ".join(
        f"{BOOK_NAMES[b].split(':')[0]}{' ' + b[2:] if '.' in b else ''}: {len(x)} chapters (1–{max(x)})"
        + (f", gaps {[k for k in range(1, max(x) + 1) if k not in set(x)]}" if len(x) != max(x) else "")
        for b, x in sorted(chap.items()) if x)
    texts = [r[1] for r in rows]
    dr = c.defect_rate(texts, vocab)
    vok, vn, vfails = verbatim_check([(r[0], r[1]) for r in rows], "\n".join(all_text))
    sheet = logs_dir() / "acq_b" / f"{EDITION_ID}.spotcheck.txt"
    c.write_spot_check_sheet(sheet, c.sample([(r[0], r[1]) for r in rows], 30, seed=1891))

    e = Edition(
        edition_id=EDITION_ID, work_id=WORK,
        title="The Yoga-Vásishtha Mahárámáyana of Válmíki — tr. Vihari-Lala Mitra (Calcutta, 1891–1899)",
        lang="en", kind="translation", source_id="project-gutenberg",
        source_url=c.pg_dir(VOLUMES[0][0]),
        license=("Public domain in the US: Mitra's translation was published in Calcutta 1891–1899 (before 1931); "
                 "the e-texts were transcribed from the 1999 Low Price Publications photographic reprint (and the "
                 "1978 Bharatiya Publishing House reprint), which add no new authorship. Mitra's death year was "
                 "not verified (a 19th-century Calcutta scholar; the acquisition plan lists India/EU status as "
                 "'likely PD'). E-text: Project Gutenberg ebooks "
                 + ", ".join(f"#{s['ebook']}" for s in sources) + ", distributed under the Project Gutenberg "
                 "License."),
        rights_class="redistributable",
        attribution=("Vihari-Lala Mitra (tr.), The Yoga-Vásishtha Mahárámáyana of Válmíki, 4 vols in 7 parts, "
                     "Calcutta, 1891–1899; e-text: Project Gutenberg (ebooks "
                     + ", ".join(f"#{s['ebook']}" for s in sources) + "), produced by Distributed Proofreaders"),
        ref_system=REF_SYSTEM, author="Vihari-Lala Mitra (tr.)", year="1891–1899",
        completeness="complete", validated=False, ingester=INGESTER,
    )
    e.validation_notes = (
        f"Chapters found per book (Mitra's numbering): {chap_txt}. {st['verse_paragraphs']} numbered verse "
        f"paragraphs and {st['unnumbered_first_verses']} unnumbered chapter-opening verses; "
        f"{st['verse_number_irregular']} places where Mitra's verse numbers jump or restart (listed in the ingest "
        f"report; duplicate refs are disambiguated as ref~2). The vulgate numbering is not that of the Mokṣopāya "
        f"critical text ({SANSKRIT}), so refs are NOT aligned with it (own ref_system). Verbatim check: "
        f"{vok}/{vn} seeded random passages found word-for-word (8-word windows) in the PG text"
        + (f" (failed: {vfails})" if vfails else "") + ". "
        f"Suspect tokens (words not in the vocabulary of the corpus's proofread PD English editions; mostly "
        f"Sanskrit names and Mitra's archaic spellings): {dr['suspect_tokens']} in {dr['tokens']} "
        f"({dr['suspect_token_rate']:.2%}). "
        + (f"Hand spot check: {SPOT_CHECK['defective']}/{SPOT_CHECK['checked']} random passages with a visible "
           f"text defect ({SPOT_CHECK['note']}). " if SPOT_CHECK["checked"] else "")
        + "Chapter numbering issues: " + ("; ".join(x for x in res.issues if "chapter" in x)[:1500] or "none") + "."
    )
    e.notes = (
        (SCOPE_NOTE + " | " if SCOPE_NOTE else "")
        + "Sources: " + "; ".join(f"PG #{s['ebook']} ({s['contents']}): {s['url']} sha256 {s['sha256']}"
                                  for s in sources)
        + ". Transcribers' notes in the e-texts: obvious misprints corrected, Sanskrit accents normalised to "
        "some extent, missing words supplied from the 1978 reprint, and light insertions marked with angle "
        "brackets <...> (kept). Deterministic cleanup by this ingester: PG header/footer/licence removed; "
        f"front matter (prospectus, preface, Mitra's introduction, contents) not included; hard-wrapped lines "
        f"joined; italics underscores removed ({st['italics_markup_removed']}); footnote marks removed and the "
        f"notes kept in extra.footnotes ({st['footnotes_attached']}); chapter titles, section headings and Mitra's "
        f"'Argument' chapter summaries ({st['arguments']}) moved out of the verse text into path / "
        "extra.chapter_title / extra.section / extra.chapter_argument (on the chapter's first passage); "
        f"illustration captions dropped ({st['illustrations_dropped']}). Paragraphs that are wholly Mitra's "
        f"bracketed explanations or headed 'Gloss'/'Commentary' ({st['gloss_paragraphs_to_notes']}), his 'NOTES' "
        f"after a chapter ({st['translator_note_paragraphs']}), tables ({st['tables_to_notes'] + st['indented_tables_to_notes']}) "
        f"and Sanskrit lines printed between verses ({st['devanagari_paragraphs_to_notes']}) go to extra.footnotes "
        f"of the passage they follow; his closing essays ('CONCLUSION', genealogy) and PG end notes are dropped "
        f"({st['back_matter_paragraphs_dropped']} paragraphs). A verse number printed inside the previous paragraph "
        f"is split off only when it is exactly the next number ({st['embedded_verse_numbers_split']}). A speaker line ('7. Agasti replied:--') "
        "and the paragraph that follows it form one passage. Mitra's parenthetical glosses are part of his printed "
        "translation and are kept. Devanagari words printed in Mitra's text are kept as transcribed. "
        + PG_LICENSE_NOTE
    )
    report = {"edition_id": EDITION_ID, "passages": len(rows), "stats": dict(st), "chapters": chap,
              "issues": res.issues, "defect": dr, "verbatim": [vok, vn, vfails], "sources": sources,
              "spot_check_sheet": str(sheet)}
    with EditionWriter(e, out_dir) as w:
        for ref, t, v, extra in rows:
            bname = BOOK_NAMES[v.book]
            chap_label = f"Chapter {v.ch}" + (f" — {v.title.title()}" if v.title else "")
            vl = f"{v.v}" + (f"–{v.end}" if v.end > v.v else "")
            w.add(Passage(ref=ref, text=t, path=[bname, chap_label, f"Verse {vl}"],
                          ref_label=f"Yoga-Vāsiṣṭha (Mitra) {v.book}.{v.ch}.{vl}", kind="verse", extra=extra))
    return report


def run(offline: bool = False) -> list[str]:
    rep = build(offline)
    (logs_dir() / "acq_b").mkdir(parents=True, exist_ok=True)
    (logs_dir() / "acq_b" / f"{EDITION_ID}.report.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("passages", "stats", "defect", "verbatim")}, ensure_ascii=False))
    return [EDITION_ID]


if __name__ == "__main__":
    run(offline="--offline" in sys.argv)
