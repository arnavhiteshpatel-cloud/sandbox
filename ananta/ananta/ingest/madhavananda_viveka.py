"""Vivekacūḍāmaṇi (ascribed to Śaṅkara), English translation with notes by Swami Madhavananda (Advaita Ashrama,
Mayavati, 1921), from Internet Archive OCR (item `vivekachudamanio00sankrich`, University of California copy).

Edition `vivekachudamani.en.madhavananda`: one passage per verse (ref = Madhavananda's verse number), the
translator's bracketed notes as `<verse>.n1` passages (kind "note"). See docs/ingest/MADHAVANANDA_VIVEKA.md.

Deterministic cleanup only: running heads ('VIVEKACHUDAMANI 3') and page numbers removed; the interleaved
Devanagari verse text, which the OCR turned into debris ('^Tfar m^T^t g%t^^'), is dropped and counted (the Sanskrit
is in the library as vivekachudamani.sa.gretil); line-end hyphens joined; verses split by a page break re-joined.
Verse numbers are accepted when they form the best increasing chain (ia_ocr.number_chain). OCR errors stay.
"""
from __future__ import annotations

import difflib
import re
from collections import Counter
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from . import ia_ocr

INGESTER = "ananta.ingest.madhavananda_viveka"
IDENT = "vivekachudamanio00sankrich"
FNAME = "vivekachudamanio00sankrich_djvu.txt"
EID = "vivekachudamani.en.madhavananda"
SA_ED = "vivekachudamani.sa.gretil"
LICENSE = ("Public domain. Swami Madhavananda (1888–1965), Vivekachudamani of Sri Sankaracharya, text with English "
           "translation, notes and an index, Advaita Ashrama, Mayavati, 1921 (title page: '1921'). US: published "
           "before 1930 → public domain. India: translator died 1965; term of 60 years after death expired at the "
           "end of 2025 (Copyright Act 1957 s.22) → public domain since 2026-01-01.")
ATTRIBUTION = ("Swami Madhavananda (tr.), Vivekachudamani of Sri Sankaracharya (Mayavati: Advaita Ashrama, 1921); OCR "
               "text from the Internet Archive scan vivekachudamanio00sankrich (University of California Libraries).")
_HEAD = re.compile(r"(?i)^(?:\d{1,3}\s+)?V\W?I\W?V\W?E\W?K\W?A\W?\s*-?\s*C\W?H\W?U\W?D\W?A\W?M\W?A\W?[NW]\W?I\W?\s*\d{0,3}\W?$")


def _is_head(s: str) -> bool:
    """Running head 'VIVEKACHUDAMANI 23' / '20 VlVEKACmJDAMANI' as the OCR spells it (fuzzy, short lines only)."""
    if _HEAD.match(s):
        return True
    if len(s) > 35:
        return False
    toks = s.split()
    best = max(toks, key=lambda t: len(re.sub(r"[^A-Za-z]", "", t)), default="")
    rest = [t for t in toks if t is not best]
    core = re.sub(r"[^A-Za-z]", "", best).upper()
    if len(core) < 10 or any(len(re.sub(r"[^A-Za-z]", "", t)) >= 4 for t in rest):
        return False
    if len(rest) > 2:   # 'VIVEKACHUDAM ANS' split in two
        return False
    return difflib.SequenceMatcher(None, core, "VIVEKACHUDAMANI").ratio() >= 0.7


_PAGE = re.compile(r"^[\[(]?\s*[\dIlivx]{1,4}\s*[\])]?\.?$")
# verse number: optional one/two-letter debris ('V 26.'), the number (OCR letter forms allowed), an optional range
# ('198-9.' = verses 198 and 199), the period; '20  A firm' (period lost) is read only as the very next number
_NUM = re.compile(r"^(?:[^\s\d\[{]{1,2}\s)?([0-9IlOoSi]{1,3})(?:\s?[-—–]\s?(\d{1,3}))?['’]?\s?(?:[.,]{1,2}|[-/](?=\s))"
                  r"\s*(?=[^\d\s.,])")
