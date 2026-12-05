"""R. E. Hume, *The Thirteen Principal Upanishads* (Oxford University Press, 1st ed. 1921) from Internet Archive
OCR (item `thirteenprincip00humegoog`, Google scan of a 1921 copy).

Produces one English edition per Upanishad: `<work>.en.hume` (13 editions). See docs/ingest/HUME_UPANISHADS.md.

Parsing (deterministic; nothing is corrected):

* The book is cut at each Upanishad's title line (found in order after the end of Hume's Introduction).
* Page structure: bare page-number lines and running heads ("BRIHAD-ARANYAKA UPANISHAD [-1.3.8") are page
  boundaries and are dropped. Page-foot footnotes are detected per page (the first footnote of a page starts with
  the OCR of a superscript 1 -- '^', '1', '>' ...; all following blocks of the page start with a footnote mark) and
  moved to `extra.footnotes` of the passage they follow.
* Hume's division headings ("FIRST ADHYAYA", "Second Brahmana", "(THIRD KHANDA)", "FOURTH VALLI" ...) set the
  section numbers; his paragraph/verse numbers ("1.", OCR "I.", "a." ...) are accepted only in sequence
  (next number, or one skipped); inline "[n]" markers split a paragraph when n is the next number. A "1." where
  a heading was not recognised starts the next section (counted as an inferred heading).
* Hume's italic topic headings (short unpunctuated blocks before a numbered paragraph) go to `extra.topic`;
  bracketed speaker cues ("[Death :]") stay in the text, where Hume prints them.
* Verse line breaks are kept (a line shorter than the measure followed by a capitalised line); prose lines are
  unwrapped, end-of-line hyphens joined by the book's own vocabulary (ia_ocr.join_lines rules).
"""
from __future__ import annotations

import difflib
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from . import ia_ocr

INGESTER = "ananta.ingest.hume_upanishads"
IDENT = "thirteenprincip00humegoog"
FNAME = "thirteenprincip00humegoog_djvu.txt"
LICENSE = ("Public domain. Robert Ernest Hume (1877–1948), The Thirteen Principal Upanishads, translated from the "
           "Sanskrit, Oxford University Press (Humphrey Milford), London 1921 — first edition; the scanned title page "
           "reads '1921' (the 2nd, revised edition of 1931 is not used). US: published before 1930 → public domain. "
           "India: author died 1948, more than 60 years ago (Copyright Act 1957 s.22) → public domain.")
ATTRIBUTION = ("R. E. Hume, The Thirteen Principal Upanishads (Oxford, 1921); OCR text from the Internet Archive scan "
               "thirteenprincip00humegoog (Google Books, digitised from a library copy).")

