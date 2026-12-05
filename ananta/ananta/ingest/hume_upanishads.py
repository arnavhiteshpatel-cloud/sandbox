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
_NUM = re.compile(rf"^(?:[\^,.•*'’]\s)?(?:(?P<o>[0-9IlioOaSsB%]{{1,2}}(?:\s?\d)?)\s?\((?P<k>{_NC}{{1,2}})\)[.,]?\s+"
                  rf"|(?P<a>{_NC}(?:\s?{_NC}){{0,2}})(?:\s?(?P<p>[.,«]{{1,2}}[;:]?)['’\"^*]{{0,2}}(?:\s+|(?=[A-Z\[]))"
                  rf"|(?<=\d)['’\"^*]{{0,2}}\s+))"
                  rf"(?=\S)")
# Kena numbers its verses "16 (3)." (running number, number within the khanda): the khanda number is used.
# A number without its period ("10 He sought", "3^ If he") is accepted only when it is exactly the next number.
_PAGE_NO = re.compile(r"^[\dIlioO]{1,3}(?:\s+[A-Za-z]{1,2}\s?\d?)?[.,]?$")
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
    """(level, number) if the line is a division heading of this Upanishad, else None. Up to three short
    tokens of OCR debris may precede the ordinal ('\\ » h/V First Khanda')."""
    s = re.sub(r"^\W+|\W+$", "", line)
    toks = s.split()
    if not 2 <= len(toks) <= 7 or len(s) > 48:
        return None
    for p in range(0, min(4, len(toks) - 1)):
        if any(len(t) > 3 or re.fullmatch(r"[a-z]{3}", t) for t in toks[:p]) or len(toks) - p > 4:
            continue
        word = re.sub(r"[^a-z]", "", "".join(toks[p + 1:]).lower())
        num = _ordinal(toks[p])
        if num is None:
            continue
        for level, kind in ((1, l1), (2, l2)):
            if kind and difflib.SequenceMatcher(None, word, kind).ratio() >= 0.7:
                if level == 1 and l2 and not toks[p].isupper() and kind == l2:
                    continue
                return level, num
    return None


def is_head(line: str) -> bool:
    """Running head (Upanishad name in a short standalone line, possibly with a ref) — or a bare ref head."""
    return len(line) < 70 and (bool(_UPAN.search(line)) and len(line.split()) <= 7 or bool(_REF_HEAD.search(line))
                               and (len(line) < 30 or len(re.findall(r"\b[a-z]{3,}\b", line)) <= 2))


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


# "N (k)." double numbers: Kena's N runs through the whole text and k is the verse of the khaṇḍa (used);
# Kauṣītaki 2 prints the standard number N with another edition's number in parentheses (N used).
INNER_NUMBER = {"kena-upanishad"}


def _strict_num(line: str, inner: bool = True) -> tuple[re.Match | None, set[int]]:
    """A printed paragraph number at the start of a line (with its period / parenthesised second number)."""
    m = _NUM.match(line)
    if not m or _IE.match(line):
        return None, set()
    if m.group("k"):
        vals = num_values(m.group("k") if inner else m.group("o").replace("%", "2"))
    else:
        vals = num_values(m.group("a"))
    return m, vals


@dataclass
class Item:
    kind: str                  # block | topic | speaker
    line: int
    lines: list
    vals: set = field(default_factory=set)
    strict: bool = False       # number printed with its period
    m: re.Match | None = None
    cont: bool = False         # continues the previous block across a page break
    notes: list = field(default_factory=list)
    n: int | None = None       # assigned number
    how: str = ""


