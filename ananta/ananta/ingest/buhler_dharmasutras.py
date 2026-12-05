"""G. Bühler, *The Sacred Laws of the Āryas* (Sacred Books of the East 2 and 14; American edition, New York:
Christian Literature Company, 1898, Part I in its revised second edition) — the dharmasūtras of Āpastamba,
Gautama, Vasiṣṭha and Baudhāyana, from the Internet Archive scan `sacredlawsofarya00buhliala` (University of
California Libraries; both parts in one volume). See docs/ingest/BUHLER_DHARMASUTRAS.md.

    apastamba-dharmasutra.en.buhler    ref "<praśna>.<khaṇḍa>.<sūtra>"   (khaṇḍas run on through a praśna)
    gautama-dharmasutra.en.buhler      ref "<praśna>.<adhyāya>.<sūtra>"  (Bühler's chapters I–XXVIII = DCS
                                        praśna 1 adhy. 1–9, praśna 2 adhy. 1–9, praśna 3 adhy. 1–10; Bühler's
                                        chapter.sūtra in extra.alt_refs)
    vasishtha-dharmasutra.en.buhler    ref "<chapter>.<sūtra>"
    baudhayana-dharmasutra.en.buhler   ref "<praśna>.<kaṇḍikā>.<sūtra>" (praśnas III–IV: "<praśna>.<adhyāya>.<sūtra>")

The ref shapes are those of the DCS Sanskrit editions held (`*-dharmasutra.sa.dcs`); sūtra counts per section are
compared with them in the meta (not forced).

Content note recorded in every meta: the dharmasūtras are normative legal-ritual texts of their time; their rules
on varṇa, on women and on punishments are historically situated and are not guidance for anyone's life today
(the same content decision acq-b made for Manu; quality_gate.STUDY_FOR_CONTENT).

Method (deterministic; no word is changed):
  * the layout file `_djvu.xml` gives each OCR paragraph's type size; SBE foot-notes are set smaller than the
    sūtras and follow them on the page (pd_scan_common.classify_page), helped by the sūtra sequence (a number that
    continues the sūtras is body, a lower number after them starts the notes);
  * running heads ("2 APASTAMBA. I, I, I.") and scan specks are dropped; the section headings ("PRASNA I, PATALA 1,
    KHANDA 1.", "CHAPTER I.") start sections, read loosely and kept in step with the section list of the DCS
    edition; where a heading is unreadable, a sūtra 1 after a run of sūtras starts the next section;
  * a body paragraph opening with the next sūtra number (OCR digit confusions allowed) starts that sūtra; other
    body paragraphs continue it; foot-notes are `kind: note` passages `<ref>.n<k>` on the sūtra they number;
  * end-of-line hyphenation is joined, lines unwrapped; OCR errors, including the SBE italic transliteration
    artefacts ('Brahma«a', 'VaLjya'), stay as they are and are flagged by the passage-level quality gate.
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import REPO_ROOT, corpus_dir, logs_dir
from . import ia_ocr
from . import pd_scan_common as c
from .manu_buhler import leading_number, verbatim_check

INGESTER = "ananta.ingest.buhler_dharmasutras"
IA_ID = "sacredlawsofarya00buhliala"
WORKS = ("apastamba", "gautama", "vasishtha", "baudhayana")
EDITION = {w: f"{w}-dharmasutra.en.buhler" for w in WORKS}
SANSKRIT = {w: f"{w}-dharmasutra.sa.dcs" for w in WORKS}
NAMES = {"apastamba": "Āpastamba", "gautama": "Gautama", "vasishtha": "Vasiṣṭha", "baudhayana": "Baudhāyana"}
TITLES = {"apastamba": "Āpastamba's Aphorisms on the Sacred Law (Āpastamba Dharmasūtra)",
          "gautama": "Gautama's Institutes of the Sacred Law (Gautama Dharmasūtra)",
          "vasishtha": "Vasiṣṭha's Institutes of the Sacred Law (Vasiṣṭha Dharmasūtra)",
          "baudhayana": "Baudhāyana's Institutes of the Sacred Law (Baudhāyana Dharmasūtra)"}
REF_SYSTEMS = {
    "apastamba": "praśna.khaṇḍa.sūtra (Bühler, SBE 2; khaṇḍas numbered through each praśna, as in DCS)",
    "gautama": "praśna.adhyāya.sūtra (Bühler's chapters I–XXVIII mapped to the DCS praśna/adhyāya division)",
    "vasishtha": "adhyāya.sūtra (Bühler, SBE 14, chapters I–XXX)",
    "baudhayana": "praśna.kaṇḍikā.sūtra (Bühler, SBE 14; praśnas III–IV by adhyāya, as in DCS)",
}
GAUTAMA_PRASNA = [(1, 9), (2, 9), (3, 10)]      # DCS: adhyāyas per praśna

CONTENT_NOTE = (
    "Context: the dharmasūtras are normative legal and ritual treatises of roughly the 3rd–1st centuries BCE. "
    "Their prescriptions on varṇa (caste), on women, on punishments graded by caste and on 'outcastes' are "
    "historically situated and were contested within the tradition and outside it; they are not guidance for "
    "anyone's life today. Quote them, if at all, as historical witnesses and say so.")

_RN = r"[IVXLl1T]{1,6}"
_PRASNA = re.compile(r"^\W{0,2}P\S{1,5}\s?N\s?A\s+(" + _RN + r")\s*[,.>;]?\s*(.*)$")
_AP_REST = re.compile(r"P\S{0,3}\s?A\s?L\s?A?\.?\s*(\d{1,2})\s*[,.]\s*K\s?H[^\d]{0,9}?(\d{1,2})")
_BA_REST = re.compile(r"A\s?D\s?H\s?Y\S{0,5}\s*(\d{1,2})\s*[,.]?\s*(?:K\s?A[^\d]{0,9}?(\d{1,2}))?")
_CHAPTER = re.compile(r"^\W{0,2}CHAPTER\s+([IVXLl1T](?:\s?[IVXLl1T]){0,5})\s*\.?\W{0,2}$")
_OUTSIDE = re.compile(r"INTRODUCTION|TRANSLITERATION|^\W{0,2}INDEX\b|ADDENDA|CORRIGENDA|^\W{0,2}CONTENTS")
_CAPS2 = re.compile(r"[A-Z]{3,}[.;,]?\s+(?:[A-Z&]{1,3}\s+)*[A-Z]{3,}")


_DEBUG = False


def roman(s: str) -> int | None:
    return ia_ocr.roman_to_int(s.replace("l", "I").replace("1", "I").replace("T", "I"))


def is_running_head(t: str) -> bool:
    t = t.strip()
    if len(t) > 75 or _PRASNA.match(t) or _CHAPTER.match(t):
        return False
    letters = [ch for ch in t if ch.isalpha()]
    up = sum(ch.isupper() for ch in letters) / max(1, len(letters))
    return bool(_CAPS2.search(t) or (up > 0.6 and re.search(r"\d", t)) or
                re.match(r"^\W{0,3}\d{1,3}\s+[A-Z]{3,}", t) or re.search(r"[A-Z]{4,}\.?\s+[IVXLl1]{1,5}\s*[,.]", t))


def expected_sections(corpus: Path) -> dict[str, list[tuple]]:
    """Per work, the ordered section keys of the DCS edition and their sūtra counts."""
    out = {}
    for w in WORKS:
        p = corpus / f"{SANSKRIT[w]}.jsonl.gz"
        keys: dict[tuple, int] = {}
        if p.exists():
            with gzip.open(p, "rt", encoding="utf-8") as fh:
                for line in fh:
                    parts = json.loads(line)["ref"].split(".")
                    if all(x.isdigit() for x in parts):
                        k = tuple(int(x) for x in parts[:-1])
                        keys[k] = max(keys.get(k, 0), int(parts[-1]))
        out[w] = list(keys.items())
    return out


def gautama_key(ch: int) -> tuple[int, int]:
    base = 0
    for pr, n in GAUTAMA_PRASNA:
        if ch <= base + n:
            return pr, ch - base
        base += n
    return 3, ch - 18


@dataclass
class Sutra:
    work: str
    key: tuple
    n: int
    lines: list[str]
    leaf: int
    notes: list[list[str]] = field(default_factory=list)


@dataclass
class Parsed:
    sutras: dict[str, list[Sutra]]
    stats: Counter
    issues: list[str]


def _bias_factory(page):
    """Sequence evidence for the body/notes split of a page (see module doc)."""
    out = {}
    hi = 0
    for p in page:
        if len(p.lines) <= 2 and (_PRASNA.match(p.lines[0].strip()) or _CHAPTER.match(p.lines[0].strip())):
            out[id(p)] = 2.0            # a section heading is set in body type; the numbering restarts after it
            ld2 = leading_number(p.lines[1].strip()) if len(p.lines) > 1 else None
            hi = min(ld2[0]) if ld2 else 0    # heading and sūtra 1 run together by the OCR
            continue
        ld = leading_number(p.lines[0].strip())
        if not ld:
            continue
        cands, _rest, clean = ld
        if not clean:
            continue
        n = min(cands)
        if hi and n < hi:
            out[id(p)] = -3.0
        elif hi and n == hi + 1:
            out[id(p)] = 1.5
        hi = max(hi, n)
    return lambda p: out.get(id(p), 0.0)


def _starts_number(line: str) -> bool:
    ld = leading_number(line)
    return bool(ld and ld[2])


def _split_heading(p: c.DPara, st: Counter) -> list[c.DPara]:
    """OCR sometimes runs a section heading and the section's first sūtra into one paragraph: split them."""
    first = p.lines[0].strip()
    if len(p.lines) < 2 or not (_PRASNA.match(first) or _CHAPTER.match(first)):
        return [p]
    st["heading_split_from_paragraph"] += 1
    out = []
    for a, b in ((0, 1), (1, len(p.lines))):
        q = c.DPara(p.page, p.idx, p.lines[a:b], p.h, p.pitch, p.confs if a == 0 else [], p.top, p.bottom, p.hmax,
                    p.line_hmax[a:b])
        q.cls = p.cls
        out.append(q)
    return out


