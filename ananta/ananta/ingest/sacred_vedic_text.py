"""Source-independent structure helpers for `ananta.ingest.sacred_vedic`.

A source parser (Project Gutenberg plain text, Wikisource HTML) turns a document into a `Page`:
an ordered list of `Block`s (headings and paragraphs) plus the page's footnotes, with footnote
references kept as ids on the block that carries them. `build_structured` then turns pages into
citable passages:

  mode "verse": headings such as 'SIXTH PRAPÂTHAKA.' / 'Eighth Khanda.' set the upper levels of the
                ref; paragraphs starting '7. ' give the last component; unnumbered paragraphs that
                follow belong to the current verse (SBE layout: the translator's explanatory
                sentences stand between the numbered verses); unnumbered paragraphs before the first
                verse of a section become prose passages '<section>.p<n>'.
  mode "sutra": numbered paragraphs that continue the sūtra sequence are sūtras (main edition);
                every other paragraph is commentary '<sūtra ref>.p<n>' ('<pāda>.0.p<n>' before the
                first sūtra) in a second edition.
  mode "prose": every paragraph is a passage '<section>.p<n>'.

Translator footnotes become kind "note" passages '<anchor ref>.n<k>' (anchor = the passage holding
the footnote mark). Nothing is generated: passage text is the source text, whitespace-tidied.
"""
from __future__ import annotations

import random
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Callable

from ..corpus import Edition, EditionWriter, Passage, corpus_dir, iter_passages
from ..textutil import quote_key

# ------------------------------------------------------------------------------------------------
# matching helpers


def plain(s: str) -> str:
    """Lower-case, diacritics stripped — for matching only."""
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


_UNITS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
          "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
          "eighteenth", "nineteenth"]
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
         "eighty": 80, "ninety": 90}
_TENS_ORD = {"twentieth": 20, "thirtieth": 30, "fortieth": 40, "fiftieth": 50, "sixtieth": 60,
             "seventieth": 70, "eightieth": 80, "ninetieth": 90, "hundredth": 100}
ORD_RE = (r"(?:(?:" + "|".join(_TENS) + r")[\s\-]+)?(?:" + "|".join(_UNITS + ["elventh"]) + r")|"
          + "|".join(_TENS_ORD))
ROMAN_RE = r"[ivxlc]+"


_ORD_TYPOS = {"elventh": "eleventh"}   # 'Elventh Khanda.' (Chāndogya II, Wikisource transcription)


def ordinal_value(w: str) -> int | None:
    w = plain(w).strip()
    w = _ORD_TYPOS.get(w, w)
    if w in _TENS_ORD:
        return _TENS_ORD[w]
    parts = re.split(r"[\s\-]+", w)
    if len(parts) == 1 and parts[0] in _UNITS:
        return _UNITS.index(parts[0]) + 1
    if len(parts) == 2 and parts[0] in _TENS and parts[1] in _UNITS:
        return _TENS[parts[0]] + _UNITS.index(parts[1]) + 1
    return None


def roman_value(s: str) -> int | None:
    s = s.lower()
    if not s or not re.fullmatch(r"c{0,3}(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})", s):
        return None
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total or None


def number_value(tok: str) -> int | None:
    tok = tok.strip().rstrip(".")
    if tok.isdigit():
        return int(tok)
    return roman_value(tok) or ordinal_value(tok)


def heading_tokens(text: str, keywords: dict[str, str]) -> list[tuple[str, int]]:
    """(level, number) pairs in a heading: 'SECOND ADHYÂYA. FOURTH VALLÎ.', 'PÂDA I.', 'BOOK II'."""
    t = plain(text)
    found: list[tuple[int, str, int]] = []
    for level, kw in keywords.items():
        for m in re.finditer(rf"\b(?P<o>{ORD_RE})\s+(?:{kw})\b", t):
            v = ordinal_value(m.group("o"))
            if v:
                found.append((m.start(), level, v))
        for m in re.finditer(rf"\b(?:{kw})\.?\s+(?P<n>\d+|{ROMAN_RE}|{ORD_RE})\b", t):
            v = number_value(m.group("n"))
            if v:
                found.append((m.start(), level, v))
    found.sort()
    out, seen = [], set()
    for _, level, v in found:
        if level not in seen:
            out.append((level, v))
            seen.add(level)
    return out


# ------------------------------------------------------------------------------------------------
# page model


@dataclass
class Footnote:
    fid: str
    label: str
    text: str


