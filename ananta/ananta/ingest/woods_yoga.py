"""J. H. Woods, *The Yoga-System of Patañjali* (Harvard Oriental Series 17, Cambridge, Mass. 1914) — the Yoga-sūtras,
Vyāsa's Yoga-bhāṣya and Vācaspati-miśra's Tattva-vaiśāradī in English — from the Internet Archive OCR of the
Toronto copy (item `yogasystemofpata00wooduoft`, NOT_IN_COPYRIGHT). See docs/ingest/WOODS_YOGA.md.

Woods prints the three layers in three sizes of type: sūtras (numbered, medium), the Comment (Vyāsa; large type,
line pitch ~78 px in the scan) and the Explanation (Vācaspati; small type, pitch ~66 px), with two-column foot-notes
(pitch ~56 px) at the page foot. The plain _djvu.txt loses the type sizes, so this ingester reads the `_djvu.xml`
line boxes and assigns each OCR paragraph to a layer by its lines' pitch and word height; a numbered line starts a
sūtra only if its words agree with the sūtra in Woods' synopsis (introduction). Three editions:

* `yoga-sutra.en.woods` — sūtras, ref `<pāda>.<sūtra>` (195 = Johnston's numbering).
* `yoga-sutra.cm.en.vyasa-woods` — the Comment, ref `<pāda>.<sūtra>.p<n>` (`<pāda>.0.p<n>` before the first sūtra).
  Woods prints Vyāsa's lead-in to a sūtra ("Now what means are there…?") before the sūtra; it is filed under that
  sūtra.
* `yoga-sutra.cm.en.vacaspati-woods` — the Explanation, same refs.

Cleanup is deterministic and counted in the meta: running heads, sheet signatures, foot-notes (dropped: the OCR
interleaves the two columns line by line, so they cannot be read), footnote reference digits glued to a word
('topic2'), hyphenation across lines (compound hyphens kept when the book itself prints the compound), paragraph
splits at page breaks and verse quotations set one line per OCR paragraph.
OCR errors are not corrected; every passage carries the quality gate's verdict (extra.quality.gate).
"""
from __future__ import annotations

import difflib
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET

from ..corpus import Edition, EditionWriter, Passage
from . import ia_ocr
from . import pd_scan_common as P

INGESTER = "ananta.ingest.woods_yoga"
IDENT = "yogasystemofpata00wooduoft"
TXT = f"{IDENT}_djvu.txt"
XML = f"{IDENT}_djvu.xml"
SUTRA_ED = "yoga-sutra.en.woods"
VYASA_ED = "yoga-sutra.cm.en.vyasa-woods"
VACASPATI_ED = "yoga-sutra.cm.en.vacaspati-woods"
COUNTS = {1: 51, 2: 55, 3: 55, 4: 34}          # Woods' sūtra numbering (= yoga-sutra.en.johnston)
PADA = {1: "Concentration (samādhi)", 2: "Means of attainment (sādhana)", 3: "Supernormal powers (vibhūti)",
        4: "Isolation (kaivalya)"}
BOOK = {"first": 1, "fiest": 1, "second": 2, "third": 3, "fourth": 4}
LICENSE = ("Public domain. James Haughton Woods (1864–1935), The Yoga-System of Patañjali, Harvard Oriental Series 17, "
           "Harvard University Press, Cambridge, Mass. 1914 (title page: '1914'). US: published 1914 → public domain. "
           "India: translator died 1935 → public domain (60 years p.m.a.). IA marks the item NOT_IN_COPYRIGHT.")
ATTRIBUTION = ("James Haughton Woods (tr.), The Yoga-System of Patañjali (Harvard Oriental Series 17, 1914); OCR text from "
               "the Internet Archive scan yogasystemofpata00wooduoft (University of Toronto, Robarts Library).")

V_PITCH, C_PITCH, NOTE_PITCH = 78.0, 66.0, 56.0
_HEAD = re.compile(r"(?i)(?:\bBoo[khlJ]\w*\s+[IVTl]+\b|^\s*\d{1,3}\s*\]|\[\s*\d{1,3}\s*$|\[\s*[—-]+\s*[ivxl]+\.|"
                   r"[ivxl]+\.\s*[\dlI]+\s*[—-]+\s*\])")