def events(L: list[str], k: int, span: tuple[int, int], stats: Counter) -> list[tuple]:
    """Phase 1: the Upanishad as a flat list of ('heading', level, num) / Item events."""
    work, _, _, l1, l2, _ = UPANISHADS[k]
    inner = work in INNER_NUMBER
    out: list = []
    prev_open = False
    for body, notes in pages(L, span[0], span[1], stats):
        body = [[x for x in bl if len(re.findall(r"[A-Za-z0-9]", x[1])) >= 2] for bl in body]
        stats["debris_lines_dropped"] += sum(len(bl) for bl in body)
        body = [bl for bl in body if bl]
        stats["debris_lines_dropped"] -= sum(len(bl) for bl in body)
        bi = -1
        while bi + 1 < len(body):
            bi += 1
            block = body[bi]
            j = 0
            while j < len(block):
                h = heading(block[j][1], l1, l2)
                if not h:
                    break
                out.append(("heading",) + h)
                stats["headings"] += 1
                prev_open = False
                j += 1
            block = block[j:]
            if j:
                # Hume's subtitle / topic lines printed right under a heading, run into the same OCR block
                t = 0
                while t < min(2, len(block) - 1):
                    ln = block[t][1]
                    if ln.startswith("(") and ln.endswith(")") or (
                            12 <= len(ln) <= 62 and not _ends_sentence(ln) and not _NUM.match(ln)
                            and re.match(r"\W{0,2}[A-Z0-9]", block[t + 1][1])):
                        t += 1
                    else:
                        break
                if t and t < len(block):
                    out.append(Item("topic", block[0][0], [" ".join(x for _, x in block[:t])]))
                    stats["topic_headings"] += 1
                    block = block[t:]
            if not block:
                continue
            # a heading or a numbered verse can start inside an OCR block (no blank line before it)
            hk = next((k2 for k2 in range(1, len(block)) if heading(block[k2][1], l1, l2)), None)
            if hk is not None:
                body.insert(bi + 1, block[hk:])
                block = block[:hk]
            for k2 in range(1, len(block)):
                m2, v2 = _strict_num(block[k2][1], inner)
                if m2 and v2 and (m2.group("p") or m2.group("k")) and \
                        re.match(r"\W{0,2}[A-Z]", block[k2][1][m2.end():]) and (
                        _ends_sentence(block[k2 - 1][1]) or len(block[k2 - 1][1]) < 56):
                    body.insert(bi + 1, block[k2:])
                    block = block[:k2]
                    stats["internal_number_splits"] += 1
                    break
            nxt = body[bi + 1] if bi + 1 < len(body) else None
            text_ = " ".join(s for _, s in block)
            m, vals = _strict_num(block[0][1], inner)
            if not m and j and len(block) <= 3 and not block[0][1].startswith("[") \
                    and not _ends_sentence(block[-1][1], text_):
                out.append(Item("topic", block[0][0], [text_]))
                stats["topic_headings"] += 1
                continue
            if _is_topic(block, nxt, l1, l2) and not (prev_open and bi == 0):
                out.append(Item("topic", block[0][0], [text_]))
                stats["topic_headings"] += 1
                continue
            if block[0][1].startswith("[") and block[-1][1].rstrip().endswith("]") and len(block) <= 4:
                out.append(Item("speaker", block[0][0], [s for _, s in block]))
                continue
            strict = bool(m and (m.group("p") or m.group("k")))
            it = Item("block", block[0][0], [s for _, s in block], vals if m else set(), strict, m,
                      cont=(bi == 0 and prev_open and not m))
            out.append(it)
            prev_open = not _TERMINAL.search(block[-1][1])
        if notes:
            last = next((x for x in reversed(out) if isinstance(x, Item) and x.kind == "block"), None)
            if last is not None:
                last.notes.extend(" ".join(s for _, s in bl) for bl in notes)
            else:
                stats["footnotes_unattached"] += len(notes)
    return out


