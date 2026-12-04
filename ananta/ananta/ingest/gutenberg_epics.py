"""Mahābhārata, Rāmāyaṇa, Purāṇas and Hindu story literature in public-domain English translations,
from Project Gutenberg (official PGLAF mirror https://gutenberg.pglaf.org/). See
docs/ingest/GUTENBERG_EPICS.md.

This module holds the two big epics and the entry point:
  * Mahābhārata, tr. Kisari Mohan Ganguli (1883–1896): PG ebooks 15474–15477 (4 volumes, 18 books)
        -> mahabharata.en.ganguli
  * Rāmāyaṇa of Vālmīki, tr. Ralph T. H. Griffith (verse, 1870–1874): PG ebook 24869
        -> ramayana-valmiki.en.griffith
Further editions: `gutenberg_dutt` (M. N. Dutt's prose Rāmāyaṇa, Viṣṇu Purāṇa, Harivaṃśa) and
`gutenberg_stories` (Tawney's Kathāsaritsāgara, Ryder's Twenty-two Goblins, Arnold's Hitopadeśa,
Milman's Nala and other episodes). Run all with `python -m ananta.ingest.gutenberg_epics [job ...]`;
the report goes to logs/gutenberg_epics_report.json.

Ganguli refs are `<book>.<section>.p<n>` with the section number as printed ("SECTION XXXIII" -> 33,
the bare "33" headings of books 8–11 and 16–18 likewise). That is the Calcutta/vulgate sectioning of
the translation, NOT critical-edition adhyāya numbering, so the ref_system differs from DCS's.
Other passage kinds inside a section: `.c<n>` colophons ("So ends the tenth section ...",
"The end of Virata Parva"), `.e<n>` bracketed notes of the e-text editor J. B. Hare, `.n<k>` the
translator's footnote number k (footnotes are numbered per book in the e-text and collected at the
end of each book; each is filed under the section whose paragraph carries the marker "[k]").
The translator's preface (book 1 front matter) is kept as kind "note", refs `preface.p<n>`.

Validation (`validate_ganguli`, run automatically): all 18 books present; per-book section numbering
checked for gaps/duplicates/order; section lists compared with the table of contents of the PG HTML
edition (volumes 1–2; volumes 3–4 have no HTML/TOC on PG, so they are compared with PG's earlier
2005 release of the same files instead); footnote markers vs. footnotes; 10 random passages checked
verbatim against the independent HTML/old-release text; boilerplate and empty-passage scan.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir, logs_dir
from ..textutil import word_count
from . import gutenberg_common as G
from .fetch import get

INGESTER = "ananta.ingest.gutenberg_epics"

# =============================================================================================
# Mahābhārata — Ganguli
# =============================================================================================

GANGULI_VOLUMES = [15474, 15475, 15476, 15477]
GANGULI_EDITION = "mahabharata.en.ganguli"
GANGULI_REF_SYSTEM = ("ganguli book.section.paragraph (Calcutta/vulgate sectioning; "
                      "NOT critical-edition numbering)")

GANGULI_BOOKS = {
    1: "Adi Parva", 2: "Sabha Parva", 3: "Vana Parva", 4: "Virata Parva", 5: "Udyoga Parva",
    6: "Bhishma Parva", 7: "Drona Parva", 8: "Karna Parva", 9: "Shalya Parva", 10: "Sauptika Parva",
    11: "Stri Parva", 12: "Santi Parva", 13: "Anusasana Parva", 14: "Aswamedha Parva",
    15: "Asramavasika Parva", 16: "Mausala Parva", 17: "Mahaprasthanika Parva",
    18: "Svargarohanika Parva",
}
# books whose section headings are bare numbers ("1", "2", ...) in this e-text (Mantra Caitanya's
# digitisation); all other books print "SECTION <roman>".
BARE_NUMBER_BOOKS = {8, 9, 10, 11, 16, 17, 18}

# title-page / running-head paragraphs that separate books inside a volume; never text
_TITLE_PARAS = {
    "the mahabharata", "of", "by", "krishna-dwaipayana vyasa", "kisari mohan ganguli", "[1883-1896]",
    "translated into english prose from the original sanskrit text", "part i", "part ii", "part iii",
}
_CREDIT = re.compile(r"^(Scanned|Proofed|Produced|Additional proofing|Reproofed)\b", re.I)
_SECTION = re.compile(r"^SECTION\s+([IVXLCDM]+)(?:\s*-\s*([IVXLCDM]+))?\.?$", re.I)
_BARE = re.compile(r"^(\d{1,3})$")
_SUBPARVA = re.compile(r"^\(([^()]*?(?:Parva|parva|Samvada)[^()]*?)\)$")
_COLOPHON = re.compile(
    r"^(\(?(So ends|And so ends|Thus ends|Here ends|The end of|END OF)\b.*|"
    r"\[End of the Bhagavad Gita\]|The Eighteen parvas of the Mahabharata are thus complete\.|"
    r"\(Anusasana Parva Continued in Volume [IVXL]+\))$", re.I)
_EDITOR_NOTE = re.compile(r"^\(?\[(NOTE:)?.*(--JBH|--John Bruno Hare)\.?\]\)?$", re.S)
_MARKER = re.compile(r"\[(\d+)\]")
_NOTE = re.compile(r"^(\d+)\.\s+(.*)$", re.S)


@dataclass
class GSection:
    book: int
    num: int
    label: str                       # "Section XXXIII"
    printed: str                     # heading as printed
    line: int
    volume: int
    subparva: str | None = None      # printed "(... Parva)" line under the heading, if any
    subparva_last: str | None = None # most recent printed sub-parva heading in this book
    items: list = field(default_factory=list)   # (kind, text, line)
    extra: dict = field(default_factory=dict)


@dataclass
class GBook:
    num: int
    volume: int
    title_printed: str = ""
    credits: list = field(default_factory=list)
    sections: list = field(default_factory=list)
    notes: dict = field(default_factory=dict)        # footnote number -> text
    note_dupes: list = field(default_factory=list)
    preface: list = field(default_factory=list)


def _subparva_name(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip().rstrip(",")
    s = re.sub(r"\s*,?\s*continued$", "", s, flags=re.I).strip().rstrip(",")
    return s


def parse_ganguli_volume(vol: int) -> tuple[list[GBook], G.PGText]:
    url, text = G.fetch_text(vol)
    pg = G.split_pg(vol, url, text)
    lines = pg.body.split("\n")
    line_off = pg.header.count("\n")   # body line 0 is the START line (1-based: line_off + 1)
    starts = [(i, int(m.group(1))) for i, l in enumerate(lines) if (m := re.match(r"^BOOK (\d+)\s*$", l))]
    books = []
    for k, (i0, bnum) in enumerate(starts):
        i1 = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
        seg = "\n".join(lines[i0 + 1:i1])
        paras = G.paragraphs(seg, line0=line_off + i0 + 2)
        books.append(_parse_book(bnum, vol, paras))
    return books, pg


def _parse_book(bnum: int, vol: int, paras: list[G.Para]) -> GBook:
    b = GBook(bnum, vol)
    sec: GSection | None = None
    mode = "front"
    last_sub = None
    expect_bare = 1
    for idx, p in enumerate(paras):
        raw = p.text.strip()
        etext_label = None
        lm = re.match(r"^(SECTION\s+[IVXLCDM]+)\s*\n\s*\[\((.+?)\)\]\s*$", raw, re.I)
        if lm and mode != "notes":
            # e.g. "SECTION XXV\n [(Bhagavad Gita Chapter I)]" — label added by the e-text editor
            raw, etext_label = lm.group(1), lm.group(2)
        flat = re.sub(r"\s+", " ", raw)
        low = flat.lower()
        if mode == "notes":
            m = _NOTE.match(raw)
            if m:
                n = int(m.group(1))
                if n in b.notes:
                    b.note_dupes.append(n)
                    n = f"{n}~dup"
                b.notes[n] = G.unwrap(m.group(2))
                last_note = n
            elif low in _TITLE_PARAS or _CREDIT.match(flat) or flat.upper() == flat:
                continue   # title page of the next book / trailing headings
            elif b.notes:
                b.notes[last_note] += "\n\n" + G.unwrap(raw)
            continue
        if flat == "FOOTNOTES":
            mode = "notes"
            continue
        if mode == "front":
            if flat in ("TRANSLATOR’S PREFACE", "TRANSLATOR'S PREFACE"):
                mode = "preface"
                continue
        if mode == "preface":
            if flat == "THE MAHABHARATA":
                mode = "front"
            else:
                b.preface.append((G.unwrap(raw), p.line))
            continue
        # section heading?
        m = _SECTION.match(flat)
        mb = _BARE.match(flat) if bnum in BARE_NUMBER_BOOKS else None
        if m or (mb and int(mb.group(1)) == expect_bare):
            if m:
                num = G.roman_to_int(m.group(1))
                printed = flat
                label = "Section " + m.group(1).upper() + (f"-{m.group(2).upper()}" if m.group(2) else "")
            else:
                num = int(mb.group(1))
                expect_bare = num + 1
                printed = flat
                label = "Section " + G.int_to_roman(num)
            sec = GSection(bnum, num, label, printed, p.line, vol)
            if m and m.group(2):
                sec.extra["covers_sections"] = [num, G.roman_to_int(m.group(2))]
            if mb:
                sec.extra["printed_heading"] = flat
            if etext_label:
                sec.extra["etext_label"] = etext_label + " (added by the e-text editor, not Ganguli's)"
                gm = re.match(r"Bhagavad Gita,? Chapter ([IVXL]+)$", etext_label)
                if gm:
                    sec.extra["alt_refs"] = {"bhagavad-gita chapter": str(G.roman_to_int(gm.group(1)))}
            # sub-parva line immediately after the heading
            if idx + 1 < len(paras):
                nm = _SUBPARVA.match(re.sub(r"\s+", " ", paras[idx + 1].text.strip()))
                if nm:
                    sec.subparva = _subparva_name(nm.group(1))
                    last_sub = sec.subparva
            sec.subparva_last = last_sub
            b.sections.append(sec)
            mode = "body"
            continue
        if mode == "front":
            if _CREDIT.match(flat):
                b.credits.append(flat)
            elif low not in _TITLE_PARAS and not b.title_printed:
                b.title_printed = flat
            continue
        # body
        if _SUBPARVA.match(flat) and sec.items == [] and sec.subparva:
            continue  # the sub-parva line already recorded
        if low in _TITLE_PARAS or flat.upper() in ("THE MAHABHARATA",):
            continue
        if _CREDIT.match(flat) and len(flat) < 200:
            continue
        if _COLOPHON.match(flat) and len(flat) < 160 and re.search(r"parva|section|gita|complete", flat, re.I):
            sec.items.append(("colophon", flat, p.line))
        elif _EDITOR_NOTE.match(flat):
            sec.items.append(("editor-note", flat, p.line))
        else:
            sec.items.append(("prose", G.unwrap(raw), p.line))
    return b


# known defects of the e-text, recorded on the affected passages (extra.quality) — never "fixed"
GANGULI_QUALITY = {
    (1, 175): "e-text defect: the text of sections CLXXV–CLXXVII is scrambled (passages interleaved "
              "mid-sentence, e.g. 'over picturesque marascetic penances'); inherited from the scan.",
    (1, 177): "e-text defect: heading 'Section CLXXVII' is printed before CLXXVI and its text is "
              "scrambled with that of CLXXV/CLXXVI (page-order error inherited from the scan).",
    (1, 176): "e-text defect: printed after CLXXVII; text scrambled, with a gap marked '(???--JBH)' by "
              "the e-text editor.",
    (2, 66): "e-text: the heading of section LXVII is missing in the e-text (and in PG's HTML edition); "
             "its text is presumably contained in this section.",
    (7, 53): "e-text: headings of sections LIV and LV are missing in the e-text (and in PG's HTML edition); "
             "their text is presumably contained in this section.",
    (7, 188): "e-text: the heading of section CLXXXIX is missing in the e-text (and in PG's HTML edition); "
              "its text is presumably contained in this section.",
    (12, 34): "printed heading 'SECTION XXXIV-XXXV': one section covering both numbers.",
    (12, 363): "the source edition has no section CCCLXIV (e-text editor's note).",
}


def _label(book: int, sec: int, para: str | None = None) -> str:
    s = f"Mahābhārata (Ganguli) {book}.{sec}"
    return s + (f" {para}" if para else "")


def ganguli_records(books: list[GBook]) -> list[Passage]:
    out: list[Passage] = []
    for b in books:
        bpath = f"Book {b.num} — {GANGULI_BOOKS[b.num]}"
        if b.preface:
            for i, (t, _) in enumerate(b.preface, 1):
                out.append(Passage(ref=f"preface.p{i}", text=t, path=["Translator's Preface"],
                                   kind="note", ref_label=f"Mahābhārata (Ganguli), Translator's Preface ¶{i}",
                                   extra={"note_by": "Kisari Mohan Ganguli (translator)",
                                          "front_matter": True}))
        # note anchors: first paragraph (in reading order) that carries the marker
        anchor: dict[int, tuple[GSection, str]] = {}
        all_anchors: dict[int, list[str]] = defaultdict(list)
        para_refs: dict[tuple[int, int], str] = {}
        for s in b.sections:
            pn = 0
            for j, (kind, t, line) in enumerate(s.items):
                if kind == "prose":
                    pn += 1
                    ref = f"{b.num}.{s.num}.p{pn}"
                    para_refs[(id(s), j)] = ref
                    for mk in _MARKER.findall(t):
                        k = int(mk)
                        all_anchors[k].append(ref)
                        anchor.setdefault(k, (s, ref))
        notes_by_sec: dict[int, list[int]] = defaultdict(list)
        orphan = []
        for k in sorted(x for x in b.notes if isinstance(x, int)):
            if k in anchor:
                notes_by_sec[id(anchor[k][0])].append(k)
            else:
                orphan.append(k)
        # orphan notes (no marker found): file under the section of the preceding anchored note
        for k in orphan:
            prev = [x for x in anchor if x < k]
            tgt = anchor[max(prev)][0] if prev else b.sections[0]
            notes_by_sec[id(tgt)].append(k)
        for s in b.sections:
            path = [bpath] + ([s.subparva] if s.subparva else []) + [s.label]
            q = GANGULI_QUALITY.get((b.num, s.num))
            base_extra = {"volume_ebook": s.volume}
            if s.subparva_last and not s.subparva:
                base_extra["subparva_last_printed"] = s.subparva_last
            base_extra.update(s.extra)
            if q:
                base_extra["quality"] = q
            pn = cn = en = 0
            for j, (kind, t, line) in enumerate(s.items):
                extra = dict(base_extra, source_line=line)
                if kind == "prose":
                    pn += 1
                    ref = f"{b.num}.{s.num}.p{pn}"
                    mks = [int(x) for x in _MARKER.findall(t)]
                    if mks:
                        extra["notes"] = [f"{b.num}.{anchor[k][0].num}.n{k}" for k in mks if k in anchor]
                    if "--JBH" in t or "-JBH]" in t:
                        extra["quality"] = ((extra.get("quality", "") + " ").lstrip() +
                                            "contains a bracketed remark of the e-text editor (JBH).")
                    out.append(Passage(ref=ref, text=t, path=path, kind="prose",
                                       ref_label=_label(b.num, s.num, f"¶{pn}"), extra=extra))
                elif kind == "colophon":
                    cn += 1
                    out.append(Passage(ref=f"{b.num}.{s.num}.c{cn}", text=t, path=path, kind="colophon",
                                       ref_label=_label(b.num, s.num, "(colophon)"), extra=extra))
                else:
                    en += 1
                    extra["note_by"] = "J. B. Hare (e-text editor)"
                    out.append(Passage(ref=f"{b.num}.{s.num}.e{en}", text=t, path=path, kind="note",
                                       ref_label=_label(b.num, s.num, "(e-text editor's note)"), extra=extra))
            for k in sorted(notes_by_sec.get(id(s), [])):
                extra = dict(base_extra, note_number=k, note_by="Kisari Mohan Ganguli (translator)",
                             anchor_refs=all_anchors.get(k, []))
                extra.pop("quality", None)
                if k not in anchor:
                    extra["quality"] = "no marker for this footnote found in the text; filed after the preceding note"
                if "JBH" in b.notes[k]:
                    extra["quality"] = ((extra.get("quality", "") + " ").lstrip() +
                                        "contains a remark of the e-text editor (JBH).")
                if f"{k}~dup" in b.notes:
                    extra["also_numbered_note"] = b.notes[f"{k}~dup"]
                out.append(Passage(ref=f"{b.num}.{s.num}.n{k}", text=b.notes[k], path=path, kind="note",
                                   ref_label=_label(b.num, s.num, f"note {k}"), extra=extra))
    return out


def _runs(nums: list[int]) -> list[list[int]]:
    """Split a sequence of section numbers into books where the numbering restarts at 1."""
    books: list[list[int]] = []
    for n in nums:
        if n == 1 or not books:
            books.append([])
        books[-1].append(n)
    return books


def _html_sections(html: str) -> tuple[list[list[int]], list[list[int]]]:
    """(headings in the HTML body, entries of the HTML table of contents), split into books."""
    toc = []
    for it in re.findall(r'<p class="toc">\s*<a href="#[^"]+">\s*(.*?)\s*</a>', html, re.S):
        m = re.match(r"^SECTION ([IVXLCDM]+)$", re.sub(r"<[^>]+>", "", it).strip(), re.I)
        if m:
            toc.append(G.roman_to_int(m.group(1)))
    body = re.sub(r'(?s)<p class="toc">.*?</p>', "", html)
    heads = [G.roman_to_int(x) for x in
             re.findall(r">\s*SECTION\s+([IVXLCDM]+)(?:-[IVXLCDM]+)?\.?\s*<", body, re.I)]
    return _runs(heads), _runs(toc)


def _old_release_sections(vol: int) -> tuple[str, str, dict[int, list[int]]] | None:
    """Section headings per book in PG's first (2005) release of the volume (old/ folder)."""
    try:
        files = G.listing(vol, "old/")
    except Exception:
        return None
    cand = [f for f in files if f.endswith(f"-{vol}.txt")]
    if not cand:
        return None
    url = G.ebook_dir(vol) + "old/" + cand[0]
    t = G.normalize_newlines(get(url, min_interval=G.MIN_INTERVAL, binary=True).decode("utf-8", "replace"))
    out: dict[int, list[int]] = defaultdict(list)
    book = None
    lines = t.split("\n")
    for i, l in enumerate(lines):
        m = re.match(r"^BOOK (\d+)\s*$", l)
        if m:
            book = int(m.group(1))
            continue
        s = l.strip()
        m = _SECTION.match(s)
        if m and book:
            out[book].append(G.roman_to_int(m.group(1)))
        elif book in BARE_NUMBER_BOOKS and _BARE.match(s) and i and not lines[i - 1].strip() \
                and i + 1 < len(lines) and not lines[i + 1].strip():
            n, last = int(s), (out[book][-1] if out[book] else 0)
            if last < n <= last + 3:
                out[book].append(n)
    return url, t, out