_BOOK = re.compile(r"^BOOK\s+(FIRST|FIEST|SECOND|THIRD|FOURTH)\s*$")
_NOTE_START = re.compile(r"^(?:\d{1,2}|[*†‡§])\s+\S")
_TERMINAL = re.compile(r"[.?!:;][\]\)'\"’”»]*$")
_GLUED_MARK = re.compile(r"(?:(?<=[a-z\]\)])|(?<=[a-z\]\)][.,;:]))([1-9])(?=[\s,.;:]|$)")
_END = re.compile(r"^APPENDIX")
_SIGNATURE = re.compile(r"(?i)\[\s*h\s*\.\s*o\s*\.\s*s\b")


@dataclass
class Line:
    page: int
    left: int
    right: int
    top: int
    h: float
    text: str
    cls: str = ""          # head | note | V (sūtra/Comment) | C (Explanation) | book
    short: bool = False    # ends well short of the measure (last line of a paragraph)
    para: int = 0          # the OCR's PARAGRAPH element (numbered through the book)
    base: float = 0        # median bottom of the words (brackets and capitals do not move it as they move top)
    indent: int = 0        # left edge minus the page's text margin (verse quotations are indented 250+ px)


def read_lines(xml: Path | bytes) -> list[list[Line]]:
    src = str(xml) if isinstance(xml, Path) else __import__("io").BytesIO(xml)
    pages: list[list[Line]] = []
    npara = 0
    for _ev, el in ET.iterparse(src, events=("end",)):
        if el.tag != "OBJECT":
            continue
        out = []
        for para in list(el.iter("PARAGRAPH")) or [el]:
            npara += 1
            for ln in para.iter("LINE"):
                ws = [w for w in ln.iter("WORD") if (w.text or "").strip()]
                if not ws:
                    continue
                cs = [[int(x) for x in (w.get("coords") or "0,0,0,0").split(",")[:4]] for w in ws]
                text = " ".join(w.text.strip() for w in ws)
                out.append(Line(len(pages), min(c[0] for c in cs), max(c[2] for c in cs), min(c[3] for c in cs),
                                statistics.median(c[1] - c[3] for c in cs), text, para=npara,
                                base=statistics.median(c[1] for c in cs)))
        pages.append(out)
        el.clear()
    return pages


def classify_page(lines: list[Line], st: Counter) -> None:
    """Mark running head, foot-notes and the layer (V = sūtra/Comment, C = Explanation) of each line."""
    if not lines:
        return
    if _HEAD.search(lines[0].text) and lines[0].top < 420:
        lines[0].cls = "head"
        st["running_heads"] += 1
    for ln in lines[-3:]:          # binder's sheet signature at the page foot: 'G [H.O.S. 17]'
        if _SIGNATURE.search(ln.text) and len(ln.text) < 25 and ln.top > 2800:
            ln.cls = "head"
            st["sheet_signatures"] += 1
    body = [ln for ln in lines if not ln.cls]
    ln_score: dict[int, float] = {}
    # foot-notes: a tail block at the page foot set at note pitch, after a larger gap, usually opening with a mark
    note_from = None
    for k in range(len(body) - 1, 0, -1):
        gap = body[k].top - body[k - 1].top
        tail = body[k:]
        tail_gaps = [b.top - a.top for a, b in zip(tail, tail[1:])]
        if body[k].top < 1800:
            break
        if (gap > 62 and all(g < 61 for g in tail_gaps) and (tail_gaps or body[k].h < 41)
                and (_NOTE_START.match(body[k].text) or gap > 75)):
            note_from = k
    if note_from is not None:
        for ln in body[note_from:]:
            ln.cls = "note"
            st["footnote_lines_dropped"] += 1
        body = body[:note_from]
    for i, ln in enumerate(body):
        if _BOOK.match(ln.text.strip()) or (ln.text.isupper() and len(ln.text) > 6 and ln.h > 44):
            ln.cls = "book"
            continue
        gaps = []
        if i > 0 and 0 < ln.top - body[i - 1].top < 100:
            gaps.append(ln.top - body[i - 1].top)
        if i + 1 < len(body) and 0 < body[i + 1].top - ln.top < 100:
            gaps.append(body[i + 1].top - ln.top)
        pitch = min(gaps, key=lambda g: abs(g - 72)) if gaps else None
        # score > 0: Comment/sūtra type; < 0: Explanation type
        score = (ln.h - 43.5) / 4.0
        if pitch is not None:
            score += (max(gaps) - 72.0) / 3.0 if len(gaps) == 2 and min(gaps) > 72 else (pitch - 72.0) / 3.0
        ln.cls = "V" if score > 0 else "C"
        ln_score[id(ln)] = score
    # one layer per OCR paragraph: the sum of its lines' scores decides (single lines are often misjudged)
    by_para: dict[int, list[Line]] = defaultdict(list)
    for ln in body:
        if ln.cls in ("V", "C"):
            by_para[ln.para].append(ln)
    for group in by_para.values():
        cls = "V" if sum(ln_score[id(x)] for x in group) > 0 else "C"
        for x in group:
            if x.cls != cls:
                st["layer_by_paragraph_vote"] += 1
                x.cls = cls
    text_lines = [x for x in body if x.cls in ("V", "C")]
    if text_lines:
        margin = min(x.left for x in text_lines)
        for x in text_lines:
            x.indent = x.left - margin
    for cls in ("V", "C"):
        rights = sorted(x.right for x in body if x.cls == cls)
        if rights:
            measure = rights[int(0.8 * (len(rights) - 1))]
            for x in body:
                if x.cls == cls:
                    x.short = x.right < measure - 110