# (work_id, title in the book, title-line regex, level-1 word, level-2 word or None, Sanskrit edition to compare)
UPANISHADS = [
    ("brihadaranyaka-upanishad", "Bṛhad-Āraṇyaka Upaniṣad", r"BRIHAD.{0,3}ARANYAKA", "adhyaya", "brahmana",
     "brihadaranyaka-upanishad.sa.gretil"),
    ("chandogya-upanishad", "Chāndogya Upaniṣad", r"CHANDOGYA", "prapathaka", "khanda", "chandogya-upanishad.sa.gretil"),
    ("taittiriya-upanishad", "Taittirīya Upaniṣad", r"TAITTIR.YA", "valli", "anuvaka", "taittiriya-upanishad.sa.gretil"),
    ("aitareya-upanishad", "Aitareya Upaniṣad", r"AITAREYA", "adhyaya", "khanda", "aitareya-upanishad.sa.gretil"),
    ("kaushitaki-upanishad", "Kauṣītaki Upaniṣad", r"KAUSHITAKI", "adhyaya", None, "kaushitaki-upanishad.sa.dcs"),
    ("kena-upanishad", "Kena Upaniṣad", r"KENA", "khanda", None, None),
    ("katha-upanishad", "Kaṭha Upaniṣad", r"KATHA", "valli", None, "katha-upanishad.sa.dcs"),
    ("isha-upanishad", "Īśā Upaniṣad", r".{0,2}[S\^]A", None, None, "isha-upanishad.sa.gretil"),
    ("mundaka-upanishad", "Muṇḍaka Upaniṣad", r"MUNDAKA", "mundaka", "khanda", "mundaka-upanishad.sa.dcs"),
    ("prashna-upanishad", "Praśna Upaniṣad", r"PRASNA", "prasna", None, "prashna-upanishad.sa.gretil"),
    ("mandukya-upanishad", "Māṇḍūkya Upaniṣad", r"MANDUKYA", None, None, "mandukya-upanishad.sa.gretil"),
    ("shvetashvatara-upanishad", "Śvetāśvatara Upaniṣad", r"SVETASVATARA", "adhyaya", None,
     "shvetashvatara-upanishad.sa.dcs"),
    ("maitrayaniya-upanishad", "Maitri (Maitrāyaṇīya) Upaniṣad", r"MAITRI", "prapathaka", None, None),
]
LEVEL_LABEL = {"adhyaya": "Adhyāya", "brahmana": "Brāhmaṇa", "prapathaka": "Prapāṭhaka", "khanda": "Khaṇḍa",
               "valli": "Vallī", "anuvaka": "Anuvāka", "mundaka": "Muṇḍaka", "prasna": "Praśna"}
ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
            "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
            "eighteenth", "nineteenth", "twentieth", "twenty-first", "twenty-second", "twenty-third",
            "twenty-fourth", "twenty-fifth", "twenty-sixth"]
_DIGIT = str.maketrans({"I": "1", "l": "1", "i": "1", "a": "2", "O": "0", "o": "0", "S": "5", "s": "5", "B": "8"})
_NC = r"[0-9IlioOaSsB]"
_NUM = re.compile(rf"^(?:[\^,.•*'’]\s)?(?:[0-9IlioOaSsB%]{{1,2}}(?:\s?\d)?\s?\((?P<k>{_NC}{{1,2}})\)[.,]?\s+"
                  rf"|(?P<a>{_NC}(?:\s?{_NC}){{0,2}})(?:(?P<p>[.,«]{{1,2}}[;:]?)['’\"^*]{{0,2}}(?:\s+|(?=[A-Z\[]))|['’\"^*]{{0,2}}\s+))"
                  rf"(?=\S)")
# Kena numbers its verses "16 (3)." (running number, number within the khanda): the khanda number is used.
# A number without its period ("10 He sought", "3^ If he") is accepted only when it is exactly the next number.
_PAGE_NO = re.compile(r"^[\dIlioO]{1,3}(?:\s+[A-Za-z]\s?\d?)?$")
_UPAN = re.compile(r"(?i)u\W?[pf]an[il1!]\W?[s5$]h?\W?[a-z]{0,2}d")
_REF_HEAD = re.compile(r"^\W{0,2}[\dIilo]{1,2}\W?\s?[.,]\s?[\dIilo«a;]{1,2}[^A-Za-z]{0,12}\]|\[\s?-\s?[\dIilo]")
_ONE_MARK = re.compile(r"^(?:[\^>•»■«]|1(?=\s))")
_ANY_MARK = re.compile(r"^(?:[\^*'’‘\"“>•»«■]|\d{1,2}(?=\s)|[lI](?=\s))")
_IE = re.compile(r"^\W{0,2}i\s?\.\s?e\.")
_TERMINAL = re.compile(r"[.?!:;'’\"”)\]—-]\s*$")
BIBLIOGRAPHY = re.compile(r"^A\s+BIBLIOGRAPHY$")


def _lines(text: str) -> list[str]:
    return [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]


def _ordinal(word: str) -> int | None:
    w = re.sub(r"[^a-z\-]", "", word.lower())
    m = difflib.get_close_matches(w, ORDINALS, n=1, cutoff=0.75)
    return ORDINALS.index(m[0]) + 1 if m else None