def assign(items: list[Item], stats: Counter, issues: list[str], label: str) -> None:
    """Phase 3, one section: choose the printed numbers that form the best increasing chain (each accepted number
    +1, each number skipped -0.45; a number without its period only when it is exactly the next one), then give
    unreadable numbers that exactly fill a gap their place in the sequence."""
    cands = [it for it in items if it.vals]
    best: list[tuple[float, int, int]] = []       # per (cand, value): (score, prev index, value)
    # a strict number may also stand for a value that differs from its reading in exactly one digit
    # ('30.' for 20, '17,.' for 12): such an option scores less than a clean reading
    alt: dict = {}
    for ci, it in enumerate(cands):
        if it.strict:
            for v in list(it.vals):
                sv = str(v)
                for pos in range(len(sv)):
                    for d in "0123456789":
                        w = sv[:pos] + d + sv[pos + 1:]
                        if w != sv and not w.startswith("0") and int(w) not in it.vals:
                            alt.setdefault((ci, int(w)), True)
    opts = sorted({(ci, v) for ci, it in enumerate(cands) for v in it.vals if v <= 120} |
                  {k for k in alt if k[1] <= 120})
    score: dict = {}
    back: dict = {}
    for ci, v in opts:
        it = cands[ci]
        gain = 0.2 if (ci, v) in alt else 1.0
        s0 = gain - 0.45 * (v - 1) if (it.strict or v == 1) and (ci, v) not in alt else None
        sc, bk = (s0, None) if s0 is not None else (float("-inf"), None)
        for (cj, w), s in score.items():
            if cj < ci and w < v:
                if not it.strict and v != w + 1 or ((ci, v) in alt or (cj, w) in alt) and v != w + 1:
                    continue
                cand = s + gain - 0.45 * (v - w - 1)
                if cand > sc:
                    sc, bk = cand, (cj, w)
        score[(ci, v)], back[(ci, v)] = sc, bk
    end = max((k for k in score if k not in alt), key=lambda x: (score[x], -x[0]), default=None)
    if end is not None:
        if score[end] > float("-inf"):
            node = end
            while node is not None:
                cands[node[0]].n = node[1]
                cands[node[0]].how = "misread digit" if node in alt else "printed"
                node = back[node]
    acc = [it for it in items if it.n is not None]
    for it in acc:
        if it.how == "misread digit":
            stats["numbers_misread_digit"] += 1
            issues.append(f"{label}: printed {it.m.group(0).strip()!r} read as {it.n} (one digit misread; "
                          f"sequence) at line {it.line + 1}")
    # fill gaps exactly matched by unread / misread numbered blocks
    blocks = [it for it in items if it.kind == "block"]
    bounds = [(None, 0)] + [(it, it.n) for it in acc]
    for (a, va), (b, vb) in zip(bounds, bounds[1:] + [(None, None)]):
        ia = blocks.index(a) + 1 if a is not None else 0
        ib = blocks.index(b) if b is not None else len(blocks)
        between = [it for it in blocks[ia:ib] if it.vals or _LOOSE_NUM.match(it.lines[0])]
        if vb is not None and between and len(between) == vb - va - 1:
            for x, it in enumerate(between, start=va + 1):
                it.n, it.how = x, "by sequence"
                stats["numbers_assigned_by_sequence"] += 1
                issues.append(f"{label}: printed {it.m.group(0).strip() if it.m else it.lines[0][:6]!r} "
                              f"read as {x} by sequence (line {it.line + 1})")
        elif vb is not None and vb - va > 1:
            stats["numbers_missing"] += vb - va - 1
            issues.append(f"{label}: number(s) {', '.join(str(x) for x in range(va + 1, vb))} not found "
                          f"before line {b.line + 1}")
    rej = [it for it in blocks if it.strict and it.n is None and it.vals]
    for it in rej:
        stats["numbers_rejected"] += 1
        issues.append(f"{label}: printed {it.m.group(0).strip()!r} at line {it.line + 1} out of sequence "
                      "(kept as text of the preceding paragraph)")