@dataclass
class Block:
    kind: str                      # "h" heading | "p" paragraph
    text: str
    centered: bool = False
    page: str | None = None        # printed page (where the source gives it)
    fnrefs: list[str] = field(default_factory=list)
    width: int = 0                 # longest raw line (plain-text sources)
    extra: dict = field(default_factory=dict)

    @property
    def headingish(self) -> bool:
        if self.kind == "h":
            return True
        t = self.text.strip()
        if not t or len(t) > 140 or "\n" in t:
            return False
        letters = [c for c in t if c.isalpha()]
        if len(letters) < 3:
            return False
        upper = sum(c.isupper() for c in letters) / len(letters) > 0.85
        return (self.centered and len(t) < 100) or (upper and len(t) < 90)


@dataclass
class Page:
    url: str
    title: str
    blocks: list[Block]
    footnotes: dict[str, Footnote]
    meta: dict = field(default_factory=dict)


# ------------------------------------------------------------------------------------------------
# passages


@dataclass
class Item:
    ref: str
    kind: str
    text: str
    path: list[str]
    label: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class Built:
    main: list[Item] = field(default_factory=list)
    cm: list[Item] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    counts: dict = field(default_factory=lambda: defaultdict(int))   # section -> numbered units
    gaps: int = 0
    mode: str = ""
    titles: list = field(default_factory=list)   # unnumbered title lines kept only as context


@dataclass
class Spec:
    """How to structure one text (see module docstring)."""
    label: str                                  # ref_label prefix, e.g. 'Chāndogya Upaniṣad (Müller)'
    levels: list = field(default_factory=list)  # [(level name, keyword regex on plain())]
    bare_level: str | None = None               # a heading that is only 'IV.' sets this level
    verse_re: str = r"^(\d+)(?:,\s*(\d+))?\.\s+"   # "7. " or "1, 2. " (two verses printed together)
    max_gap: int = 2
    poetry: bool = False
    skip_preamble: bool = False                 # ignore text before the first structural heading
    ref_fn: Callable | None = None              # (values, n) -> (ref, alt_refs) | None (= not in this edition)
    cm_label: str | None = None
    unit: str = "Verse"
    colophon_re: str | None = None
    renumber: dict = field(default_factory=dict)   # {(section, printed number): number} — misprinted numbers


_TERMINAL = re.compile(r"[.?!:;\"'’”)\]—-]\s*$")