def heading(line: str, l1: str | None, l2: str | None) -> tuple[int, int] | None:
    """(level, number) if the line is a division heading of this Upanishad, else None."""
    s = line.strip("() *^'.")
    toks = s.split()
    if not 2 <= len(toks) <= 4 or len(s) > 40:
        return None
    word = re.sub(r"[^a-z]", "", "".join(toks[1:]).lower())
    num = _ordinal(toks[0])
    if num is None:
        return None
    for level, kind in ((1, l1), (2, l2)):
        if kind and difflib.SequenceMatcher(None, word, kind).ratio() >= 0.7:
            if level == 1 and l2 and not toks[0].isupper() and kind == l2:
                continue
            return level, num
    return None


def is_head(line: str) -> bool:
    """Running head (Upanishad name in a short standalone line, possibly with a ref) — or a bare ref head."""
    return len(line) < 70 and (bool(_UPAN.search(line)) and len(line.split()) <= 7 or bool(_REF_HEAD.search(line))
                               and len(line) < 30)


def find_spans(L: list[str], start: int = 0) -> list[tuple[int, int]]:
    """Line spans (title line, end) of the 13 Upanishads, in book order."""
    spans, pos = [], start
    for k, (_, _, rx, *_r) in enumerate(UPANISHADS):
        pat = re.compile(rf"(?i)^\W{{0,3}}{rx}\W{{0,2}}\s*{_UPAN.pattern[4:]}\W{{0,3}}\w?$" if k != 7
                         else rf"(?i)^\W{{0,3}}I{rx}\s?{_UPAN.pattern[4:]}\W{{0,3}}\w?$")
        for i in range(pos, len(L)):
            if pat.match(L[i]) and len(L[i]) < 45:
                spans.append(i)
                pos = i + 1
                break
        else:
            raise ValueError(f"title of {UPANISHADS[k][0]} not found")
    end = next(i for i in range(pos, len(L)) if BIBLIOGRAPHY.search(L[i]))
    return [(spans[k], spans[k + 1] if k + 1 < len(spans) else end) for k in range(len(spans))]


def _blocks(lines: list[tuple[int, str]]) -> list[list[tuple[int, str]]]:
    out, cur = [], []
    for i, s in lines:
        if s:
            cur.append((i, s))
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _mostly_long(block: list[tuple[int, str]]) -> bool:
    return sum(len(s) > 70 for _, s in block) * 2 > len(block)


def pages(L: list[str], a: int, b: int, stats: Counter) -> list[tuple[list, list]]:
    """Split L[a:b] at page boundaries; return [(body blocks, footnote blocks)] per page."""
    out, cur = [], []

    def flush():
        blocks = _blocks(cur)
        k = None
        for j, bl in enumerate(blocks):
            first = bl[0][1]
            if _ONE_MARK.match(first) or (_mostly_long(bl) and _ANY_MARK.match(first)):
                rest = blocks[j + 1:]
                if all(_ANY_MARK.match(x[0][1]) or _mostly_long(x) for x in rest):
                    k = j
                    break
        if k is None:
            out.append((blocks, []))
        else:
            out.append((blocks[:k], blocks[k:]))
            stats["footnote_blocks"] += len(blocks) - k
            stats["footnote_lines"] += sum(len(x) for x in blocks[k:])
        cur.clear()

    for i in range(a + 1, b):
        s = L[i]
        if _PAGE_NO.match(s) and (not L[i - 1] or not L[min(i + 1, len(L) - 1)]):
            stats["page_numbers"] += 1
            flush()
        elif is_head(s) and (not L[i - 1] or not L[min(i + 1, len(L) - 1)]):
            stats["running_heads"] += 1
            flush()
        else:
            cur.append((i, s))
    flush()
    return out