@dataclass
class Seg:
    layer: str                 # sutra | vyasa | vacaspati
    pada: int
    sutra: int
    paras: list = field(default_factory=list)      # list[list[Line]]


def _sutra_start(text: str, expect: int) -> bool:
    m = re.match(r"^(\S{1,3}?)[.,]\s+\S", text)
    return bool(m) and expect in P.num_candidates(m.group(1))


_ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4}


def read_synopsis(text: str) -> dict[tuple[int, int], str]:
    """Woods' introduction lists every sūtra ('i. 1 Now the exposition of yoga …, i. 2 Yoga is …'). Its opening
    words confirm a numbered line in the body as the sūtra and not a numbered list item of the Comment."""
    starts = [m.start() for m in re.finditer(r"translated\s+in\s+groups", text)]
    if not starts:
        return {}
    region = text[starts[-1]:starts[-1] + 60000]
    ms = list(re.finditer(r"\b(i|ii|iii|iv)\s*\.\s+(\d{1,2})\s+(?=[A-Z\[(])", region))
    out: dict[tuple[int, int], str] = {}
    for m, nx in zip(ms, ms[1:] + [None]):
        body = re.split(r"\n\s*\n", region[m.end():nx.start() if nx else m.end() + 400])[0]
        out.setdefault((_ROMAN[m.group(1)], int(m.group(2))), re.sub(r"\s+", " ", body).strip())
    return out


def _words(t: str) -> list[str]:
    return re.findall(r"[a-z]{2,}", t.lower())


def _agrees(line: str, synopsis_entry: str | None) -> bool:
    """The line shares at least two words of four or more letters with the synopsis entry (which sometimes
    paraphrases the bracketed supplements). True when there is no entry."""
    if not synopsis_entry:
        return True
    a = {w for w in _words(re.sub(r"^\S{1,3}?[.,]\s+", "", line)) if len(w) >= 4}
    b = {w for w in _words(synopsis_entry) if len(w) >= 4}
    return len(a & b) >= min(2, len(a), len(b))