def validate_ganguli(books: list[GBook], data_path) -> dict:
    report: dict = {"books": {}, "problems": [], "spot_checks": []}
    got = sorted(b.num for b in books)
    report["all_18_books"] = got == list(range(1, 19))
    if not report["all_18_books"]:
        report["problems"].append(f"books present: {got}")
    indep: dict[int, tuple[str, list[int]]] = {}
    tocs: dict[int, list[int]] = {}
    check_texts = []
    for vol in GANGULI_VOLUMES:
        vbooks = [b.num for b in books if b.volume == vol]
        h = G.fetch_html(vol)
        if h:
            check_texts.append(G.html_to_text(h[1]))
            heads, toc = _html_sections(h[1])
            if len(heads) == len(vbooks):
                for bn, lst in zip(vbooks, heads):
                    indep[bn] = (f"section headings of PG's HTML edition ({h[0]})", lst)
            else:
                report["problems"].append(f"vol {vol}: HTML has {len(heads)} heading runs, expected {len(vbooks)}")
            if len(toc) == len(vbooks):
                tocs.update(zip(vbooks, toc))
        else:
            old = _old_release_sections(vol)
            if old:
                url, txt, d = old
                check_texts.append(txt)
                for bn in vbooks:
                    indep[bn] = (f"section headings of PG's 2005 release ({url}); PG has no HTML/TOC for this volume",
                                 d.get(bn, []))
    total = 0
    for b in sorted(books, key=lambda x: x.num):
        nums = [s.num for s in b.sections]
        total += len(nums)
        mx = max(nums)
        missing = sorted(set(range(1, mx + 1)) - set(nums))
        dup = sorted(n for n, c in Counter(nums).items() if c > 1)
        disorder = [(nums[i], nums[i + 1]) for i in range(len(nums) - 1) if nums[i + 1] != nums[i] + 1
                    and nums[i + 1] not in missing and nums[i] + 1 not in missing]
        src, lst = indep.get(b.num, ("none", []))
        markers = set()
        for s in b.sections:
            for kind, t, _ in s.items:
                if kind == "prose":
                    markers.update(int(x) for x in _MARKER.findall(t))
        notes = {k for k in b.notes if isinstance(k, int)}
        empty = sum(1 for s in b.sections if not any(k == "prose" for k, _, _ in s.items))
        row = {
            "name": GANGULI_BOOKS[b.num], "volume_ebook": b.volume, "sections": len(nums),
            "highest_section": mx, "missing_numbers": missing, "duplicate_numbers": dup,
            "out_of_order": disorder, "independent_list": src, "independent_count": len(lst),
            "matches_independent_list": lst == nums,
            "only_in_etext": sorted(set(nums) - set(lst)), "only_in_independent": sorted(set(lst) - set(nums)),
            "independent_duplicates": sorted(n for n, c in Counter(lst).items() if c > 1),
            "footnotes": len(notes), "footnote_markers": len(markers),
            "notes_without_marker": sorted(notes - markers), "markers_without_note": sorted(markers - notes),
            "duplicate_note_numbers": b.note_dupes, "sections_without_prose": empty,
        }
        if b.num in tocs:
            row["html_toc_entries"] = len(tocs[b.num])
            row["html_toc_lacks"] = sorted(set(nums) - set(tocs[b.num]))
        report["books"][b.num] = row
        if lst != nums:
            report["problems"].append(f"book {b.num}: e-text headings differ from {src}: "
                                      f"only in e-text {row['only_in_etext']}, only in independent "
                                      f"{row['only_in_independent']}, independent duplicates {row['independent_duplicates']}")
        if empty:
            report["problems"].append(f"book {b.num}: {empty} sections without prose")
    report["total_sections"] = total
    recs = list(iter_passages(data_path))
    report["passages"] = len(recs)
    report["words"] = sum(word_count(r["text"]) for r in recs)
    report["empty_passages"] = sum(1 for r in recs if not r["text"].strip())
    report["boilerplate_hits"] = G.find_boilerplate(r["text"] for r in recs)
    ok, det = G.spot_check(recs, check_texts, k=10)
    report["spot_checks"] = det
    report["spot_checks_passed"] = ok
    report["kinds"] = dict(Counter(r["kind"] for r in recs))
    return report