class _Builder:
    def __init__(self, spec: Spec, mode: str):
        self.spec, self.mode = spec, mode
        self.lv = [n for n, _ in spec.levels]
        self.kw = dict(spec.levels)
        self.state: dict[str, int | None] = {n: None for n in self.lv}
        self.labels: dict[str, str | None] = {n: None for n in self.lv}
        self.out = Built(mode=mode)
        self.vre = re.compile(spec.verse_re)
        self.expect: dict[str, int] = {}
        self.cur: Item | None = None
        self.last_anchor: str | None = None
        self.para = Counter()
        self.note_k = Counter()
        self.started = not spec.skip_preamble

    def values(self) -> list[int]:
        vals = [self.state[n] for n in self.lv]
        while vals and vals[-1] is None:
            vals.pop()
        return [v if v is not None else 0 for v in vals]

    def section(self) -> str:
        return ".".join(str(v) for v in self.values())

    def heading(self, text: str) -> bool:
        toks = heading_tokens(text, self.kw) if self.kw else []
        if not toks and self.spec.bare_level:
            m = re.fullmatch(r"\s*([ivxlc]+|\d+)\s*\.?\s*", plain(text))
            if m and number_value(m.group(1)):
                toks = [(self.spec.bare_level, number_value(m.group(1)))]
        toks = [(n, v) for n, v in toks if v]
        if not toks:
            return False
        for name, v in toks:
            i = self.lv.index(name)
            self.state[name] = v
            self.labels[name] = text.strip()[:160]
            for d in self.lv[i + 1:]:
                self.state[d] = None
                self.labels[d] = None
        self.cur = None
        self.last_anchor = self.section() or None
        self.started = True
        return True

    def bare_heading(self, text: str) -> bool:
        """A short line made only of level keywords and numbers ('First Khanda.') — a heading even
        when the source does not centre or capitalise it."""
        t = plain(text).strip()
        if not self.kw or len(t) > 60 or "\n" in t or self.vre.match(text):
            return False
        kws = "|".join(f"(?:{k})" for k in self.kw.values())
        rest = re.sub(rf"\b(?:{ORD_RE}|{ROMAN_RE}|\d+|{kws})\b", " ", t)
        return not re.search(r"[a-z0-9]", rest)

    def path(self, tail: str) -> list[str]:
        return [self.spec.label] + [lab for n in self.lv if (lab := self.labels[n])] + [tail]

    def ref_for(self, n: int):
        vals = self.values()
        if self.spec.ref_fn:
            return self.spec.ref_fn(vals, n)
        return ".".join(str(v) for v in vals + [n]), {}

    def text(self, b: Block, page: Page) -> None:
        if not self.started:
            return
        seg = b.text
        sec = self.section()
        if self.spec.colophon_re and re.search(self.spec.colophon_re, seg):
            base = sec or "0"
            self.out.main.append(Item(f"{base}.colophon", "colophon", seg, self.path("Colophon"),
                                      f"{self.spec.label} {base} (colophon)", {"source_url": page.url}))
            return
        m = self.vre.match(seg) if self.mode in ("verse", "sutra") else None
        n = int(m.group(1)) if m else None
        printed = None
        if n is not None and (sec, n) in self.spec.renumber:
            printed, n = n, self.spec.renumber[(sec, n)]
            self.out.issues.append(f"renumbered: {sec} printed {printed} read as {n}")
        exp = self.expect.get(sec, 1)
        if n is not None and exp <= n <= exp + self.spec.max_gap:
            last = n
            if m.lastindex and m.lastindex >= 2 and m.group(2):   # '1, 2. Next follows ...'
                last = max(n, int(m.group(2)))
            self.expect[sec] = last + 1
            r = self.ref_for(n)
            if r is None:
                self.cur, self.last_anchor = None, None
                return
            if n > exp:
                self.out.gaps += 1
                self.out.issues.append(f"gap: {sec or '-'} expected {exp}, found {n}")
            body = seg[m.end():].strip()
            pieces: list[tuple[int, str]] = []
            if self.mode == "verse":
                # later verse numbers run into the same paragraph ('... enjoy it. 2. They enter ... 3. He who')
                parts: list[tuple[int | None, str]] = [(None, body)]
                while True:
                    k = self.expect[sec]
                    mm = re.search(rf"(?<=[.?!'’”)\]—])\s+{k}\.\s+(?=[A-Z‘'\"“(])", parts[-1][1])
                    if not mm:
                        break
                    head = parts[-1][1]
                    parts[-1] = (parts[-1][0], head[:mm.start()])
                    parts.append((k, head[mm.end():]))
                    self.expect[sec] = k + 1
                body = parts[0][1]
                pieces = [(k, t) for k, t in parts[1:]]
            if printed is not None:
                last = n
                self.expect[sec] = n + 1
            self._verse(b, page, sec, n, last, body, r)
            if printed is not None:
                self.cur.extra["printed_number"] = printed
            for k, txt in pieces:
                rk = self.ref_for(k)
                if rk is not None:
                    self._verse(b, page, sec, k, k, txt.strip(), rk, inline=True)
            return
        if self.mode == "verse" and self.cur is not None:
            k = self.expect.get(sec, 1)
            mm = re.search(rf"(?<=[.?!'’”)\]—:])\s+{k}\.\s+(?=[A-Z‘'\"“(])", seg)
            if mm:
                # the next verse number stands inside an unnumbered paragraph ('(... says:) 7. "Fire enters')
                self.cur.text += "\n\n" + seg[:mm.start()].strip()
                self.text(Block(b.kind, seg[mm.start():].strip(), b.centered, b.page, [], b.width), page)
                return
            self.cur.text += "\n\n" + seg
            return
        if self.mode != "sutra" and self.spec.ref_fn:
            r0 = self.ref_for(0)          # the edition's own numbering of this section
            if r0 is None:
                return
            sec = r0[0].rsplit(".", 1)[0] if "." in r0[0] else ""
        base = (self.cur.ref if (self.mode == "sutra" and self.cur) else
                (f"{sec}.0" if self.mode == "sutra" else sec)) or "0"
        self.para[base] += 1
        k = self.para[base]
        kind = "commentary" if self.mode == "sutra" else ("verse" if self.spec.poetry else "prose")
        label = self.spec.cm_label if self.mode == "sutra" else self.spec.label
        extra = {"source_url": page.url}
        if b.page:
            extra["page"] = b.page
        tail = f"{self.cur.path[-1]}, ¶{k}" if (self.mode == "sutra" and self.cur) else f"¶{k}"
        it = Item(f"{base}.p{k}", kind, seg, self.path(tail), f"{label} {base} ¶{k}", extra)
        (self.out.cm if self.mode == "sutra" else self.out.main).append(it)
        self.last_anchor = it.ref

    def _verse(self, b: Block, page: Page, sec: str, n: int, last: int, body: str, r, inline: bool = False) -> None:
        ref, alt = r
        extra = {"source_url": page.url}
        if b.page:
            extra["page"] = b.page
        if alt:
            extra["alt_refs"] = alt
        if last > n:
            extra["verse_range"] = f"{n}–{last}"
        if inline:
            extra["inline_number"] = True      # the number stands inside the preceding paragraph
        unit = f"{self.spec.unit}s {n}, {last}" if last > n else f"{self.spec.unit} {n}"
        label = f"{self.spec.label} {ref}" + (f"–{last}" if last > n else "")
        self.cur = Item(ref, "verse", body, self.path(unit), label, extra)
        self.out.main.append(self.cur)
        self.out.counts[sec] += last - n + 1
        self.last_anchor = ref

    def notes(self, b: Block, page: Page, used: set[str]) -> None:
        for fid in b.fnrefs:
            fn = page.footnotes.get(fid)
            if fn is None or fid in used or not fn.text.strip():
                continue
            used.add(fid)
            self._note(fn, page, self.last_anchor or self.section() or "0")

    def _note(self, fn: Footnote, page: Page, anchor: str, unanchored: bool = False) -> None:
        self.note_k[anchor] += 1
        k = self.note_k[anchor]
        extra = {"source_url": page.url, "note_label": fn.label, "anchor_ref": anchor}
        if unanchored:
            extra["unanchored"] = True
        label = self.spec.cm_label if (self.mode == "sutra" and self.spec.cm_label) else self.spec.label
        it = Item(f"{anchor}.n{k}", "note", fn.text.strip(), self.path(f"Note {fn.label or k}"),
                  f"{label} {anchor}, note {fn.label or k}", extra)
        (self.out.cm if self.mode == "sutra" else self.out.main).append(it)

    def page(self, page: Page) -> None:
        used: set[str] = set()
        for b in page.blocks:
            if (b.headingish or self.bare_heading(b.text)) and self.heading(b.text):
                self.notes(b, page, used)
                continue
            if b.kind == "h" or (b.headingish and not self.vre.match(b.text)):
                if self.started:
                    self.out.titles.append(b.text.strip()[:100])
                continue  # an unnumbered title ('KHÂNDOGYA-UPANISHAD.') — context only
            self.text(b, page)
            if self.started:
                self.notes(b, page, used)
        for fid, fn in page.footnotes.items():
            if fid not in used and fn.text.strip() and self.started and self.last_anchor:
                self._note(fn, page, self.last_anchor, unanchored=True)


