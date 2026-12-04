"""HTML handling for classic Internet Sacred Text Archive (ISTA, sacred-texts.com) pages.

Used by `ananta.ingest.sacred_vedic`. Classic ISTA pages share a few conventions that must be
removed or turned into structure before any text is stored:

* a navigation block at the top (``Sacred Texts  Hinduism  Index  Previous  Next``, CD-shop image)
  and a ``Next: ...`` line at the bottom;
* printed-page markers, e.g. ``<font size="1" color="green"><a name="page_12">p. 12</a></font>``;
* footnote references ``<a href="#fn_3"><font size="1">1</font></a>`` and a footnote section after
  ``<h3>Footnotes</h3>`` whose entries look like
  ``<p><a name="fn_3"></a><a href="sbe01004.htm#fr_3">12:1</a> note text</p>``.

`parse_page` returns the remaining text as an ordered list of `Block`s (headings and paragraphs,
``<br>`` kept as line breaks) with the printed page and the footnote ids each block refers to, plus
the page's footnotes. Nothing is rewritten: text is only whitespace-normalised.
"""
from __future__ import annotations

import re
import unicodedata
import urllib.parse
from dataclasses import dataclass, field

import httpx
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from .fetch import cache_path, get


class Blocked(RuntimeError):
    """The site refused the request (HTTP 401/403/429/503, robots.txt, or a bot-challenge page)."""


class NotClassicPage(RuntimeError):
    """The URL returned something other than a classic ISTA text page (e.g. the 2026 web app)."""


_CHALLENGE_MARKERS = ("_cf_chl_opt", "<title>Just a moment", "cf-browser-verification")


def fetch_html(url: str) -> str:
    """Fetch through the shared polite cached fetcher; map refusals to `Blocked`."""
    try:
        html = get(url)
    except httpx.HTTPStatusError as ex:
        code = ex.response.status_code
        mitigated = ex.response.headers.get("cf-mitigated", "")
        if code in (401, 403, 429, 503):
            raise Blocked(f"{url}: HTTP {code}" + (f" (cf-mitigated: {mitigated})" if mitigated else "")) from ex
        raise
    except PermissionError as ex:  # robots.txt
        raise Blocked(str(ex)) from ex
    if any(m in html for m in _CHALLENGE_MARKERS):
        # a challenge page served with 200 must not stay in the raw cache as if it were the source
        cache_path(url).unlink(missing_ok=True)
        raise Blocked(f"{url}: bot-challenge page returned")
    if "/_app/immutable/" in html:
        raise NotClassicPage(f"{url}: not a classic ISTA page (new web app)")
    return html


# ------------------------------------------------------------------------------------------------
# small text helpers

def plain(s: str) -> str:
    """Lower-case, strip diacritics (Müller's â, ñ, s with dots ...) — for matching only."""
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


_UNITS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
          "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
          "eighteenth", "nineteenth"]
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
         "eighty": 80, "ninety": 90}
_TENS_ORD = {"twentieth": 20, "thirtieth": 30, "fortieth": 40, "fiftieth": 50, "sixtieth": 60,
             "seventieth": 70, "eightieth": 80, "ninetieth": 90, "hundredth": 100}
ORD_RE = (r"(?:(?:" + "|".join(_TENS) + r")[\s\-]+)?(?:" + "|".join(_UNITS) + r")|"
          + "|".join(_TENS_ORD))
ROMAN_RE = r"[ivxlc]+"


def ordinal_value(w: str) -> int | None:
    w = plain(w).strip()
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
    """Find (level, number) pairs in a heading such as 'SECOND ADHYÂYA. FOURTH VALLÎ.' or
    'PRASNA I, PATALA 1, KHANDA 1.' — keywords maps level name -> regex on `plain` text."""
    t = plain(text)
    found: list[tuple[int, str, int]] = []
    for level, kw in keywords.items():
        for m in re.finditer(rf"\b(?P<o>{ORD_RE})\s+(?:{kw})\b", t):
            v = ordinal_value(m.group("o"))
            if v:
                found.append((m.start(), level, v))
        for m in re.finditer(rf"\b(?:{kw})\.?\s+(?P<n>\d+|{ROMAN_RE})\b", t):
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
    kind: str                     # "h" (heading) | "p" (paragraph / text run) | "hr"
    text: str
    level: int = 0                # 1–6 for <h1>..<h6>
    centered: bool = False
    page: str | None = None       # printed page in force at the start of the block
    fnrefs: list[str] = field(default_factory=list)
    after_pagebreak: bool = False  # a printed-page marker stood between this block and the previous one
    tag: str = ""

    @property
    def headingish(self) -> bool:
        if self.kind == "h":
            return True
        t = self.text.strip()
        if not t or len(t) > 160 or "\n" in t.strip():
            return False
        letters = [c for c in t if c.isalpha()]
        upper = letters and sum(c.isupper() for c in letters) / len(letters) > 0.85
        return bool(self.centered and (upper or len(t) < 90)) or bool(upper and len(t) < 90 and len(letters) > 3)