def ingest_ganguli() -> tuple[str, dict]:
    books: list[GBook] = []
    pgs: dict[int, G.PGText] = {}
    for vol in GANGULI_VOLUMES:
        bs, pg = parse_ganguli_volume(vol)
        books.extend(bs)
        pgs[vol] = pg
    credits = {b.num: b.credits for b in books}
    e = Edition(
        edition_id=GANGULI_EDITION, work_id="mahabharata",
        title="The Mahabharata of Krishna-Dwaipayana Vyasa — translated into English prose by Kisari Mohan Ganguli",
        lang="en", kind="translation", source_id=G.SOURCE_ID,
        source_url=", ".join(G.ebook_dir(v) for v in GANGULI_VOLUMES),
        license=G.license_text("1883–1896"), rights_class="redistributable",
        attribution=G.attribution("Kisari Mohan Ganguli", "1883–1896", GANGULI_VOLUMES),
        ref_system=GANGULI_REF_SYSTEM, author="Kisari Mohan Ganguli", year="1883–1896",
        ingester=INGESTER,
        notes=(
            "Published by Pratap Chandra Roy, Bharata Press, Calcutta, 1883–1896 (translator's name withheld "
            "until completion). E-text: sacred-texts.com / Distributed Proofreaders (J. B. Hare; books 8–11 and "
            "16–18 scanned and proofed by Mantra Caitanya; vol. 3 reproofed by David King), released by "
            "Project Gutenberg as ebooks #15474 (books 1–3), #15475 (4–7), #15476 (8–12), #15477 (13–18). "
            "E-text credits per book: " + json.dumps(credits, ensure_ascii=False) + ". "
            "Paths: [Book, printed sub-parva heading (only where the e-text prints one under the section "
            "heading; extra.subparva_last_printed carries the most recent one otherwise), Section]. "
            "Footnote markers '[k]' are kept in the text as given; extra.notes links a paragraph to its "
            "footnotes. Books 8–11 and 16–18 have no footnotes in this e-text. Bracketed remarks by the "
            "e-text editor ('--JBH') are kept as given and flagged in extra.quality. " + G.PG_LICENSE_NOTE),
    )
    recs = ganguli_records(books)
    with EditionWriter(e) as w:
        for p in recs:
            w.add(p)
    data_path = corpus_dir() / f"{GANGULI_EDITION}.jsonl.gz"
    rep = validate_ganguli(books, data_path)
    _finish(e, rep, _ganguli_verdict(rep))
    return GANGULI_EDITION, rep