@dataclass
class Unit:
    sec: tuple            # (l1, l2) section numbers (0 = absent)
    n: int                # paragraph/verse number (0 = matter before the first number)
    line: int
    paras: list = field(default_factory=list)     # list of list[str] (raw lines)
    footnotes: list = field(default_factory=list)
    topic: list = field(default_factory=list)
    printed: str = ""
    implicit: bool = False


_DIGIT_ALT = {"I": "1", "l": "1", "i": "1", "a": "2", "O": "0", "o": "0", "S": "58", "s": "5", "B": "8"}


def num_values(tok: str) -> set[int]:
    """Possible values of an OCR'd paragraph number ('I a' -> 12, 'S' -> 5 or 8)."""
    opts = [""]
    for ch in tok.replace(" ", ""):
        alts = ch if ch.isdigit() else _DIGIT_ALT.get(ch, "")
        if not alts:
            return set()
        opts = [o + a for o in opts for a in alts]
    return {int(o) for o in opts if o}


def _ends_sentence(line: str, block_text: str = "") -> bool:
    last = re.sub(r"[\s'’\"”*^]+$", "", line)
    return bool(re.search(r"[.,;:!—\-)\]]$", last)) or (last.endswith("?") and bool(re.search(r"['’\"“”]", block_text)))


def _is_topic(block: list[tuple[int, str]], nxt: list[tuple[int, str]] | None, l1=None, l2=None) -> bool:
    """Hume's italic topic heading: <=3 short lines, unpunctuated end, followed by a numbered paragraph,
    a speaker cue or a division heading."""
    if len(block) > 3 or any(len(s) > 62 for _, s in block) or _NUM.match(block[0][1]):
        return False
    if block[0][1].startswith(("[", "(")) or _ends_sentence(block[-1][1], " ".join(s for _, s in block)):
        return False
    if nxt is None:
        return False
    f = nxt[0][1]
    return bool(_NUM.match(f) or f.startswith("[") or heading(f, l1, l2))


