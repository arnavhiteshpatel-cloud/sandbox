"""F. S. Growse, *The Rámáyana of Tulsi Dás*, translated from the original Hindi (6th edition, revised and
corrected, Allahabad: Ram Narain Lal, 1914; Growse's translation first appeared 1876–1883), from the Internet
Archive scan `rmyanaoftuls00tulauoft` (University of Toronto). See docs/ingest/GROWSE_TULSIDAS.md.

    ramcharitmanas.en.growse    one passage per dohā group: the caupāīs / chands / sorathās that lead up to a
                                dohā together with that dohā, ref "<book>.<dohā number>" in Growse's numbering
                                ("<book>.0" = the opening invocation and sorathās; "<book>.<n>+" = verses after
                                the book's last dohā; "<book>.colophon" = the closing colophon). A dohā printed as a range ("Dohá 34-36") is one passage under its
                                first number with extra.covers.

Growse's dohā numbering differs from the Gītā Press numbering used by `ramcharitmanas.awa.wikisource-belvedere`
(Bāla 367 vs 361, Ayodhyā 313 vs 326, Araṇya 41 vs 46, Laṅkā 118 vs 121, Uttara 127 vs 130), so the edition has
its own ref_system and is not claimed to align with the Awadhi text.

Method (deterministic; no word is changed): body text and page-foot notes are told apart by type size from the
`_djvu.xml` layout file (pd_scan_common.classify_page); running heads and scan specks are dropped; the unit labels
("Chaupái 3.", "Dohá 12.", "Sorathá 1.", "Chhand 4.") become structure, not text; end-of-line hyphenation is
joined; footnote marks glued to words ('bards2', 'honoured.^') are removed and the notes kept in extra.page_notes.
OCR errors (notably the accented vowels of names: 'Rdma', 'R^ma', 'Sitd' for Ráma, Sítá) are left as they are and
counted in extra.quality.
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

INGESTER = "ananta.ingest.growse_tulsidas"
IA_ID = "rmyanaoftuls00tulauoft"
EDITION_ID = "ramcharitmanas.en.growse"
WORK = "ramcharitmanas"
AWADHI = "ramcharitmanas.awa.wikisource-belvedere"
REF_SYSTEM = ("<book 1–7>.<dohā number in Growse's numbering> — each passage groups the caupāīs (and chands, "
              "sorathās) with the dohā that closes them; <book>.0 = opening invocation; '<n>+' = verses after the last dohā; <book>.colophon = colophon "
              "(Growse, 6th ed. 1914)")
BOOKS = ["Childhood (Bāla-kāṇḍa)", "Ayodhyā (Ayodhyā-kāṇḍa)", "The Forest (Araṇya-kāṇḍa)",
         "Kishkindhā (Kiṣkindhā-kāṇḍa)", "The Beautiful (Sundara-kāṇḍa)", "Laṅkā (Laṅkā-kāṇḍa)",
         "The Sequel (Uttara-kāṇḍa)"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]
GITA_PRESS = [361, 326, 46, 30, 60, 121, 130]    # dohā counts of the Gītā Press text (as in the Belvedere meta)

# Result of reading the 30 seeded random passages of logs/acq_b/ramcharitmanas.en.growse.spotcheck.txt (seed 1914)
# by hand, 2026-12-05. Re-read and update if the parser changes.
SCOPE_NOTE = (
    "retrieval=study — kept out of the guide's conversation retrieval: in a hand check of 30 seeded random passages, "
    "25 (83%) showed OCR damage a reader would notice, mostly in names with accented vowels ('Rdma', 'R^ma', "
    "'Kd,kabhusundi', 'Girijd' for Ráma, Kákabhusundi, Girijá) and stray marks ('/', '■', 'assembl}^'), so the "
    "English is not clean enough to quote to a person. The translation itself is readable and useful for study."
)

# ------------------------------------------------------------------------------------------ labels

_LABEL = re.compile(
    r"^\W{0,2}(?P<kind>[CGOQ]\s?h\s?[a-z(^é]{1,3}\s?[uvwnií(^]?\s?[pP][a-z(^é]{0,3}[il]?|D\s?o\s?[hWU]\s?[a-zéá^]?|"
    r"S\s?o\s?r\s?[a-z^]{1,5}|S\s?o\s?r\s?e|[CG]\s?h\s?h\s?[a-z]{1,2}\s?n\s?d\s?[a-z]{0,2}|C\s?h\s?a\s?n\s?d\s?[a-z]{0,2}|S\s?[l1]\s?o\s?k\s?[a-z]{0,2})"
    r"(?P<rest>.{0,30})$")
_BOOK = re.compile(r"^\W{0,2}B\s?O\s?O\s?K\s+([IVXl1]{1,4})\b")
_INVOCATION = re.compile(r"^\W{0,2}Sanskrit\s+Invocation", re.I)
_COLOPHON = re.compile(r"^\W{0,3}(?:T|t)h[iu]+s\s+endeth", re.I)


def label_kind(word: str) -> str:
    w = re.sub(r"\s", "", word).lower()
    if w.startswith(("doh", "dow", "dou")):
        return "doha"
    if w.startswith("sor"):
        return "soratha"
    if w.startswith(("chh", "ghh", "chan")):
        return "chhand"
    if w.startswith(("sl", "s1")):
        return "sloka"
    return "chaupai"


def parse_label(line: str) -> dict | None:
    """'Dohd 34-36. tfC' -> {'kind': 'doha', 'start': {34}, 'end': {36}, 'clean': True}. None if not a label."""
    m = _LABEL.match(line.strip())
    if not m:
        return None
    rest = m.group("rest")
    kind = label_kind(m.group("kind"))
    # the label line holds only the label, a number (or range) and scan noise — never running text
    numbered = re.match(r"\s*[\dIlSOoiQUuzZ$&?sBd^]{1,4}(?:\s?[-—–]\s?[\dIlSOoiQUuzZ$&?sBd^]{1,4})?\s?[.,:/]", rest)
    if not (numbered and (kind in ("doha", "chaupai") or not re.search(r"[a-z]{3,}", rest[numbered.end():]))):
        if re.search(r"[a-z]{3,}", rest) or len(re.findall(r"[A-Za-z]{3,}", rest)) > 1:
            return None
    nm = re.match(r"\s*([\dIlSOoiQUuzZ$&?sBd^]{1,4})(?:\s?[-—–]\s?([\dIlSOoiQUuzZ$&?sBd^]{1,4}))?\s?[.,:/]?",
                  rest)
    start, end, clean, tok = set(), set(), False, ""
    if nm and nm.group(1):
        tok = nm.group(0).strip()
        start = label_candidates(nm.group(1))
        clean = nm.group(1).isdigit()
        if nm.group(2):
            end = label_candidates(nm.group(2))
            clean = clean and nm.group(2).isdigit()
    return {"kind": kind, "start": start, "end": end, "clean": clean, "label": line.strip(), "tok": tok}


# extra confusions seen in this scan's label numbers ('2QQ' = 266, 'U5' = 145, '2i4' = 244, '2^d' = 249)
_LABEL_DIGIT = {"Q": "069", "U": ["14"], "u": ["14"], "i": "14", "d": "9", "^": "0123456789", "S": "358",
                "s": "358"}


def label_candidates(tok: str) -> set[int]:
    import itertools
    opts = []
    for ch in tok.replace(" ", ""):
        if ch.isdigit():
            opts.append([ch])
        elif ch in _LABEL_DIGIT:
            v = _LABEL_DIGIT[ch]
            opts.append(list(v))
        elif ch in c.OCR_DIGIT:
            v = c.OCR_DIGIT[ch]
            opts.append([v] if ch in "nH" else list(v))
        else:
            return set()
    out = set()
    for combo in itertools.islice(itertools.product(*opts), 2000):
        x = "".join(combo)
        if x and len(x) <= 3 and int(x) > 0:
            out.add(int(x))
    return out


def assign_numbers(labels: list[dict]) -> tuple[list[tuple[int, int, str]], list[str]]:
    """Dohā numbers for the dohā labels of one book, in order: (start, end, how).

    Growse's printed numbering has genuine jumps (dohās translated together, e.g. 'Dohá 34-36', or numbers
    skipped), so a label is not simply 'previous + 1'. Clean labels that keep the sequence increasing (the
    longest such chain) are anchors; each label between two anchors takes the smallest of its OCR readings that
    fits between them, else — only when the gap leaves no choice — the one number possible; otherwise
    previous + 1, marked 'guess'."""
    n = len(labels)
    vals: list[tuple[int, int] | None] = [None] * n
    for i, lb in enumerate(labels):
        if lb["clean"] and len(lb["start"]) == 1:
            st_ = min(lb["start"])
            en = min(lb["end"]) if lb["end"] else st_
            if en >= st_:
                vals[i] = (st_, en)
    # longest chain of clean labels with increasing numbers that leaves room for the labels between them
    idx = [i for i in range(n) if vals[i]]
    best: dict[int, tuple[int, int | None]] = {}
    for a in idx:
        best[a] = (1, None)
        if vals[a][0] < a + 1:          # need room for the labels before it
            best[a] = (0, None)
            continue
        for b in idx:
            if b >= a:
                break
            if best[b][0] and vals[a][0] - vals[b][1] >= a - b and best[b][0] + 1 > best[a][0]:
                best[a] = (best[b][0] + 1, b)
    anchors = set()
    if best:
        k = max(best, key=lambda x: best[x][0])
        while k is not None:
            anchors.add(k)
            k = best[k][1]
    out: list[tuple[int, int, str]] = []
    notes = []
    prev_end = 0
    for i, lb in enumerate(labels):
        if i in anchors:
            out.append((vals[i][0], vals[i][1], "printed"))
            prev_end = vals[i][1]
            continue
        nxt = next((j for j in range(i + 1, n) if j in anchors), None)
        hi = vals[nxt][0] - (nxt - i) if nxt is not None else prev_end + 50
        fits = sorted(x for x in lb["start"] if prev_end < x <= hi)
        if fits:
            s0 = fits[0]
            ends = sorted(x for x in lb["end"] if s0 < x <= hi)
            e0 = ends[0] if ends else s0
            how = "printed" if lb["clean"] else "read"
        elif hi == prev_end + 1:
            s0 = e0 = prev_end + 1
            how = "forced"
        else:
            s0 = e0 = prev_end + 1
            how = "guess"
        if how != "printed":
            notes.append(f"{lb['label'][:18]!r} -> {s0}{'–' + str(e0) if e0 > s0 else ''} ({how})")
        out.append((s0, e0, how))
        prev_end = e0
    return out, notes


_HEAD_WORDS = re.compile(r"[A-Z]{3,}|L\s?a\s?n\s?k\s?a")


def is_running_head(ln: str) -> bool:
    ln = ln.strip()
    return (len(ln) <= 40 and len(ln.split()) <= 6 and bool(_HEAD_WORDS.search(ln)) and not _BOOK.match(ln)
            and not parse_label(ln) and not _INVOCATION.match(ln))


# ------------------------------------------------------------------------------------------ inline marks

_MARK_TOKEN = re.compile(r"(?<!\S)[\^*]{1,3}(?!\S)")
_MARK_AFTER_PUNCT = re.compile(r"(?<=[.,;:!?'\"’”)])[\^*\d]{1,2}(?=\s|$)")
_MARK_AFTER_WORD = re.compile(r"(?<=[a-z]{3})(?:\^|\d)(?=[\s,.;:!?'\"’”)]|$)")


def strip_note_marks(t: str, stats: Counter) -> str:
    n0 = len(t)
    for rx in (_MARK_TOKEN, _MARK_AFTER_PUNCT, _MARK_AFTER_WORD):
        t, k = rx.subn("", t)
        stats["footnote_marks_removed"] += k
    if len(t) != n0:
        t = re.sub(r"[ \t]{2,}", " ", t)
    return t


# ------------------------------------------------------------------------------------------ parse

class Unit:
    def __init__(self, kind: str, label: str, info: dict | None = None):
        self.kind, self.label, self.info = kind, label, info or {}
        self.lines: list[str] = []
        self.paras: list[list[str]] = []

    def add_para(self, lines: list[str]):
        self.paras.append(list(lines))


def walk(pages: list[list[c.DPara]], body_pitch: float, body_h: float, stats: Counter):
    """Yield events in reading order: ('book', n) ('label', info) ('text', lines) ('pagenotes', [texts], page)."""
    started = after_book = False
    for page in pages:
        c.classify_page(page, body_pitch, body_h, is_running_head)
        notes = []
        for p in page:
            if p.cls == "head":
                stats["running_heads_removed"] += 1
                continue
            if p.cls == "junk":
                stats["specks_removed"] += 1
                continue
            first = p.lines[0].strip()
            mb = _BOOK.match(first)
            if mb:
                started = True
                after_book = True
                yield ("book", mb.group(1))
                continue
            if after_book and len(p.lines) <= 2 and len(p.text) <= 40 and not re.search(r"[a-z]{4,}", p.text):
                stats["book_titles_removed"] += 1      # 'AYODHYA.' / 'THE SEQUEL' / 'lanKa.' under the book heading
                continue
            after_book = False
            if not started:
                continue
            if p.cls == "note":
                notes.append(p.lines)
                continue
            # split the paragraph at label lines
            buf: list[str] = []
            for ln in p.lines:
                s = ln.strip()
                info = parse_label(s)
                if info or _INVOCATION.match(s):
                    if buf:
                        yield ("text", buf)
                        buf = []
                    yield ("label", info or {"kind": "invocation", "label": s, "start": set(), "end": set(),
                                             "clean": False})
                else:
                    buf.append(ln)
            if buf:
                yield ("text", buf)
        if started and notes:
            yield ("pagenotes", notes, page[0].page if page else 0)


def roman_book(tok: str) -> int | None:
    t = tok.replace("l", "I").replace("1", "I").upper()
    return ROMAN.index(t) + 1 if t in ROMAN else None


class Parse:
    def __init__(self):
        self.groups: list[dict] = []
        self.stats = Counter()
        self.issues: list[str] = []
        self.issue_books: list[int] = []


def parse(pages, body_pitch, body_h) -> Parse:
    out = Parse()
    st = out.stats
    events = list(walk(pages, body_pitch, body_h, st))
    book = 0
    group: dict | None = None
    unit: Unit | None = None
    expect = 1
    seen_doha = False
    dohas_in_book: list[int] = []

    def new_group(ref_n, kind="verse"):
        return {"book": book, "n": ref_n, "units": [], "kind": kind, "notes": [], "covers": None}

    def close():
        nonlocal group
        if group and any(u.paras for u in group["units"]):
            if group["kind"] == "verse" and group["n"] != 0 and not group.get("closing"):
                group["n"] = f"{expect - 1}+"     # verses after the book's last dohā
            out.groups.append(group)
        group = None

    # dohā numbers, book by book
    numbers: dict[int, tuple[int, int, str]] = {}
    cur_book: list[int] = []

    def solve():
        if cur_book:
            res, notes = assign_numbers([events[j][1] for j in cur_book])
            for j, r in zip(cur_book, res):
                numbers[j] = r
            out.issues.extend(f"book {len(out.issue_books) + 1}: {x}" for x in notes)
            out.issue_books.append(len(notes))
            cur_book.clear()

    for i, e in enumerate(events):
        if e[0] == "book":
            solve()
        elif e[0] == "label" and e[1]["kind"] == "doha":
            cur_book.append(i)
    solve()

    for i, ev in enumerate(events):
        if ev[0] == "book":
            close()
            n = roman_book(ev[1]) or book + 1
            if n != book + 1:
                out.issues.append(f"book heading {ev[1]!r} read as {n}; expected {book + 1}")
            book = book + 1
            expect, seen_doha, dohas_in_book = 1, False, []
            group = new_group(0)
            unit = None
            st["books"] += 1
            continue
        if ev[0] == "pagenotes":
            target = group or (out.groups[-1] if out.groups else None)
            if target is not None:
                for lines in ev[1]:
                    target["notes"].append(c.join_lines(lines, st))
                    st["page_notes"] += 1
            continue
        if ev[0] == "label":
            info = ev[1]
            k = info["kind"]
            if k == "doha":
                st["doha_labels"] += 1
                # close the running group's text, then this dohā becomes the group's closing unit
                s, e, how = numbers[i]
                st[f"doha_numbers_{how}"] += 1
                if group is not None and (group.get("closing") or (group["n"] == 0 and all(
                        u.kind in ("invocation", "soratha", "sloka") for u in group["units"]))):
                    close()                       # consecutive dohās, or the opening invocation, stay apart
                if group is None:
                    group = new_group(s)
                group["n"] = s
                group["covers"] = list(range(s, e + 1)) if e > s else None
                unit = Unit("doha", info["label"], info)
                group["units"].append(unit)
                group["closing"] = True
                seen_doha = True
                expect = e + 1
                dohas_in_book.append(s)
                continue
            # any other label: a dohā group that already has its dohā is complete
            if group is not None and group.get("closing"):
                close()
            if group is None:
                group = new_group(expect if seen_doha else 0)
            if k in ("chaupai", "chhand") and not seen_doha and group["n"] == 0 and any(
                    u.kind in ("invocation", "soratha", "sloka") for u in group["units"]):
                close()                       # the opening invocation/sorathās end before the first caupāī
                group = new_group(expect)
            unit = Unit(k, info["label"], info)
            group["units"].append(unit)
            st[f"labels_{k}"] += 1
            continue
        # text
        lines = ev[1]
        first = lines[0].strip()
        if _COLOPHON.match(first) or (group and group.get("kind") == "colophon"):
            if group is None or group.get("kind") != "colophon":
                close()
                group = new_group("colophon", kind="colophon")
                unit = Unit("colophon", "")
                group["units"].append(unit)
                st["colophons"] += 1
            unit.add_para(lines)
            continue
        if group is None:
            group = new_group(expect if seen_doha else 0)
        if unit is None or unit not in group["units"]:
            unit = Unit("text", "")
            group["units"].append(unit)
        unit.add_para(lines)
    close()
    return out


# ------------------------------------------------------------------------------------------ build

def group_text(g: dict, st: Counter) -> str:
    parts = []
    for u in g["units"]:
        for para in u.paras:
            t = c.join_lines(para, st)
            t = strip_note_marks(t, st)
            if t:
                parts.append(t)
    return c.nfc("\n".join(parts))


def verbatim_check(texts: list[str], raw_text: str, k: int = 40, seed: int = 13) -> tuple[int, int, list[str]]:
    key = quote_words(re.sub(r"-\s*\n\s*(?=[a-z])", "", raw_text))
    picks = c.sample(list(enumerate(texts)), k, seed=seed)
    ok, fails = 0, []
    for i, t in picks:
        q = quote_words(t).split()
        wins = [" ".join(q[j:j + 6]) for j in (0, max(0, len(q) // 2 - 3), max(0, len(q) - 6))] if len(q) >= 6 \
            else [" ".join(q)]
        if all(w in key for w in wins):
            ok += 1
        else:
            fails.append(str(i))
    return ok, len(picks), fails


SPOT_CHECK = {"checked": 30, "defective": 25, "note": "mostly accented vowels in names and stray marks"}


def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    meta = c.ia_metadata(IA_ID, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(IA_ID, offline=offline)
    imprint = c.check_title_page(text, [r"RAMAYANA", r"GROWSE", r"SIXTH EDITION", r"RAM NARAIN LAL"])
    xurl, _x, xraw = c.ia_text(IA_ID, f"{IA_ID}_djvu.xml", offline=offline)
    pages = c.djvu_pages(xraw)
    bp, bh = c.body_metrics(pages)
    res = parse(pages, bp, bh)
    st = res.stats
    vocab = c.Vocabulary.from_corpus(corpus_dir(), c.VOCAB_EDITIONS)

    rows = []
    per_book: dict[int, list[int]] = {}
    for g in res.groups:
        t = group_text(g, st)
        if not t:
            continue
        ref = f"{g['book']}.{g['n']}"
        extra: dict = {"units": [u.label for u in g["units"] if u.label]}
        if g["covers"]:
            extra["covers"] = [f"{g['book']}.{n}" for n in g["covers"]]
        if g["notes"]:
            extra["page_notes"] = g["notes"]
        q = {}
        sus = c.suspect_tokens(t, vocab)
        if sus:
            q["suspect_tokens"] = sus[:30]
        if q:
            extra["quality"] = q
        kind = "colophon" if g["kind"] == "colophon" else "verse"
        if isinstance(g["n"], int) and g["n"] > 0:
            per_book.setdefault(g["book"], []).append(g["n"])
            if g["covers"]:
                per_book[g["book"]].extend(g["covers"][1:])
        rows.append((ref, t, g, extra, kind))

    # coverage per book against Growse's own last dohā number
    cov = {}
    for b in range(1, 8):
        got = sorted(set(per_book.get(b, [])))
        hi = max(got) if got else 0
        miss = [n for n in range(1, hi + 1) if n not in set(got)]
        cov[b] = {"dohas": len(got), "highest": hi, "missing": miss, "gita_press": GITA_PRESS[b - 1]}
    texts = [r[1] for r in rows if r[4] == "verse"]
    dr = c.defect_rate(texts, vocab)
    vok, vn, vfails = verbatim_check(texts, text)
    sheet = logs_dir() / "acq_b" / f"{EDITION_ID}.spotcheck.txt"
    c.write_spot_check_sheet(sheet, c.sample([(r[0], r[1]) for r in rows if r[4] == "verse"], 30, seed=1914))

    e = Edition(
        edition_id=EDITION_ID, work_id=WORK,
        title="The Rámáyana of Tulsi Dás — tr. F. S. Growse (6th ed., Allahabad 1914)",
        lang="en", kind="translation", source_id="internet-archive",
        source_url=f"https://archive.org/details/{IA_ID}",
        license=("Public domain: this printing published Allahabad (Ram Narain Lal) 1914 (IA date; Growse's "
                 "translation first published 1876–1883) — public domain in the US (published before 1931); "
                 "F. S. Growse died 1893 — public domain in India (life + 60) and the UK/EU (life + 70). The 6th "
                 "edition is marked 'revised and corrected' without naming a reviser; as a 1914 publication it is "
                 f"public domain in the US either way. Scan: Internet Archive {IA_ID} (University of Toronto), "
                 "marked NOT_IN_COPYRIGHT."),
        rights_class="redistributable",
        attribution=("F. S. Growse (tr.), The Rámáyana of Tulsi Dás, 6th ed., Ram Narain Lal, Allahabad, 1914; OCR "
                     f"text: Internet Archive, {url}"),
        ref_system=REF_SYSTEM, author="Frederic Salmon Growse (1836–1893)", year="1914 (1st ed. 1876–1883)",
        completeness="partial", validated=False, ingester=INGESTER,
    )
    cov_txt = "; ".join(
        f"Book {ROMAN[b - 1]}: {v['dohas']} dohā numbers up to {v['highest']} (Gītā Press {v['gita_press']})"
        + (f", missing {v['missing'][:12]}" if v["missing"] else "") for b, v in cov.items())
    e.validation_notes = (
        f"Dohā coverage in Growse's own numbering: {cov_txt}. Growse's dohā counts differ from the Gītā Press "
        f"numbering of {AWADHI} in Books I, II, III, VI and VII, so refs are NOT aligned with the Awadhi edition "
        f"(own ref_system). Verbatim check: {vok}/{vn} seeded random passages found word-for-word (6-word "
        f"windows) in the raw OCR text" + (f" (failed: {vfails})" if vfails else "") + ". "
        f"OCR quality: {dr['suspect_tokens']} suspect tokens in {dr['tokens']} ({dr['suspect_token_rate']:.2%}); "
        f"{dr['passages_with_suspects']}/{dr['passages']} passages contain at least one. "
        + (f"Hand spot check: {SPOT_CHECK['defective']}/{SPOT_CHECK['checked']} random passages with visible OCR "
           f"damage ({SPOT_CHECK['note']}). " if SPOT_CHECK["checked"] else "")
        + ("Numbering issues: " + "; ".join(res.issues[:25]) + (" …" if len(res.issues) > 25 else "") + ". "
           if res.issues else "")
        + "Not marked validated: uncorrected OCR."
    )
    e.notes = (
        (SCOPE_NOTE + " | " if SCOPE_NOTE else "")
        + f"Source: Internet Archive item {IA_ID} (IA date {date}); title page read: " + "; ".join(imprint)
        + f". Raw files: {url} (sha256 {c.sha256(raw)}), {xurl} (sha256 {c.sha256(xraw)}). Deterministic cleanup "
        f"only: running heads ({st['running_heads_removed']}) and scan specks ({st['specks_removed']}) removed; unit "
        f"labels (Chaupái/Dohá/Sorathá/Chhand) moved out of the text into extra.units; end-of-line hyphenation "
        f"joined ({st['hyphenation_joined']}); footnote marks glued to words removed ({st['footnote_marks_removed']}); "
        f"page-foot notes ({st['page_notes']}) separated by type size and kept in extra.page_notes of the passage "
        "being read at the foot of that page (a note may refer to an earlier passage on the same page). Growse's "
        "Introduction is not included. OCR errors are left as they are and flagged in extra.quality.suspect_tokens."
    )
    report = {"edition_id": EDITION_ID, "passages": len(rows), "stats": dict(st), "coverage": cov,
              "issues": res.issues, "defect": dr, "verbatim": [vok, vn, vfails], "spot_check_sheet": str(sheet)}
    with EditionWriter(e, out_dir) as w:
        for ref, t, g, extra, kind in rows:
            b = g["book"]
            n = g["n"]
            if n == 0:
                sect = "Invocation"
            elif kind == "colophon":
                sect = "Colophon"
            elif isinstance(n, str):
                sect = f"After dohā {n.rstrip('+')}"
            else:
                sect = f"Dohā {n}" + (f"–{g['covers'][-1]}" if g["covers"] else "")
            label = f"Rāmcaritmānas (Growse) {ROMAN[b - 1]}, {sect[0].lower() + sect[1:]}"
            w.add(Passage(ref=ref, text=t, path=[f"Book {ROMAN[b - 1]}: {BOOKS[b - 1]}", sect],
                          ref_label=label, kind=kind, extra=extra))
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