def parse(pages: list[list[c.DPara]], body_pitch: float, body_h: float, expected: dict[str, list[tuple]]) -> Parsed:
    st: Counter = Counter()
    issues: list[str] = []
    for page in pages:
        c.classify_page(page, body_pitch, body_h, is_running_head, _bias_factory(page))
    sutras: dict[str, list[Sutra]] = {w: [] for w in WORKS}
    work: str | None = None
    widx = -1
    sec = -1             # index into expected[work]
    cur: Sutra | None = None
    seen_heading = False
    outside = True
    last_note: list[str] | None = None
    recent: list[Sutra] = []       # sūtras of this page and the one before (for notes)
    leaf_prev = 0
    jump: tuple | None = None
    pre: list[list[c.DPara]] = []
    for page in pages:
        b = []
        for p in page:
            if p.cls == "body":
                for q in c.split_lines(p, _starts_number):
                    b.extend(_split_heading(q, st))
            elif p.cls == "note":
                b.append(p)
        pre.append(b)
    flat = [p for b in pre for p in b if p.cls == "body"]
    pos = {id(p): i for i, p in enumerate(flat)}

    def continues_from_one(p, v: int = 1) -> bool:
        """The next numbered sūtra paragraphs read v+1 and v+2, with no section heading before them."""
        want, i = v + 1, pos.get(id(p), len(flat)) + 1
        while i < len(flat) and want <= v + 2 and i - pos[id(p)] <= 12:
            q = flat[i].lines[0].strip()
            if len(flat[i].lines) <= 2 and (_PRASNA.match(q) or _CHAPTER.match(q)):
                return False
            ld2 = leading_number(q)
            if ld2:
                if want not in ld2[0]:
                    return False
                want += 1
            i += 1
        return want > v + 2

    for page_i, page in enumerate(pages):
        if page and page[0].page != leaf_prev:
            leaf_prev = page[0].page
            recent = [s for s in recent if s.leaf >= leaf_prev - 1]
        heads = [p for p in page if p.cls == "head"]
        st["running_heads_removed"] += len(heads)
        if any(_OUTSIDE.search(p.text) for p in heads):
            if not outside and work is not None:
                st["outside_pages"] += 1
            outside, cur = True, None
            continue
        body = pre[page_i]
        st["specks_removed"] += sum(1 for p in page if p.cls == "junk")
        for p in body:
            first = p.lines[0].strip()
            if p.cls == "body" and len(p.lines) <= 2 and _OUTSIDE.search(first) and first.isupper():
                outside, cur = True, None
                continue
            # ---- section headings
            if p.cls == "body" and len(p.lines) <= 2:
                key, start_work = None, None
                m = _PRASNA.match(first.replace("\n", " "))
                if m:
                    pr = roman(m.group(1))
                    ma = _AP_REST.search(m.group(2))
                    mb = _BA_REST.search(m.group(2))
                    if ma and "ADHY" not in m.group(2).upper():
                        key = (pr, int(ma.group(2))) if pr else None
                        start_work = "apastamba" if (pr, int(ma.group(1)), int(ma.group(2))) == (1, 1, 1) else None
                        is_heading = True
                    elif mb:
                        key = (pr, int(mb.group(2)) if mb.group(2) else int(mb.group(1))) if pr else None
                        if pr and pr >= 3 and not mb.group(2):
                            key = (pr, int(mb.group(1)))
                        start_work = "baudhayana" if pr == 1 and int(mb.group(1)) == 1 and \
                            (mb.group(2) or "1") == "1" else None
                        is_heading = True
                    else:
                        is_heading = True
                else:
                    mc = _CHAPTER.match(first)
                    is_heading = bool(mc)
                    if mc:
                        rn = mc.group(1).replace(" ", "")
                        ch = roman(rn)
                        if ch and ch > 30 and rn.endswith("L"):    # 'XI I L': the closing 'I.' read as 'L'
                            ch = roman(rn[:-1] + "I")
                            st["chapter_numeral_final_L_read_as_I"] += 1
                        if ch == 1 and work in (None, "apastamba"):
                            start_work = "gautama"
                        elif ch == 1 and work == "gautama" and sec > 20:
                            start_work = "vasishtha"
                        if ch:
                            nxt_work = start_work or work
                            key = gautama_key(ch) if nxt_work == "gautama" else (ch,)
                if is_heading:
                    if _DEBUG:
                        print("HEAD", p.page, work, sec, key, repr(first[:50]))
                    if start_work and (work is None or WORKS.index(start_work) > WORKS.index(work)):
                        work, sec, outside, cur = start_work, -1, False, None
                        st[f"work_start_{work}"] += 1
                    if work is None or outside and not start_work:
                        if work is not None and key is not None:
                            outside = False     # a heading after an inserted plate / intro page resumes the work
                        else:
                            continue
                    keys = [k for k, _n in expected[work]]
                    if key in keys and sec < keys.index(key) <= sec + 3:
                        jumped = keys.index(key) == sec + 2
                        if keys.index(key) > sec + 1:
                            issues.append(f"{work} {keys[sec + 1]}: heading not found")
                        sec = keys.index(key)
                        jump = (sec, len(sutras[work])) if jumped else None
                    elif key in keys and keys.index(key) == sec:
                        if jump is not None and jump[0] == sec:
                            # the earlier heading was this one misread: its sūtras belong to the skipped section
                            for s_ in sutras[work][jump[1]:]:
                                s_.key = keys[sec - 1]
                            issues.append(f"{work} {keys[sec - 1]}: heading misread as {keys[sec]} (relabelled)")
                            st["heading_misread_relabelled"] += 1
                            jump = None
                        else:
                            st["heading_repeated"] += 1
                        cur, seen_heading = None, True
                        continue
                    else:
                        sec += 1
                        st["heading_by_sequence"] += 1
                        if sec >= len(keys):
                            issues.append(f"{work}: heading {first!r} beyond the last section")
                            sec = len(keys) - 1
                    cur, seen_heading = None, True
                    st["section_headings"] += 1
                    continue
            if work is None or outside:
                continue
            keys = [k for k, _n in expected[work]]
            if sec < 0:
                continue
            ld = leading_number(first)
            if p.cls == "body":
                last_note = None
                v = None
                if ld:
                    cands, rest, clean = ld
                    exp = (cur.n + 1) if cur and cur.key == keys[sec] else 1
                    if exp in cands:
                        v = exp
                    elif 1 in cands and (clean or re.match(r"^\W{0,2}[iIl1]\s?[.,]\s", first)) and cur is not None \
                            and cur.n >= 5 and not seen_heading and sec + 1 < len(keys) and continues_from_one(p):
                        sec += 1                    # the heading of this section was not read
                        v = 1
                        st["section_by_number_reset"] += 1
                        issues.append(f"{work} {keys[sec]}: heading unreadable; started at sūtra 1")
                    elif clean and (exp < min(cands) <= exp + 3 or
                                    exp < min(cands) <= exp + 9 and continues_from_one(p, min(cands))):
                        v = min(cands)
                        issues.append(f"{work} {keys[sec]}.{exp}–{v - 1}: not found")
                if v is not None:
                    cur = Sutra(work, keys[sec], v, [rest] + p.lines[1:], p.page)
                    sutras[work].append(cur)
                    recent.append(cur)
                    seen_heading = False
                    st["sutra_paragraphs"] += 1
                elif cur is not None:
                    cur.lines.extend(p.lines)
                    st["sutra_continuations"] += 1
                else:
                    st["body_before_first_sutra"] += 1
                continue
            # ---- foot-note
            target, text = None, p.lines
            if ld and ld[2]:
                n = min(ld[0])
                rest = ld[1]
                m2 = re.match(r"^([0-9IilT]{1,2})\s?\.\s+(?=\S)", rest)
                if m2 and c.num_candidates(m2.group(1)):     # 'KHANDA. SŪTRA.' at the head of a section's notes
                    n2 = min(c.num_candidates(m2.group(1)))
                    hit = [s for s in reversed(recent) if s.n == n2 and s.key[-1] == n]
                    if hit:
                        target, rest = hit[0], rest[m2.end():]
                if target is None:
                    hit = [s for s in reversed(recent) if s.n == n]
                    target = hit[0] if hit else None
                if target is not None:
                    text = [rest] + p.lines[1:]
            if target is not None:
                last_note = list(text)
                target.notes.append(last_note)
                st["note_paragraphs"] += 1
            elif last_note is not None:
                last_note.append("\n")
                last_note.extend(p.lines)
                st["note_continuations"] += 1
            else:
                st["notes_unattached"] += 1
    return Parsed(sutras, st, issues)