def _ganguli_verdict(rep: dict) -> tuple[str, bool, str]:
    b = rep["books"]
    gaps = {k: v["missing_numbers"] for k, v in b.items() if v["missing_numbers"]}
    order = {k: v["out_of_order"] for k, v in b.items() if v["out_of_order"]}
    # a section the independent witness has but the e-text lacks would be a real loss
    lost = {k: v["only_in_independent"] for k, v in b.items() if v["only_in_independent"]}
    differ = {k: {"only_in_etext": v["only_in_etext"], "independent_duplicates": v["independent_duplicates"]}
              for k, v in b.items() if not v["matches_independent_list"]}
    toc_lacks = {k: v["html_toc_lacks"] for k, v in b.items() if v.get("html_toc_lacks")}
    counts = ", ".join(f"{k}:{v['sections']}" for k, v in sorted(b.items()))
    fn_ok = all(not v["notes_without_marker"] and not v["markers_without_note"] for v in b.values())
    ok = (rep["all_18_books"] and not lost and rep["empty_passages"] == 0 and not rep["boilerplate_hits"]
          and rep["spot_checks_passed"] == len(rep["spot_checks"]) and fn_ok)
    notes = (
        f"All 18 books present: {rep['all_18_books']}. Sections per book (headed in the e-text): {counts}; "
        f"total {rep['total_sections']} sections. Independent check of the section lists: vols 1–2 against the "
        f"section headings of PG's HTML edition — identical for books 1–7; vols 3–4 (no HTML/TOC on PG) against "
        f"PG's 2005 release — no section of the old release is missing here ({'none lost' if not lost else 'LOST: ' + str(lost)}); "
        f"differences {differ or 'none'} are heading errors of the 2005 release that the current release corrected "
        f"(book 11: old release lacks heading 13; books 13/14: a misprinted numeral appears twice). PG's HTML table "
        f"of contents omits {toc_lacks or 'nothing'} although the HTML body has those headings. "
        f"Numbering gaps in the e-text: {gaps or 'none'} — 2.67, 7.54–55 and 7.189 are headings missing from the "
        f"e-text (and from PG's HTML); their text is presumably merged into 2.66, 7.53 and 7.188 (flagged in "
        f"extra.quality). 12.35 is printed together with 12.34 ('SECTION XXXIV-XXXV'); 12.364 does not exist in "
        f"the source edition (e-text editor's note). Out of order: {order or 'none'} (Adi 'Section CLXXVII' "
        f"printed before CLXXVI; the text of 1.175–1.177 is scrambled in the scan — kept as given, flagged). "
        f"Footnote markers and footnotes agree in every book: {fn_ok} (books 8–11 and 16–18 have no footnotes "
        f"in this e-text). Spot checks: {rep['spot_checks_passed']}/{len(rep['spot_checks'])} random passages "
        f"found verbatim in the independent HTML/2005 text. Empty passages: {rep['empty_passages']}; PG "
        f"boilerplate in passages: {len(rep['boilerplate_hits'])}.")
    return ("complete", ok, notes)