_NUM_NOPERIOD = re.compile(r"^(\d{1,3})\s+(?=[A-Z][a-z]*\s)")
_LOOSE = re.compile(r"^\S{1,6}\s?[.,]\s+(?=[A-Z(])")
# a note may begin after a stray OCR mark: 'r  [The idea is ...'
_NOTE = re.compile(r"^(?:[^\s\[{\\]{1,2}\s+)?(?:[\[{]|\\_?\s?(?=[A-Z]))")   # '[', '{' or '\' / '\_' for '['

_MARGIN = re.compile(r"^\s*(?!\d+\s)([^\s.,]{1,3})\s{3,}(?=\S)")
_JUNK_TOKEN = re.compile(r"[\^%$#@*■•<>|»«\\]|[a-z][A-Z]|^(?:rv|rs|fv)_?\W*$")
_MARKS = {"rv", "rs", "fv", "fN", "rN"}   # margin ornaments the OCR read as two letters on a line of their own
_GARBLED_LEAD = re.compile(r"^(?:\S*[^\sA-Za-z]\S*\s+){1,3}(?=[A-Z][a-z])")   # '\'\' *i(il"  Work is ...'
_CLOSE = re.compile(r"[\]}](?:\s*\S{0,3})?$")   # ']' closing a note, perhaps followed by a stray mark ('] vX')


def _bracket(line: str) -> bool:
    """A note's opening or closing line ('{Resiraini^t^ centres—', 'happiness. ] vX'); never dropped as debris."""
    return bool(_NOTE.match(line) or _CLOSE.search(line))


def _debris(line: str, vocab: ia_ocr.Vocab) -> bool:
    """Devanagari/ornament debris: ia_ocr.deva_garbage, or a line mostly made of junk tokens ('sr^m^TCR^^Tnr^TTg')."""
    if ia_ocr.deva_garbage(line, vocab):
        return True
    toks = line.split()
    junk = sum(len(t) for t in toks if _JUNK_TOKEN.search(t))
    return junk >= 0.5 * max(1, sum(len(t) for t in toks))
_TERMINAL = re.compile(r"[.?!;:'’\"”)\]]\s*$")
SPOT_CHECK = ("Spot check (2026-12-05, 30 random passages, ia_ocr.sample seed 20261206): 3/30 (10%) serious "
              "defects (a verse with several garbled words: 401 'hi the One Entity perfectly hill ... Jiikc'; 566 'As "
              "riiilk pomed into milk'; one verse cut short by a false note opener, since fixed), 12/30 minor OCR "
              "errors (a stray letter or '^' in a word), 15/30 clean. Not clean enough to quote to a person without "
              "the page in hand: retrieval=study.")


def _vals(tok: str) -> set[int]:
    t = tok.translate(str.maketrans({"I": "1", "l": "1", "i": "1", "O": "0", "o": "0", "S": "5"}))
    return {int(t)} if t.isdigit() else set()


def _range_end(start: int, tail: str | None) -> int:
    """'198-9' → 199, '200-1' → 201, '13-14' → 14."""
    if not tail:
        return start
    s = str(start)
    end = int(s[:-len(tail)] + tail) if len(tail) < len(s) else int(tail)
    return end if start < end <= start + 3 else start


