"""Manmatha Nath Dutt's prose translations (Calcutta, 1891–1897) from Project Gutenberg
(PGLAF mirror; transcribed by James Simmons from Internet Archive / Google Books scans):

  * Rāmāyaṇa, all seven kāṇḍas (1891–1894): PG ebooks 57265, 57826, 60188, 62496
        -> ramayana-valmiki.en.dutt      refs <kanda>.<section>.p<n>
  * Viṣṇu Purāṇa, "based on Professor H. H. Wilson's translation" (1896): PG ebook 66208
        -> vishnu-purana.en.dutt         refs <part>.<section>.p<n>
  * Harivaṃśa, "translated literally into English prose" (1897): PG ebook 61937
        -> harivamsha.en.dutt            refs <division>.<chapter>.p<n>   (1 = Harivaṃśa/Viṣṇu parvas,
                                                                          2 = Bhaviṣya parva)

One parser serves all three: column-0 division headings (kāṇḍa / PART / parva), column-0 section or
chapter headings, prose paragraphs, end-of-division colophons, and the translator's footnotes —
superscript-numbered notes collected at the end of each section (Rāmāyaṇa, Harivaṃśa) or "[n]" notes
collected at the end of the book (Viṣṇu Purāṇa). Front matter (title pages, publisher's
introductions, the tables of contents, transcriber's notes) is not ingested; the tables of contents
are used to validate the section lists.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from ..textutil import word_count
from . import gutenberg_common as G

INGESTER = "ananta.ingest.gutenberg_dutt"
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
_SUPMAP = {c: str(i) for i, c in enumerate(SUP)}
_SUP_MARK = re.compile(rf"(?<=[^\s{SUP}])([{SUP}]+)")
_SUP_NOTE = re.compile(rf"^\s{{0,6}}([{SUP}]+)\s+(.*)$", re.S)
_BR_MARK = re.compile(r"\[(\d+)\]")
_BR_NOTE = re.compile(r"^\[(\d+)\]\s+(.*)$", re.S)


def sup_int(s: str) -> int:
    return int("".join(_SUPMAP[c] for c in s))


@dataclass
class Spec:
    edition_id: str
    work_id: str
    title: str
    ebooks: list[int]
    year: str
    ref_system: str
    label: str                                   # "Rāmāyaṇa (Dutt)"
    divisions: list[tuple[str, int, str]]        # (regex for a column-0 heading, number, display name)
    section_re: str                              # column-0 heading; group 1 roman, optional group 2 title
    section_word: str                            # "Section" / "Chapter"
    note_style: str                              # "sup" | "bracket-end"
    toc_re: str                                  # TOC entry regex (group 1 roman)
    toc_div_re: list[tuple[str, int]]            # TOC division lines -> division number
    notes: str = ""
    preface_note: str = ""
    expect_complete: bool = True
    multiline_heads: bool = False                # chapter titles may wrap onto a second line


@dataclass
class DSection:
    div: int
    num: int
    label: str
    title: str
    line: int
    ebook: int
    items: list = field(default_factory=list)    # (kind, text, line, extra)


def _flat(t: str) -> str:
    # a hyphen at a line end in the e-text ("high-\nsouled") flattens to "high- souled": rejoin as "high-souled"
    # (whitespace only; whether the printer meant a compound or a broken word is not guessed)
    return re.sub(r"(?<=[^\W\d_])- (?=[a-z])", "-", re.sub(r"\s+", " ", t)).strip()


def parse(spec: Spec):
    sections: list[DSection] = []
    toc: dict[int, list[int]] = defaultdict(list)
    end_notes: dict[int, str] = {}
    texts = []
    div_re = [(re.compile(rx), n, name) for rx, n, name in spec.divisions]
    sec_re = re.compile(spec.section_re)
    for eb in spec.ebooks:
        url, text = G.fetch_text(eb)
        pg = G.split_pg(eb, url, text)
        texts.append(pg.body)
        lines = pg.body.split("\n")
        off = pg.header.count("\n")
        # table of contents (indented entries with dotted leaders, or "Section I.—" summaries)
        tdiv = None
        for l in lines:
            for rx, n in spec.toc_div_re:
                if re.match(rx, l):
                    tdiv = n
            m = re.match(spec.toc_re, l)
            if m and tdiv:
                try:
                    toc[tdiv].append(G.roman_to_int(m.group(1)))
                except ValueError:
                    toc[tdiv].append(-1)    # misprinted numeral in the contents (e.g. 'XXXN')
        paras = G.paragraphs(pg.body, line0=off + 1)
        cur_div, sec = None, None
        started = False
        mode = "body"
        for p in paras:
            raw = p.text
            first = raw.split("\n", 1)[0]
            flat = _flat(raw)
            if re.search(r"\.{6,}", raw):
                continue                                    # table of contents
            dm = None
            if first == first.lstrip():
                for rx, n, name in div_re:
                    if rx.match(flat):
                        dm = (n, name)
                        break
            if dm:
                cur_div = dm[0]
                continue
            one_line = "\n" not in raw.strip()
            sm = (sec_re.match(flat) if first == first.lstrip() and
                  (one_line or (spec.multiline_heads and flat.upper() == flat)) else None)
            if sm and cur_div is not None:
                gd = sm.groupdict()
                rom = gd.get("rom")
                title = (gd.get("title") or "").strip()
                bad = None
                if rom is None:                       # unnumbered opening unit ("THE PRELUDE.")
                    num, rom = 0, None
                else:
                    try:
                        num = G.roman_to_int(rom)
                    except ValueError:
                        num, bad = -1, rom
                if bad:
                    # misprinted numeral: number it after the previous section, flag it
                    prev = sections[-1].num if sections and sections[-1].div == cur_div else 0
                    num = prev + 1
                label = f"{spec.section_word} {rom}" if rom else _flat(sm.group(0)).title().rstrip(".")
                sec = DSection(cur_div, num, label, title, p.line, eb)
                if gd.get("mark"):
                    sec.head_marks = [sup_int(gd["mark"])]
                if bad:
                    sec.items.append(("flag", f"printed heading '{flat}' has a misprinted numeral; numbered "
                                              f"{num} from its position", p.line, {}))
                sections.append(sec)
                started = True
                continue
            if not started or sec is None:
                continue
            if spec.note_style == "bracket-end" and _BR_NOTE.match(raw.strip()):
                mode = "endnotes"
            if mode == "endnotes":
                m = _BR_NOTE.match(raw.strip())
                if m:
                    k = int(m.group(1))
                    end_notes[k] = G.strip_italics(G.unwrap(m.group(2)))
                    last = k
                elif end_notes:
                    end_notes[last] += "\n\n" + G.strip_italics(G.unwrap(raw))
                continue
            if spec.note_style == "sup":
                m = _SUP_NOTE.match(raw) if raw[:1] == " " else None
                if m:
                    sec.items.append(("note", G.strip_italics(G.unwrap(m.group(2))), p.line,
                                      {"note_number": sup_int(m.group(1))}))
                    continue
                if raw.startswith("      ") and sec.items and sec.items[-1][0] == "note":
                    k, t, ln, ex = sec.items[-1]
                    sec.items[-1] = (k, t + "\n\n" + G.strip_italics(G.unwrap(raw)), ln, ex)
                    continue
            if re.match(r"^(THE )?END\b|^END OF\b", flat) and len(flat) < 80:
                sec.items.append(("colophon", flat, p.line, {}))
                continue
            if raw.startswith("    ") and len(flat) < 40 and flat.isupper():
                continue                                    # stray running heads
            sec.items.append(("prose", G.strip_italics(G.unwrap(raw)), p.line, {}))
    return sections, toc, end_notes, texts


def renumber(sections: list[DSection]) -> list[str]:
    """Dutt's printed section numerals contain misprints (garbled or transposed numerals such as CXI for
    XCI, which his own contents list repeats). Where a run of up to four headings breaks the sequence and
    the following heading resumes it exactly (prev, X, Y, prev+3), the run is numbered prev+1, prev+2 from
    its position; the printed heading is kept in extra.printed_heading and the change is flagged. Other
    irregularities (skipped numbers, numbers printed twice) are kept as printed and flagged."""
    changes = []
    by = defaultdict(list)
    for s in sections:
        by[s.div].append(s)
    for div, secs in by.items():
        prev = None
        i = 0
        while i < len(secs):
            s = secs[i]
            if s.num == 0 or prev is None or s.num == prev + 1:
                prev = s.num if s.num else prev
                if prev is None and s.num:
                    prev = s.num
                i += 1
                continue
            fixed = False
            for j in range(i + 1, min(i + 5, len(secs) + 1)):
                resume = secs[j].num if j < len(secs) else None
                run = secs[i:j]
                at_end = resume is None and len(run) == 1 and s.num < prev   # last heading, numeral repeated
                if (resume == prev + len(run) + 1 or at_end) and \
                        all(r.num != prev + k + 1 for k, r in enumerate(run)):
                    for k, r in enumerate(run):
                        r.printed_num = r.num
                        r.num = prev + k + 1
                        r.items.insert(0, ("flag", f"printed heading '{r.label}' is out of sequence; numbered "
                                                   f"{r.num} from its position (between {prev} and {resume})",
                                           r.line, {}))
                        changes.append(f"{div}.{r.num} (printed '{r.label}')")
                    prev = prev + len(run)
                    i = j
                    fixed = True
                    break
            if not fixed:
                s.items.insert(0, ("flag", f"printed heading '{s.label}' does not follow {prev} (numbering as "
                                           f"printed in the book and its contents list; kept)", s.line, {}))
                prev = max(prev, s.num) if s.num > prev else prev
                i += 1
    return changes


def _move_stray_notes(spec: Spec, sections: list[DSection]) -> None:
    """A note printed at the end of section k whose marker sits in section k-1 (page boundary): move it."""
    if spec.note_style != "sup":
        return
    def marks(s):
        out = set()
        for kind, t, _, _ in s.items:
            if kind == "prose":
                out.update(sup_int(x) for x in _SUP_MARK.findall(t))
        return out
    for i in range(1, len(sections)):
        cur, prev = sections[i], sections[i - 1]
        mc, mp = marks(cur), marks(prev)
        have_prev = {ex["note_number"] for k, _, _, ex in prev.items if k == "note"}
        keep = []
        for it in cur.items:
            if it[0] == "note" and it[3]["note_number"] not in mc and it[3]["note_number"] in mp \
                    and it[3]["note_number"] not in have_prev:
                prev.items.append(it)
            else:
                keep.append(it)
        cur.items = keep


def records(spec: Spec, sections: list[DSection], end_notes: dict[int, str]) -> tuple[list[Passage], dict]:
    out: list[Passage] = []
    divname = {n: name for _, n, name in spec.divisions}
    st = {"markers": 0, "notes": 0, "unmatched_notes": [], "markers_without_note": []}
    # end-note anchoring (bracket style): first paragraph carrying the marker
    anchor: dict[int, tuple[int, str]] = {}
    if end_notes:
        for si, s in enumerate(sections):
            pn = 0
            for kind, t, _, _ in s.items:
                if kind == "prose":
                    pn += 1
                    for mk in _BR_MARK.findall(t):
                        anchor.setdefault(int(mk), (si, f"{s.div}.{s.num}.p{pn}"))
    notes_for = defaultdict(list)
    for k in sorted(end_notes):
        if k in anchor:
            notes_for[anchor[k][0]].append(k)
        else:
            st["unmatched_notes"].append(k)
            notes_for[len(sections) - 1].append(k)
    for si, s in enumerate(sections):
        shown = (f"{spec.section_word} {G.int_to_roman(s.num)}" if getattr(s, "printed_num", None) is not None
                 else s.label)
        path = [divname[s.div], shown + (f" — {s.title.rstrip('.')}" if s.title else "")]
        base = f"{s.div}.{s.num}"
        lab = f"{spec.label} {base}"
        flags = [t for k, t, _, _ in s.items if k == "flag"]
        sec_extra = {"volume_ebook": s.ebook}
        if flags:
            sec_extra["quality"] = " ".join(flags)
        if getattr(s, "printed_num", None) is not None:
            sec_extra["printed_heading"] = s.label
        markers_here: dict[int, str] = {k: base for k in getattr(s, "head_marks", [])}
        pn = cn = 0
        for kind, t, line, ex in s.items:
            if kind == "prose":
                pn += 1
                ref = f"{base}.p{pn}"
                extra = dict(sec_extra, source_line=line)
                mks = ([sup_int(x) for x in _SUP_MARK.findall(t)] if spec.note_style == "sup"
                       else [int(x) for x in _BR_MARK.findall(t)])
                for k in mks:
                    markers_here.setdefault(k, ref)
                st["markers"] += len(mks)
                if mks:
                    extra["notes"] = [f"{base}.n{k}" for k in mks]
                out.append(Passage(ref=ref, text=t, path=path, kind="prose", ref_label=f"{lab} ¶{pn}", extra=extra))
            elif kind == "colophon":
                cn += 1
                out.append(Passage(ref=f"{base}.c{cn}", text=t, path=path, kind="colophon",
                                   ref_label=f"{lab} (colophon)", extra=dict(sec_extra, source_line=line)))
        if spec.note_style == "sup":
            for kind, t, line, ex in s.items:
                if kind != "note":
                    continue
                k = ex["note_number"]
                st["notes"] += 1
                extra = {"note_number": k, "note_by": "M. N. Dutt (translator/editor)", "source_line": line,
                         "anchor_ref": markers_here.get(k)}
                if k not in markers_here:
                    st["unmatched_notes"].append(f"{base}.n{k}")
                    extra["quality"] = "no marker with this number found in the section"
                out.append(Passage(ref=f"{base}.n{k}", text=t, path=path, kind="note",
                                   ref_label=f"{lab}, note {k}", extra=extra))
            have = {ex["note_number"] for kind, _, _, ex in s.items if kind == "note"}
            st["markers_without_note"] += [f"{base}:{k}" for k in markers_here if k not in have]
        else:
            for k in notes_for.get(si, []):
                st["notes"] += 1
                out.append(Passage(ref=f"{base}.n{k}", text=end_notes[k], path=path, kind="note",
                                   ref_label=f"{lab}, note {k}",
                                   extra={"note_number": k, "note_by": "M. N. Dutt (translator/editor)",
                                          "anchor_ref": anchor.get(k, (None, None))[1]}))
            st["markers_without_note"] += [f"{base}:{k}" for k in markers_here if k not in end_notes]
    return out, st


def ingest(spec: Spec) -> tuple[str, dict]:
    sections, toc, end_notes, texts = parse(spec)
    toc_raw = {d: list(v) for d, v in toc.items()}
    changes = renumber(sections)
    _move_stray_notes(spec, sections)
    recs, st = records(spec, sections, end_notes)
    st["renumbered"] = changes
    e = Edition(
        edition_id=spec.edition_id, work_id=spec.work_id, title=spec.title, lang="en", kind="translation",
        source_id=G.SOURCE_ID, source_url=", ".join(G.ebook_dir(n) for n in spec.ebooks),
        license=G.license_text(spec.year), rights_class="redistributable",
        attribution=G.attribution("Manmatha Nath Dutt", spec.year, spec.ebooks),
        ref_system=spec.ref_system, author="Manmatha Nath Dutt", year=spec.year, ingester=INGESTER,
        notes=spec.notes + " Superscript/[n] footnote markers are kept in the text as given; extra.notes links a "
              "paragraph to its notes. PG plain-text italics markup (_..._) removed. Front matter (title "
              "pages, publisher's introduction, contents, transcriber's notes) not ingested. " + G.PG_LICENSE_NOTE)
    with EditionWriter(e) as w:
        for p in recs:
            w.add(p)
    rep = validate(spec, sections, toc_raw, st)
    from .gutenberg_epics import _finish
    _finish(e, rep, rep.pop("_verdict"))
    return spec.edition_id, rep


def validate(spec: Spec, sections, toc, st) -> dict:
    rep: dict = {"divisions": {}, "problems": []}
    by = defaultdict(list)          # printed numbers (comparable with the printed contents list)
    inferred = defaultdict(list)    # numbers used in refs
    for s in sections:
        if s.num:                      # unit 0 (a prelude) has no entry in the contents numbering
            pn = getattr(s, "printed_num", None)
            by[s.div].append(pn if pn is not None else s.num)
            inferred[s.div].append(s.num)
    divname = {n: name for _, n, name in spec.divisions}
    all_ok = True
    for d in sorted(divname):
        nums = by.get(d, [])
        t = toc.get(d, [])
        inf = inferred.get(d, [])
        row = {"name": divname[d], "sections": len(nums), "highest": max(inf) if inf else None,
               "missing_numbers": sorted(set(range(1, max(inf) + 1)) - set(inf)) if inf else [],
               "duplicates": sorted(n for n, c in Counter(inf).items() if c > 1),
               "toc_entries": len(t), "matches_toc": t == nums,
               "only_in_text": sorted(set(nums) - set(t)), "only_in_toc": sorted(set(t) - set(nums) - set(inf)),
               "toc_duplicates": sorted(n for n, c in Counter(t).items() if c > 1)}
        rep["divisions"][d] = row
        if not nums:
            all_ok = False
            rep["problems"].append(f"division {d} ({divname[d]}) has no sections")
        if [x for x in row["only_in_toc"] if x != -1]:
            all_ok = False      # the contents list has a section whose heading the e-text lacks
    rep["total_sections"] = len(sections)
    rep["footnotes"] = st["notes"]
    rep["footnote_markers"] = st["markers"]
    rep["notes_without_marker"] = st["unmatched_notes"]
    rep["markers_without_note"] = st["markers_without_note"]
    data = corpus_dir() / f"{spec.edition_id}.jsonl.gz"
    recs = list(iter_passages(data))
    rep["passages"] = len(recs)
    rep["words"] = sum(word_count(r["text"]) for r in recs)
    rep["empty_passages"] = sum(1 for r in recs if not r["text"].strip())
    rep["boilerplate_hits"] = G.find_boilerplate(r["text"] for r in recs)
    indep = []
    for n in spec.ebooks:
        h = G.fetch_html(n)
        if h:
            indep.append(G.html_to_text(h[1]))
    ok, det = G.spot_check(recs, indep or [], k=10) if indep else (0, ["no HTML edition to check against"])
    rep["spot_checks"], rep["spot_checks_passed"] = det, ok
    rep["kinds"] = dict(Counter(r["kind"] for r in recs))
    divs = "; ".join(f"{v['name']}: {v['sections']} (contents {v['toc_entries']}"
                     + (f", only in text {v['only_in_text']}" if v["only_in_text"] else "")
                     + (f", only in contents {v['only_in_toc']}" if v["only_in_toc"] else "")
                     + (f", numbering gaps {v['missing_numbers']}" if v["missing_numbers"] else "")
                     + (f", duplicate numbers {v['duplicates']}" if v["duplicates"] else "") + ")"
                     for v in rep["divisions"].values())
    valid = (all_ok and rep["empty_passages"] == 0 and not rep["boilerplate_hits"]
             and indep and ok == len(det))
    notes = (f"Sections per division (printed headings vs. the book's own table of contents; numbering gaps and "
             f"duplicates refer to the ref numbers after repairing obvious misprints): {divs}. Total {len(sections)}. "
             f"Sections numbered from their position because the printed numeral is a misprint: "
             f"{st.get('renumbered') or 'none'}. Remaining duplicate refs are disambiguated '~2' by the corpus "
             f"writer (extra.duplicate_of_ref). "
             f"Footnotes {st['notes']}, markers {st['markers']}; notes without a marker in their section: "
             f"{len(st['unmatched_notes'])}; markers without a note: {len(st['markers_without_note'])}. "
             f"Spot checks against PG's HTML edition: {ok}/{len(det)}. Empty passages: {rep['empty_passages']}; "
             f"boilerplate hits: {len(rep['boilerplate_hits'])}. " + spec.preface_note)
    rep["_verdict"] = ("complete" if spec.expect_complete and all_ok else "partial" if not all_ok else "complete",
                       bool(valid), notes)
    return rep


# --------------------------------------------------------------------------------------------
KANDA_RE = [
    (r"^B[ĀA]LAK[ĀA]NDAM\.?$", 1, "Bālakāṇḍa"),
    (r"^AYODHY[ĀA]\s?K[ĀA]NDAM\.?$", 2, "Ayodhyākāṇḍa"),
    (r"^[ĀA]RANYA\s?K[ĀA]NDAM\.?$", 3, "Araṇyakāṇḍa"),
    (r"^KISHKINDH[ĀA]\s?K[ĀA]NDAM\.?$", 4, "Kiṣkindhākāṇḍa"),
    (r"^SUNDARA\s?K[ĀA]NDAM\.?$", 5, "Sundarakāṇḍa"),
    (r"^YUDDHA\s?K[ĀA]NDAM\.?$", 6, "Yuddhakāṇḍa"),
    (r"^UTTARA\s?K[ĀA]NDAM\.?$", 7, "Uttarakāṇḍa"),
]

RAMAYANA = Spec(
    edition_id="ramayana-valmiki.en.dutt", work_id="ramayana-valmiki",
    title="The Rāmāyaṇa — translated into English prose from the original Sanskrit of Valmiki, ed. Manmatha Nath Dutt",
    ebooks=[57265, 57826, 60188, 62496], year="1891–1894",
    ref_system=("dutt kanda.section.paragraph (M. N. Dutt's own section numbering, 1891–94; not Griffith's "
                "canto numbering and not critical-edition sarga numbering)"),
    label="Rāmāyaṇa (Dutt)", divisions=KANDA_RE, section_re=rf"^SECTI[O0]N (?P<rom>[IVXLCN0]+)\.?(?P<mark>[{SUP}]*)$", section_word="Section",
    note_style="sup", toc_re=r"^\s{4,}SECTI[O0]N ([IVXLCN0]+)\.?\s*\.{4,}",
    toc_div_re=[(r"^\s{2,}B[ĀA]LAK[ĀA]NDAM", 1), (r"^\s{2,}AYODHY[ĀA]", 2), (r"^\s{2,}[ĀA]RANYA K", 3),
                (r"^\s{2,}KISHKINDH", 4), (r"^\s{2,}SUNDARA", 5), (r"^\s{2,}YUDDHA", 6), (r"^\s{2,}UTTARA", 7)],
    notes=("Calcutta: Girish Chandra Chackravarti, Deva Press, 1891–1894 ('Edited and published by Manmatha Nath "
           "Dutt'). Complete prose translation of all seven kāṇḍas, in PG's four volumes: #57265 Bāla+Ayodhyā, "
           "#57826 Araṇya+Kiṣkindhā+Sundara, #60188 Yuddha, #62496 Uttara. The PG transcriber (James Simmons) "
           "normalized italic 'â' to 'ā', corrected obvious misspellings and in vols 2–4 harmonized some name "
           "spellings."),
)

VISHNU = Spec(
    edition_id="vishnu-purana.en.dutt", work_id="vishnu-purana",
    title="A Prose English Translation of Vishnupuranam (based on Professor H. H. Wilson's translation), ed. Manmatha Nath Dutt",
    ebooks=[66208], year="1896",
    ref_system="dutt-wilson part.section.paragraph (the six aṃśas as 'Parts', Wilson's chapter division as 'Sections')",
    label="Viṣṇu Purāṇa (Dutt)",
    divisions=[(rf"^PART {r}\.$", i, f"Part {r}") for i, r in
               enumerate(["I", "II", "III", "IV", "V", "VI"], 1)],
    section_re=r"^SECTION (?P<rom>[IVXLC]+)\.$", section_word="Section", note_style="bracket-end",
    toc_re=r"^Section ([IVXLC]+)\.\s*\S", toc_div_re=[(rf"^PART {r}[.:]$", i) for i, r in
                                                     enumerate(["I", "II", "III", "IV", "V", "VI"], 1)],
    notes=("Calcutta: H. C. Dass, Elysium Press, 1896. Dutt's version is an English prose rendering based on "
           "H. H. Wilson's 1840 translation (without Wilson's notes). The PG transcriber reports that the "
           "original 'badly needed proofreading' and that he corrected spellings, punctuation and nested "
           "quotations where the intent was obvious, consulting Wilson's translation for unclear passages — "
           "so this e-text is an edited text, not a diplomatic transcription."),
    preface_note=("The book's contents list gives Wilson's chapter arguments; it was used only to count sections."),
)

HARIVAMSHA = Spec(
    edition_id="harivamsha.en.dutt", work_id="harivamsha",
    title="A Prose English Translation of Harivamsha (translated literally into English prose), ed. Manmatha Nath Dutt",
    ebooks=[61937], year="1897",
    ref_system=("dutt harivamsha division.chapter.paragraph (1 = Harivaṃśa proper incl. Viṣṇu-parva, chapters numbered "
                "continuously as printed; 2 = Bhaviṣya-parva, numbered afresh); not critical-edition numbering"),
    label="Harivaṃśa (Dutt)",
    divisions=[(r"^HARIVAMSHA\.?$", 1, "Harivaṃśa"), (r"^BHAVISHYA PARVA", 2, "Bhaviṣya Parva (the Book of the Future)")],
    section_re=rf"^(?:CHAPTER\.? (?P<rom>[IVXLC]+)\.?(?P<mark>[{SUP}]*)|THE PRELUDE\.)\s+(?P<title>.*)$",
    section_word="Chapter", note_style="sup", multiline_heads=True,
    toc_re=r"^\s{4,}CHAPTER\.? ([IVXLC]+)\.", toc_div_re=[(r"^\s{2,}HARIVAMSHA \.", 1), (r"^\s{2,}BHAVISHYA", 2)],
    notes=("Calcutta: H. C. Dass, Elysium Press, 1897. Paragraph-final numbers in parentheses, e.g. '(21-41)', are "
           "Dutt's śloka ranges and are kept as given. 'The Prelude' is filed as chapter 0 of division 1. The printed "
           "chapter numbering of division 1 jumps from CXXVII to CCXVIII (the book's contents agree); refs keep the "
           "printed numbers."),
    preface_note=("The gap 128–217 in division 1 is a numbering slip of the printed book, not lost text: chapter "
                  "CXXVII ('Narada's advice and Indra's answers') runs straight on into CCXVIII ('Narada's advice') "
                  "and the footnote numbering is continuous (²⁹⁰ → ²⁹¹)."),
)

JOBS = [("dutt-ramayana", lambda: ingest(RAMAYANA)), ("dutt-vishnu", lambda: ingest(VISHNU)),
        ("dutt-harivamsha", lambda: ingest(HARIVAMSHA))]