def build_structured(spec: Spec, pages: list[Page], mode: str) -> Built:
    b = _Builder(spec, mode)
    for p in pages:
        b.page(p)
    return b.out


# ------------------------------------------------------------------------------------------------
# validation


NAV_PASSAGE = re.compile(r"^\s*(next|previous|contents|index|back|top|home)\s*[:.]?\s*$|^\s*[←→↑]\s*$", re.I)


def chunk_check(items: list[Item], sources: dict[str, str], seed: str, k: int = 10) -> tuple[int, int, list[str]]:
    """k seeded random passages: ≥90 % of their 8-word chunks must occur (quote_key-normalised) in the
    independently extracted text of the raw source file they came from."""
    keys = {u: quote_key(t) for u, t in sources.items()}
    pool = [it for it in items if it.kind != "note" and it.extra.get("source_url") in keys and len(it.text) > 20]
    sample = random.Random(seed).sample(pool, min(k, len(pool)))
    ok, fails = 0, []
    for it in sample:
        hay = keys[it.extra["source_url"]]
        words = re.findall(r"\w+", it.text)
        chunks = [" ".join(words[i:i + 8]) for i in range(0, len(words), 8)] or [it.text]
        hit = sum(1 for c in chunks if quote_key(c) in hay)
        if hit / len(chunks) >= 0.9:
            ok += 1
        else:
            fails.append(f"{it.ref} ({hit}/{len(chunks)} chunks)")
    return ok, len(sample), fails


def dcs_counts(work_id: str) -> Counter | None:
    p = corpus_dir() / f"{work_id}.sa.dcs.jsonl.gz"
    if not p.exists():
        return None
    c: Counter = Counter()
    for r in iter_passages(p):
        if "~" not in r["ref"]:
            c[r["ref"].rsplit(".", 1)[0]] += 1
    return c


def compare_counts(ours: dict, other: dict, name: str) -> str:
    common = [k for k in ours if k in other]
    same = sum(1 for k in common if ours[k] == other[k])
    diff = [f"{k}: {ours[k]} vs {other[k]}" for k in common if ours[k] != other[k]][:6]
    return (f"{name}: {same}/{len(common)} shared sections have equal verse counts "
            f"({len(ours)} sections here, {len(other)} in {name})" + (f"; e.g. {diff}" if diff else ""))


def write_edition(e: Edition, items: list[Item]) -> None:
    with EditionWriter(e) as w:
        for it in items:
            w.add(Passage(ref=it.ref, text=it.text, path=it.path, kind=it.kind, ref_label=it.label,
                          extra=it.extra))
