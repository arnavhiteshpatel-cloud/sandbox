"""Tamil devotional / classical works from Project Madurai (Unicode HTML etexts).

Source: https://www.projectmadurai.org/pmworks.html  — files pm_etexts/utf8/pmuniNNNN.html.
Every file carries the PM credit header ("You are welcome to freely distribute this file,
provided this header page is kept intact"); the site adds that downloads are for personal use and
that online redistribution needs the coordinators' consent → rights_class "personal-use".

Parsers are per layout family:
  * dotted refs  — Tēvāram (t.p.v), Kamba Rāmāyaṇam (kāṇḍa.paṭalam.verse), Periya Purāṇam
  * trailing verse numbers — Tirukkuṟaḷ, Tiruvācakam, Tirumantiram, Kandar Anubhūti
  * "NNN:" pāsuram numbers — Nālāyira Divya Prabandham (global 4000 numbering), Abhirāmi Antāti
  * "பாடல் N" song headers — Tiruppugaḻ
Counts are validated against each file's own table of contents (உள்ளுறை) where present.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, OrderedDict

from bs4 import BeautifulSoup

from ..corpus import Edition, Passage
from .regional_common import PM_TERMS, emit_edition, pm_body, pm_html, pm_lines, pm_url, skip

SRC = "project-madurai"
ING = "ananta.ingest.regional_ta"
SEQ = "sequential within source (no standard numbering)"

SKIP_LINE = re.compile(r"^\s*(திருச்சிற்றம்பலம்|உள்ளுறை அட்டவணைக்குத் திரும்ப|Back|-{3,}|_{3,}|\*{3,})\s*$")


def _ed(edition_id, work_id, title, files, *, author, ref_system, completeness, notes="", year=None,
        lang="ta", kind="original", rights="personal-use", license_=PM_TERMS, attribution=None):
    return Edition(edition_id=edition_id, work_id=work_id, title=title, lang=lang, kind=kind, source_id=SRC,
                   source_url=" ".join(pm_url(f) for f in files), license=license_, rights_class=rights,
                   attribution=attribution or f"{title}: e-text by Project Madurai (www.projectmadurai.org); "
                                              f"PM header page credits retained in the raw cache.",
                   ref_system=ref_system, author=author, year=year, script="Taml" if lang == "ta" else None,
                   completeness=completeness, notes=notes, ingester=ING)


def _src(files) -> str:
    return "\n".join(pm_html(f) for f in files)


def _logical_lines(buf: list[str]) -> list[list[str]]:
    """Group physical lines into logical verse lines: heavily indented lines continue the previous one."""
    out: list[list[str]] = []
    for ln in buf:
        if out and re.match(r"^\s{3,}\S", ln) and not re.match(r"^\s{3,}\S.*\t", ln):
            out[-1].append(ln)
        else:
            out.append([ln])
    return out


# ============================================================================ Tirukkuṟaḷ

def tirukkural() -> list[str]:
    fid = "0001"
    L = pm_body(pm_lines(fid))
    pal = iyal = None
    adh_name = None
    buf: list[str] = []
    ps = []
    names: dict[int, str] = {}
    typos = []
    for ln in L:
        s = ln.strip()
        m = re.match(r"^(\d+)[.,]+(\d+)[.,]+\s*(\d+)\.?\s+(\S.*)$", s)
        if m and not re.search(r"\t\s*\d+\s*$", ln):
            adh_name = m.group(4).strip(); buf = []; continue
        m = re.match(r"^(\d+)\.(\d+)\.?\s+(\S.*)$", s)
        if m and not re.search(r"\t\s*\d+\s*$", ln):
            iyal = m.group(3).strip(); buf = []; continue
        m = re.match(r"^(\d+)\.\s+(\S.*)$", s)
        if m and not re.search(r"\t\s*\d+\s*$", ln):
            pal = m.group(2).strip(); buf = []; continue
        m = re.search(r"^(.*?)\t\s*(\d+)\s*$", ln)
        if m:
            n = len(ps) + 1                      # canonical position; the source has 4 misprinted numbers
            adh = (n - 1) // 10 + 1
            if (n - 1) % 10 == 0:
                names[adh] = adh_name or ""
            extra = {"adhikaram_no": adh, "adhikaram": names.get(adh, "")}
            if int(m.group(2)) != n:
                extra["source_number"] = m.group(2)
                typos.append((n, m.group(2)))
            text = "\n".join([*(b.strip() for b in buf), m.group(1).strip()])
            ps.append(Passage(ref=str(n), text=text, kind="verse",
                              path=[pal or "", iyal or "", f"அதிகாரம் {adh} {names.get(adh, '')}".strip(), f"குறள் {n}"],
                              ref_label=f"Tirukkuṟaḷ {n}", extra=extra))
            buf = []
            continue
        if SKIP_LINE.match(ln) or "முற்றிற்று" in s or s in (">", "<"):    # stray markup residue (before 1169)
            continue
        buf.append(ln)
    nlines = Counter(p.text.count("\n") + 1 for p in ps)
    three = [p.ref for p in ps if p.text.count("\n") == 2]
    # a 3-line kuṟaḷ is a first line wrapped in the source (e.g. 27); anything else would be a parse error
    ok = len(ps) == 1330 and set(nlines) <= {2, 3} and len(three) <= 2 and len([n for n in names.values() if n]) == 133
    notes = (f"Count check: {len(ps)} kuṟaḷ parsed (expected 1330); every kuṟaḷ has 2 lines: "
             f"{'yes' if set(nlines) == {2} else f'{dict(nlines)} (3 lines = first line wrapped in the source: {three})'}; "
             f"adhikāram headings found for "
             f"{len([n for n in names.values() if n])}/133 adhikārams. Refs follow the canonical sequence; the "
             f"source misprints {len(typos)} verse numbers {typos} (printed number kept in extra.source_number).")
    e = _ed("tirukkural.ta.pm", "tirukkural", "Tirukkuṟaḷ (திருக்குறள்) of Tiruvaḷḷuvar", [fid],
            author="Tiruvaḷḷuvar", ref_system="kuṟaḷ number 1–1330 (standard)",
            completeness="complete" if len(ps) == 1330 else "partial",
            notes="Classification: ethical literature (nīti; Patiṉeṇkīḻkkaṇakku), not scripture in the narrow sense; "
                  "its first adhikāram (கடவுள் வாழ்த்து) is devotional. PM e-text prepared by K. Kalyanasundaram.")
    return [x for x in [emit_edition(e, ps, _src([fid]), script="Taml", count_ok=ok, count_notes=notes)] if x]


# ============================================================================ dotted-ref family

TOC_RANGE = re.compile(r"^\s*(\d+)\.(\d+)\s*\.?\s*\t?\s*(\S.*?)\s*\t?\s*(?:\d+\s*)?\(\s*(\d+)\s*-\s*(\d+)\s*\)")


def _junk_line(s: str) -> bool:
    """A line of conversion debris (e.g. a legacy-font tag rendered as '<ஸ\u0bbcௗ நே௬ஸ\u0bbc …'): several
    unassigned Tamil-block code points.  A single trailing unassigned character (PM's U+0BFF line-end artefact)
    does not make a line junk."""
    cn = sum(1 for c in s if unicodedata.category(c) == "Cn")
    return cn >= 3


def parse_dotted(files: list[str], *, four_line: bool, plain_numbers: bool = False):
    """Verses terminated by a tab + 'a.b.c' reference (or, with plain_numbers, by a trailing verse
    number inside the current heading's unit).  Returns (passages, toc, info)."""
    ref_re = re.compile(r"^(.*?)\s*\t[\s\t]*(\d+\.\d+\.\d+)\s*$")
    num_re = re.compile(r"^(.*\S)(?:\s*\t|\s{2,})\s*(\d{1,4})\s*$")
    head_re = re.compile(r"^\s*(\d+)\s*\.\s*(\d+)\s*\.?\s+([^\t\d(][^\t]*?)\s*(\(\s*\d+\s*-\s*\d+\s*\))?\s*$")
    ps: list[Passage] = []
    toc: dict[str, tuple[str, int]] = {}
    heads: dict[str, str] = {}
    seen: dict[str, str] = {}
    dup_same = dup_diff = 0
    notes_by_ref: dict[str, list[str]] = {}
    topics = 0
    units_done: set[str] = set()
    junk: list[str] = []
    for fid in files:
        L = pm_body(pm_lines(fid))
        buf: list[str] = []
        cur_head = ""
        pan = None
        for ln in L:
            s = ln.strip()
            if "மின்பதிப்பு" in s or re.search(r"\(\s*\d+\s*-\s*\d+\s*\)\s*(மின்பதிப்பு)?\s*$", s):
                m = TOC_RANGE.match(s)
                if m:
                    key = f"{int(m.group(1))}.{int(m.group(2))}"
                    toc.setdefault(key, (m.group(3).strip(" .:"), int(m.group(5)) - int(m.group(4)) + 1))
                    if not ln.startswith("\t") and "மின்பதிப்பு" not in s:
                        heads[key] = m.group(3).strip(" .:")
                        cur_head = key
                    buf = []
                    continue
            m = head_re.match(s)
            if m and not ref_re.match(ln):
                key = f"{int(m.group(1))}.{int(m.group(2))}"
                if buf and ps:
                    notes_by_ref.setdefault(ps[-1].ref, []).extend(x.strip() for x in buf)
                heads.setdefault(key, m.group(3).strip(" .:"))
                if cur_head:
                    units_done.add(cur_head)
                cur_head = key
                buf = []
                pan = None
                continue
            if re.match(r"^(பண்|பன்)\s*[-–:]", s):
                pan = s.split("-", 1)[-1].strip() if "-" in s else s
                continue
            if SKIP_LINE.match(ln) or re.match(r"^\d+\.?$", s):
                continue
            m = ref_re.match(ln)
            serial = None
            if not m and plain_numbers and cur_head and not re.match(r"^\s*\d+\s*$", ln):
                m2 = num_re.match(ln)
                if m2:
                    n = int(m2.group(2))
                    last = [int(p.ref.rsplit(".", 1)[1]) for p in ps[-1:] if p.ref.rsplit(".", 1)[0] == cur_head]
                    if n > 40:
                        serial, n = n, (last[0] + 1 if last else 1)
                    m = re.match(r"^(.*)$", m2.group(1))
                    m = (m, f"{cur_head}.{n}")
            if m:
                if isinstance(m, tuple):
                    m, ref = m
                    m = type("M", (), {"group": lambda self, i, _t=m.group(1): _t if i == 1 else ref})()
                else:
                    ref = m.group(2)
                body = [*buf, m.group(1)] if m.group(1).strip() else list(buf)
                body = [re.sub(r"^\s*\d+\s*\.?\s*\t\s*", "", b) for b in body]    # leading serials
                body = [re.sub(r"^(\d{3,5})\.\s*(?=\S)", "", b) for b in body]     # '6198.பூவரும்'
                foot = [b.strip() for b in body if re.match(r"^\s*\(\*+\)", b)]
                body = [b for b in body if not re.match(r"^\s*\(\*+\)", b) and b.strip()]
                topic = None
                if four_line:
                    groups = _logical_lines(body)
                    if len(groups) > 4:
                        topic = " ".join(" ".join(x.strip() for x in g) for g in groups[:-4])
                        topics += 1
                        groups = groups[-4:]
                    body = [x for g in groups for x in g]
                text = "\n".join(b.strip() for b in body).strip()
                a, b_, c = (int(x) for x in ref.split("."))
                ref = f"{a}.{b_}.{c}"
                hk = f"{a}.{b_}"
                src_ref = None
                if cur_head and hk != cur_head:
                    if hk in units_done:           # misprinted ref pointing at a finished unit
                        src_ref, hk = ref, cur_head
                        ref = f"{hk}.{c}"
                    else:                          # heading missed: trust the printed ref
                        cur_head = hk
                extra = {}
                if src_ref:
                    extra["source_ref"] = src_ref
                if serial:
                    extra["source_serial"] = serial
                if foot:
                    extra["source_notes"] = foot
                if topic:
                    extra["topic"] = topic
                if pan:
                    extra["pan"] = pan
                if junk:
                    extra["excluded_source_lines"] = junk
                    extra["excluded_note"] = "line(s) of encoding debris in the source (not verse text), left out"
                    junk = []
                if ref in seen:
                    if seen[ref] == text:
                        dup_same += 1
                    else:
                        dup_diff += 1
                    buf = []
                    continue
                seen[ref] = text
                lost = bool(re.match(r"^\*", text) and ("சிதை" in text or "கிடைக்க" in text) and text.count("\n") == 0)
                if lost:
                    extra["lost_verse_placeholder"] = True
                ps.append(Passage(ref=ref, text=text, kind="note" if lost else "verse", path=[hk, heads.get(hk, toc.get(hk, ("", 0))[0])],
                                  extra=extra))
                buf = []
                continue
            if _junk_line(s):
                junk.append(s)
                continue
            buf.append(ln)
    ps, n_split = _split_merged(ps)
    info = {"n_split": n_split, "dup_same": dup_same, "dup_diff": dup_diff, "topics": topics, "notes_by_ref": notes_by_ref, "heads": heads}
    return ps, toc, info


def _split_merged(ps: list[Passage]) -> tuple[list[Passage], int]:
    """A verse whose printed ref is missing in the source gets merged into the next one.  When a
    verse has exactly twice the modal line count of its unit and the preceding verse number is
    missing, split it at the midpoint and give the first half the missing number (flagged)."""
    by: dict[str, list[Passage]] = OrderedDict()
    for p in ps:
        by.setdefault(p.ref.rsplit(".", 1)[0], []).append(p)
    out: list[Passage] = []
    n_split = 0
    for unit, vs in by.items():
        counts = Counter(v.text.count("\n") + 1 for v in vs if v.kind == "verse")
        mode = counts.most_common(1)[0][0] if counts else 0
        have = {int(v.ref.rsplit(".", 1)[1]) for v in vs}
        for v in vs:
            n = int(v.ref.rsplit(".", 1)[1])
            lines = v.text.split("\n")
            if (v.kind == "verse" and mode >= 2 and len(lines) == 2 * mode and n > 1 and (n - 1) not in have
                    and counts[mode] >= 3):
                first = Passage(ref=f"{unit}.{n - 1}", text="\n".join(lines[:mode]), kind="verse", path=list(v.path),
                                extra={"ref_inferred": "verse number missing in source; split from merged block"})
                v.text = "\n".join(lines[mode:])
                v.extra = dict(v.extra, ref_inferred="merged block split at midpoint")
                have.add(n - 1)
                out.append(first)
                n_split += 1
            out.append(v)
    return out, n_split


def _count_check(ps, toc, label_unit: str) -> tuple[bool, str]:
    lost = [p.ref for p in ps if p.kind == "note"]
    ps = [p for p in ps if p.kind == "verse"]
    have = Counter(p.ref.rsplit(".", 1)[0] for p in ps)
    mism = {k: (have.get(k, 0), n) for k, (_, n) in toc.items() if have.get(k, 0) != n}
    extra_units = sorted(set(have) - set(toc))
    seq_bad = []
    by: dict[str, list[int]] = {}
    for p in ps:
        k, v = p.ref.rsplit(".", 1)
        by.setdefault(k, []).append(int(v))
    lost_by = Counter(r.rsplit(".", 1)[0] for r in lost)
    for k, vs in by.items():
        if sorted(vs + [int(r.rsplit(".", 1)[1]) for r in lost if r.rsplit(".", 1)[0] == k]) != list(range(1, len(vs) + lost_by[k] + 1)):
            seq_bad.append(k)
    ok = not mism and not seq_bad
    note = (f"Count check vs the file's own table of contents: {len(have)} {label_unit}s parsed, {len(toc)} listed; "
            f"{len(ps)} verses. Mismatching {label_unit}s (parsed, toc): "
            f"{dict(list(mism.items())[:12]) if mism else 'none'}{' …' if len(mism) > 12 else ''}; "
            f"{label_unit}s not in toc: {extra_units[:10] or 'none'}; non-consecutive verse numbering in: "
            f"{seq_bad[:10] or 'none'}. Verses marked lost in the source (kept as kind=note): {len(lost)}.")
    return ok, note


TEVARAM = [
    ("tevaram-sambandar", "Tēvāram of Tiruñāṉacampantar (Tirumuṟai 1–3)", "Tiruñāṉacampantar (Sambandar)",
     ["0150", "0151", "0157", "0162", "0173", "0179"]),
    ("tevaram-appar", "Tēvāram of Tirunāvukkaracar / Appar (Tirumuṟai 4–6)", "Tirunāvukkaracar (Appar)",
     ["0181", "0182", "0186", "0188", "0192", "0196"]),
    ("tevaram-sundarar", "Tēvāram of Cuntaramūrtti / Sundarar (Tirumuṟai 7)", "Cuntaramūrtti (Sundarar)",
     ["0207", "0211"]),
]


def tevaram() -> list[str]:
    made = []
    for wid, title, author, files in TEVARAM:
        ps, toc, info = parse_dotted(files, four_line=False, plain_numbers=True)
        notes_by = info["notes_by_ref"]
        out = []
        last_unit = None
        for p in ps:
            unit = p.ref.rsplit(".", 1)[0]
            t, pk, v = p.ref.split(".")
            p.ref_label = f"Tēvāram {p.ref} ({author.split(' (')[0]})"
            p.path = [f"Tirumuṟai {t}", f"Patikam {t}.{int(pk)} {info['heads'].get(unit, toc.get(unit, ('', 0))[0])}".strip(),
                      f"Verse {v}"]
            out.append(p)
            if p.ref in notes_by:
                txt = "\n".join(x for x in notes_by[p.ref] if x and not SKIP_LINE.match(x))
                if txt and any(unicodedata.category(c) == "Lo" for c in txt):   # not a lone artefact character
                    out.append(Passage(ref=f"{unit}.note", text=txt, kind="note", path=p.path[:2],
                                       ref_label=f"Tēvāram {unit} (temple note)"))
            last_unit = unit
        ok, note = _count_check(ps, toc, "patikam")
        note += f" {info['n_split']} verse(s) recovered by splitting a block merged because the source omits its number (extra.ref_inferred)."
        if info["dup_same"] or info["dup_diff"]:
            note += f" Duplicate refs across files: {info['dup_same']} identical, {info['dup_diff']} differing (first kept)."
        nj = sum(1 for p in ps if p.extra.get("excluded_source_lines"))
        if nj:
            note += f" {nj} line(s) of encoding debris left out (extra.excluded_source_lines)."
        nbff = sum(1 for p in out if "\u0bff" in p.text)
        if nbff:
            note += (f" {nbff} passages keep the source's stray U+0BFF (unassigned code point that PM's TSCII→Unicode "
                     f"conversion left at line ends) exactly as in the source.")
        e = _ed(f"{wid}.ta.pm", wid, title, files, author=author,
                ref_system="tirumuṟai.patikam.verse (Tēvāram; Project Madurai / Dharmapuram-style numbering)",
                completeness="complete" if ok else "partial",
                notes="Temple notes after each patikam (sthala, svāmi/devī names) kept as kind=note passages "
                      "'<t>.<p>.note'. Pan (musical mode) in extra.pan. Footnotes marked (*) in extra.source_notes.")
        r = emit_edition(e, out, _src(files), script="Taml", count_ok=ok, count_notes=note)
        if r:
            made.append(r)
    return made


KAMBA = ["0414_01", "0414_02", "0422_01", "0422_02", "0430", "0455", "0478", "0539", "0541_01", "0541_02",
         "0545_01", "0545_02", "0558_01", "0558_02", "0561_01", "0561_02"]
KANDA = {1: "பாலகாண்டம் (Bāla)", 2: "அயோத்தியா காண்டம் (Ayodhyā)", 3: "ஆரணிய காண்டம் (Āraṇya)",
         4: "கிட்கிந்தா காண்டம் (Kiṣkindhā)", 5: "சுந்தர காண்டம் (Sundara)", 6: "யுத்த காண்டம் (Yuddha)"}


def kamba() -> list[str]:
    ps, toc, info = parse_dotted(KAMBA, four_line=True)
    for p in ps:
        k, pt, v = p.ref.split(".")
        name = info["heads"].get(f"{k}.{pt}") or toc.get(f"{k}.{pt}", ("", 0))[0]
        p.path = [f"Kāṇḍam {k} {KANDA.get(int(k), '')}", f"Paṭalam {k}.{pt} {name}".strip(), f"Verse {v}"]
        p.ref_label = f"Kamba Rāmāyaṇam {p.ref}"
    ok, note = _count_check(ps, toc, "paṭalam")
    note += (f" {info['topics']} verses were preceded by topic sub-headings (moved to extra.topic). "
             f"Overlapping files (pm0558/pm0561 both contain Yuddha paṭalams 26–32): {info['dup_same']} identical "
             f"duplicate verses skipped, {info['dup_diff']} differing duplicates (first kept).")
    kandas = sorted({int(p.ref.split('.')[0]) for p in ps})
    e = _ed("kamba-ramayanam.ta.pm", "kamba-ramayanam", "Kamba Rāmāyaṇam (இராமாவதாரம்) of Kampar", KAMBA,
            author="Kampar", ref_system="kāṇḍam.paṭalam.verse (Project Madurai numbering)",
            completeness="partial",
            notes=f"Kāṇḍas present: {kandas} (Bāla–Yuddha as published by PM; Uttara kāṇḍam not in PM). "
                  "PM gives the text in word-separated (patam pirittu) form, e.g. 'தாம் உள ஆக்கலும்' for the "
                  "continuous 'தாமுள வாக்கலும்'; it is stored as given.")
    r = emit_edition(e, ps, _src(KAMBA), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


PERIYA = ["0209", "0215", "0218", "0224", "0225", "0226", "0227"]


def periya_puranam() -> list[str]:
    ps, toc, info = parse_dotted(PERIYA, four_line=True)
    for p in ps:
        a, b, v = p.ref.split(".")
        name = info["heads"].get(f"{a}.{b}", "")
        p.path = [f"Carukkam/section {a}.{b} {name}".strip(), f"Verse {v}"]
        p.ref_label = f"Periya Purāṇam {p.ref}"
    have = Counter(p.ref.rsplit(".", 1)[0] for p in ps)
    seq_bad = [k for k in have if [int(p.ref.rsplit('.', 1)[1]) for p in ps if p.ref.rsplit('.', 1)[0] == k]
               != list(range(1, have[k] + 1))]
    ok = not seq_bad
    note = (f"Count check: {len(ps)} verses in {len(have)} sections; verse numbering consecutive within every "
            f"section: {'yes' if ok else 'NO ' + str(seq_bad[:10])}. The PM files have no per-section verse "
            f"totals to compare against. {info['topics']} verses preceded by extra lines (moved to extra.topic).")
    e = _ed("periya-puranam.ta.pm", "periya-puranam", "Periya Purāṇam (Tiruttoṇṭar Purāṇam) of Cēkkiḻār", PERIYA,
            author="Cēkkiḻār", ref_system="carukkam/section.sub-section.verse as numbered in the Project Madurai files",
            completeness="partial",
            notes="PM has published kāṇṭam 1 (carukkams 1–5) and kāṇṭam 2 carukkam 6 (parts 1–4) only; the remaining "
                  "carukkams were not available. Global serial numbers of the PM files are not used as refs.")
    r = emit_edition(e, ps, _src(PERIYA), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


# ============================================================================ Tiruvācakam

def tiruvachakam() -> list[str]:
    files = ["0003_01", "0003_02"]
    toc: "OrderedDict[int, tuple[str, int, int]]" = OrderedDict()
    for fid in files:
        for ln in pm_body(pm_lines(fid)):
            m = re.match(r"^\s*(\d+)\.?\s+(\S.*?)\s*\(\s*(\d+)\s*(?:-\s*(\d+))?\s*\)\s*மின்பதிப்பு", ln)
            if m:
                a = int(m.group(3)); b = int(m.group(4) or a)
                toc[int(m.group(1))] = (m.group(2).strip(), a, b)
    ps: list[Passage] = []
    linenum_stripped = 0
    sec = 0
    for fid in files:
        L = pm_body(pm_lines(fid))
        sub = None
        buf: list[str] = []
        meta: list[str] = []
        started = False
        for ln in L:
            s = ln.strip()
            if "மின்பதிப்பு" in s:
                continue
            m = re.match(r"^(\d+)\.\s*(\S.*)$", s)
            if m and int(m.group(1)) in toc and int(m.group(1)) == sec + 1 and not re.search(r"\s\d+\s*$", s) and \
                    (int(m.group(1)) > 10 or re.sub(r"\s", "", toc[int(m.group(1))][0])[:5] in re.sub(r"\s", "", s)):
                # finish an agaval section (single-number) that has no closing verse number
                if sec and toc[sec][1] == toc[sec][2] and buf:
                    ps.append(_tv_passage(toc, sec, toc[sec][1], buf, meta, None)); buf = []
                sec = int(m.group(1)); sub = None; buf = []; meta = []; started = True
                continue
            if not started:
                continue
            if m and sec and toc[sec][1] != toc[sec][2]:
                sub = s; buf = []; continue
            if SKIP_LINE.match(ln) or s in ("Back",):
                if sec and toc[sec][1] == toc[sec][2] and buf and s.startswith("திருச்சிற்றம்பலம்"):
                    ps.append(_tv_passage(toc, sec, toc[sec][1], buf, meta, None)); buf = []
                continue
            if re.match(r"^\(.*\)$", s) and not buf:
                meta.append(s); continue
            if sec and toc[sec][1] == toc[sec][2]:          # agaval: one long poem, line numbers every 5 lines
                m2 = re.match(r"^(.*\S)\s+(\d+)\s*$", s)
                if m2 and int(m2.group(2)) % 5 == 0:
                    buf.append(m2.group(1)); linenum_stripped += 1
                else:
                    buf.append(s)
                continue
            m2 = re.match(r"^(.*\S)\s+(\d+)\s*$", s)
            exp = (int(ps[-1].ref) + 1) if ps else 1
            if m2 and int(m2.group(2)) == exp:
                buf.append(m2.group(1))
                ps.append(_tv_passage(toc, sec, exp, buf, meta, sub)); buf = []
                continue
            buf.append(s)
        if sec and toc[sec][1] == toc[sec][2] and buf:
            ps.append(_tv_passage(toc, sec, toc[sec][1], buf, meta, None))
    have = Counter(p.extra["patikam_no"] for p in ps)
    mism = {k: (have.get(k, 0), b - a + 1) for k, (_, a, b) in toc.items() if have.get(k, 0) != b - a + 1}
    nums = [int(p.ref) for p in ps]
    ok = not mism and nums == list(range(1, len(nums) + 1)) and len(toc) == 51
    note = (f"Count check vs the files' tables of contents: {len(toc)} patikams listed (expected 51), {len(ps)} "
            f"verses parsed, numbered 1–{nums[-1] if nums else 0} {'consecutively' if nums == list(range(1, len(nums) + 1)) else 'WITH GAPS'}; "
            f"patikams whose verse count differs from the toc range: {mism or 'none'}. Poems 1–4 (akaval) are one passage "
            f"each; their marginal line numbers (every 5th line, {linenum_stripped} in all) are omitted from the text.")
    e = _ed("tiruvachakam.ta.pm", "tiruvachakam", "Tiruvācakam (திருவாசகம்) of Māṇikkavācakar", files,
            author="Māṇikkavācakar", ref_system="verse number 1–(end) running through the whole Tiruvācakam (Project Madurai / standard Tirumuṟai 8 numbering)",
            completeness="complete" if ok else "partial",
            notes="Tirumuṟai 8. Patikam number and name in extra.patikam_no / path.")
    r = emit_edition(e, ps, _src(files), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


def _tv_passage(toc, sec, n, buf, meta, sub):
    name = toc[sec][0]
    extra = {"patikam_no": sec, "patikam": name}
    if meta:
        extra["source_notes"] = list(meta)
    if sub:
        extra["subsection"] = sub
    return Passage(ref=str(n), text="\n".join(buf), kind="verse",
                   path=[f"{sec}. {name}", *( [sub] if sub else []), f"பாடல் {n}"],
                   ref_label=f"Tiruvācakam {n} ({sec}. {name})", extra=extra)


# ============================================================================ trailing-number poems

def _parse_trailing(lines: list[str], *, start: int = 1, heading_re=None, max_jump: int = 1):
    """Verses end with a line whose trailing number == next expected verse number.
    Lines of the form 'N.' alone are verse-number labels (dropped).  heading_re lines become path."""
    ps: list[Passage] = []
    buf: list[str] = []
    path: list[str] = []
    exp = start
    gaps = []
    for ln in lines:
        s = ln.strip()
        if SKIP_LINE.match(ln):
            continue
        if re.match(r"^\d+\s*\.?\s*$", s):
            continue
        if heading_re and heading_re.match(s) and not re.search(r"\s\d+\s*$", s):
            path = [s]; buf = []; continue
        m = re.match(r"^(.*\S)\s+(\d+)\s*\.?\s*$", s)
        if m:
            n = int(m.group(2))
            if exp <= n <= exp + max_jump - 1:
                if n != exp:
                    gaps.append((exp, n))
                buf.append(m.group(1))
                ps.append(Passage(ref=str(n), text="\n".join(buf), kind="verse", path=list(path)))
                buf = []
                exp = n + 1
                continue
        buf.append(s)
    return ps, gaps, buf


def tirumantiram() -> list[str]:
    files = ["0004", "0009_01", "0009_02", "0009_03", "0010_01", "0010_02", "0010_03"]
    ps: list[Passage] = []
    seen: set[int] = set()
    dups = 0
    heads: list[str] = []
    marker = re.compile(r"^\.?\s*(\d{1,4})\s*\.{0,3}\s*$")
    headl = re.compile(r"^\.?\s*\(?\d{1,3}\)?\s*\.{1,3}\s*([^\d\s(.].*)$")

    def flush(cur, buf, var):
        nonlocal dups
        if cur is None:
            return
        body = [b for b in buf if b]
        sv = None
        if body:
            m = re.match(r"^(.*\S)\s+(\d+)\s*\.?\s*$", body[-1])
            if m:
                body[-1], sv = m.group(1), int(m.group(2))
        if not body:
            return
        if cur in seen:
            dups += 1
            return
        seen.add(cur)
        extra = {}
        if cur in printed:
            extra["source_number"] = printed[cur]
            extra["ref_inferred"] = "verse number misprinted in the source; corrected from the sequence"
        if sv is not None:
            extra["section_verse"] = sv
        if var:
            extra["variant_readings"] = var
        ps.append(Passage(ref=str(cur), text="\n".join(body), kind="verse", path=list(heads),
                          ref_label=f"Tirumantiram {cur}", extra=extra))

    printed: dict[int, int] = {}
    for f in files:
        cur = None; buf: list[str] = []; var: list[str] = []
        lines = pm_body(pm_lines(f))
        mk = [(k, int(marker.match(ln.strip()).group(1))) for k, ln in enumerate(lines)
              if not SKIP_LINE.match(ln) and marker.match(ln.strip())]
        fix = {k: r for (k, _), r in zip(mk, _resolve_seq([n for _, n in mk]))}
        for k, ln in enumerate(lines):
            s = ln.strip()
            if SKIP_LINE.match(ln) or "முற்றிற்று" in s or s.startswith(("This ", "Please ")):
                continue
            m = marker.match(s)
            if m:
                flush(cur, buf, var)
                cur, pr = fix.get(k, (int(m.group(1)), None)); buf = []; var = []
                if pr is not None and cur not in seen:
                    printed[cur] = pr
                continue
            if s.startswith(".(") or s.startswith("(") and re.match(r"^\(\d+\)\.", s):
                var.append(s); continue
            mh = headl.match(s)
            if mh or (cur is None and len(s) < 60) or re.search(r"தந்திரம்\s*$", s):
                flush(cur, buf, var)
                cur = None; buf = []; var = []
                h = (mh.group(1) if mh else s).strip()
                if re.search(r"தந்திரம்", h):
                    heads = [h]
                else:
                    heads = heads[:1] + [h]
                continue
            buf.append(s)
        flush(cur, buf, var)
    ps.sort(key=lambda p: int(p.ref))
    nums = [int(p.ref) for p in ps]
    gaps = [(a, b) for a, b in zip(nums, nums[1:]) if b != a + 1]
    n = len(ps)
    ok = not gaps and n >= 3000
    note = (f"Count check: {n} verses parsed, numbered {nums[0] if nums else 0}–{nums[-1] if nums else 0} (PM numbering, "
            f"continuous through the tantirams); missing numbers / jumps: {gaps[:25] or 'none'}{' …' if len(gaps) > 25 else ''} "
            f"({len(gaps)} in all); repeated numbers skipped: {dups}; misprinted numbers corrected from the sequence: "
            f"{len(printed)}. Numbers 1155–1418 are absent from PM's files (0009_02 ends at 1154, 0009_03 starts at "
            f"1419). Traditional count ~3000 verses + pāyiram.")
    e = _ed("tirumantiram.ta.pm", "tirumantiram", "Tirumantiram (திருமந்திரம்) of Tirumūlar", files, author="Tirumūlar",
            ref_system="verse number as in the Project Madurai files (continuous through all nine tantirams)",
            completeness="complete" if ok else "partial",
            notes="Tirumuṟai 10. Verse number within its chapter (when printed at the line end) in extra.section_verse; "
                  "variant readings printed as '.(1). …' after a verse are in extra.variant_readings (the inline markers "
                  "'.(1).' are kept in the text as in the source). Some PM files contain stray Latin letters inside Tamil "
                  "words (e.g. 'செபஞ்f'), an encoding artefact recorded in extra.quality.")
    r = emit_edition(e, ps, _src(files), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


# ============================================================================ Nālāyira Divya Prabandham

NDP = [  # standard global pāsuram ranges (1–4000)
    (1, 12, "tiruppallandu", "திருப்பல்லாண்டு", "Tiruppallāṇṭu", "Periyāḻvār"),
    (13, 473, "periyalvar-tirumoli", "பெரியாழ்வார் திருமொழி", "Periyāḻvār Tirumoḻi", "Periyāḻvār"),
    (474, 503, "tiruppavai", "திருப்பாவை", "Tiruppāvai", "Āṇṭāḷ"),
    (504, 646, "nacciyar-tirumoli", "நாச்சியார் திருமொழி", "Nācciyār Tirumoḻi", "Āṇṭāḷ"),
    (647, 751, "perumal-tirumoli", "பெருமாள் திருமொழி", "Perumāḷ Tirumoḻi", "Kulacēkara Āḻvār"),
    (752, 871, "tiruccanda-viruttam", "திருச்சந்த விருத்தம்", "Tirucchanda Viruttam", "Tirumaḻicai Āḻvār"),
    (872, 916, "tirumalai", "திருமாலை", "Tirumālai", "Toṇṭaraṭippoṭi Āḻvār"),
    (917, 926, "tiruppalliyelucci", "திருப்பள்ளியெழுச்சி", "Tiruppaḷḷiyeḻucci", "Toṇṭaraṭippoṭi Āḻvār"),
    (927, 936, "amalanadipiran", "அமலனாதிபிரான்", "Amalaṉātipirāṉ", "Tiruppāṇ Āḻvār"),
    (937, 947, "kanninun-siruttambu", "கண்ணிநுண்சிறுத்தாம்பு", "Kaṇṇinuṇ Ciṟuttāmpu", "Maturakavi Āḻvār"),
    (948, 2031, "periya-tirumoli", "பெரிய திருமொழி", "Periya Tirumoḻi", "Tirumaṅkai Āḻvār"),
    (2032, 2051, "tirukkuruntandakam", "திருக்குறுந்தாண்டகம்", "Tirukkuṟuntāṇṭakam", "Tirumaṅkai Āḻvār"),
    (2052, 2081, "tirunedundandakam", "திருநெடுந்தாண்டகம்", "Tiruneṭuntāṇṭakam", "Tirumaṅkai Āḻvār"),
    (2082, 2181, "mudal-tiruvandadi", "முதல் திருவந்தாதி", "Mutal Tiruvantāti", "Poykai Āḻvār"),
    (2182, 2281, "irandam-tiruvandadi", "இரண்டாம் திருவந்தாதி", "Iraṇṭām Tiruvantāti", "Pūtattāḻvār"),
    (2282, 2381, "munram-tiruvandadi", "மூன்றாம் திருவந்தாதி", "Mūṉṟām Tiruvantāti", "Pēyāḻvār"),
    (2382, 2477, "nanmukan-tiruvandadi", "நான்முகன் திருவந்தாதி", "Nāṉmukaṉ Tiruvantāti", "Tirumaḻicai Āḻvār"),
    (2478, 2577, "tiruviruttam", "திருவிருத்தம்", "Tiruviruttam", "Nammāḻvār"),
    (2578, 2584, "tiruvasiriyam", "திருவாசிரியம்", "Tiruvāciriyam", "Nammāḻvār"),
    (2585, 2671, "periya-tiruvandadi", "பெரிய திருவந்தாதி", "Periya Tiruvantāti", "Nammāḻvār"),
    (2672, 2672, "tiruvelukurrirukkai", "திருவெழுகூற்றிருக்கை", "Tiruveḻukūṟṟirukkai", "Tirumaṅkai Āḻvār"),
    (2673, 2712, "siriya-tirumadal", "சிறிய திருமடல்", "Ciṟiya Tirumaṭal", "Tirumaṅkai Āḻvār"),
    (2713, 2790, "periya-tirumadal", "பெரிய திருமடல்", "Periya Tirumaṭal", "Tirumaṅkai Āḻvār"),
    (2791, 3892, "tiruvaymoli", "திருவாய்மொழி", "Tiruvāymoḻi", "Nammāḻvār"),
    (3893, 4000, "ramanuja-nurrandadi", "இராமானுச நூற்றந்தாதி", "Irāmāṉuca Nūṟṟantāti", "Tiruvaraṅkattamutaṉār"),
]
def _nfc_key(x: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", x)).rstrip(".")


NDP_HEADINGS = {_nfc_key(r[3]) for r in NDP} | {_nfc_key(x) for x in ("காப்பு", "தனியன்", "தனியன்கள்", "ஸ்ரீ:", "வெண்பாக்கள்", "வெண்பா")}
NDP_FILES = ["0005_01", "0005_02", "0006_01", "0006_02", "0007", "0008_01", "0008_02"]
METER = re.compile(r"(விருத்தம்|வெண்பா|கலித்துறை|தாழிசை|கலிப்பா|ஆசிரியப்பா|வஞ்சிப்பா|கொச்சக|நேரிசை|இன்னிசை|செந்துறை|"
                   r"குறள்வெண்|அகவல்|தரவு)\s*\d*\.?\s*$")
NONVERSE = re.compile(r"(அருளிச்\s*செய்|அருளியது|தனியன்|திருவடிகளே\s*சரணம்|^ஸ்ரீ|ராமானுஜாய|நம:|முற்றிற்று|"
                      r"^\d+\s*:\s*\S|பத்து\s*$|திருமொழி\s*$|This |Please |webpage|^\(.*\)$)")


def divya_prabandham() -> list[str]:
    verses: dict[int, dict] = {}
    srcnos: dict[int, str | None] = {}
    tanians: list[tuple[int, list[str]]] = []      # (next pāsuram no., lines)
    dup = 0
    for fid in NDP_FILES:
        L = pm_body(pm_lines(fid))
        cur = None; buf: list[str] = []; closed = False; tmoli = None; cur_tmoli = None; leftover: list[str] = []
        last = max(verses) if verses else 0

        def flush():
            nonlocal dup
            if cur is None or not buf:
                return
            body = list(buf)
            alt = None; vno = None
            m = re.match(r"^(.*\S)\s+(\d+\.\d+\.\d+)\s*$", body[-1])
            if m:
                body[-1], alt = m.group(1), m.group(2)
            else:
                m = re.match(r"^(.*\S)\s+(\d{1,3})\s*\.?\s*$", body[-1])
                if m:
                    body[-1], vno = m.group(1), int(m.group(2))
            if cur in verses:
                dup += 1; return
            verses[cur] = {"lines": [b.strip() for b in body], "decad": alt, "vno": vno, "tmoli": cur_tmoli}

        resolved = _ndp_markers(L, last)
        for k, ln in enumerate(L):
            s = ln.strip()
            if k in resolved and resolved[k] is None:
                continue                                   # second half of a split number ("2" / "010")
            if k in resolved:
                n_src = resolved[k]
                flush()
                if leftover:
                    tl = [x for x in leftover if not NONVERSE.search(x) and not METER.search(x) and not SKIP_LINE.match(x)
                          and "பாடல்கள்" not in x and _nfc_key(x) not in NDP_HEADINGS]
                    if len(tl) >= 2:
                        tanians.append((n_src[0], tl))
                    leftover = []
                cur, src_no = n_src
                cur_tmoli = tmoli
                if cur not in verses:
                    srcnos[cur] = src_no
                last = max(last, cur); buf = []; closed = False
                continue
            mt = re.match(r"^(\d{1,2})\s*:\s*(\S.*)$", s)
            if mt:
                tmoli = f"{mt.group(1)}: {mt.group(2)}"
                closed = closed or bool(buf)
                leftover.append(s); continue
            if closed or cur is None:
                leftover.append(s); continue
            if SKIP_LINE.match(ln) or NONVERSE.search(s) or METER.search(s):
                if buf:
                    closed = True
                leftover.append(s)
                continue
            buf.append(s)
            if re.search(r"\s(\d+\.\d+\.\d+|\d{1,3}\.?)\s*$", s) and not re.search(r"\(\d\)\s*$", s):
                closed = True
        flush()
    # a work's / tirumoli's last verse may run on into following unmarked material (vāḻi verses, the next work's
    # taṉiyaṉ): trim it to the modal line count of its group and keep the excess out of the text
    groups: dict = {}
    for n in sorted(verses):
        rng = next((r for r in NDP if r[0] <= n <= r[1]), None)
        groups.setdefault((rng[2] if rng else None, verses[n]["tmoli"]), []).append(n)
    trimmed = 0
    for key, ns in groups.items():
        counts = Counter(len(verses[n]["lines"]) for n in ns[:-1])
        if not counts:
            continue
        mode, freq = counts.most_common(1)[0]
        last_v = verses[ns[-1]]
        if freq >= 3 and len(last_v["lines"]) >= mode + 2:
            last_v["excess"] = last_v["lines"][mode:]
            last_v["lines"] = last_v["lines"][:mode]
            trimmed += 1
    made = []
    for a, b, slug, ta_name, en_name, author in NDP:
        nums = [n for n in sorted(verses) if a <= n <= b]
        if slug == "siriya-tirumadal":
            skip(f"divya-prabandham-{slug}", "ta", SRC,
                 "PM etext 0007 has this work only in a defective conversion from an ad-hoc romanisation "
                 "(e.g. 'ங்க' printed '-ண்க' as in 'உர-ண்கிலும்', final 'ய்' printed 'இ' as in 'போஇ', 'துழாஇ', "
                 "'வெஃஆவே'), with kaṇṇi numbers 1–76 instead of pāsuram numbers; refused as garbled")
            continue
        if not nums:
            skip(f"divya-prabandham-{slug}", "ta", SRC, "no pāsurams of this range found in the Project Madurai files")
            continue
        ps = []
        for (nxt, tl) in tanians:
            if a <= nxt <= b and nxt == nums[0]:
                ps.append(Passage(ref="taniyan", text="\n".join(tl), kind="verse", path=[ta_name, "தனியன்"],
                                  ref_label=f"{en_name}, taṉiyaṉ", extra={"taniyan": True,
                                  "note": "invocatory verse(s) by later ācāryas, printed before the work"}))
        for n in nums:
            v = verses[n]
            alt = {}
            if v["decad"]:
                alt["decad"] = v["decad"]
            path = [ta_name] + ([v["tmoli"]] if v["tmoli"] else []) + [f"பாசுரம் {n}"]
            extra = {"alt_refs": alt} if alt else {}
            if v["vno"]:
                extra["verse_in_decad"] = v["vno"]
            if v.get("excess"):
                extra["excluded_following_lines"] = "\n".join(v["excess"])
            if srcnos.get(n):
                extra["source_number"] = srcnos[n]
                extra["ref_inferred"] = "pāsuram number misprinted in the source; corrected from the sequence"
            ps.append(Passage(ref=str(n), text="\n".join(v["lines"]), kind="verse", path=path,
                              ref_label=f"{en_name} (NDP {n})", extra=extra))
        missing = [n for n in range(a, b + 1) if n not in verses]
        ok = not missing
        note = (f"Count check vs the standard Nālāyira numbering ({a}–{b}, {b - a + 1} pāsurams): {len(nums)} parsed; "
                f"missing numbers: {_ranges(missing) or 'none'}.")
        wid = f"divya-prabandham-{slug}"
        e = _ed(f"{wid}.ta.pm", wid, f"{en_name} ({ta_name}) — Nālāyira Divya Prabandham", NDP_FILES, author=author,
                ref_system="Nālāyira Divya Prabandham global pāsuram number (1–4000, standard numbering)",
                completeness="complete" if ok else "partial",
                notes=f"Component work of the Nālāyira Divya Prabandham (pāsurams {a}–{b}). Decad refs printed in the source "
                      f"(e.g. 1.1.5) are in extra.alt_refs.decad; taṉiyaṉs printed before the work are one passage 'taniyan'. "
                      f"Repetition marks '(2)' are kept as printed.")
        r = emit_edition(e, ps, _src([f for f in NDP_FILES]), script="Taml", count_ok=ok, count_notes=note)
        if r:
            made.append(r)
    return made


def _ndp_markers(L: list[str], last: int) -> dict:
    """Find pāsuram-number lines and resolve source misprints from the sequence.

    Returns {line index: (number, printed number or None)}; value None marks a line consumed as the second
    half of a number split over two lines ("2" / "010" = 2010)."""
    raw = []
    for k, ln in enumerate(L):
        s = unicodedata.normalize("NFC", ln.strip())
        m = re.match(r"^(\d{1,4})\s*[:@]?\s*$", s) or re.match(r"^(\d{3,4})\s+(பெரிய திருமொழி)$", s)
        if m:
            raw.append((k, int(m.group(1)), s))
    out: dict = {}
    i = 0
    while i < len(raw):
        k, n, s = raw[i]
        exp = last + 1
        nxt = [raw[i + j][1] for j in range(1, 4) if i + j < len(raw)]
        if n == exp:
            out[k] = (n, None)
        elif i + 1 < len(raw) and raw[i + 1][0] == k + 1 and int(f"{n}{L[k + 1].strip()}") == exp:
            out[k] = (exp, f"{n} / {L[k + 1].strip()}"); out[k + 1] = None; i += 1
        elif any(v == exp + j for j, v in enumerate(nxt, 1)):
            out[k] = (exp, s)
        elif last < n <= last + 60:
            out[k] = (n, None)
        elif n <= last and n >= last - 3:
            out[k] = (n, None)                          # duplicated number: flush() drops it as duplicate
        else:
            i += 1
            continue                                    # stray digit line (e.g. the "2" of a broken "1.6.2")
        last = max(last, out[k][0])
        i += 1
    return out


def _resolve_seq(nums: list[int]) -> list[tuple[int, int | None]]:
    """Correct isolated misprints in a running number sequence: a number that breaks the sequence while the
    following number(s) continue it is replaced by the expected one. Returns [(number, printed-if-changed)]."""
    out = []
    last = None
    for i, n in enumerate(nums):
        if last is None or n == last + 1:
            out.append((n, None)); last = n; continue
        nxt = nums[i + 1:i + 3]
        if nxt and (nxt[0] == last + 2 or (len(nxt) > 1 and nxt[1] == last + 3)):
            out.append((last + 1, n)); last = last + 1
        else:
            out.append((n, None)); last = max(last, n)
    return out


def _ranges(nums: list[int]) -> str:
    out = []
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in out)


# ============================================================================ Tiruppugaḻ

SANTAM_LETTERS = set("தனநாெேிீ்ைகடமஜுொோஞண") | set(" .-–,0123456789/()+")


def _is_santam(s: str) -> bool:
    """Rhythm-syllable lines (cantam) such as 'தனன தந்த ...... தனதான' or 'தகதிமி-2, தகிட-1 1/2'."""
    toks = [t for t in re.split(r"[\s,./()+–-]+", s) if t and not t.isdigit() and t != "......"]
    return bool(toks) and all(t.startswith("த") for t in toks)


def tiruppugal() -> list[str]:
    files = ["0180", "0187", "0189", "0191"]
    ps: list[Passage] = []
    cur = None
    seen = set()
    for f in files:
        L = pm_body(pm_lines(f))
        for ln in L:
            s = ln.strip()
            m = re.match(r"^பாடல்\s*(\d+)\s*(?:-+|–)?\s*(.*)$", s)
            if m:
                if cur:
                    ps.append(cur)
                n = int(m.group(1))
                cur = {"n": n, "title": m.group(2).strip(), "raga": None, "santam": [], "lines": [], "notes": []}
                continue
            if cur is None or SKIP_LINE.match(ln):
                continue
            if re.match(r"^ராகம்", s) or re.match(r"^தாளம்", s):
                cur["raga"] = s; continue
            if not cur["lines"] and _is_santam(s):
                cur["santam"].append(s); continue
            if re.match(r"^(This |Please |\S+ webpage)", s):
                continue
            cur["lines"].append(s)
    if cur:
        ps.append(cur)
    out = []
    fixed = _resolve_seq([c["n"] for c in ps])
    for c, (n_fix, printed) in zip(ps, fixed):
        if printed is not None:
            c["printed"] = c["n"]; c["n"] = n_fix
    for c in ps:
        if c["n"] in seen or not c["lines"]:
            continue
        seen.add(c["n"])
        extra = {"deity_or_place": c["title"]}
        if c.get("printed"):
            extra["source_number"] = c["printed"]
            extra["ref_inferred"] = "song number misprinted in the source (duplicate/out of sequence); corrected from the sequence"
        if c["raga"]:
            extra["raga_tala"] = c["raga"]
        if c["santam"]:
            extra["santam"] = "\n".join(c["santam"])
        out.append(Passage(ref=str(c["n"]), text="\n".join(c["lines"]), kind="verse",
                           path=[f"பாடல் {c['n']} {c['title']}".strip()], ref_label=f"Tiruppukaḻ {c['n']}", extra=extra))
    nums = [int(p.ref) for p in out]
    gaps = [(a, b) for a, b in zip(nums, nums[1:]) if b != a + 1]
    ok = not gaps and nums[:1] == [1]
    note = (f"Count check: {len(out)} songs parsed, numbered {nums[0] if nums else 0}–{nums[-1] if nums else 0}; "
            f"gaps: {gaps[:15] or 'none'} (PM's four files list 1–1326; the received corpus has ~1330 songs).")
    e = _ed("tiruppugal.ta.pm", "tiruppugal", "Tiruppukaḻ (திருப்புகழ்) of Aruṇakirinātar", files, author="Aruṇakirinātar",
            ref_system="song number as in the Project Madurai files (1–1326)", completeness="complete" if ok else "partial",
            notes="One passage per song. The rhythmic pattern (cantam) printed before each song is in extra.santam and the "
                  "rāga/tāḷa line in extra.raga_tala (rāga assignments are modern performance tradition).")
    r = emit_edition(e, out, _src(files), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


# ============================================================================ Abhirāmi Antāti, Kandar Anubhūti

def abhirami_antati() -> list[str]:
    fid = "0026_01"
    L = pm_body(pm_lines(fid))
    ps = []
    i = 0
    while i < len(L):
        s = L[i].strip()
        m = re.match(r"^(\d{1,3})\s*:\s*(\S.*)$", s)
        if m:
            n = int(m.group(1))
            lines = [m.group(2)] + [x.strip() for x in L[i + 1:i + 4]]
            ps.append(Passage(ref=str(n), text="\n".join(lines), kind="verse", path=[f"பாடல் {n}"],
                              ref_label=f"Abhirāmi Antāti {n}"))
            i += 4
            continue
        i += 1
    nums = [int(p.ref) for p in ps]
    ok = nums == list(range(1, 101))
    # the 4-line rule: every verse line should be a short metrical line; explanation lines are long prose
    long_lines = [p.ref for p in ps if any(len(x) > 70 for x in p.text.split("\n"))]
    ok = ok and not long_lines
    note = (f"Count check: {len(ps)} antāti verses (expected 100 numbered 1–100: {'yes' if nums == list(range(1, 101)) else 'NO'}); "
            f"verses whose 4 lines look like prose (possible mis-split): {long_lines or 'none'}. The file interleaves a modern "
            f"prose explanation after each verse; only the 4 verse lines are ingested. Kāppu and nūṟpayaṉ verses are not "
            f"numbered in the file and were not ingested.")
    e = _ed("abhirami-antati.ta.pm", "abhirami-antati", "Abhirāmi Antāti (அபிராமி அந்தாதி) of Abhirāmi Paṭṭar", [fid],
            author="Abhirāmi Paṭṭar", ref_system="verse number 1–100 (standard)", completeness="complete" if ok else "partial",
            notes="Verse text only; the interleaved modern Tamil prose explanation (copyright status unclear) is excluded.")
    r = emit_edition(e, ps, _src([fid]), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []


def kandar_anubhuti() -> list[str]:
    fid = "0023"
    L = pm_body(pm_lines(fid))
    start = next((i for i, l in enumerate(L) if re.match(r"^\s*கந்தர்\s*(அனுபூதி|அநுபூதி)\s*$", l.strip())), None)
    if start is None:
        skip("kandar-anubhuti", "ta", SRC, "section heading not found in pm0023")
        return []
    kappu: list[str] = []
    verses: dict[int, list[str]] = {}
    notes: dict[int, str] = {}
    buf: list[str] = []
    stage = "head"
    exp = 1
    for ln in L[start + 1:]:
        s = ln.strip()
        if stage == "head":
            if s == "நூல்":
                stage = "body"
            elif s != "காப்பு" and not s.startswith("("):
                kappu.append(s)
            continue
        if SKIP_LINE.match(ln) or (re.search(r"(விருத்தம்|அலங்காரம்)\s*$", s) and len(s) < 40):
            break
        m = re.match(r"^(.*\S)\s+(\d{1,2})\s*$", s)
        if not m:
            buf.append(s)
            continue
        buf.append(m.group(1))
        n = int(m.group(2))
        if n == exp + 1 and len(buf) > 4:              # previous verse truncated in the source and unnumbered
            verses[exp] = buf[:-4]
            notes[exp] = "verse truncated in the source (incomplete last line, no verse number printed)"
            buf = buf[-4:]
        verses[n] = buf
        buf = []
        exp = n + 1
        if n == 51:
            break
    out = []
    if len(kappu) == 4:
        out.append(Passage(ref="kappu", text="\n".join(kappu), kind="verse", path=["காப்பு"],
                           ref_label="Kandar Anubhūti, kāppu"))
    for n in sorted(verses):
        extra = {"source_note": notes[n]} if n in notes else {}
        out.append(Passage(ref=str(n), text="\n".join(verses[n]), kind="verse", path=[f"பாடல் {n}"],
                           ref_label=f"Kandar Anubhūti {n}", extra=extra))
    nums = sorted(verses)
    not4 = [n for n in nums if len(verses[n]) != 4]
    ok = nums == list(range(1, 52)) and not not4 and not notes
    note = (f"Count check: kāppu {'found' if len(kappu) == 4 else 'NOT found'} + {len(nums)} verses (expected 51, numbered "
            f"1–51: {'yes' if nums == list(range(1, 52)) else 'NO'}); verses not of 4 lines: {not4 or 'none'}; "
            f"truncated in source: {sorted(notes) or 'none'}.")
    e = _ed("kandar-anubhuti.ta.pm", "kandar-anubhuti", "Kandar Anubhūti (கந்தர் அனுபூதி) of Aruṇakirinātar", [fid],
            author="Aruṇakirinātar", ref_system="verse number 1–51 (standard); 'kappu' for the invocation",
            completeness="complete" if nums == list(range(1, 52)) and not notes else "partial",
            notes="Extracted from PM etext no. 23, which also contains Kandar Alaṅkāram and the Vēl/Mayil/Cēval viruttams "
                  "(not ingested here)." + (" Verse(s) " + ", ".join(map(str, sorted(notes))) + " are truncated in the source."
                                            if notes else ""))
    r = emit_edition(e, out, _src([fid]), script="Taml", count_ok=ok, count_notes=note)
    return [r] if r else []

# ============================================================================ English: Kural (Pope; Drew & Lazarus), 1886

def tirukkural_english() -> list[str]:
    fid = "0153"
    # the HTML has stray raw line breaks inside lines (even inside words: "wat\nch"); real breaks are <br>.
    # The prose translation is set in <i>…</i>; mark it so it can be told apart from the couplet.
    h = pm_html(fid).lstrip("\ufeff").replace("\r", "").replace("\n", "")
    h = re.sub(r"(?is)<i>(.*?)</i>", lambda m: "\n\x01" + re.sub(r"(?i)<br\s*/?>", "\x02", m.group(1)) + "\n", h)
    h = re.sub(r"(?i)<br\s*/?>|</?(p|tr|div|h\d|table|center|li|hr|title)(\s[^>]*)?>", "\n", h)
    t = BeautifulSoup(h, "lxml").get_text()
    L = pm_body([x.replace("\xa0", " ").rstrip() for x in t.split("\n") if x.replace("\x01", "").strip()])
    heads = re.compile(r"^\s*(PART\s+[IVX]+\.?.*|\d+\.\d+(?:\.\d+)?\.?\s+\S.*)$")
    entries: list[dict] = []
    path: dict = {"part": None, "sec": None, "ch": None}
    cur = None
    for ln in L:
        s = ln.strip()
        m = re.match(r"^(\d{1,4})\s*[.,]?\s*$", s)
        if m:
            cur = {"n": int(m.group(1)), "lines": [], "path": [x for x in (path["part"], path["sec"], path["ch"]) if x]}
            entries.append(cur)
            continue
        h = heads.match(s)
        if h:
            if s.upper().startswith("PART"):
                path.update(part=s, sec=None, ch=None)
            elif re.match(r"^\d+\.\d+\.\d+", s):
                path["ch"] = s
            else:
                path.update(sec=s, ch=None)
            cur = None
            continue
        if s.startswith("End of tirukkuRaL"):
            break
        if cur is not None and s:
            cur["lines"].append(s)
    fixed = _resolve_seq([e["n"] for e in entries])
    pope, prose = [], []
    odd = []
    seen = set()
    for e, (n, printed) in zip(entries, fixed):
        if n in seen or not e["lines"]:
            continue
        seen.add(n)
        extra = {"source_number": printed} if printed is not None else {}
        plain = [x for x in e["lines"] if not x.startswith("\x01")]
        couplet = plain[:2]
        rest = [x.lstrip("\x01").replace("\x02", "\n").strip() for x in e["lines"] if x.startswith("\x01")]
        if not rest and len(plain) > 2:                # prose printed without the opening <i>
            rest = ["\n".join(plain[2:])]
            extra["source_note"] = "prose line not italicised in the source; identified by position"
        elif len(plain) > 2:
            couplet = plain
        if len(couplet) != 2 or len(rest) != 1:
            odd.append(n)
        pope.append(Passage(ref=str(n), text="\n".join(couplet), kind="verse", path=e["path"],
                            ref_label=f"Kural {n}", lang="en", extra=dict(extra)))
        if rest:
            prose.append(Passage(ref=str(n), text="\n".join(rest), kind="prose", path=e["path"],
                                 ref_label=f"Kural {n}", lang="en", extra=dict(extra)))
    nums = sorted(int(p.ref) for p in pope)
    ok = nums == list(range(1, 1331)) and not odd
    note = (f"Count check: {len(pope)} kurals (expected 1–1330: {'yes' if nums == list(range(1, 1331)) else 'NO'}; "
            f"missing in the source: {_ranges(sorted(set(range(1, 1331)) - set(nums))) or 'none'}); "
            f"entries not in the expected 2 verse lines + 1 prose line layout: {odd[:20] or 'none'}"
            f"{' …' if len(odd) > 20 else ''} ({len(odd)}).")
    lic = ("Translation published 1886 (W. H. Allen), public domain; " + PM_TERMS)
    made = []
    e1 = _ed("tirukkural.en.pope", "tirukkural", "The Sacred Kurral — English verse translation by G. U. Pope (1886)",
             [fid], author="G. U. Pope (translator)", ref_system="kural number 1–1330", year=1886, lang="en",
             kind="translation", license_=lic, completeness="complete" if nums == list(range(1, 1331)) else "partial",
             notes="Pope's rhymed couplet renderings, from 'The Sacred Kurral of Tiruvalluva-Nayanar' (1886) as keyed by "
                   "Project Madurai (etext 153). The prose translation printed under each couplet is a separate edition "
                   "(tirukkural.en.drew-lazarus).")
    e1.script = "Latn"
    r = emit_edition(e1, pope, _src([fid]), script=None, count_ok=ok, count_notes=note)
    if r:
        made.append(r)
    e2 = _ed("tirukkural.en.drew-lazarus", "tirukkural",
             "Tirukkural — English prose translation by W. H. Drew (1–630) and John Lazarus (631–1330), as printed 1886",
             [fid], author="W. H. Drew; John Lazarus (translators)", ref_system="kural number 1–1330", year=1886,
             lang="en", kind="translation", license_=lic, completeness="complete" if len(prose) == 1330 else "partial",
             notes="Literal prose translation printed under Pope's couplets in the 1886 volume (Drew's 1840/1852 "
                   "translation for kurals 1–630, completed by Lazarus).")
    e2.script = "Latn"
    r = emit_edition(e2, prose, _src([fid]), script=None, count_ok=ok and len(prose) == 1330,
                     count_notes=note.replace("kurals", "kurals with prose") + f" Prose passages: {len(prose)}.")
    if r:
        made.append(r)
    return made


# ============================================================================ entry point

def run() -> list[str]:
    made: list[str] = []
    for fn in (tirukkural, tirukkural_english, tevaram, tiruvachakam, tirumantiram, divya_prabandham, tiruppugal,
               abhirami_antati, kandar_anubhuti, kamba, periya_puranam):
        print(f"[ta] {fn.__name__}", flush=True)
        made += fn()
    skip("tiruvachakam", "en", SRC,
         "G. U. Pope's 1900 English Tiruvācakam (PM etexts 0094, 0222) was found, but the translation is interleaved "
         "with Pope's notes and introductions and numbered by his own stanza/line scheme (Roman stanza numerals, running "
         "line numbers), which does not map cleanly onto the Tamil verse numbers; not parsed in this pass")
    return made