def parse(text: str, k: int, span: tuple[int, int], stats: Counter, L: list[str] | None = None) -> dict:
    """Units of one Upanishad (index k in UPANISHADS)."""
    work, _, _, l1, l2, _ = UPANISHADS[k]
    L = L or _lines(text)
    a, b = span
    units: list[Unit] = []
    issues: list[str] = []
    sec = [0, 0]
    if l1 is None:
        sec = [0, 0]
    cur: Unit | None = None
    pending_topic: list[str] = []
    page_list = pages(L, a, b, stats)
    prev_open = False   # last paragraph of the previous page did not end a sentence

    def new_unit(n: int, line: int, printed: str = "", implicit: bool = False) -> Unit:
        nonlocal cur, pending_topic
        cur = Unit(tuple(sec), n, line, printed=printed, implicit=implicit)
        if pending_topic:
            cur.topic = pending_topic
            pending_topic = []
        units.append(cur)
        return cur

    for body, notes in page_list:
        body = list(body)
        bi = -1
        while bi + 1 < len(body):
            bi += 1
            block = body[bi]
            # headings may open a block, with a topic line below them
            j = 0
            while j < len(block):
                h = heading(block[j][1], l1, l2)
                if not h:
                    break
                level, num = h
                if level == 1:
                    sec[0], sec[1] = num, 0
                else:
                    sec[1] = num
                stats["headings"] += 1
                cur = None
                prev_open = False
                j += 1
            block = block[j:]
            if not block:
                continue
            nxt = body[bi + 1] if bi + 1 < len(body) else None
            if j and not _NUM.match(block[0][1]) and len(block) <= 3 and not block[0][1].startswith("[") \
                    and not _ends_sentence(block[-1][1], " ".join(s for _, s in block)):
                pending_topic.append(" ".join(s for _, s in block))
                stats["topic_headings"] += 1
                continue
            if _is_topic(block, nxt, l1, l2) and not (prev_open and bi == 0):
                pending_topic.append(" ".join(s for _, s in block))
                stats["topic_headings"] += 1
                continue
            if block[0][1].startswith("[") and nxt is not None and _NUM.match(nxt[0][1]) \
                    and block[-1][1].rstrip().endswith("]"):
                # speaker cue: belongs to the next numbered verse
                pending_topic.append("\x00" + "\n".join(s for _, s in block))
                stats["speaker_cues"] += 1
                continue
            m = _NUM.match(block[0][1])
            expected = (cur.n + 1) if cur is not None else 1
            vals = num_values(m.group("k") or m.group("a")) if m else set()
            if m and not (m.group("p") or m.group("k")):
                vals &= {expected}          # no period: only the exact next number
            printed = m.group(0).strip() if m else ""
            started = False
            if vals:
                if cur is not None and 1 in vals and cur.n >= 1 and not cur.implicit and expected not in vals \
                        and m.group("p") and re.match(r"[\W]{0,2}[A-Z]", block[0][1][m.end():]):
                    # restart without a recognised heading -> next section
                    if l2:
                        sec[1] += 1
                    elif l1:
                        sec[0] += 1
                    stats["inferred_headings"] += 1
                    issues.append(f"{work}: section heading inferred before line {block[0][0] + 1}")
                    new_unit(1, block[0][0], printed)
                    started = True
                elif cur is not None and cur.implicit and 1 in vals:
                    cur.n, cur.implicit = 0, False
                    new_unit(1, block[0][0], printed)
                    started = True
                elif expected in vals or (cur is not None and expected + 1 in vals):
                    val = expected if expected in vals else expected + 1
                    if val != expected:
                        issues.append(f"{work} {'.'.join(str(x) for x in sec if x)}: number {expected} not found "
                                      f"(line {block[0][0] + 1})")
                        stats["numbers_skipped"] += 1
                    new_unit(val, block[0][0], printed)
                    started = True
                elif m.group("p") or m.group("k"):
                    stats["numbers_out_of_sequence"] += 1
                    issues.append(f"{work}: number {printed!r} out of sequence (expected {expected}) at line "
                                  f"{block[0][0] + 1}")
            lines = [s for _, s in block]
            if started:
                lines[0] = lines[0][m.end():]
                if pending_topic:
                    pass
            elif cur is None:
                new_unit(1, block[0][0], implicit=True)
            # a numbered verse can start inside an OCR block (no blank line before it)
            nexp = cur.n + 1
            for k2 in range(1, len(block)):
                m2 = _NUM.match(block[k2][1])
                if m2 and (m2.group("p") or m2.group("k")) and not _IE.match(block[k2][1]) and \
                        num_values(m2.group("k") or m2.group("a")) & {nexp, nexp + 1}:
                    body.insert(bi + 1, block[k2:])
                    block, lines = block[:k2], lines[:k2]
                    stats["internal_number_splits"] += 1
                    break
            if pending_topic and cur is not None and not started:
                # a topic heading that was not followed by a number: keep it as Hume's heading
                cur.topic.extend(pending_topic)
                pending_topic = []
            speak = [t[1:] for t in cur.topic if t.startswith("\x00")]
            if speak and started:
                cur.topic = [t for t in cur.topic if not t.startswith("\x00")]
                lines = speak[0].split("\n") + lines
            if bi == 0 and prev_open and not started and cur.paras:
                cur.paras[-1].extend(lines)
                stats["paragraph_rejoins"] += 1
            else:
                cur.paras.append(lines)
            prev_open = not _TERMINAL.search(lines[-1])
        if notes and cur is not None:
            cur.footnotes.extend(" ".join(s for _, s in bl) for bl in notes)
        elif notes:
            stats["footnotes_unattached"] += len(notes)
    return {"units": units, "issues": issues}