def parse(text: str, vocab: ia_ocr.Vocab) -> dict:
    st: Counter = Counter()
    L = []
    for x in text.splitlines():
        # a margin mark the OCR read before a line ('*2_     the aversion'): short non-word token + wide gap
        m = _MARGIN.match(x)
        if m and m.group(1) not in ("a", "A", "I", "O"):
            x = x[m.end():]
            st["margin_marks_dropped"] += 1
        L.append(re.sub(r"\s+", " ", x).strip())
    start = next(i for i, s in enumerate(L) if re.match(r"^[I1l]\.\s+I bow to Govinda", s))
    end = next(i for i in range(start, len(L)) if re.fullmatch(r"INDEX\.?", L[i]))
    blocks: list[dict] = []
    cur: list[str] = []
    page_break = False
    at = start

    def flush():
        nonlocal cur, page_break
        if cur:
            blocks.append({"lines": cur, "line": at, "after_break": page_break})
            page_break = False
        cur = []

    for i in range(start, end):
        s = L[i]
        if not s:
            flush()
            continue
        if _is_head(s) or (_PAGE.match(s) and not L[i - 1] and not L[min(i + 1, end)]):
            st["running_heads" if _is_head(s) else "page_numbers"] += 1
            flush()
            page_break = True
            continue
        if not cur:
            at = i
        cur.append(s)
    flush()
    # drop Devanagari debris (whole blocks, or debris lines at a block's edge)
    kept = []
    for b in blocks:
        ls = b["lines"]
        while ls and _debris(ls[0], vocab) and not _NUM.match(ls[0]) and not _bracket(ls[0]):
            ls = ls[1:]
            st["devanagari_debris_lines_dropped"] += 1
        while ls and _debris(ls[-1], vocab) and not _bracket(ls[-1]):
            ls = ls[:-1]
            st["devanagari_debris_lines_dropped"] += 1
        mark = " ".join(ls).strip("■• ")
        if ls and (mark in _MARKS or (len(mark) <= 3 and not mark.isalnum())):
            st["stray_marks_dropped"] += 1
            continue
        if ls:
            b["lines"] = ls
            kept.append(b)
    # a note printed directly under the verse (no blank line) starts its own block
    split = []
    for b in kept:
        ls, cut = b["lines"], 0
        for x in range(1, len(ls)):
            if _NOTE.match(ls[x]):
                split.append({**b, "lines": ls[cut:x]} if cut == 0 else {**b, "lines": ls[cut:x], "after_break": False})
                cut = x
                st["notes_split_from_verse_block"] += 1
        split.append(b if cut == 0 else {**b, "lines": ls[cut:], "after_break": False})
    blocks = split
    # verse numbers
    for b in blocks:
        b["n"], b["how"], b["m"], b["end"] = None, "", None, None
        if _NOTE.match(b["lines"][0]):
            continue
        m = _NUM.match(b["lines"][0])
        if m and _vals(m.group(1)):
            b["m"], b["vals"], b["strict"] = m, _vals(m.group(1)), True
        elif (m := _NUM_NOPERIOD.match(b["lines"][0])):
            b["m"], b["vals"], b["strict"] = m, {int(m.group(1))}, False
    cands = [b for b in blocks if b["m"]]
    for b, (v, how) in zip(cands, ia_ocr.number_chain([(b["vals"], b["strict"]) for b in cands], limit=700)):
        if v is not None:
            b["n"], b["how"] = v, how
            b["end"] = _range_end(v, b["m"].group(2)) if b["strict"] and b["m"].lastindex == 2 else v
    # a number without its period right after a combined passage ('4-5.' ... '6  Let'): the chain saw 4, not 5
    last = None
    for b in blocks:
        if b["n"] is not None:
            last = b
        elif b["m"] and not b["strict"] and last is not None and b["vals"] == {last["end"] + 1}:
            nxt = next((x["n"] for x in blocks[blocks.index(b) + 1:] if x["n"] is not None), None)
            if nxt is None or nxt > last["end"] + 1:
                b["n"] = b["end"] = last["end"] + 1
                b["how"] = "printed"
                last = b
    # numbers the OCR garbled beyond reading ('fi^S.'): fill a gap when the paragraphs that start like a verse
    # between two accepted numbers are exactly as many as the missing numbers
    acc = [i for i, b in enumerate(blocks) if b["n"] is not None]
    for i, j in zip([-1] + acc, acc):
        va = blocks[i]["end"] if i >= 0 else 0
        vb = blocks[j]["n"]
        between = [b for b in blocks[i + 1:j]
                   if not _NOTE.match(b["lines"][0]) and (b["m"] or _LOOSE.match(b["lines"][0]))]
        if vb - va > 1 and not between:
            # a number lost entirely: the one paragraph that follows a closed note and starts a new sentence
            between = [b for p, b in zip(blocks[i:j], blocks[i + 1:j])
                       if _CLOSE.search(p["lines"][-1]) and not _NOTE.match(b["lines"][0])
                       and not _CLOSE.search(b["lines"][-1]) and _GARBLED_LEAD.match(b["lines"][0])]
        if vb - va > 1 and len(between) == vb - va - 1:
            for x, b in enumerate(between, start=va + 1):
                b["m"] = b["m"] or _LOOSE.match(b["lines"][0]) or _GARBLED_LEAD.match(b["lines"][0])
                b["n"], b["end"], b["how"] = x, x, "by sequence"
                st["verse_numbers_by_sequence"] += 1
    # after the last accepted number: a verse-like paragraph whose garbled number is one digit from the next
    # number ('.530.' for 580)
    while acc := [i for i, b in enumerate(blocks) if b["n"] is not None]:
        k = acc[-1]
        nxt = blocks[k]["end"] + 1
        tail = [b for b in blocks[k + 1:] if not _NOTE.match(b["lines"][0]) and (m := _LOOSE.match(b["lines"][0]))
                and (d := re.sub(r"\D", "", m.group(0))) and int(d) in ({nxt} | ia_ocr.one_digit_variants(nxt))]
        if not tail:
            break
        b = tail[0]
        b["m"] = _LOOSE.match(b["lines"][0])
        b["n"], b["end"], b["how"] = nxt, nxt, "misread digit"
    verses: dict[int, dict] = {}
    issues: list[str] = []
    cur_v = None
    in_note = False
    for b in blocks:
        ls = b["lines"]
        if b["n"] is not None:
            m = b["m"]
            cur_v = verses.setdefault(b["n"], {"text": [], "notes": [], "line": b["line"], "printed": m.group(0).strip(),
                                               "how": b["how"], "end": b["end"]})
            cur_v["text"].append([ls[0][m.end():]] + ls[1:])
            in_note = False
            continue
        if cur_v is None:
            st["lines_before_verse_1"] += len(ls)
            continue
        lost_bracket = (not in_note and bool(_CLOSE.search(ls[-1])) and not any("[" in x for x in ls)
                        and not (b["after_break"] and ls[0][:1].islower()))
        if lost_bracket:
            st["notes_with_lost_opening_bracket"] += 1
        # '[i^ense^ helps ...' continuing an unfinished verse sentence with no ']' anywhere: an OCR '[' for a letter
        false_open = (not in_note and not cur_v["notes"] and re.match(r"^\[[a-z]", ls[0])
                      and not any(_CLOSE.search(x) for x in ls) and not _TERMINAL.search(cur_v["text"][-1][-1]))
        if false_open:
            cur_v["text"][-1].extend(ls)
            st["false_note_openers_rejoined"] += 1
            continue
        if _NOTE.match(ls[0]) or in_note or lost_bracket:
            if in_note and cur_v["notes"]:
                cur_v["notes"][-1].extend(ls)
            else:
                cur_v["notes"].append(list(ls))
            in_note = not _CLOSE.search(ls[-1])
            continue
        if b["m"] and b["strict"]:
            st["numbers_out_of_sequence"] += 1
            issues.append(f"printed {b['m'].group(0).strip()!r} at line {b['line'] + 1} out of sequence; "
                          "kept as text of the preceding verse")
        tgt = cur_v["notes"] if cur_v["notes"] else cur_v["text"]
        if b["after_break"] and (ls[0][:1].islower() or not _TERMINAL.search(tgt[-1][-1])):
            tgt[-1].extend(ls)
            st["paragraph_rejoins"] += 1
        elif cur_v["notes"]:
            # unbracketed text after a note: continuation of the verse or a stray paragraph; keep with the notes
            cur_v["notes"][-1].extend(ls)
            issues.append(f"unbracketed paragraph at line {b['line'] + 1} kept with note {len(cur_v['notes'])} of "
                          f"the preceding verse: {' '.join(ls)[:60]!r}")
            st["unbracketed_lines_after_note"] += len(ls)
        else:
            cur_v["text"].append(list(ls))
    covered = {x for v, r in verses.items() for x in range(v, r["end"] + 1)}
    missing = [x for x in range(1, max(covered) + 1) if x not in covered] if covered else []
    for v, r in sorted(verses.items()):
        if r["how"] == "misread digit":
            issues.append(f"printed {r['printed']!r} read as {v} (one digit misread; sequence)")
        elif r["how"] == "by sequence":
            issues.append(f"printed {r['printed']!r} read as {v} by sequence (number garbled)")
    return {"verses": verses, "stats": st, "issues": issues, "missing": missing}