def parse(text: str, k: int, span: tuple[int, int], stats: Counter, L: list[str] | None = None) -> dict:
    """Units of one Upanishad (index k in UPANISHADS)."""
    work, _, _, l1, l2, _ = UPANISHADS[k]
    L = L or _lines(text)
    ev = events(L, k, span, stats)
    issues: list[str] = []
    # Phase 2: sections (headings; a strict '1.' after higher numbers without a recognised heading starts the next)
    sections: list[tuple[list, list]] = []
    sec = [0, 0]
    cur_items: list = []
    seen_num = False

    def close():
        if cur_items:
            sections.append((list(sec), list(cur_items)))
        cur_items.clear()

    inferred: list | None = None      # the section number we inferred, until a real heading confirms it
    for e in ev:
        if isinstance(e, tuple):
            new = [e[2], 0] if e[1] == 1 else [sec[0], e[2]]
            if inferred is not None and new == inferred and sections:
                # the heading we inferred is printed right after: the '1.' was a misread number of the
                # previous section -> undo the inference
                prev_sec, prev_items = sections.pop()
                cur_items[:0] = prev_items
                sec[:] = prev_sec
                stats["inferred_headings"] -= 1
                issues.pop(next(i for i in range(len(issues) - 1, -1, -1) if "heading inferred" in issues[i]))
                close()
            else:
                close()
            inferred = None
            seen_num = False
            sec[:] = new
            continue
        if e.kind == "block" and e.strict and e.vals == {1} and seen_num and \
                re.match(r"\W{0,2}[A-Z'‘\[]", e.lines[0][e.m.end():]):
            close()
            if l2 and sec[1]:
                sec[1] += 1
            elif l1:
                sec[0] += 1
            inferred = list(sec)
            stats["inferred_headings"] += 1
            issues.append(f"{work}: section heading inferred before line {e.line + 1}")
        if e.kind == "block" and e.vals and (e.strict or e.vals & {1, 2}):
            seen_num = seen_num or any(v > 1 for v in e.vals) or e.strict
        cur_items.append(e)
    close()
    units: list[Unit] = []
    for secv, items in sections:
        label = f"{work} {'.'.join(str(x) for x in secv if x)}"
        assign(items, stats, issues, label)
        cur: Unit | None = None
        pend_topic: list[str] = []
        pend_speaker: list[str] = []
        for it in items:
            if it.kind == "topic":
                pend_topic.extend(it.lines)
                continue
            if it.kind == "speaker":
                pend_speaker.extend(it.lines)
                continue
            lines = list(it.lines)
            if it.n is not None:
                if it.m is not None:
                    lines[0] = lines[0][it.m.end():]
                elif it.how == "by sequence":
                    lm = _LOOSE_NUM.match(lines[0])
                    lines[0] = lines[0][lm.end():] if lm else lines[0]
                if cur is not None and cur.implicit and it.n == 1:
                    cur.n, cur.implicit = 0, False
                cur = Unit(tuple(secv), it.n, it.line,
                           printed=(it.m.group(0).strip() if it.m else lines[0][:0]) +
                           ("" if it.how == "printed" else f" (read as {it.n}: {it.how})"))
                units.append(cur)
                cur.paras.append(pend_speaker + lines)
                pend_speaker = []
                cur.topic, pend_topic = pend_topic, []
            else:
                if cur is None:
                    first = next((x.n for x in items if x.n is not None), None)
                    cur = Unit(tuple(secv), 1 if first in (None, 2) else 0, it.line, implicit=first is None)
                    if first == 2:
                        cur.printed = "(unnumbered; 1 by sequence)"
                    units.append(cur)
                    cur.topic, pend_topic = pend_topic, []
                elif pend_topic:
                    cur.topic.extend(pend_topic)
                    pend_topic = []
                if it.cont and cur.paras and not pend_speaker:
                    cur.paras[-1].extend(lines)
                    stats["paragraph_rejoins"] += 1
                else:
                    cur.paras.append(pend_speaker + lines)
                pend_speaker = []
            cur.footnotes.extend(it.notes)
        if cur is not None and (pend_speaker or pend_topic):
            if pend_speaker:
                cur.paras.append(pend_speaker)
            cur.topic.extend(pend_topic)
    # matter under a level-1 heading before its first level-2 heading that is only a subtitle (or OCR debris)
    keep: list[Unit] = []
    carry: list[str] = []
    for u in units:
        if u.n == 0 or u.implicit:
            # Hume's topic headings that the OCR ran into the opening matter
            while u.paras and _topic_like(u.paras[0]) and (len(u.paras) > 1 or u.n == 0):
                para = u.paras.pop(0)
                spk = [x for x in para if x.startswith("[") and x.rstrip().endswith("]")]
                carry.append(" ".join(x for x in para if x not in spk))
                if spk:
                    u.paras.insert(0, spk)
                    break
                stats["topic_headings"] += 1
            if u.n == 0 and (not u.paras or all(x.startswith("[") for p in u.paras for x in p)):
                if u.paras and keep is not None:
                    carry_speaker = [x for p in u.paras for x in p]
                    nxt = next((v for v in units if v.sec == u.sec and v.n == 1), None)
                    if nxt is not None:
                        nxt.paras[0][:0] = carry_speaker
                continue
        txt = " ".join(" ".join(p) for p in u.paras)
        if len(re.findall(r"[A-Za-z]", txt)) < 3 and not u.footnotes:
            stats["debris_units_dropped"] += 1
            carry.extend(u.topic)
            continue
        if l2 and u.sec[1] == 0 and u.n <= 1 and len(txt) < 100 and (
                not _ends_sentence(txt.rstrip()) or re.fullmatch(r"\(.*\)\W*", txt.strip())):
            carry.extend(u.topic + [txt])
            stats["topic_headings"] += 1
            continue
        if carry:
            u.topic = carry + u.topic
            carry = []
        keep.append(u)
    return {"units": keep, "issues": issues}