_LOOSE_NUM = re.compile(r"^(?:[^\w\s]{1,2}\s){0,2}(?:[0-9IlioOaSsBJ%]{1,2}(?:\s?[0-9IlioOaSsBJ])?[.,«]{1,2}['’]?\s*"
                        r"|(?:\S{1,2}\s){0,2}\(\d{1,2}\)[.,'’]{0,2}\s+)(?=\S)")


def split_inline(units: list[Unit], stats: Counter, issues: list[str] | None = None) -> list[Unit]:
    """Fill single gaps in a section's numbering:

    * an inline '[n]' (or Kena-style '10 (2).') marker where n is the missing number splits the paragraph;
    * otherwise, when exactly one paragraph of the unit before the gap starts with a damaged number
      ('31.' for 21, 'I J.' for 11), that paragraph becomes the missing number (recorded as 'by sequence')."""
    have = {(u.sec, u.n) for u in units}
    out = []
    for idx, u in enumerate(units):
        out.append(u)
        nxt_n = u.n + 1
        while (u.sec, nxt_n) not in have:
            later = [x.n for x in units[idx + 1:] if x.sec == u.sec]
            if not later or min(later) <= nxt_n:
                break
            last = out[-1]
            hit = None
            for pi, para in enumerate(last.paras):
                for li, ln in enumerate(para):
                    m = re.search(rf"\[{nxt_n}\]\s*|(?:(?<=\s)|^)[^\s(]{{1,2}}(?:\s[^\s(]{{1,2}})?\s?\({nxt_n}\)[.,']?\s+",
                                  ln)
                    if m:
                        hit = (pi, li, m, "inline marker")
                        break
                if hit:
                    break
            if not hit and min(later) == nxt_n + 1:
                cands = [(pi, li, m) for pi, para in enumerate(last.paras) for li, ln in enumerate(para)
                         if (pi or li) and (m := _LOOSE_NUM.match(ln)) and not _IE.match(ln)
                         and (li == 0 or _ends_sentence(para[li - 1]))]
                if len(cands) == 1:
                    pi, li, m = cands[0]
                    hit = (pi, li, m, "by sequence")
            if not hit:
                break
            pi, li, m, how = hit
            para = last.paras[pi]
            before = para[:li] + ([para[li][:m.start()].rstrip()] if para[li][:m.start()].strip() else [])
            after = [para[li][m.end():]] + para[li + 1:]
            if before and re.fullmatch(r"\[[^\]]{1,60}\]", before[-1]):     # speaker cue belongs to the verse
                after.insert(0, before.pop())
            new = Unit(u.sec, nxt_n, last.line, printed=m.group(0).strip() + ("" if how == "inline marker"
                                                                               else f" (read as {nxt_n} by sequence)"))
            new.paras = [after] + last.paras[pi + 1:]
            last.paras = last.paras[:pi] + ([before] if before else [])
            new.footnotes, last.footnotes = last.footnotes, []
            out.append(new)
            have.add((u.sec, nxt_n))
            stats["inline_number_splits" if how == "inline marker" else "numbers_assigned_by_sequence"] += 1
            if issues is not None:
                tag = f" {'.'.join(str(x) for x in u.sec if x)}: number {nxt_n} not found"
                issues[:] = [x for x in issues if tag not in x]
            nxt_n += 1
    return out


def render(paras: list[list[str]], vocab: ia_ocr.Vocab, stats: Counter, measure: int = 52) -> str:
    """Join lines: keep a verse line break (short line + capitalised next line), unwrap prose."""
    out_paras = []
    for lines in paras:
        lines = [x for x in lines if x.strip()]
        if not lines:
            continue
        caps = [bool(re.match(r"^[\W]{0,2}[A-Z]", ln)) for ln in lines[1:]]
        verse = len(lines) >= 2 and sum(caps) >= 0.6 * len(caps)
        chunks, cur = [], [lines[0]]
        for prev, ln, cap in zip(lines, lines[1:], caps):
            if (verse or len(prev) < measure and _ends_sentence(prev)) and cap and not prev.endswith("-"):
                chunks.append(cur)
                cur = [ln]
                stats["verse_line_breaks_kept"] += 1
            else:
                cur.append(ln)
        chunks.append(cur)
        out_paras.append("\n".join(ia_ocr.join_lines(c, vocab, stats) for c in chunks))
    return "\n".join(out_paras)