def note_text(lines: list[str], stats: Counter) -> str:
    paras, buf = [], []
    for ln in lines:
        if ln == "\n":
            if buf:
                paras.append(c.join_lines(buf, stats))
            buf = []
        else:
            buf.append(ln)
    if buf:
        paras.append(c.join_lines(buf, stats))
    return "\n".join(paras)


def ref_of(work: str, key: tuple, n: int) -> str:
    return ".".join(str(x) for x in key) + f".{n}"


LICENSE = ("Public domain: G. Bühler (1837–1898), The Sacred Laws of the Āryas, Sacred Books of the East vols. 2 "
           "(2nd ed., revised) and 14, American edition, New York: Christian Literature Company, 1898 (first "
           "published Oxford 1879/1882) — public domain in the US (published before 1931) and in India and life+70 "
           "countries (translator died 1898). Scan: Internet Archive sacredlawsofarya00buhliala (University of "
           "California Libraries), marked NOT_IN_COPYRIGHT.")


def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    meta = c.ia_metadata(IA_ID, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(IA_ID, offline=offline)
    imprint = c.check_title_page(text, [r"SACRED\s+LAWS\s+OF\s+THE\s+ARYAS", r"GEORG\s+BUHLER", r"1898"])
    xurl, _xt, xraw = c.ia_text(IA_ID, f"{IA_ID}_djvu.xml", offline=offline)
    pages = c.djvu_pages(xraw)
    bp, bh = c.body_metrics(pages)
    exp = expected_sections(corpus_dir())
    P = parse(pages, bp, bh, exp)
    st = P.stats
    report = {"stats": dict(st), "issues": P.issues, "editions": {}}
    for w in WORKS:
        rows = []
        per: Counter = Counter()
        for s in P.sutras[w]:
            per[s.key] = max(per[s.key], s.n)
        seen: Counter = Counter()
        for s in P.sutras[w]:
            ref = ref_of(w, s.key, s.n)
            seen[ref] += 1
            if seen[ref] > 1:
                ref = f"{ref}~{seen[ref]}"
                st["duplicate_refs"] += 1
            t = c.nfc(c.join_lines(s.lines, st))
            extra = {"leaf": s.leaf}
            if w == "gautama":
                chap = sum(n for _p, n in GAUTAMA_PRASNA[:s.key[0] - 1]) + s.key[1]
                extra["alt_refs"] = {"Bühler chapter.sūtra": f"{chap}.{s.n}"}
            rows.append(Passage(ref=ref, text=t, kind="verse",
                                path=[TITLES[w], ".".join(map(str, s.key)), f"Sūtra {s.n}"],
                                ref_label=f"{NAMES[w]} Dharmasūtra (Bühler) {ref}", extra=extra))
            for k, nl in enumerate(s.notes, 1):
                nt = c.nfc(note_text(nl, st))
                if nt:
                    rows.append(Passage(ref=f"{ref}.n{k}", text=nt, kind="note",
                                        path=[TITLES[w], ".".join(map(str, s.key)), f"Sūtra {s.n}", f"Note {k}"],
                                        ref_label=f"{NAMES[w]} Dharmasūtra (Bühler) {ref}, note {k}",
                                        extra={"note_on": ref}))
        dcs = dict(exp[w])
        cmp_ = [f"{'.'.join(map(str, k))}: {per.get(k, 0)}/{n}" for k, n in dcs.items() if per.get(k, 0) != n]
        n_sutras = sum(1 for r in rows if r.kind == "verse")
        vok, vn, vfails = verbatim_check([r.text for r in rows if r.kind == "verse"], text, k=30)
        e = Edition(
            edition_id=EDITION[w], work_id=f"{w}-dharmasutra",
            title=f"{TITLES[w]} — tr. G. Bühler (Sacred Laws of the Āryas, SBE {'2' if w in ('apastamba', 'gautama') else '14'}; "
                  "American ed. 1898)",
            lang="en", kind="translation", source_id="internet-archive",
            source_url=f"https://archive.org/details/{IA_ID}", license=LICENSE, rights_class="redistributable",
            attribution=(f"G. Bühler (tr.), The Sacred Laws of the Āryas, SBE {'2' if w in ('apastamba', 'gautama') else '14'}, "
                         f"American edition, New York 1898; OCR text: Internet Archive, {url}"),
            ref_system=REF_SYSTEMS[w], author="Georg Bühler (1837–1898)", year="1898",
            completeness="complete" if not cmp_ and n_sutras else "partial", validated=False, ingester=INGESTER)
        e.validation_notes = (
            f"{n_sutras} sūtras in {len(per)} sections; DCS edition {SANSKRIT[w]} has {sum(dcs.values())} in "
            f"{len(dcs)}. Sections whose highest Bühler sūtra number differs from the DCS count (found/DCS): "
            + ("; ".join(cmp_[:60]) if cmp_ else "none") + ". Refs share the DCS shape but are Bühler's numbers; "
            "they are not claimed to align sūtra by sūtra. "
            f"Verbatim check: {vok}/{vn} seeded random sūtras found word-for-word in the raw OCR text"
            + (f" (failed: {vfails})" if vfails else "") + ".")
        e.notes = (
            "retrieval=study — dharmasūtra kept out of guidance for its content (as Manu, acq-b) and uncorrected OCR. | "
            + CONTENT_NOTE + " | Source and method: Internet Archive item " + IA_ID + f" (IA date {date}); title page "
            "read: " + "; ".join(imprint) + f". Raw files: {url} (sha256 {c.sha256(raw)}), {xurl} (sha256 "
            f"{c.sha256(xraw)}). Deterministic cleanup only: running heads removed, scan specks removed, sūtra numbers "
            "moved into the ref, section headings moved into the ref, end-of-line hyphenation joined, lines unwrapped; "
            "Bühler's foot-notes separated by type size and sequence and kept as kind 'note' passages '<ref>.n<k>'. "
            "Bühler's introductions and the index are not included. OCR errors, including the SBE italic "
            "transliteration artefacts, are left as printed by the OCR; the passage-level quality gate flags them.")
        with EditionWriter(e, out_dir) as wr:
            for r in rows:
                wr.add(r)
        report["editions"][EDITION[w]] = {"passages": len(rows), "sutras": n_sutras, "sections": len(per),
                                          "dcs_sections": len(dcs), "mismatch": cmp_, "verbatim": [vok, vn, vfails]}
    report["stats"] = dict(st)
    return report


def copy_to_repo() -> None:
    import shutil
    for e in EDITION.values():
        for suf in (".jsonl.gz", ".meta.json"):
            shutil.copyfile(corpus_dir() / f"{e}{suf}", REPO_ROOT / "corpus" / f"{e}{suf}")


def run(offline: bool = False) -> list[str]:
    rep = build(offline)
    d = logs_dir() / "acq_d"
    d.mkdir(parents=True, exist_ok=True)
    (d / "buhler_dharmasutras.report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str),
                                                       encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "mismatch"} for k, v in rep["editions"].items()},
                     ensure_ascii=False))
    return list(EDITION.values())


if __name__ == "__main__":
    run(offline="--offline" in sys.argv)