@dataclass
class Page:
    url: str
    title: str
    blocks: list[Block]
    footnotes: dict[str, Footnote]


@dataclass
class TocEntry:
    depth: int
    text: str
    url: str


_PAGE_TXT = re.compile(r"^\s*\[?\s*p(?:age)?\.?\s*([0-9]+[a-z]?|[ivxlcdm]+)\s*\]?\s*$", re.I)
_SENT = re.compile("([PF])([^]*)")
NAV_WORDS = {"sacred texts", "hinduism", "index", "previous", "next", "contents", "start reading",
             "page index", "buy this book", "buy this book at amazon.com", "sacred-texts", "home",
             "ista", "search", "cd-rom", "buy the cd-rom", "faq", "contact", "top", "back"}
_NAV_LINE = re.compile(r"^\s*(next|previous)\s*:", re.I)
_INLINE_WRAP = {"font", "span", "small", "sup", "sub", "b", "i", "em", "strong", "big", "a", "u", "tt"}
_BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "center", "li", "ul", "ol",
          "dl", "dt", "dd", "table", "tr", "td", "th", "pre", "body", "html", "form", "section",
          "address", "caption", "tbody", "thead", "article", "main", "header", "footer"}
_HEAD = {"h1", "h2", "h3", "h4", "h5", "h6"}


def _attached(el: Tag, root: Tag) -> bool:
    p = el
    while p is not None:
        if p is root:
            return True
        p = p.parent
    return False


def _outermost_same_text(el: Tag, txt: str) -> Tag:
    top = el
    while (top.parent is not None and isinstance(top.parent, Tag) and top.parent.name in _INLINE_WRAP
           and top.parent.get_text("", strip=True) == txt):
        top = top.parent
    return top


def _is_nav_container(el: Tag) -> bool:
    links = el.find_all("a")
    if not links:
        return False
    navish = sum(1 for a in links if plain(a.get_text(" ", strip=True)) in NAV_WORDS or a.find("img"))
    other = el.get_text(" ", strip=True)
    for a in links:
        other = other.replace(a.get_text(" ", strip=True), "")
    return navish >= 2 and len(other.strip("  |·-")) < 40


def strip_navigation(body: Tag) -> None:
    for t in body.find_all(["script", "style", "noscript", "iframe", "form"]):
        t.decompose()
    for c in body.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for el in list(body.find_all(["center", "div", "p", "table", "td", "font", "span"])):
        if _attached(el, body) and _is_nav_container(el):
            el.decompose()
    for el in list(body.find_all(["center", "div", "p", "font", "span"])):
        if _attached(el, body) and _NAV_LINE.match(el.get_text(" ", strip=True)) and len(el.get_text()) < 300:
            el.decompose()
    for a in list(body.find_all("a")):
        if _attached(a, body) and a.find("img"):
            a.decompose()
    for img in list(body.find_all("img")):
        img.decompose()
    for el in list(body.find_all(["p", "center", "div", "font"])):
        if _attached(el, body) and re.search(r"buy this book|buy the cd", el.get_text(" ", strip=True), re.I) \
                and len(el.get_text(" ", strip=True)) < 120:
            el.decompose()