def sanskrit_counts(edition_id: str | None, directory: Path | None = None) -> dict | None:
    """{section prefix: number of numbered units} from a Sanskrit edition in the corpus (None if absent)."""
    if not edition_id:
        return None
    p = (directory or corpus_dir()) / f"{edition_id}.jsonl.gz"
    if not p.exists():
        return None
    out: Counter = Counter()
    for r in iter_passages(p):
        ref = r["ref"]
        if not re.fullmatch(r"\d+(?:\.\d+)*", ref):
            continue
        parts = ref.split(".")
        out[".".join(parts[:-1])] += 1
    return dict(out)


# Aitareya: Hume numbers the khaṇḍas continuously (4 = Adhyāya 2, 5 = Adhyāya 3); the standard refs (and the
# GRETIL Sanskrit edition) are adhyāya.mantra for Adhyāyas 2 and 3.
FLAT_L1 = {"aitareya-upanishad": {2, 3}}


def ref_of(work_levels: tuple, u: Unit, flat: set = frozenset()) -> str:
    l1, l2 = work_levels
    parts = []
    if l1:
        parts.append(u.sec[0])
        if l2 and u.sec[1] and u.sec[0] not in flat:
            parts.append(u.sec[1])
    parts.append(u.n)
    return ".".join(str(x) for x in parts)


