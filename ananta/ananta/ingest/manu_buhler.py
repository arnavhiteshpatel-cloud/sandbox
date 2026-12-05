"""G. Bühler, *The Laws of Manu* (Sacred Books of the East 25, Oxford: Clarendon Press, 1886) — English
translation of the Manusmṛti with Bühler's notes (extracts from seven commentaries), from the Internet Archive
scan `lawsofmanu00bh` (Princeton Theological Seminary Library). See docs/ingest/MANU_BUHLER.md.

    manusmriti.en.buhler     one passage per śloka, ref "<adhyāya>.<śloka>" in Bühler's (Kullūka vulgate)
                             numbering; Bühler's foot-notes on the verse in extra.notes

Content warning recorded in the edition meta: the Manusmṛti is a dharmaśāstra, a normative legal-ritual text of
its time. Its rules on varṇa (caste), on women, on punishments and on "outcastes" are historically situated
prescriptions, contested inside the tradition and outside it; they are not guidance for a person's life today.

Method (deterministic; no word is changed):
  * the layout file `lawsofmanu00bh_djvu.xml` gives each OCR paragraph's type size; SBE foot-notes are set at
    about 80% of the body size, so body (verse) and note paragraphs are told apart by line pitch / word height;
  * running heads ("26 LAWS OF MANU. I, 99.") and scan specks are dropped; chapter headings start a chapter;
  * a body paragraph opening with a number that reads (with the usual OCR confusions: I/l/T→1, O/o→0, 'no'→110)
    as the next expected verse number starts that verse; other body paragraphs continue the current verse;
  * note paragraphs opening with a verse number start the note on that verse; others continue the last note;
  * end-of-line hyphenation is joined, lines are unwrapped; OCR errors (including the SBE italic transliteration
    artefacts such as "Brahma/^a" for Brāhmaṇa) are left as they are and counted in extra.quality.

The Sanskrit `manusmriti.sa.dcs` follows the DCS base edition, whose per-adhyāya counts differ from Bühler's in
adhyāyas 1, 9 and 11, so this edition keeps its own ref_system (no automatic alignment is claimed).
"""
from __future__ import annotations

import gzip
import itertools
import json
import re
import sys
from collections import Counter
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir, logs_dir
from ..textutil import quote_words
from . import pd_scan_common as c

INGESTER = "ananta.ingest.manu_buhler"
IA_ID = "lawsofmanu00bh"
EDITION_ID = "manusmriti.en.buhler"
WORK = "manusmriti"
SANSKRIT = "manusmriti.sa.dcs"
REF_SYSTEM = "adhyāya.śloka (Bühler, SBE 25, 1886: Kullūka/vulgate numbering)"
# Bühler's verse counts per adhyāya (the printed numbering of SBE 25; Kullūka's vulgate, 2,684 ślokas)
CANON = [119, 249, 286, 260, 169, 97, 226, 420, 336, 131, 265, 126]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

CONTEXT_NOTE = (
    "Context: the Manusmṛti is a dharmaśāstra, a normative legal and ritual treatise composed around the 2nd–3rd "
    "century CE. Its prescriptions on varṇa (caste), on women's dependence, on punishments graded by caste and on "
    "'outcastes' are historically situated and were contested within the tradition itself (other smṛtis, bhakti "
    "and reform movements) and outside it; they are not guidance for anyone's life today. Quote it, if at all, as "
    "a historical witness and say so; never present its caste or gender rules as what scripture asks of the person."
)