_LOOSE_NUM = re.compile(r"^(?:[^\w\s]{1,2}\s){0,2}(?:[0-9IlioOaSsBJTD%]{1,2}(?:\s?[0-9IlioOaSsBJTD])?\s?[.,«]{1,2}['’]?\s*"
                        r"|(?:\S{1,2}\s){0,2}\(\d{1,2}\)[.,'’]{0,2}\s+)(?=\S)")


_OCR_OF = {"1": "Il", "2": "a", "0": "Oo", "5": "S", "8": "B"}


def _ocr_forms(n: int) -> str:
    """Regex for the OCR letter forms of n ('[a]' = [2])."""
    sv = str(n)
    if not any(c in _OCR_OF for c in sv):
        return "(?!)"
    return "".join(f"[{_OCR_OF.get(c, '')}]" if c in _OCR_OF else c for c in sv)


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
            if later and min(later) <= nxt_n:
                break
            # letter forms ('[a]' = [2]) only inside a gap the later numbers prove; digits also at a section end
            body = " ".join(" ".join(p) for p in out[-1].paras)
            letter = rf"\[{_ocr_forms(nxt_n)}\]\s*|" if later or f"[{nxt_n + 1}]" in body else ""
            last = out[-1]
            hit = None
            for pi, para in enumerate(last.paras):
                for li, ln in enumerate(para):
                    m = re.search(rf"{letter}\[{nxt_n}\]\s*|(?:(?<=\s)|^)[^\s(]{{1,2}}(?:\s[^\s(]{{1,2}})?\s?\({nxt_n}\)[.,']?\s+",
                                  ln)
                    if m:
                        hit = (pi, li, m, "inline marker")
                        break
                if hit:
                    break
            if not hit and later and min(later) == nxt_n + 1:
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
            nxt_n += 1
    return out


def _topic_like(para: list[str]) -> bool:
    return len(para) <= 4 and all(len(x) <= 64 for x in para) and not _NUM.match(para[0]) and \
        not re.search(r"[.,;:!?]$", re.sub(r"[\s'’\"”*^]+$", "", " ".join(x for x in para if not x.startswith("[")))) \
        and \
        not para[0].startswith("[")


def missing_numbers(units: list[Unit], work: str) -> list[str]:
    by: dict = {}
    for u in units:
        by.setdefault(u.sec, set()).add(u.n)
    out = []
    for sec, ns in by.items():
        gap = [x for x in range(1, max(ns) + 1) if x not in ns]
        if gap:
            out.append(f"{work} {'.'.join(str(x) for x in sec if x)}: number(s) {', '.join(map(str, gap))} not found")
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


def sanskrit_refs(edition_id: str | None, directory: Path | None = None) -> list[str] | None:
    """Numeric refs of a Sanskrit edition in the corpus (None if absent)."""
    if not edition_id:
        return None
    p = (directory or corpus_dir()) / f"{edition_id}.jsonl.gz"
    if not p.exists():
        return None
    return [r["ref"] for r in iter_passages(p) if re.fullmatch(r"\d+(?:\.\d+)*", r["ref"])]


def _section(ref: str) -> str:
    return ref.rsplit(".", 1)[0] if "." in ref else ""