def segment(pages: list[list[Line]], st: Counter,
            synopsis: dict[tuple[int, int], str] | None = None) -> tuple[list[Seg], dict]:
    """Walk the body in reading order and cut it into sūtra / Comment / Explanation segments."""
    segs: list[Seg] = []
    pada, sutra, started, ended = 0, 0, False, False
    found: dict[int, list[int]] = defaultdict(list)
    cur: Seg | None = None
    pending: Seg | None = None          # Comment text after an Explanation block: lead-in to the next sūtra
    in_sutra = 0
    sutra_para = echo_para = -1

    def new(layer: str, s: int) -> Seg:
        nonlocal cur
        cur = Seg(layer, pada, s)
        segs.append(cur)
        return cur

    for page in pages:
        if ended:
            break
        for idx, ln in enumerate(page):
            nxt = page[idx + 1] if idx + 1 < len(page) else None
            if ln.cls in ("V", "C"):
                ln.text = strip_marks(ln.text, st)
            t = ln.text.strip()
            if not started:
                if t.startswith("May he, who, having abandoned"):
                    started, pada = True, 1
                    new("vyasa", 0)
                else:
                    continue
            if _END.match(t):
                ended = True
                break
            if ln.cls in ("head", "note"):
                continue
            if ln.cls == "book":
                m = _BOOK.match(t)
                if m and BOOK[m.group(1).lower()] == pada + 1:
                    pada, sutra = pada + 1, 0
                    cur, pending, in_sutra = None, None, 0
                    st["book_headings"] += 1
                continue
            if pada == 0:
                continue
            expect = sutra + 1
            hit = None
            if ln.h >= 41:
                # the next number, or the one after it when a sūtra is not printed on its own (3.20 is not set in
                # sūtra type; Woods' foot-note: 'This sutra is omitted by Vijñāna Bhikṣu')
                hit = next((n for n in (expect, expect + 1) if n <= COUNTS[pada] and _sutra_start(t, n)), None)
                if hit is not None and not _agrees(t, (synopsis or {}).get((pada, hit))):
                    st["numbered_line_not_the_sutra_per_synopsis"] += 1
                    hit = None
            if hit is not None:
                if hit != expect:
                    st["sutra_not_printed_separately"] += 1
                sutra = expect = hit
                found[pada].append(sutra)
                lead = pending
                pending = None
                seg = new("sutra", sutra)
                seg.paras.append([ln])
                in_sutra, sutra_para = 1, ln.para
                if lead is not None:          # the Comment's lead-in belongs to this sūtra
                    lead.sutra = sutra
                num = re.match(r"^\S{1,3}?[.,]\s+", t).end()
                rest = _after_sutra_end(t, num) or _sutra_stop(t, ln, nxt, num)
                if rest is not None:
                    in_sutra = 0
                    if rest:
                        seg.paras[-1] = [_with_text(ln, t[:len(t) - len(rest)].rstrip())]
                        new("vyasa", sutra).paras.append([_with_text(ln, rest)])
                continue
            if in_sutra and (ln.para == sutra_para or (not _sutra_end(cur.paras[-1][-1].text) and ln.h >= 41)):
                # The sūtra is set in its own type (pitch ~70 px, word height ~46 px) and may have two sentences
                # (3.17). The OCR paragraph sometimes runs on into the Comment and sometimes splits the sūtra
                # line by line, so the sūtra goes on until a stop where the line is short or the next line is in
                # Comment type (a stop is never followed by lines in the small Explanation type: h < 41).
                rest = _after_sutra_end(t) or _sutra_stop(t, ln, nxt)
                if rest is not None:
                    in_sutra = 0
                    if rest:
                        cur.paras[-1].append(_with_text(ln, t[:len(t) - len(rest)].rstrip()))
                        new("vyasa", sutra).paras.append([_with_text(ln, rest)])
                    else:
                        cur.paras[-1].append(ln)
                    continue
                cur.paras[-1].append(ln)
                in_sutra += 1
                if in_sutra > 6:
                    st["sutra_end_not_found"] += 1
                    in_sutra = 0
                continue
            if in_sutra and not _sutra_end(cur.paras[-1][-1].text):
                st["sutra_unterminated_at_paragraph_end"] += 1
            in_sutra = 0
            # Vācaspati opens his explanation by repeating the sūtra with its number ('19. [As a result of …')
            if sutra and ln.para != echo_para and _sutra_start(t, sutra) and cur is not None and cur.layer != "sutra":
                echo_para = ln.para
                st["explanation_opened_by_sutra_echo"] += 1
            layer = "vacaspati" if ln.para == echo_para else ("vyasa" if ln.cls == "V" else "vacaspati")
            if layer == "vyasa" and cur is not None and cur.layer == "vacaspati" and sutra < COUNTS[pada]:
                pending = new("vyasa", sutra)          # provisional; re-filed when the next sūtra starts
                pending.paras.append([ln])
                continue
            if cur is None or cur.layer != layer:
                if layer == "vacaspati":
                    pending = None         # the Comment block was not a lead-in: it stays with this sūtra
                new(layer, sutra).paras.append([ln])
                continue
            # paragraph break: the previous line ended a sentence well short of the measure
            last = cur.paras[-1][-1] if cur.paras and cur.paras[-1] else None
            # a quoted verse: indented lines, one OCR paragraph each, kept together
            verse = last is not None and last.indent >= 150 and ln.indent >= 150 and last.page == ln.page
            if last is None or (last.para != ln.para and not verse):
                cur.paras.append([ln])
            elif _TERMINAL.search(last.text) and last.short and not verse:
                cur.paras.append([ln])
            else:
                cur.paras[-1].append(ln)
    return segs, found