# Results of reading the 30 seeded random passages of logs/acq_b/manusmriti.en.buhler.spotcheck.txt (seed 1886)
# by hand, 2026-12-05. Re-read and update if the parser changes.
SCOPE_NOTE = (
    "Study scope (kept out of the guide's conversation retrieval): in a hand check of 30 seeded random passages, "
    "12 (40%) had OCR damage visible to a reader (SBE italic transliteration artefacts such as 'Brahma;^a', "
    "'^udra', 'pa7^as'; stray marks such as '/lA', '\\ . |', 'w^orld'), so the English is not clean enough to quote "
    "to a person; and its caste and gender rules need the historical framing above whenever it is cited."
)
HAND_ALIGNMENT_CHECK = (
    "Hand comparison with the Sanskrit of manusmriti.sa.dcs: refs coincide at 2.6, 3.222, 8.314, 10.88, 11.23, "
    "11.241 and 12.100; they differ at 1.91 (DCS counts sentences in adhyāya 1: 145 units vs 119 ślokas), "
    "9.81 (DCS 9.81 'yā rogiṇī' = Bühler 9.82), 9.234 (DCS 9.234 'asaṃbhojyā' = Bühler 9.238) and 11.55 "
    "(DCS 11.55 'anṛtaṃ ca samutkarṣe' = Bühler 11.56)."
)

# ------------------------------------------------------------------------------------------ numbers

_OCR_DIGIT = {"I": "1", "l": "1", "i": "1", "|": "1", "!": "1", "T": "1", "t": "1", "J": "17", "j": "17", "L": "1",
              "]": "17", "[": "1", "O": "0", "o": "0", "Q": "0", "D": "0", "S": "58", "s": "58", "B": "8",
              "g": "9", "q": "9", "Z": "2", "z": "2", "G": "6", "b": "6", "A": "4", "n": "11", "H": "11",
              "y": "7", "?": "7", "&": "8", "$": "8", "e": "6"}

_NUM_HEAD = re.compile(r"^((?:'?[0-9IlLiTtJjSsOoQDBgqZzGbAnHy|!?&$\[\]e]'?){1,4}(?:\s[0-9IlTtio]{1,2}){0,2})"
                       r"(?:\s?[-–]\s?[0-9IlTtSsOoyj]{1,4})?\s?[.,·:]\s*")
_JUNK_PREFIX = re.compile(r"^[^\w\s]{1,3}\s+|^[a-z]{1,2}[^\w\s]{0,2}\s+(?=\d)")


def num_candidates(tok: str, limit: int = 256) -> set[int]:
    """All integers an OCR'd number token can stand for (I/l/T→1, O/o→0, S→5|8, j→1|7, 'no'→110 …)."""
    tok = tok.replace(" ", "").replace("'", "")
    opts = []
    for ch in tok:
        if ch.isdigit():
            opts.append([ch])
        elif ch in _OCR_DIGIT:
            v = _OCR_DIGIT[ch]
            opts.append([v] if ch in "nH" else list(v))
        else:
            return set()
    out = set()
    for combo in itertools.islice(itertools.product(*opts), limit):
        s = "".join(combo)
        if s and len(s) <= 3:
            out.add(int(s))
    return out


def leading_number(text: str) -> tuple[set[int], str, bool] | None:
    """(candidate numbers, rest of the text, clean) if the paragraph opens with a verse/note number."""
    m = _NUM_HEAD.match(text)
    if not m:
        j = _JUNK_PREFIX.match(text)
        m = _NUM_HEAD.match(text[j.end():]) if j else None
        if not m:
            return None
        text = text[j.end():]
    tok = m.group(1)
    if not re.search(r"\d", tok) and not re.fullmatch(r"[IlTt|!ino]+", tok.replace(" ", "")):
        return None
    cands = num_candidates(tok)
    if not cands:
        return None
    after = m.group(0)[len(tok):].strip()
    clean = tok.isdigit() and re.fullmatch(r"(?:[-–]\s?\d{1,3})?\s?\.", after) is not None
    return cands, text[m.end():], clean


# ------------------------------------------------------------------------------------------ parsing