def compare_counts(hume_refs: list[str], sk_refs: list[str]) -> list[str]:
    """Per-section counts of Hume's numbered units vs the Sanskrit edition's. A Sanskrit ref deeper than Hume's
    (BAU 3.9.28.1-7; Taitt. 3.1.1 where Hume numbers the Bhṛgu-vallī anuvākas 3.1-3.10) is counted at Hume's
    depth, so only real differences in numbering are reported."""
    H = set(hume_refs)
    mapped = []
    for r in sk_refs:
        parts = r.split(".")
        hit = r
        if r not in H:
            for d in range(len(parts) - 1, 0, -1):
                if ".".join(parts[:d]) in H:
                    hit = ".".join(parts[:d])
                    break
        mapped.append(hit)
    sk = Counter(_section(x) for x in dict.fromkeys(mapped))
    hc = Counter(_section(x) for x in hume_refs)
    out = []
    for key in sorted(set(sk) | set(hc), key=lambda x: [int(t) for t in x.split(".") if t]):
        if sk.get(key, 0) != hc.get(key, 0):
            out.append(f"{key or '(whole)'}: Hume {hc.get(key, 0)} / Sanskrit {sk.get(key, 0)}")
    return out


# Aitareya: Hume numbers the khaṇḍas continuously (4 = Adhyāya 2, 5 = Adhyāya 3); the standard refs (and the
# GRETIL Sanskrit edition) are adhyāya.mantra for Adhyāyas 2 and 3.
FLAT_L1 = {"aitareya-upanishad": {2, 3}}
# Taittirīya Bhṛgu-vallī: no anuvāka headings; Hume's paragraphs [1]-[10] are the anuvākas -> refs 3.1-3.10.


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
        units = split_inline(P["units"], stats)
        P["issues"] = [x for x in P["issues"] if "not found" not in x] + missing_numbers(units, work)
        refs = [ref_of((l1, l2), u, FLAT_L1.get(work, set())) for u in units]
        sk = sanskrit_refs(sa, sanskrit_dir)
        comparable = bool(sk) and (not sa.endswith(".dcs") or work == "katha-upanishad")
        mism = compare_counts([r for r, u in zip(refs, units) if u.n], sk) if comparable else []
        eid = f"{work}.en.hume"
        n_out = 0
        texts = [render(u.paras, vocab, stats) for u in units]   # before the notes: rendering counts hyphens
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
            for r, u, txt in zip(refs, units, texts):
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


# Spot check (2026-12-05): 30 passages drawn at random (seed 20261205) from all 13 editions together (one book,
# one OCR, one parser). 4/30 = 13% seriously defective (a page-foot note run into the text; a key word garbled
# ('o^t/Z-nature' for 'ad-nature'); a topic heading or a stray number run into the text), 17/30 with minor OCR
# damage (mostly inside Hume's parenthesised Sanskrit terms: '{ire^tha\', '(Atman)y', '!' read as 'I'),
# 9/30 clean. Not clean enough to quote to a person -> study scope.
SPOT_CHECK = ("retrieval=study: uncorrected 1921 OCR; spot check of 30 random passages across the 13 Hume editions: "
              "4/30 (13%) seriously defective (footnote or topic heading run into the text, garbled key words), "
              "17/30 minor OCR damage (mostly in parenthesised Sanskrit terms), 9/30 clean.")
SPOT_CHECKS: dict[str, str] = {w[0]: SPOT_CHECK for w in UPANISHADS}


def run() -> list[str]:
    meta = ia_ocr.ia_metadata(IDENT)["metadata"]
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    imprint = ia_ocr.check_imprint(text, r"OXFORD\s+UNIVERSITY\s+PRESS\s+LONDON[\s\S]{0,300}?19[23]\d", window=20000)
    if "1921" not in imprint or re.search(r"SECOND\s+EDITION|REVISED", text[:20000]):
        raise ValueError(f"{IDENT}: title page imprint {imprint!r} is not the 1921 first edition")
    if "NOT_IN_COPYRIGHT" not in str(meta.get("possible-copyright-status", "")):
        raise ValueError(f"{IDENT}: IA does not mark the item NOT_IN_COPYRIGHT")
    rep = build(text, url, sha, imprint, ref_vocab=ia_ocr.reference_vocab())
    return list(rep)


if __name__ == "__main__":
    print(run())
