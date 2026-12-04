"""Shared helpers for the Project Gutenberg ingesters (`gutenberg_epics`, `gutenberg_dutt`,
`gutenberg_stories`).

Source: the official PGLAF mirror https://gutenberg.pglaf.org/ (www.gutenberg.org was down for
maintenance on 2026-12-04). Files live at <mirror>/<d1>/<d2>/.../<n>/ where d1.. are the digits of the
ebook number except the last one (ebook 15474 -> /1/5/4/7/15474/). Every download goes through
`ananta.ingest.fetch.get(url, min_interval=2.0)`, so the raw files are cached under
raw/gutenberg.pglaf.org/ and re-runs are offline.

Licence handling: the Project Gutenberg header/footer (the "This eBook is for the use of anyone
anywhere ..." notice, the START/END markers and the full licence text) is cut off before parsing and
never becomes a passage. The essential statement is kept in Edition.license / Edition.notes.
"""
from __future__ import annotations

import html as _html
import random
from html.parser import HTMLParser
import re
import unicodedata
from dataclasses import dataclass, field

from ..textutil import quote_key
from .fetch import get

SOURCE_ID = "project-gutenberg"
MIRROR = "https://gutenberg.pglaf.org/"
MIN_INTERVAL = 2.0

PG_LICENSE_NOTE = (
    "Project Gutenberg header statement: \"This eBook is for the use of anyone anywhere at no cost and "
    "with almost no restrictions whatsoever. You may copy it, give it away or re-use it under the terms "
    "of the Project Gutenberg License included with this eBook or online at www.gutenberg.org.\" "
    "The Project Gutenberg header, footer and licence text were removed from the passages; the "
    "underlying printed text is in the public domain in the US. 'Project Gutenberg' is a trademark: "
    "this corpus is a derived, reformatted copy and is not presented as a Project Gutenberg edition."
)


def license_text(year: str) -> str:
    return (f"Public domain in the US (published {year}); e-text: Project Gutenberg, distributed under "
            f"the Project Gutenberg License")


def attribution(translator: str, year: str, ebooks) -> str:
    if isinstance(ebooks, int):
        ebooks = [ebooks]
    nums = ", ".join(f"#{n}" for n in ebooks)
    word = "ebook" if len(ebooks) == 1 else "ebooks"
    return f"{translator} (tr.), {year}; e-text: Project Gutenberg ({word} {nums})"


# --- locating and fetching files --------------------------------------------------------------

def ebook_dir(n: int) -> str:
    s = str(n)
    if len(s) == 1:
        return f"{MIRROR}0/{s}/"
    return MIRROR + "/".join(s[:-1]) + f"/{s}/"


def listing(n: int, sub: str = "") -> list[str]:
    t = get(ebook_dir(n) + sub, min_interval=MIN_INTERVAL)
    return [h for h in re.findall(r'<a href="([^"]+)">', t) if h != "../"]


def _decode(b: bytes, name: str) -> str:
    if name.endswith("-8.txt"):
        try:
            return b.decode("utf-8")
        except UnicodeDecodeError:
            return b.decode("cp1252", errors="replace")
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252", errors="replace")


def fetch_text(n: int, prefer: tuple[str, ...] = ("-0.txt", ".txt", "-8.txt")) -> tuple[str, str]:
    """Return (url, text) of the best plain-text variant of ebook n (UTF-8 first)."""
    files = listing(n)
    for suf in prefer:
        name = f"{n}{suf}"
        if name in files:
            url = ebook_dir(n) + name
            b = get(url, min_interval=MIN_INTERVAL, binary=True)
            t = _decode(b, name)
            return url, normalize_newlines(t)
    raise FileNotFoundError(f"no plain-text file for ebook {n} in {files}")