def build(text: str, url: str, sha: str, imprint: str, out_dir: Path | None = None, ref_vocab: set | None = None,
          sanskrit_dir: Path | None = None, only: set | None = None) -> dict:
    L = _lines(text)
    # the translation starts at the first "FIRST ADHYAYA" (the table of contents lists the titles before it)
    spans = find_spans(L, start=next(i for i, s in enumerate(L) if s == "FIRST ADHYAYA") - 8)
    body_lines = [s for a, b in spans for s in L[a:b]]
    vocab = ia_ocr.Vocab(body_lines, ref_vocab)
    report = {}
    for k, span in enumerate(spans):
        work, title, _, l1, l2, sa = UPANISHADS[k]
        if only and work not in only:
            continue
        stats: Counter = Counter()
        P = parse(text, k, span, stats, L)
        units = split_inline(P["units"], stats, P["issues"])
        refs = [ref_of((l1, l2), u, FLAT_L1.get(work, set())) for u in units]
        counts: Counter = Counter(r.rsplit(".", 1)[0] if "." in r else "" for r, u in zip(refs, units) if u.n)
        sk = sanskrit_counts(sa, sanskrit_dir)
        mism = []
        comparable = sa is not None and sk is not None and not sa.endswith(".dcs") or work == "katha-upanishad"
        if sk and comparable:
            for key in sorted(set(sk) | set(counts), key=lambda x: [int(t) for t in x.split(".") if t]):
                if sk.get(key, 0) != counts.get(key, 0):
                    mism.append(f"{key or '(whole)'}: Hume {counts.get(key, 0)} / Sanskrit {sk.get(key, 0)}")
        eid = f"{work}.en.hume"
        n_out = 0
        ref_system = ".".join([LEVEL_LABEL[x] for x in (l1, l2) if x] + ["paragraph/verse"]) + \
            " as numbered by Hume (1921); '.0' = matter before the first number of a section"
        notes = (f"Uncorrected OCR of Hume's first edition (Oxford 1921; IA {IDENT}; raw text sha256 {sha}); "
                 f"title page read as {imprint!r}. Mechanical cleanup only: page numbers {stats['page_numbers']} and "
                 f"running heads {stats['running_heads']} removed; {stats['footnote_blocks']} page-foot footnote "
                 f"blocks moved to extra.footnotes; Hume's topic headings ({stats['topic_headings']}) moved to "
                 f"extra.topic; hyphenation joined {stats['hyphen_joined']}, compound hyphens kept "
                 f"{stats['hyphen_kept']}; verse line breaks kept {stats['verse_line_breaks_kept']}; inline [n] "
                 f"paragraph markers split {stats['inline_number_splits']}. Inline footnote marks and OCR errors "
                 "(e.g. diacritics lost, 'I' for '!') are left as printed by the OCR. " + SPOT_CHECKS.get(work, ""))
        vnotes = (f"{len(units)} units; numbered sections compared with {sa or 'no Sanskrit edition'}"
                  + (f" ({'comparable' if comparable else 'not comparable: DCS counts sentences, not verses'})"
                     if sk else " (not in the library)")
                  + (f"; count mismatches ({len(mism)}): {'; '.join(mism[:40])}" if mism else
                     ("; all section counts agree" if sk and comparable else ""))
                  + f"; numbering issues {len(P['issues'])}: {'; '.join(P['issues'][:20])}")
        ed = Edition(edition_id=eid, work_id=work, title=f"{title} — tr. R. E. Hume (1921)", lang="en",
                     kind="translation", source_id="internet-archive", source_url=url, license=LICENSE,
                     rights_class="redistributable", attribution=ATTRIBUTION, ref_system=ref_system,
                     author="Robert Ernest Hume", year="1921", script="Latn",
                     completeness="complete", validated=bool(sk and comparable and not mism),
                     validation_notes=vnotes, notes=notes, ingester=INGESTER)
        with EditionWriter(ed, out_dir) as w:
            for r, u in zip(refs, units):
                txt = render(u.paras, vocab, stats)
                if not txt.strip():
                    continue
                path = [f"{title} (Hume)"]
                if l1 and u.sec[0]:
                    path.append(f"{LEVEL_LABEL[l1]} {u.sec[0]}")
                if l2 and u.sec[1]:
                    path.append(f"{LEVEL_LABEL[l2]} {u.sec[1]}")
                path.append(f"{u.n}" if u.n else "Opening")
                ex: dict = {"source_line": u.line + 1}
                if u.printed:
                    ex["printed_number"] = u.printed
                topics = [t for t in u.topic if not t.startswith("\x00")]
                if topics:
                    ex["topic"] = topics
                if u.footnotes:
                    ex["footnotes"] = u.footnotes
                q = ia_ocr.suspect_tokens(txt, vocab)
                ex["quality"] = {"ocr": "uncorrected OCR (IA scan of the 1921 edition)",
                                 **({"suspect_tokens": q} if q else {})}
                w.add(Passage(ref=r, text=txt, path=path, kind="verse" if "\n" in txt and u.n else "prose",
                              ref_label=f"{title} {r} (Hume)", extra=ex))
                n_out += 1
        report[eid] = {"passages": n_out, "mismatches": mism, "issues": P["issues"], "stats": dict(stats),
                       "comparable": bool(sk and comparable), "units": units, "refs": refs}
    return report


SPOT_CHECKS: dict[str, str] = {}


def run() -> list[str]:
    meta = ia_ocr.ia_metadata(IDENT)["metadata"]
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    imprint = ia_ocr.check_imprint(text, r"OXFORD UNIVERSITY PRESS[\s\S]{0,400}?19[23]\d", window=20000)
    if "1921" not in imprint:
        raise ValueError(f"{IDENT}: title page imprint {imprint!r} is not the 1921 first edition")
    if "NOT_IN_COPYRIGHT" not in str(meta.get("possible-copyright-status", "")):
        raise ValueError(f"{IDENT}: IA does not mark the item NOT_IN_COPYRIGHT")
    rep = build(text, url, sha, imprint, ref_vocab=ia_ocr.reference_vocab())
    return list(rep)


if __name__ == "__main__":
    print(run())