def _finish(e: Edition, rep: dict, verdict: tuple[str, bool, str]) -> None:
    """Write completeness/validated/validation_notes into the meta file written by EditionWriter."""
    meta_p = corpus_dir() / f"{e.edition_id}.meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    meta["completeness"], meta["validated"], meta["validation_notes"] = verdict
    meta["stats"]["words"] = rep.get("words")
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


# =============================================================================================
# Rāmāyaṇa — Griffith (verse)
# =============================================================================================

GRIFFITH_EBOOK = 24869
GRIFFITH_EDITION = "ramayana-valmiki.en.griffith"
GRIFFITH_REF_SYSTEM = ("griffith book.canto.paragraph (Griffith's own canto numbering of his 1870–74 verse "
                       "translation, Books I–VI; not critical-edition sarga numbering)")
GRIFFITH_BOOKS = {1: "Bāla Kāṇḍa", 2: "Ayodhyā Kāṇḍa", 3: "Araṇya Kāṇḍa", 4: "Kiṣkindhā Kāṇḍa",
                  5: "Sundara Kāṇḍa", 6: "Yuddha Kāṇḍa"}
_G_FN = re.compile(r"\((\d+)\)")


def _griffith_parse():
    url, text = G.fetch_text(GRIFFITH_EBOOK)
    pg = G.split_pg(GRIFFITH_EBOOK, url, text)
    body = pg.body
    lines = body.split("\n")
    # locate the main divisions (after the contents list)
    def find(pat, start=0):
        for i in range(start, len(lines)):
            if re.match(pat, lines[i]):
                return i
        return None
    inv = find(r"^INVOCATION\.")
    app = find(r"^APPENDIX\.\s*$", inv)
    idx = find(r"^INDEX OF PRINCIPAL NAMES\s*$", app)
    fn = find(r"^FOOTNOTES\s*$", idx)
    toc_lines = lines[:inv]
    # table of contents: canto numbers per book
    toc: dict[int, list[int]] = defaultdict(list)
    book = None
    for l in toc_lines:
        m = re.match(r"^(BOOK|Book) ([IVX]+)\.", l)
        if m:
            book = G.roman_to_int(m.group(2))
            continue
        if l.startswith("APPENDIX"):
            book = None
        m = re.match(r"^\s+Canto ([IVXLC]+)\.", l)
        if m and book:
            toc[book].append(G.roman_to_int(m.group(1)))
    # footnotes
    notes: dict[int, str] = {}
    cur = None
    for p in G.paragraphs("\n".join(lines[fn + 1:])):
        # a note starts with its number (indented 1-8 spaces; sometimes preceded by a stray '_' of
        # the italics markup); numbers run 1..N, so only the expected next number starts a note
        m = re.match(r"^(_?)\s{1,8}(\d{1,4})\s+(.*)$", p.text, re.S)
        if m and int(m.group(2)) == (cur or 0) + 1:
            cur = int(m.group(2))
            body = m.group(1) + m.group(3)
            first, _, rest = body.partition("\n")
            is_verse = bool(rest) and all(len(x.strip()) < 50 for x in body.split("\n"))
            notes[cur] = G.strip_italics(G.verse_lines(body) if is_verse else G.unwrap(body))
        elif cur is not None:
            t = p.text
            is_verse = t.count("\n") >= 1 and all(len(x.strip()) < 50 for x in t.split("\n"))
            notes[cur] += "\n\n" + G.strip_italics(G.verse_lines(t) if is_verse else G.unwrap(t))
    # main text: invocation + books
    units = []   # (book, canto, label, title, [paras])
    book, cur_unit = 0, None
    for p in G.paragraphs("\n".join(lines[inv:app])):
        t = p.text.strip()
        m = re.match(r"^BOOK ([IVX]+)\.(\(\d+\))?\s*$", t)
        if m:
            book = G.roman_to_int(m.group(1))
            cur_unit = None
            if m.group(2):
                units.append([book, 0, "Book heading", "", [("heading-note", t, p.line)]])
            continue
        m = re.match(r"^Canto ([IVXLC]+)\.\s*(.*)$", t)
        if m and "\n" not in t:
            title = _G_FN.sub("", m.group(2)).strip()
            cur_unit = [book, G.roman_to_int(m.group(1)), f"Canto {m.group(1)}", title, []]
            if _G_FN.search(m.group(2)):
                cur_unit[4].append(("heading-note", t, p.line))
            units.append(cur_unit)
            continue
        if t.startswith("INVOCATION."):
            cur_unit = [0, 0, "Invocation", "", [("heading-note", t, p.line)]]
            units.append(cur_unit)
            continue
        if cur_unit is None:
            cur_unit = [book, 0, "Book heading", "", []]
            units.append(cur_unit)
        cur_unit[4].append(("verse", t, p.line))
    # appendix and additional notes (Griffith's)
    appendix = G.paragraphs("\n".join(lines[app + 1:idx]))
    return pg, toc, units, notes, appendix