def fetch_html(n: int) -> tuple[str, str] | None:
    """Return (url, html) of the -h HTML version of ebook n, if the mirror has one."""
    files = listing(n)
    if f"{n}-h/" not in files:
        return None
    inner = listing(n, f"{n}-h/")
    for cand in (f"{n}-h.htm", f"{n}-h.html", f"{n}-0.htm"):
        if cand in inner:
            url = ebook_dir(n) + f"{n}-h/" + cand
            b = get(url, min_interval=MIN_INTERVAL, binary=True)
            return url, _decode(b, cand)
    return None


def normalize_newlines(t: str) -> str:
    return t.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")


# --- Project Gutenberg boilerplate -------------------------------------------------------------

_START = re.compile(r"^\*\*\*[ \t]*START OF (THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*$", re.M | re.I)
_END = re.compile(r"^(\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG EBOOK|End of (the )?Project Gutenberg'?s? )",
                  re.M | re.I)


@dataclass
class PGText:
    ebook: int
    url: str
    header: str
    body: str
    footer: str
    meta: dict = field(default_factory=dict)


def split_pg(n: int, url: str, text: str) -> PGText:
    """Cut the PG header (up to and including the START marker) and footer (from the END marker)."""
    m = _START.search(text)
    if not m:
        raise ValueError(f"ebook {n}: no START marker")
    start = m.end()
    # the START line can wrap onto a second line ("... VOLUME 4 UTTARA\nKĀNDA ***")
    nxt = text[start:start + 200].split("\n", 2)
    if len(nxt) > 1 and nxt[1].strip().endswith("***") and len(nxt[1]) < 80 and nxt[0].strip() == "":
        start += len(nxt[0]) + 1 + len(nxt[1])
    e = _END.search(text, start)
    end = e.start() if e else len(text)
    header, body, footer = text[:m.start()], text[start:end], text[end:]
    meta = {}
    for key in ("Title", "Author", "Translator", "Release Date", "Posting Date", "Last Updated",
                "Most recently updated", "Language", "Character set encoding", "Produced by", "Credits"):
        mm = re.search(rf"^\[?{re.escape(key)}:\s*(.+(?:\n {{2,}}\S.*)*)", header + "\n" + footer, re.M)
        if mm:
            meta[key] = re.sub(r"\s+", " ", mm.group(1)).strip(" ]")
    mm = re.search(r"^Produced by[^\n]*(?:\n[^\n]+)*", body[:3000], re.M)
    if mm:
        meta["Produced by (body)"] = re.sub(r"\s+", " ", mm.group(0)).strip()
    return PGText(n, url, header, body, footer, meta)


BOILERPLATE = re.compile(
    r"project gutenberg|gutenberg\.org|gutenberg-tm|pglaf|\*\*\* ?(start|end) of|"
    r"distributed proof|pgdp\.net|this ebook is for the use of anyone|"
    r"literary archive foundation|sacred-texts\.com", re.I)
_PRODUCED = re.compile(r"^(Produced by|This file was produced|E-text prepared by|Scanned (at|and)|"
                       r"Transcriber'?s note)", re.I)


def find_boilerplate(texts) -> list[str]:
    return [t[:120] for t in texts if BOILERPLATE.search(t) or _PRODUCED.search(t)]


# --- text helpers ----------------------------------------------------------------------------

_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(s: str) -> int:
    s = s.upper().strip()
    if not s or any(c not in _ROMAN for c in s):
        raise ValueError(s)
    total = 0
    for i, c in enumerate(s):
        v = _ROMAN[c]
        if i + 1 < len(s) and _ROMAN[s[i + 1]] > v:
            total -= v
        else:
            total += v
    return total