_HEAD = re.compile(r"LAWS\s+OF\s+MANU|^\W{0,3}[IVXLT1l]{1,5}\s*[,.]\s*\S{1,6}\s+[A-Z][A-Z ,.'&-]{4,}|"
                   r"^\W{0,3}\d{1,3}\s+[A-Z][A-Z ,.'&-]{4,}")
_CHAPTER = re.compile(r"^\W{0,2}C\s?h?\s?[a-z]{2,4}t?\s?[ec]r\s+([IVXLl1T]{1,5})\W{0,3}$", re.I)
_PRINTED_PAGE = re.compile(r"^\s*(\d{1,3})\s|\s(\d{1,3})\s*$")


_HEAD_LOOSE = re.compile(r"^\W{0,3}(?:\d{1,3}\s+.*)?[IVXLTl1inH]{1,5}\s*[,.]\s*[\dIlTSsOoZzi]{1,4}\s*[.,-]?"
                         r"(?:\s+[A-Za-z].*)?$|^\W{0,2}\d{1,3}\s+.*[A-Z]{3,}\s+[A-Z]{2,}|[A-Z]{3,}\.?\s+[A-Z]{3,}.*\s\d{1,3}\W{0,2}$")


# a paragraph opening that is probably a damaged verse number ('2,^.', "']'].", 'yj.'); only ever used together
# with the sequence check (the following verse numbers must continue the count)
_NUMISH = re.compile(r"^\W{0,2}(?:(?=\S{0,6}[\d^\]\[])\S{1,6}|[A-Za-z]{1,2}['’\"^]?[.,:])\s+")
_CAPS2 = re.compile(r"[A-Z]{3,}[.;,]?\s+(?:[A-Z&]{1,3}\s+)*[A-Z]{3,}")


def is_running_head(ln: str) -> bool:
    if len(ln) < 80 and (_CAPS2.search(ln) or (re.match(r"^\W{0,2}[IVXLl1TH]{1,4}\s?[,.]", ln)
                                                and re.search(r"\s\d\s?\d?\s?\d?\W{0,2}$", ln))):
        return True
    return bool(_HEAD.search(ln) or (_HEAD_LOOSE.match(ln) and len(ln) < 70))


def printed_page(head: str) -> int | None:
    m = _PRINTED_PAGE.search(head)
    if not m:
        return None
    return int(m.group(1) or m.group(2))


# Bühler's notes open with parallel-text references and commentator names
_NOTE_OPENING = re.compile(r"^\W{0,2}(?:Ap|Gaut|Vas|Vi|Baudh|Y[a-z%&^]{1,3}n|Medh|Kull|Gov|Nar|Nand|Ragh|K|See|Regarding|"
                           r"According|Most|The\s+commentators|Some)\b\.?")


def note_bias(page: list[c.DPara]) -> dict[int, float]:
    """Content evidence for the page split: a paragraph whose clean number is lower than an earlier one on the
    page starts the notes (-3); one whose text after the number opens like a Bühler note (-1.5)."""
    out: dict[int, float] = {}
    hi = 0
    for p in page:
        if _CHAPTER.match(p.lines[0].strip()) and len(p.lines) == 1:
            out[id(p)] = 2.0       # a chapter heading is set in body type; numbering restarts after it
            hi = 0
            continue
        ld = leading_number(p.lines[0].strip())
        if not ld:
            continue
        cands, rest, clean = ld
        b = 0.0
        if clean:
            n = min(cands)
            if hi and n < hi:
                b -= 3.0
            hi = max(hi, n)
        if _NOTE_OPENING.match(rest):
            b -= 1.5
        if b:
            out[id(p)] = b
    return out


_NOTE_LINE = re.compile(r"^\W{0,2}(?:\d{1,3}(?:\s?[-–]\s?\d{1,3})?\.\s+)?(?:Ap|Gaut|Vas|Vi|Baudh|Y\S{1,3}n|Medh|Kull|"
                        r"Gov|Nar|Nand|Ragh)\.\s?(?:[IVXL]+|[A-Z])")