def _sutra_end(t: str) -> bool:
    """The text ends a sentence, or ends with the dash after which Vyāsa completes the sūtra (2.47)."""
    return bool(re.search(r"(?:[.?!][\]\)'\"’”]*|—)\s*$", t))


_STOP = re.compile(r"[.?!][\]\)'\"’”]*(?:\s+(?=[A-Z\[(«])|\s*$)")


_JUNK_TAIL = re.compile(r"[.?!]\s+[^A-Za-z\s]*[a-z]{0,2}[^A-Za-z\s]+$")     # 'Self. wv**"^' (scan noise after the stop)


def _sutra_stop(t: str, ln: Line, nxt: Line | None, start: int = 0) -> str | None:
    """Where the sūtra ends in this line: None = it goes on; '' = at the line's end; else the Comment text after it."""
    stops = [m for m in _STOP.finditer(t, start)]
    # Comment type: pitch ~78 px against the sūtra's ~70 (brackets shift a line's top, descenders its base, so
    # the smaller of the two gaps is used), or word height >= 48.5 px against ~46
    comment_next = (nxt is None or min(nxt.base - ln.base, nxt.top - ln.top) >= 75 or nxt.h >= 48.5)
    if _JUNK_TAIL.search(t[start:]):
        return ""
    if not stops:                      # a short last line without a stop ('… for the sight of the self-')
        return "" if (ln.short and comment_next) else None
    if stops[-1].end() == len(t):
        return "" if (ln.short or comment_next) else None
    if comment_next:
        return t[stops[0].end():]
    return None


def _after_sutra_end(t: str, start: int = 0) -> str:
    """Text after the sūtra's closing stop when the Comment runs on in the same line ('verbal-communication, i.')."""
    t = t[start:]
    m = re.search(r"(?:[.?!][\]\)]?|,)\s+(?=(?:i|ii|iii|iv)\.\s+[A-Z])", t)
    if not m or m.end() >= len(t):
        return ""
    return t[m.end():]


def _with_text(ln: Line, text: str) -> Line:
    return Line(ln.page, ln.left, ln.right, ln.top, ln.h, text, ln.cls, ln.short, ln.para, ln.base, ln.indent)


def strip_marks(text: str, st: Counter) -> str:
    """Footnote reference digits glued to a word ('topic2 commences', 'separately.2') — the notes are dropped."""
    out, n = _GLUED_MARK.subn("", text)
    st["footnote_marks_removed"] += n
    return out