def int_to_roman(n: int) -> str:
    out = []
    for v, sym in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                   (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out.append(sym)
            n -= v
    return "".join(out)


@dataclass
class Para:
    text: str          # raw paragraph (original line breaks)
    line: int          # 1-based line number of its first line within the parsed string


def paragraphs(s: str, line0: int = 1) -> list[Para]:
    """Split on blank lines, keeping each paragraph's starting line number."""
    out: list[Para] = []
    buf: list[str] = []
    start = None
    for i, ln in enumerate(s.split("\n")):
        if ln.strip():
            if not buf:
                start = i
            buf.append(ln)
        elif buf:
            out.append(Para("\n".join(buf), line0 + start))
            buf = []
    if buf:
        out.append(Para("\n".join(buf), line0 + start))
    return out


def unwrap(p: str) -> str:
    """Join the hard-wrapped lines of a prose paragraph (PG wraps at ~72 columns; the files checked
    have no end-of-line hyphenation, so a space join is lossless). A line ending in an em-dash
    pair '--' or '—' is joined without a space."""
    lines = [ln.strip() for ln in p.split("\n") if ln.strip()]
    out = ""
    for ln in lines:
        if not out:
            out = ln
        elif out.endswith("--") or out.endswith("—"):
            out += ln
        else:
            out += " " + ln
    return out


def verse_lines(p: str) -> str:
    """Keep verse line breaks, drop indentation."""
    return "\n".join(ln.strip() for ln in p.split("\n") if ln.strip())


_ITAL = re.compile(r"(?<![\w*])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w*])")


def strip_italics(s: str) -> str:
    """Remove the plain-text italics markup of PG files (_word_) — markup, not text."""
    return _ITAL.sub(r"\1", s)


def html_to_text(h: str) -> str:
    h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    # page-number markers of PG/TEI HTML ("[pg 237]", <span class="pagenum">) are not text
    h = re.sub(r'(?is)<span[^>]*class="[^"]*(pagenum|tei-pb)[^"]*"[^>]*>.*?</span>', " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return _html.unescape(h)


def fold(s: str) -> str:
    """Comparison form for witnesses that differ only in diacritics and note-marker numbering or
    placement: footnote markers '[n]' and all digits removed, combining marks dropped."""
    s = re.sub(r"\d+", "", re.sub(r"\[\d+\]", " ", s))
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def spot_check(passages: list[dict], source_texts: list[str], k: int = 10, seed: int = 108,
               folded: bool = False) -> tuple[int, list[str]]:
    """Check that k random passages occur verbatim (case/punctuation/whitespace-insensitive, via
    textutil.quote_key) in the given source texts. Returns (passed, details). With folded=True both
    sides are compared in fold() form (diacritics and '[n]' markers ignored)."""
    f = fold if folded else (lambda x: x)
    keys = [quote_key(f(unicodedata.normalize("NFC", s.replace("_", "")))) for s in source_texts]
    rnd = random.Random(seed)
    pool = [p for p in passages if len(p["text"]) > 40] or passages
    picks = rnd.sample(pool, min(k, len(pool)))
    ok, details = 0, []
    for p in picks:
        q = quote_key(f(p["text"]))
        # long passages: check head, middle and tail windows (footnote markers may be relocated)
        windows = [q] if len(q) <= 300 else [q[:150], q[len(q) // 2 - 75:len(q) // 2 + 75], q[-150:]]
        hit = all(any(w in key for key in keys) for w in windows)
        ok += hit
        details.append(f"{p['ref']}: {'ok' if hit else 'NOT FOUND'}")
    return ok, details


# --- a minimal DOM for the TEI-derived PG HTML editions -----------------------------------------

_VOID = {"br", "hr", "img", "meta", "link", "input", "col", "area", "base", "wbr"}


class HNode:
    __slots__ = ("tag", "attrs", "children", "line")

    def __init__(self, tag: str, attrs: dict, line: int):
        self.tag, self.attrs, self.children, self.line = tag, attrs, [], line

    def classes(self) -> list[str]:
        return (self.attrs.get("class") or "").split()

    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, HNode):
                yield from c.iter()

    def text(self) -> str:
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class _Dom(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = HNode("#root", {}, 0)
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = HNode(tag, dict(attrs), self.getpos()[0])
        self.stack[-1].children.append(n)
        if tag not in _VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(HNode(tag, dict(attrs), self.getpos()[0]))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, d):
        self.stack[-1].children.append(d)


def parse_dom(h: str) -> HNode:
    d = _Dom()
    d.feed(h)
    d.close()
    return d.root