def _is_note_line(line: str) -> bool:
    """A line of Bühler's notes (parallel references 'Baudh. II, 11, 16' or a commentator's name)."""
    return bool(_NOTE_LINE.match(line))


def _starts_number(line: str) -> bool:
    """A line inside a paragraph that may open a new verse (decided later by the verse sequence)."""
    ld = leading_number(line)
    return bool(ld and (ld[2] or re.search(r"\d", line[:4]))) or bool(re.match(r"^\W{0,2}\S{0,4}\d\S{0,4}[.,]\s", line))


class ManuParse:
    def __init__(self):
        self.verses: dict[tuple[int, int], dict] = {}
        self.order: list[tuple[int, int]] = []
        self.stats = Counter()
        self.issues: list[str] = []


def parse(pages: list[list[c.DPara]], body_pitch: float, body_h: float) -> ManuParse:
    """Pages (from c.djvu_pages) → verses with notes. Starts at the 'Chapter I.' heading, stops after XII.126."""
    out = ManuParse()
    st = out.stats
    ch = 0
    expect = 1
    cur: dict | None = None
    note_ch, last_note_v = 0, 0
    cur_note: list | None = None
    started = False
    for page in pages:
        bias = note_bias(page)
        c.classify_page(page, body_pitch, body_h, is_running_head, lambda p: bias.get(id(p), 0.0))
    flat: list[c.DPara] = []
    for page in pages:
        body, notes = [], []
        for p in page:
            if p.cls == "body":
                b, n = c.split_trailing_lines(p, _is_note_line)
                if n is not None:
                    st["note_lines_split_from_verses"] += len(n.lines)
                    notes.append(n)
                for part in c.split_lines(b, _starts_number):
                    body.append(part)
            else:
                (notes if p.cls == "note" else body).append(p)
        flat.extend(body + notes)
    ppage = None
    page_notes = False
    last_leaf = 0

    def next_number(i: int) -> tuple[set[int], int]:
        """Candidate numbers of the next body paragraph that opens with a readable number (or {0} at a chapter
        heading), and how many paragraphs opening with an unreadable number come before it."""
        k = 0
        for q in flat[i + 1:i + 60]:
            if q.cls != "body":
                continue
            t = q.lines[0].strip()
            if _CHAPTER.match(t):
                return {0}, k
            ld = leading_number(t)
            if ld:
                return ld[0], k
            if _NUMISH.match(t):
                k += 1
        return {0}, k

    def in_sequence(i: int, n: int) -> bool:
        """Is paragraph i, read as verse n, followed by the expected numbers?"""
        cands, k = next_number(i)
        return n + 1 + k in cands or (cands == {0} and n + k == CANON[ch - 1])

    for i, p in enumerate(flat):
        if ch == 12 and expect > CANON[11] and p.page != last_leaf:
            break
        if p.page != last_leaf:
            last_leaf, ppage, page_notes = p.page, None, False
        if p.cls == "head":
            ppage = printed_page(p.lines[0])
            st["running_heads_removed"] += 1
            continue
        first = p.lines[0].strip()
        m = _CHAPTER.match(first) if len(p.lines) == 1 else None
        if m:
            if ch < 12:
                ch += 1
                expect = 1
                cur = None
                started = True
                st["chapter_headings"] += 1
            continue
        if not started:
            continue
        if p.cls == "junk":
            st["specks_removed"] += 1
            continue
        if p.cls == "body" and not page_notes and _is_note_line(first) and cur is not None:
            page_notes = True          # a foot-note line that the type-size split left in the body
            st["note_lines_moved_from_body"] += 1
        if p.cls == "body" and not page_notes:
            lead = leading_number(first)
            if (lead and lead[2] and cur is not None and max(lead[0]) < cur["v"] and cur["ch"] == ch
                    and c.type_vote(p, body_pitch, body_h) != "body"):
                page_notes = True     # a lower clean number after the verses: the page's notes begin
        if p.cls == "body" and not page_notes:
            v = None
            if lead:
                cands, rest, clean = lead
                if expect in cands:
                    v = expect
                elif (clean and expect < min(cands) <= min(expect + 12, CANON[ch - 1])
                      and in_sequence(i, min(cands))):
                    v = min(cands)
                    out.issues.append(f"{ch}.{expect}–{v - 1}: no verse paragraph found before {ch}.{v}")
            if (v is None and cur is not None and not (lead and lead[2]) and _NUMISH.match(first)
                    and in_sequence(i, expect)):
                v, rest = expect, _NUMISH.sub("", first, count=1)
                st["verse_numbers_inferred_from_sequence"] += 1
                out.issues.append(f"{ch}.{v}: printed number unreadable ({first[:8]!r}); assigned from sequence")
            if v is not None:
                cur = {"ch": ch, "v": v, "lines": [rest] + p.lines[1:], "notes": [], "confs": list(p.confs),
                       "leaf": p.page, "page": ppage}
                out.verses[(ch, v)] = cur
                out.order.append((ch, v))
                expect = v + 1
                st["verse_paragraphs"] += 1
            elif cur is not None:
                cur["lines"].extend(p.lines)
                cur["confs"].extend(p.confs)
                st["verse_continuations"] += 1
                if lead:
                    out.issues.append(f"{ch}.{cur['v']}: body paragraph opening with an unexpected number "
                                      f"{first[:12]!r} kept as continuation")
            continue
        # note paragraph
        page_notes = True
        text = first
        mch = re.match(r"^\W{0,2}([IVXL]{1,5})\.\s+(?=\S)", text)
        if mch and mch.group(1) in ROMAN and ROMAN.index(mch.group(1)) + 1 in (note_ch + 1, ch):
            note_ch, last_note_v = ROMAN.index(mch.group(1)) + 1, 0
            text = text[mch.end():]
        lead = leading_number(text)
        target = None
        if lead:
            cands = lead[0]
            for cch in [note_ch] + ([ch] if ch != note_ch else []):
                if cch < 1:
                    continue
                lo = last_note_v if cch == note_ch else 0
                hi = expect - 1 if cch == ch else CANON[cch - 1]
                ok = sorted(n for n in cands if lo <= n <= hi and (cch, n) in out.verses)
                if ok:
                    target = ok[0]
                    if cch != note_ch:
                        note_ch = cch
                    rest = lead[1]
                    break
        if target is not None:
            cur_note = [rest] + p.lines[1:]
            out.verses[(note_ch, target)]["notes"].append(cur_note)
            last_note_v = target
            st["note_paragraphs"] += 1
        elif cur_note is not None:
            cur_note.append("\n")
            cur_note.extend(p.lines)
            st["note_continuations"] += 1
        else:
            st["notes_unattached"] += 1
    return out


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