def build(pages: list[list[Line]], url_txt: str, url_xml: str, sha_xml: str, imprint: str,
          out_dir: Path | None = None, ref_vocab: set | None = None,
          synopsis: dict[tuple[int, int], str] | None = None) -> dict:
    st: Counter = Counter()
    for page in pages:
        classify_page(page, st)
    segs, found = segment(pages, st, synopsis)
    book_lines = [ln.text for pg in pages for ln in pg if ln.cls in ("V", "C")]
    vocab = ia_ocr.Vocab(book_lines, ref_vocab or set())

    def para_text(lines: list[Line]) -> str:
        return strip_marks(ia_ocr.join_lines([x.text for x in lines], vocab, st), st)

    sutras: dict[str, str] = {}
    printed: dict[str, str] = {}
    comm: dict[str, dict[str, list]] = {"vyasa": defaultdict(list), "vacaspati": defaultdict(list)}
    order: list[str] = []
    n_sutra_segs = 0
    for si, s in enumerate(segs):
        n_sutra_segs += s.layer == "sutra"
        ref = f"{s.pada}.{s.sutra}"
        if ref not in order:
            order.append(ref)
        if s.layer == "sutra":
            t = para_text([x for p in s.paras for x in p])
            m = re.match(r"^(\S{1,3}?)[.,]\s+", t)
            printed[ref] = m.group(1) if m else ""
            sutras[ref] = t[m.end():] if m else t
        else:
            for p in s.paras:
                t = para_text(p)
                if re.search(r"[A-Za-z]{3}", t):
                    comm[s.layer][ref].append((si, n_sutra_segs, t))
    # A paragraph that ends without a stop goes on in the next one: within one segment (page breaks, the OCR's
    # one-paragraph-per-line verse) whatever the next one starts with; across segments of the layer (an
    # Explanation block wrongly cut into the Comment) only with a lower-case start and never across a sūtra (a
    # lead-in such as 'Now, among those who follow the vehement method,' is not continued by the comment after it).
    for layer in comm:
        for ref, ps in comm[layer].items():
            merged: list[str] = []
            prev = None
            for si, ns, t in ps:
                if merged and not _TERMINAL.search(merged[-1]) and (
                        si == prev[0] or (ns == prev[1] and re.match(r"[a-z]", t))):
                    merged[-1] = (merged[-1][:-1] + t) if merged[-1].endswith("-") else merged[-1] + " " + t
                    st["paragraph_rejoins"] += 1
                else:
                    merged.append(t)
                prev = (si, ns)
            comm[layer][ref] = merged
    missing = {p: sorted(set(range(1, COUNTS[p] + 1)) - set(found.get(p, []))) for p in COUNTS}
    n_found = sum(len(set(v)) for v in found.values())
    # cross-check: Vācaspati repeats each sūtra ('… in the following sūtra: 12. The restriction of …')
    echo = 0
    for ref, t in sutras.items():
        words = re.sub(r"^\S+\s+", "", t).split()[:3]
        if words and any(" ".join(words) in x for x in comm["vacaspati"].get(ref, [])):
            echo += 1

    # cross-check: the introduction's synopsis prints every sūtra again (a second OCR reading, sometimes paraphrased)
    agree = 0
    for ref, t in sutras.items():
        e = (synopsis or {}).get(tuple(int(x) for x in ref.split(".")))
        if e and difflib.SequenceMatcher(None, _words(t.replace("-", "")), _words(e.replace("-", ""))).ratio() >= 0.8:
            agree += 1

    def ref_sort(r: str):
        a, b = r.split(".")
        return int(a), int(b)

    vnote = (f"sūtras found {n_found}/195 (pāda counts {dict((p, len(set(v))) for p, v in found.items())}); missing "
             f"{ {p: m for p, m in missing.items() if m} or 'none'}; sūtra text echoed in Vācaspati's explanation "
             f"{echo}/{len(sutras)}; sūtra wording agrees (word similarity >= 0.8) with the introduction's synopsis for "
             f"{agree}/{len(sutras)} (the synopsis sometimes paraphrases or breaks off). Numbering is Woods' (= yoga-sutra.en.johnston, 195 sūtras); yoga-sutra.sa.dcs "
             f"holds 186.")
    common = dict(lang="en", source_id="internet-archive", source_url=url_xml, license=LICENSE,
                  rights_class="redistributable", attribution=ATTRIBUTION, author="J. H. Woods", year="1914",
                  script="Latn", validated=False, ingester=INGESTER, validation_notes=vnote)
    cleanup = (f"Uncorrected OCR (IA {IDENT}; layers assigned from the _djvu.xml line boxes, sha256 {sha_xml}; plain "
               f"text {url_txt}); title page read as {imprint!r}. Deterministic cleanup only, counts: "
               f"{dict(sorted(st.items()))}. Foot-notes are dropped (two-column OCR interleaved line by line). OCR "
               f"errors are left as printed by the OCR; each passage carries extra.quality.gate "
               f"(ananta/ingest/quality_gate.py). retrieval=study until the gate is validated for these editions.")
    out = {}
    eds = [
        (Edition(edition_id=SUTRA_ED, work_id="yoga-sutra", title="Yoga-sūtra — tr. J. H. Woods (1914)", kind="translation",
                 ref_system="pāda.sūtra (195 sūtras, Woods = Johnston numbering)",
                 completeness="complete" if n_found == 195 else "partial", notes=cleanup, **common),
         [(r, sutras[r]) for r in sorted(sutras, key=ref_sort)], "verse"),
    ]
    for eid, layer, who in ((VYASA_ED, "vyasa", "Vyāsa's Yoga-bhāṣya"),
                            (VACASPATI_ED, "vacaspati", "Vācaspati-miśra's Tattva-vaiśāradī")):
        items = [(f"{r}.p{k}", t) for r in sorted(comm[layer], key=ref_sort) for k, t in enumerate(comm[layer][r], 1)]
        eds.append((Edition(edition_id=eid, work_id="yoga-sutra", title=f"Yoga-sūtra — {who}, tr. J. H. Woods (1914)",
                            kind="commentary-translation", commentary_on="yoga-sutra",
                            ref_system="pāda.sūtra.p<n>: paragraphs on each sūtra; <pāda>.0.p<n> = before the first "
                                       "sūtra of a pāda (Vyāsa's lead-in to a sūtra is filed under that sūtra)",
                            completeness="complete" if n_found == 195 else "partial", notes=cleanup, **common),
                    items, "commentary"))
    for ed, items, kind in eds:
        with EditionWriter(ed, out_dir) as w:
            for ref, text in items:
                pada, s = int(ref.split(".")[0]), ref.split(".")[1]
                label = {"verse": "Yoga-sūtra", "commentary": "Yoga-sūtra"}[kind]
                path = [f"Pāda {pada} — {PADA[pada]}", f"Sūtra {s}" if s != "0" else "Introduction"]
                who = "" if kind == "verse" else (" (Vyāsa, tr. Woods)" if ed.edition_id == VYASA_ED
                                                  else " (Vācaspati, tr. Woods)")
                w.add(Passage(ref=ref, text=text, path=path, kind=kind,
                              ref_label=f"{label} {pada}.{s}{who if kind != 'verse' else ' (Woods)'}",
                              extra={"quality": {"ocr": "uncorrected OCR (IA scan of the 1914 edition)"},
                                     **({"printed_number": printed.get(ref, "")} if kind == "verse" else {})}))
        out[ed.edition_id] = len(items)
    return {"passages": out, "found": n_found, "missing": missing, "echo": echo, "synopsis_agree": agree,
            "stats": dict(st)}


def run(offline: bool = False, out_dir: Path | None = None) -> dict:
    meta = P.ia_metadata(IDENT, offline)
    if "NOT_IN_COPYRIGHT" not in str(meta.get("metadata", {}).get("possible-copyright-status", "")):
        raise ValueError(f"{IDENT}: IA does not mark the item NOT_IN_COPYRIGHT")
    P.check_ia_date(meta, 1929)
    url_txt, text, _raw = P.ia_text(IDENT, TXT, offline)
    imprint = ia_ocr.check_imprint(text, r"YOGA-SYSTEM\s+OF\s+PATANJALI[\s\S]{0,900}?1914", window=8000)
    url_xml, _x, raw_xml = P.ia_text(IDENT, XML, offline)
    pages = read_lines(raw_xml)
    return build(pages, url_txt, url_xml, P.sha256(raw_xml), imprint, out_dir, ia_ocr.reference_vocab(),
                 read_synopsis(text))


if __name__ == "__main__":
    import sys
    r = run(offline="--offline" in sys.argv)
    print({k: v for k, v in r.items()})