def _griffith_records(units, notes, appendix) -> tuple[list[Passage], dict]:
    out: list[Passage] = []
    anchors: dict[int, str] = {}
    note_home: dict[int, tuple] = {}
    for u in units:
        for kind, t, _ in u[4]:
            pass
    stats = {"cantos": defaultdict(list)}
    for book, canto, label, title, items in units:
        if book and canto:
            stats["cantos"][book].append(canto)
        if book == 0:
            path = ["Invocation"]
            refbase = "0.inv"
        elif canto == 0:
            path = [f"Book {G.int_to_roman(book)} — {GRIFFITH_BOOKS[book]}"]
            refbase = f"{book}.0"
        else:
            path = [f"Book {G.int_to_roman(book)} — {GRIFFITH_BOOKS[book]}",
                    f"{label}" + (f" — {title.rstrip('.')}" if title else "")]
            refbase = f"{book}.{canto}"
        pn = 0
        unit_notes = []
        for kind, t, line in items:
            txt = G.strip_italics(G.verse_lines(t))
            if kind == "heading-note":
                # 'INVOCATION.(1)' / 'BOOK V.(787)': only the note marker matters
                for mk in _G_FN.findall(t):
                    unit_notes.append(int(mk))
                    anchors.setdefault(int(mk), f"{refbase}")
                continue
            pn += 1
            ref = f"{refbase}.p{pn}"
            mks = [int(x) for x in _G_FN.findall(txt) if int(x) in notes]
            for k in mks:
                anchors.setdefault(k, ref)
                if k not in unit_notes:
                    unit_notes.append(k)
            lab = ("Rāmāyaṇa (Griffith), Invocation" if book == 0 else
                   f"Rāmāyaṇa (Griffith) {G.int_to_roman(book)}.{canto}" if canto else
                   f"Rāmāyaṇa (Griffith) Book {G.int_to_roman(book)}") + f" ¶{pn}"
            extra = {"source_line": line}
            if mks:
                extra["notes"] = [f"{refbase}.n{k}" for k in mks]
            out.append(Passage(ref=ref, text=txt, path=path, kind="verse", ref_label=lab, extra=extra))
        for k in unit_notes:
            if k in note_home:
                continue
            note_home[k] = refbase
            out.append(Passage(ref=f"{refbase}.n{k}", text=notes[k], path=path, kind="note",
                               ref_label=(f"Rāmāyaṇa (Griffith) {refbase}, note {k}"
                                          if book else f"Rāmāyaṇa (Griffith), Invocation, note {k}"),
                               extra={"note_number": k, "note_by": "R. T. H. Griffith (translator)",
                                      "anchor_ref": anchors.get(k)}))
    # appendix: Griffith's summary of the Uttarakāṇḍa, comparative versions of canto I.14 and his
    # Additional Notes — kept as notes (translator's apparatus), not as Vālmīki's text
    sec, sn = "Appendix", 0
    lang = None      # the Appendix quotes Schlegel's Latin, Gorresio's Italian and Fauche's French canto I.14
    for p in appendix:
        t = p.text.strip()
        flat = re.sub(r"\s+", " ", t)
        if flat == "ADDITIONAL NOTES.":
            sec, sn, lang = "Additional Notes", 0, None
            continue
        if flat.startswith("Caput XIV. RATIO"):
            lang = "la"
        elif flat.startswith("Caput XIV. IL MEZZO"):
            lang = "it"
        elif flat == "XIV." and sec == "Appendix":
            lang = "fr"
        sn += 1
        is_verse = all(len(l.strip()) < 60 for l in t.split("\n")) and t.count("\n") >= 1
        txt = G.strip_italics(G.verse_lines(t) if is_verse else G.unwrap(t))
        slug = "app" if sec == "Appendix" else "addnotes"
        mks = [int(x) for x in _G_FN.findall(txt) if int(x) in notes and int(x) not in note_home]
        extra = {"note_by": "R. T. H. Griffith (translator)", "back_matter": True, "source_line": p.line}
        if mks:
            extra["notes"] = [f"{slug}.n{k}" for k in mks]
        out.append(Passage(ref=f"{slug}.p{sn}", text=txt, path=[sec], kind="note", lang=lang,
                           ref_label=f"Rāmāyaṇa (Griffith), {sec} ¶{sn}", extra=extra))
        if flat in ("SCHLEGEL.", "GORRESIO.", "HIPPOLYTE FAUCHE."):
            lang = None
        for k in mks:
            if k in note_home:
                continue
            note_home[k] = slug
            out.append(Passage(ref=f"{slug}.n{k}", text=notes[k], path=[sec], kind="note",
                               ref_label=f"Rāmāyaṇa (Griffith), {sec}, note {k}",
                               extra={"note_number": k, "note_by": "R. T. H. Griffith (translator)",
                                      "anchor_ref": f"{slug}.p{sn}", "back_matter": True}))
    stats["unplaced_notes"] = sorted(set(notes) - set(note_home))
    return out, stats