# ------------------------------------------------------------------------------------------ checks

def dcs_counts(corpus: Path) -> dict[int, int]:
    p = corpus / f"{SANSKRIT}.jsonl.gz"
    cnt: Counter = Counter()
    if p.exists():
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                cnt[int(json.loads(line)["ref"].split(".")[0])] += 1
    return dict(cnt)


def verbatim_check(texts: list[str], raw_text: str, k: int = 40) -> tuple[int, int, list[str]]:
    """k seeded random passages: three 8-word windows of each must occur in the raw OCR text (after the same
    hyphenation join), proving that passages are the source's words in the source's order."""
    key = quote_words(re.sub(r"-\s*\n\s*(?=[a-z])", "", raw_text))
    picks = c.sample(list(enumerate(texts)), k, seed=25)
    ok, fails = 0, []
    for i, t in picks:
        q = quote_words(t).split()
        wins = [" ".join(q[j:j + 8]) for j in (0, max(0, len(q) // 2 - 4), max(0, len(q) - 8))] if len(q) >= 8 \
            else [" ".join(q)]
        if all(w in key for w in wins):
            ok += 1
        else:
            fails.append(str(i))
    return ok, len(picks), fails


# ------------------------------------------------------------------------------------------ build

def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    meta = c.ia_metadata(IA_ID, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(IA_ID, offline=offline)
    imprint = c.check_title_page(text, [r"THE LAWS OF MANU", r"G\.\s*B[UÜ]HLER", r"CLARENDON PRESS\s+1886"])
    xurl, _xt, xraw = c.ia_text(IA_ID, f"{IA_ID}_djvu.xml", offline=offline)
    pages = c.djvu_pages(xraw)
    bp, bh = c.body_metrics(pages)
    res = parse(pages, bp, bh)
    st = res.stats
    vocab = c.Vocabulary.from_corpus(corpus_dir(), c.VOCAB_EDITIONS)

    per_ch = Counter(chv[0] for chv in res.order)
    missing = [f"{ch}.{v}" for ch in range(1, 13) for v in range(1, CANON[ch - 1] + 1) if (ch, v) not in res.verses]
    dcs = dcs_counts(corpus_dir())
    dcs_cmp = {ch: (per_ch.get(ch, 0), CANON[ch - 1], dcs.get(ch)) for ch in range(1, 13)}
    dcs_diff = {ch: v for ch, v in dcs_cmp.items() if v[1] != v[2]}

    passages = []
    for ch, v in res.order:
        r = res.verses[(ch, v)]
        t = c.nfc(c.join_lines(r["lines"], st))
        notes = [c.nfc(note_text(n, st)) for n in r["notes"]]
        q = {}
        sus = c.suspect_tokens(t, vocab)
        if sus:
            q["suspect_tokens"] = sus[:30]
        nxt = []
        k = v + 1
        while k <= CANON[ch - 1] and (ch, k) not in res.verses:
            nxt.append(f"{ch}.{k}")
            k += 1
        if nxt:
            # the printed number of the following verse(s) was not recognised, so their text is most likely
            # part of this passage
            q["may_include_text_of"] = nxt
        extra = {"leaf": r["leaf"]}
        if r["page"]:
            extra["printed_page"] = r["page"]
        if notes:
            extra["notes"] = notes
        if q:
            extra["quality"] = q
        passages.append((ch, v, t, extra))

    texts = [p[2] for p in passages]
    dr = c.defect_rate(texts, vocab)
    vok, vn, vfails = verbatim_check(texts, text)
    sheet = logs_dir() / "acq_b" / f"{EDITION_ID}.spotcheck.txt"
    picks = c.sample([(f"{ch}.{v}", t) for ch, v, t, _ in passages], 30, seed=1886)
    c.write_spot_check_sheet(sheet, picks)

    n_notes = sum(len(p[3].get("notes", [])) for p in passages)
    e = Edition(
        edition_id=EDITION_ID, work_id=WORK,
        title="The Laws of Manu — tr. G. Bühler, with extracts from seven commentaries (SBE 25, 1886)",
        lang="en", kind="translation", source_id="internet-archive",
        source_url=f"https://archive.org/details/{IA_ID}",
        license=("Public domain: published Oxford (Clarendon Press) 1886 — public domain in the US (published before "
                 "1931); Georg Bühler died 1898 — public domain in India (life + 60) and the UK/EU (life + 70). Scan: "
                 f"Internet Archive {IA_ID} (Princeton Theological Seminary Library), marked NOT_IN_COPYRIGHT."),
        rights_class="redistributable",
        attribution=("G. Bühler (tr.), The Laws of Manu, Sacred Books of the East vol. 25, Clarendon Press, Oxford, "
                     f"1886; OCR text: Internet Archive, {url}"),
        ref_system=REF_SYSTEM, author="Georg Bühler (1837–1898)", year="1886",
        completeness="complete" if not missing else "partial",
        validated=False,
        notes="",
        ingester=INGESTER,
    )
    e.validation_notes = (
        f"Verses found per adhyāya vs Bühler's printed numbering: "
        + "; ".join(f"{ch}: {n}/{exp}" for ch, (n, exp, _d) in dcs_cmp.items())
        + f" ({len(passages)}/{sum(CANON)} ślokas"
        + (f"; missing {missing[:40]}" if missing else "") + "). "
        f"Comparison with {SANSKRIT} per-adhyāya counts (Bühler, DCS): "
        + ("; ".join(f"{ch}: {exp} vs {d}" for ch, (_n, exp, d) in dcs_diff.items()) or "all equal")
        + ". Refs are therefore NOT claimed to align with the DCS edition (different ref_system); in adhyāyas whose "
        "counts agree the numbers usually coincide, but this was not verified verse by verse. "
        f"Verbatim check: {vok}/{vn} seeded random passages found word-for-word in the raw OCR text"
        + (f" (failed: {vfails})" if vfails else "") + ". "
        f"OCR quality: {dr['suspect_tokens']} suspect tokens in {dr['tokens']} ({dr['suspect_token_rate']:.2%}); "
        f"{dr['passages_with_suspects']}/{dr['passages']} passages contain at least one. "
        + ("Segmentation issues: " + "; ".join(res.issues[:20]) + ". " if res.issues else "")
        + HAND_ALIGNMENT_CHECK + " Not marked validated: uncorrected OCR."
    )
    e.notes = (
        "retrieval=study — " + SCOPE_NOTE + " | " + CONTEXT_NOTE + " | Source and method: Internet Archive item " + IA_ID + f" (IA date {date}); title page read: "
        + "; ".join(imprint) + f". Raw files: {url} (sha256 {c.sha256(raw)}), {xurl} (sha256 {c.sha256(xraw)}). "
        "Deterministic cleanup only: running heads removed (" + str(st["running_heads_removed"]) + "), scan specks "
        "removed (" + str(st["specks_removed"]) + "), printed verse numbers moved out of the text into the ref, "
        "end-of-line hyphenation joined (" + str(st["hyphenation_joined"]) + "), lines unwrapped; Bühler's foot-notes "
        f"separated from the verses by type size and attached to their verse in extra.notes ({n_notes} notes; "
        f"{st['notes_unattached']} note paragraphs could not be attached and were dropped). The ~140-page "
        "Introduction and the Index are not included. OCR errors, including the SBE italic transliteration "
        "artefacts (e.g. 'Brahma/^a', 'var/za', '/S'udra' for Brāhmaṇa, varṇa, Śūdra), are left as printed by the "
        "OCR and flagged per passage in extra.quality.suspect_tokens. "
    )
    report = {"edition_id": EDITION_ID, "passages": len(passages), "stats": dict(st), "missing": missing,
              "issues": res.issues, "defect": dr, "verbatim": [vok, vn, vfails], "dcs": dcs_cmp,
              "spot_check_sheet": str(sheet)}
    with EditionWriter(e, out_dir) as w:
        for ch, v, t, extra in passages:
            w.add(Passage(ref=f"{ch}.{v}", text=t, path=[f"Adhyāya {ROMAN[ch - 1]}", f"Śloka {v}"],
                          ref_label=f"Manusmṛti (Bühler) {ch}.{v}", kind="verse", extra=extra))
    return report


def run(offline: bool = False) -> list[str]:
    rep = build(offline)
    (logs_dir() / "acq_b").mkdir(parents=True, exist_ok=True)
    (logs_dir() / "acq_b" / f"{EDITION_ID}.report.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("passages", "stats", "defect", "verbatim")}, ensure_ascii=False))
    return [EDITION_ID]


if __name__ == "__main__":
    run(offline="--offline" in sys.argv)