def _extract_footnotes(body: Tag) -> dict[str, Footnote]:
    notes: dict[str, Footnote] = {}
    head = None
    for el in body.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "b", "center", "font"]):
        if el.get_text(" ", strip=True).lower().rstrip(":") == "footnotes":
            head = el
            break
    if head is None:
        return notes
    # climb to the child of a container that holds the following footnote paragraphs
    anchor = head
    while anchor.parent is not None and anchor.next_sibling is None and anchor.parent is not body:
        anchor = anchor.parent
    sibs = []
    nxt = anchor.next_sibling
    while nxt is not None:
        sibs.append(nxt)
        nxt = nxt.next_sibling
    for s in sibs:
        if not isinstance(s, Tag):
            continue
        name_as = s.find_all("a", attrs={"name": True})
        if s.name == "a" and s.get("name"):
            name_as = [s] + name_as
        fid = next((a["name"] for a in name_as if str(a["name"]).startswith("fn")), None)
        back = s.find("a", href=re.compile(r"#fr"))
        label = back.get_text(" ", strip=True) if back else ""
        if back:
            back.decompose()
        text = _linear_text(s).strip()
        if fid is None:
            if notes and text:  # continuation paragraph of the previous note
                last = list(notes.values())[-1]
                last.text += "\n\n" + text
            continue
        if text or label:
            notes[fid] = Footnote(fid, label, text)
    prev = anchor.previous_sibling
    while prev is not None and isinstance(prev, NavigableString) and not prev.strip():
        prev = prev.previous_sibling
    for s in sibs:
        s.extract()
    anchor.decompose()
    if isinstance(prev, Tag) and prev.name == "hr":
        prev.decompose()
    return notes


def _mark_pages_and_fnrefs(body: Tag) -> None:
    # empty <a name="page_12"></a>
    for a in list(body.find_all("a", attrs={"name": re.compile(r"^page_?\w+$", re.I)})):
        if not _attached(a, body):
            continue
        txt = a.get_text("", strip=True)
        m = _PAGE_TXT.match(txt) if txt else None
        num = m.group(1) if m else re.sub(r"^page_?", "", a["name"], flags=re.I)
        top = _outermost_same_text(a, txt) if txt else a
        top.replace_with(NavigableString(f"P{num}"))
    for el in list(body.find_all(["font", "span", "small", "a", "sup"])):
        if not _attached(el, body):
            continue
        txt = el.get_text("", strip=True)
        m = _PAGE_TXT.match(txt) if txt else None
        if m and not (el.name == "a" and el.get("href")):
            top = _outermost_same_text(el, txt)
            top.replace_with(NavigableString(f"P{m.group(1)}"))
    for a in list(body.find_all("a", href=True)):
        if not _attached(a, body):
            continue
        frag = urllib.parse.urlsplit(a["href"]).fragment
        if frag.startswith("fn"):
            txt = a.get_text("", strip=True)
            top = _outermost_same_text(a, txt) if txt else a
            top.replace_with(NavigableString(f"F{frag}"))


def _linear_text(el: Tag) -> str:
    out: list[str] = []

    def walk(n):
        for c in n.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                out.append(re.sub(r"\s+", " ", str(c)))
            elif c.name == "br":
                out.append("\n")
            elif c.name in _BLOCK:
                out.append("\n")
                walk(c)
                out.append("\n")
            else:
                walk(c)
    walk(el)
    return "\n".join(line.strip() for line in "".join(out).split("\n")).strip("\n")


def _linearize(body: Tag) -> list[tuple[str, int, bool, str, str]]:
    """-> list of (kind, level, centered, tag, raw_text_with_sentinels)."""
    blocks: list[tuple[str, int, bool, str, str]] = []
    buf: list[str] = []
    cur = {"centered": False, "tag": ""}

    def flush():
        text = "".join(buf)
        buf.clear()
        if text.strip():
            blocks.append(("p", 0, cur["centered"], cur["tag"], text))

    def walk(node: Tag, centered: bool):
        for c in node.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                buf.append(re.sub(r"\s+", " ", str(c)))
                continue
            name = c.name
            if name == "br":
                buf.append("\n")
            elif name == "hr":
                flush()
                blocks.append(("hr", 0, False, "hr", ""))
            elif name in _HEAD:
                flush()
                t = _linear_text_keep(c)
                if t.strip():
                    blocks.append(("h", int(name[1]), centered or c.get("align", "").lower() == "center", name, t))
            elif name in _BLOCK:
                flush()
                c_centered = centered or name == "center" or str(c.get("align", "")).lower() == "center"
                saved = dict(cur)
                cur["centered"], cur["tag"] = c_centered, name
                walk(c, c_centered)
                flush()
                cur.update(saved)
            else:
                walk(c, centered)

    walk(body, False)
    flush()
    return blocks