def ingest_griffith() -> tuple[str, dict]:
    pg, toc, units, notes, appendix = _griffith_parse()
    recs, st = _griffith_records(units, notes, appendix)
    e = Edition(
        edition_id=GRIFFITH_EDITION, work_id="ramayana-valmiki",
        title="The Rámáyan of Válmíki — translated into English verse by Ralph T. H. Griffith",
        lang="en", kind="translation", source_id=G.SOURCE_ID, source_url=G.ebook_dir(GRIFFITH_EBOOK),
        license=G.license_text("1870–1874"), rights_class="redistributable",
        attribution=G.attribution("Ralph T. H. Griffith", "1870–1874", GRIFFITH_EBOOK),
        ref_system=GRIFFITH_REF_SYSTEM, author="Ralph T. H. Griffith", year="1870–1874", ingester=INGESTER,
        notes=("London: Trübner & Co.; Benares: E. J. Lazarus and Co., 1870–1874 (5 vols). Books I–VI in verse; "
               "Griffith gives no translation of the Uttarakāṇḍa (only a prose summary in his Appendix, kept here "
               "as kind 'note'). Griffith himself omitted a number of cantos (see validation_notes); his numbering "
               "is kept as printed. Passages are verse paragraphs (stanza groups as printed), refs "
               "<book>.<canto>.p<n>; the Invocation is 0.inv.p<n>. Footnote markers '(k)' are kept in the text "
               "(numbered through the whole work); notes are filed as <book>.<canto>.n<k>. PG plain-text italics "
               "markup (_..._) removed. The Index of Principal Names is not ingested. " + G.PG_LICENSE_NOTE),
    )
    with EditionWriter(e) as w:
        for p in recs:
            w.add(p)
    data_path = corpus_dir() / f"{GRIFFITH_EDITION}.jsonl.gz"
    rep = {"books": {}, "problems": []}
    for b in range(1, 7):
        got = st["cantos"].get(b, [])
        exp = toc.get(b, [])
        rep["books"][b] = {"cantos": len(got), "toc_cantos": len(exp), "matches_toc": got == exp,
                           "highest": max(got) if got else None,
                           "omitted_numbers": sorted(set(range(1, max(got) + 1)) - set(got)) if got else []}
    rep["total_cantos"] = sum(v["cantos"] for v in rep["books"].values())
    rep["unplaced_notes"] = st["unplaced_notes"]
    recs2 = list(iter_passages(data_path))
    rep["passages"] = len(recs2)
    rep["words"] = sum(word_count(r["text"]) for r in recs2)
    rep["empty_passages"] = sum(1 for r in recs2 if not r["text"].strip())
    rep["boilerplate_hits"] = G.find_boilerplate(r["text"] for r in recs2)
    h = G.fetch_html(GRIFFITH_EBOOK)
    ok, det = G.spot_check(recs2, [G.html_to_text(h[1])] if h else [pg.body], k=10)
    rep["spot_checks"], rep["spot_checks_passed"] = det, ok
    rep["kinds"] = dict(Counter(r["kind"] for r in recs2))
    allmatch = all(v["matches_toc"] for v in rep["books"].values())
    omitted = {b: v["omitted_numbers"] for b, v in rep["books"].items() if v["omitted_numbers"]}
    notes_txt = (f"Cantos per book: {', '.join(f'{b}:{v['cantos']}' for b, v in rep['books'].items())} "
                 f"(total {rep['total_cantos']}); identical to the file's own table of contents: {allmatch}. "
                 f"Canto numbers Griffith skipped (also absent from his contents): {omitted}. "
                 f"Footnotes not anchored: {len(rep['unplaced_notes'])}. Spot checks against PG's HTML edition: "
                 f"{ok}/{len(det)}. Empty passages: {rep['empty_passages']}; boilerplate hits: "
                 f"{len(rep['boilerplate_hits'])}. Complete as published by Griffith (Books I–VI; no Uttarakāṇḍa "
                 f"translation) — marked 'partial' relative to the full Rāmāyaṇa.")
    valid = allmatch and rep["empty_passages"] == 0 and not rep["boilerplate_hits"] and ok == len(det)
    _finish(e, rep, ("partial", valid, notes_txt))
    return GRIFFITH_EDITION, rep


# =============================================================================================
# entry point
# =============================================================================================

def run(only: list[str] | None = None) -> list[str]:
    from . import gutenberg_dutt, gutenberg_stories
    jobs = [("ganguli", ingest_ganguli), ("griffith", ingest_griffith)]
    jobs += gutenberg_dutt.JOBS + gutenberg_stories.JOBS
    made, report = [], {}
    rp = logs_dir() / "gutenberg_epics_report.json"
    if rp.exists():
        try:
            report = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            report = {}
    for name, fn in jobs:
        if only and name not in only:
            continue
        res = fn()
        for eid, rep in (res if isinstance(res, list) else [res]):
            made.append(eid)
            report[eid] = rep
            print(f"{eid}: {rep.get('passages')} passages, {rep.get('words')} words", file=sys.stderr)
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return made


if __name__ == "__main__":
    for x in run(sys.argv[1:] or None):
        print(x)