def build(text: str, url: str, sha: str, imprint: str, out_dir: Path | None = None, ref_vocab: set | None = None,
          sanskrit_dir: Path | None = None) -> dict:
    vocab = ia_ocr.Vocab(text.splitlines(), ref_vocab)
    P = parse(text, vocab)
    st, verses = P["stats"], P["verses"]
    sa = sanskrit_dir or corpus_dir()
    sa_p = sa / f"{SA_ED}.jsonl.gz"
    sa_n = sum(1 for r in iter_passages(sa_p) if re.fullmatch(r"\d+", r["ref"])) if sa_p.exists() else None
    n_notes = 0
    top = max((r["end"] for r in verses.values()), default=0)
    sa_refs = sorted(int(r["ref"]) for r in iter_passages(sa_p) if re.fullmatch(r"\d+", r["ref"])) if sa_p.exists() else []
    sa_gap = sorted(set(range(1, max(sa_refs) + 1)) - set(sa_refs)) if sa_refs else []
    combined = [f"{v}–{r['end']}" for v, r in sorted(verses.items()) if r["end"] > v]
    vnotes = (f"verse passages {len(verses)} covering numbers 1–{top} (printed as combined passages: "
              f"{', '.join(combined) or 'none'}; extra.covers lists them); missing numbers {P['missing'] or 'none'}. "
              f"Sanskrit edition {SA_ED}: {sa_n if sa_n is not None else 'not in library'} numbered verses"
              + (f" (1–{max(sa_refs)}, without {sa_gap})" if sa_refs else "")
              + f"; Madhavananda numbers 1–{top}. Verse numbers are Madhavananda's and are not re-aligned to GRETIL "
              f"(the two recensions differ by {abs(top - (sa_n or 0))} in count). Numbering issues "
              f"{len(P['issues'])}: {'; '.join(P['issues'])}")
    ed = Edition(edition_id=EID, work_id="vivekachudamani", title="Vivekacūḍāmaṇi — tr. Swami Madhavananda (1921)",
                 lang="en", kind="translation", source_id="internet-archive", source_url=url, license=LICENSE,
                 rights_class="redistributable", attribution=ATTRIBUTION,
                 ref_system="verse as numbered by Madhavananda (1921); '<verse>.n<k>' = translator's notes",
                 author="Swami Madhavananda", year="1921", script="Latn",
                 completeness="complete" if not P["missing"] else "partial", validated=False,
                 validation_notes=vnotes, ingester=INGESTER, notes="")
    passages = []
    for v in sorted(verses):
        r = verses[v]
        # Madhavananda's verses are single prose paragraphs: blocks split by the scan's spacing are re-joined;
        # Devanagari debris lines inside a verse (not at its first line) are dropped
        lines = [x for p in r["text"] for x in p]
        keep = lines[:1]
        for x in lines[1:]:
            if _debris(x, vocab):
                st["devanagari_debris_lines_dropped"] += 1
            else:
                keep.append(x)
        txt = ia_ocr.join_lines(keep, vocab, st)
        if not txt.strip():
            continue
        q = ia_ocr.suspect_tokens(txt, vocab)
        ex = {"source_line": r["line"] + 1, "printed_number": r["printed"],
              "quality": {"ocr": "uncorrected OCR (IA scan of the 1921 edition)", **({"suspect_tokens": q} if q else {})}}
        if r["how"] == "misread digit":
            ex["number_note"] = f"printed {r['printed']!r}, read as {v} by sequence (one digit misread)"
        elif r["how"] == "by sequence":
            ex["number_note"] = f"printed {r['printed']!r} (garbled), read as {v} by sequence"
        lab = f"{v}–{r['end']}" if r["end"] > v else str(v)
        if r["end"] > v:
            ex["covers"] = [str(x) for x in range(v, r["end"] + 1)]
        passages.append(Passage(ref=str(v), text=txt, path=["Vivekacūḍāmaṇi (Madhavananda)", f"Verse {lab}"],
                                kind="verse", ref_label=f"Vivekacūḍāmaṇi {lab} (Madhavananda)", extra=ex))
        k = 0
        for nt in r["notes"]:
            t = ia_ocr.join_lines([x for x in nt if not _debris(x, vocab) or _bracket(x)], vocab, st)
            if not re.search(r"[A-Za-z]{3}", t):
                st["empty_notes_dropped"] += 1
                continue
            k += 1
            passages.append(Passage(ref=f"{v}.n{k}", text=t, path=["Vivekacūḍāmaṇi (Madhavananda)", f"Verse {v}",
                                                                   f"Note {k}"],
                                    kind="note", ref_label=f"Vivekacūḍāmaṇi {v}, note (Madhavananda)",
                                    extra={"anchor_ref": str(v), "source_line": r["line"] + 1}))
            n_notes += 1
    ed.notes = (f"Uncorrected OCR of the 1921 Mayavati edition (IA {IDENT}; raw text sha256 {sha}); title page read "
                f"as {imprint!r}. Mechanical cleanup only: running heads {st['running_heads']} and page numbers "
                f"{st['page_numbers']} removed; Devanagari verse text garbled by the OCR dropped "
                f"({st['devanagari_debris_lines_dropped']} lines; the Sanskrit is vivekachudamani.sa.gretil); "
                f"hyphenation joined {st['hyphen_joined']}, compound hyphens kept {st['hyphen_kept']}; verses re-joined "
                f"across page breaks {st['paragraph_rejoins']}; translator's bracketed notes ({n_notes}) are passages "
                f"'<verse>.n<k>'. All cleanup counts: {dict(sorted(st.items()))}. OCR errors are left as printed by the "
                f"OCR. " + SPOT_CHECK)
    with EditionWriter(ed, out_dir) as w:
        for p in passages:
            w.add(p)
    return {"passages": len(passages), "verses": len(verses), "notes": n_notes, "missing": P["missing"],
            "issues": P["issues"], "stats": dict(st), "sanskrit_verses": sa_n}


def run() -> dict:
    meta = ia_ocr.ia_metadata(IDENT)["metadata"]
    if "NOT_IN_COPYRIGHT" not in str(meta.get("possible-copyright-status", "")):
        raise ValueError(f"{IDENT}: IA does not mark the item NOT_IN_COPYRIGHT")
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    imprint = ia_ocr.check_imprint(text, r"MADHAVANANDA[\s\S]{0,300}?MAYAVATI[\s\S]{0,80}?1921", window=8000)
    return build(text, url, sha, imprint, ref_vocab=ia_ocr.reference_vocab())


if __name__ == "__main__":
    print({k: v for k, v in run().items() if k != "issues"})