def _linear_text_keep(el: Tag) -> str:
    out: list[str] = []
    for d in el.descendants:
        if isinstance(d, NavigableString) and not isinstance(d, Comment):
            out.append(re.sub(r"\s+", " ", str(d)))
        elif isinstance(d, Tag) and d.name == "br":
            out.append("\n")
    return "".join(out)


def _clean_lines(s: str) -> str:
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in s.split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    out = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", out)


def parse_page(html: str, url: str) -> Page:
    soup = BeautifulSoup(html, "lxml")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    body = soup.body or soup
    strip_navigation(body)
    footnotes = _extract_footnotes(body)
    _mark_pages_and_fnrefs(body)
    blocks: list[Block] = []
    page_no: str | None = None
    pending_break = False
    for kind, level, centered, tag, raw in _linearize(body):
        if kind == "hr":
            blocks.append(Block("hr", "", tag="hr", page=page_no))
            continue
        start_page = page_no
        fnrefs: list[str] = []
        first_content = None
        pieces: list[str] = []
        pos = 0
        for m in _SENT.finditer(raw):
            pieces.append(raw[pos:m.start()])
            if m.group(1) == "P":
                if first_content is None and not "".join(pieces).strip():
                    start_page = m.group(2)
                page_no = m.group(2)
            else:
                fnrefs.append(m.group(2))
            pos = m.end()
        pieces.append(raw[pos:])
        text = _clean_lines("".join(pieces))
        if not text:
            pending_break = pending_break or "P" in raw
            continue
        blocks.append(Block(kind, text, level=level, centered=centered, page=start_page, fnrefs=fnrefs,
                            after_pagebreak=pending_break or raw.lstrip().startswith("P"), tag=tag))
        pending_break = False
    return Page(url=url, title=title, blocks=blocks, footnotes=footnotes)


def parse_index(html: str, url: str) -> list[TocEntry]:
    """Links of a book's index page in reading order, with their nesting depth.
    Navigation, images, off-site links and links outside the book's directory are dropped."""
    soup = BeautifulSoup(html, "lxml")
    body = soup.body or soup
    strip_navigation(body)
    base = urllib.parse.urlsplit(url)
    base_dir = base.path.rsplit("/", 1)[0] + "/"
    out: list[TocEntry] = []
    seen: set[str] = set()
    for a in body.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("mailto:", "javascript:")):
            continue
        absu = urllib.parse.urljoin(url, href)
        u = urllib.parse.urlsplit(absu)
        if u.netloc != base.netloc or not u.path.startswith(base_dir):
            continue
        clean = urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, "", ""))
        if clean == urllib.parse.urlunsplit((base.scheme, base.netloc, base.path, "", "")):
            continue
        if not re.search(r"\.html?$", u.path):
            continue
        text = a.get_text(" ", strip=True)
        if not text or plain(text) in NAV_WORDS:
            continue
        if clean in seen:
            continue
        seen.add(clean)
        depth = sum(1 for p in a.parents if isinstance(p, Tag) and p.name in ("blockquote", "ul", "ol", "dl"))
        out.append(TocEntry(depth=depth, text=text, url=clean))
    return out


def page_plain_text(html: str) -> str:
    """Independent, simple text extraction of a raw page, used only for spot checks."""
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style"]):
        t.decompose()
    return soup.get_text(" ")


def index_metadata(html: str) -> dict:
    """Year in square brackets and 'translated by ...' from a book's index/title page."""
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(" ", strip=True)
    meta: dict = {}
    m = re.search(r"\[(1[5-9]\d\d)(?:\s*[-–,]\s*(?:1[5-9])?\d\d)?\]", text)
    if m:
        meta["year"] = m.group(1)
        meta["year_text"] = m.group(0)
    m = re.search(r"(?:translated|tr\.|rendered)\s+(?:into English\s+)?by\s+([^\[\]\n]{3,120}?)(?:\s*\[|\s{2,}|$)",
                  text, re.I)
    if m:
        meta["translator_text"] = m.group(1).strip()
    return meta
