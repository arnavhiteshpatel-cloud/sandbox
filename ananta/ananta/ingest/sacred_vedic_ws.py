"""English Wikisource access and parsing for `ananta.ingest.sacred_vedic`.

Access (robots.txt-compliant, as in `regional_common`): Wikimedia's robots.txt disallows `/w/`
(api.php), so pages are read as `/wiki/<Title>?action=raw` (wikitext: used only to find sub-pages)
and `/wiki/<Title>?action=render` (parsed HTML with the proofread scan pages transcluded), through
`ananta.ingest.fetch.get` with ≥3 s between requests and an extra exponential back-off when the
shared IP is rate-limited (HTTP 429). Everything is cached under raw/en.wikisource.org/.

Parsing (`ws_page`): Wikisource chrome is removed (header template, `ws-noexport`, auxiliary TOCs,
layout switches); printed-page markers (`span.pagenum`, which also carry the ProofreadPage quality
of each transcluded scan page) become `Block.page`; `<ref>` marks become footnote ids and the
reference list becomes `Page.footnotes`; `follow=` continuation marks are dropped (MediaWiki already
merged their text into the note). Müller's italic letters (his notation for cerebrals/palatals, e.g.
Na<i>k</i>iketas) are kept as plain letters.
"""
from __future__ import annotations

import re
import time

import httpx
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from .fetch import BlockedError, get
from .regional_common import ws_url
from .sacred_vedic_text import Block, Footnote, Page

LANG = "en"
MIN_INTERVAL = 3.0
SOURCE_ID = "wikisource-en"


class WSUnavailable(RuntimeError):
    pass


def ws_get(title: str, action: str | None = "render") -> str | None:
    """Fetch a Wikisource page (None if it does not exist). Retries 429/5xx with back-off."""
    url = ws_url(LANG, title, action)
    for k in range(5):
        try:
            return get(url, min_interval=MIN_INTERVAL)
        except BlockedError:
            raise
        except httpx.HTTPStatusError as ex:
            code = ex.response.status_code
            if code == 404:
                return None
            if code in (429, 500, 502, 503, 504):
                time.sleep(20 * 2 ** k)
                continue
            raise
        except RuntimeError as ex:  # fetch.get gave up after its own 429/503 retries
            if "failed to fetch" in str(ex):
                time.sleep(20 * 2 ** k)
                continue
            raise
        except httpx.HTTPError:
            time.sleep(10 * 2 ** k)
            continue
    raise WSUnavailable(f"Wikisource kept refusing {url} (rate limit)")


def page_url(title: str) -> str:
    return ws_url(LANG, title, None)


def subpages(raw: str, parent: str) -> list[str]:
    """Relative sub-page links ([[/First Prapâthaka/]]) of a contents page, in order."""
    out = []
    for target in re.findall(r"\[\[\s*(/[^\]|#]+?)\s*(?:\|[^\]]*)?\]\]", raw):
        t = parent + "/" + target.strip("/").strip()
        if t not in out:
            out.append(t)
    return out


_BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "center", "li", "ul", "ol", "dl",
          "dt", "dd", "table", "tr", "td", "th", "pre", "section", "tbody", "thead", "caption"}
_HEAD = {"h1", "h2", "h3", "h4", "h5", "h6"}
_SENT = re.compile("([PF])([^]*)")
_CHROME = ["style", "link", "meta", "script", "#ws-data", ".ws-noexport", ".dynamic_layout_overrider",
           ".wst-auxtoc", ".ws-summary", ".wst-dhr", ".mw-empty-elt", ".noprint", ".mw-editsection",
           ".ws-cover", "figure", ".wst-pagebreak", ".licenseContainer", ".wst-header",
           ".ambox", ".metadata", ".mbox-text"]   # maintenance notices ('A scan-backed, verifiable version ...')


def _centered(el: Tag) -> bool:
    # 'wst-block-center' centres a block (e.g. a whole Upaniṣad page), not its text
    cls = [c for c in el.get("class", []) if "block-center" not in c]
    style = (el.get("style") or "").replace(" ", "").lower()
    return (el.name == "center" or any("center" in c for c in cls) or "text-align:center" in style
            or str(el.get("align", "")).lower() == "center")


def prepare(html: str) -> tuple[Tag, dict[str, Footnote], dict]:
    soup = BeautifulSoup(html, "lxml")
    root = soup.select_one(".mw-parser-output") or soup.body or soup
    meta = {"page_quality": []}
    for c in root.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for pn in root.select("span.pagenum"):
        num = pn.get("data-page-number") or ""
        q = pn.get("data-page-quality")
        if q is not None and q.isdigit():
            meta["page_quality"].append(int(q))
        pn.replace_with(NavigableString(f"P{num}"))
    notes: dict[str, Footnote] = {}
    for ol in root.select("ol.references"):
        for li in ol.find_all("li", recursive=False):
            fid = li.get("id")
            txt_el = li.select_one(".reference-text") or li
            for b in txt_el.select(".mw-cite-backlink"):
                b.decompose()
            text = _text_of(txt_el)
            if fid:
                notes[fid] = Footnote(fid, li.get("data-mw-footnote-number", ""), text)
        ol.decompose()
    for sup in root.select("sup.reference, sup.mw-ref"):
        if "mw-ref-follow" in sup.get("class", []):
            sup.decompose()
            continue
        a = sup.find("a", href=True)
        frag = a["href"].split("#", 1)[1] if a and "#" in a["href"] else ""
        sup.replace_with(NavigableString(f"F{frag}"))
    for sel in _CHROME:
        for el in root.select(sel):
            el.decompose()
    for el in root.select(".reflist, .wst-smallrefs"):
        el.decompose()
    return root, notes, meta


def _text_of(el: Tag) -> str:
    out: list[str] = []
    for d in el.descendants:
        if isinstance(d, NavigableString) and not isinstance(d, Comment):
            out.append(re.sub(r"\s+", " ", str(d)))
        elif isinstance(d, Tag) and d.name == "br":
            out.append("\n")
    return _tidy("".join(out))


def _tidy(s: str) -> str:
    s = s.replace("​", "").replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _linearize(root: Tag) -> list[tuple[str, bool, str]]:
    blocks: list[tuple[str, bool, str]] = []
    buf: list[str] = []
    state = {"centered": False}

    def flush():
        text = "".join(buf)
        buf.clear()
        if _SENT.sub("", text).strip() or "P" in text:
            blocks.append(("p", state["centered"], text))

    def walk(node: Tag, centered: bool):
        for c in node.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                buf.append(re.sub(r"\s+", " ", str(c)))
                continue
            if c.name == "br":
                buf.append("\n")
            elif c.name == "hr":
                flush()
            elif c.name in _HEAD:
                flush()
                blocks.append(("h", True, _text_keep(c)))
            elif c.name in _BLOCK:
                flush()
                cc = centered or _centered(c)
                saved = state["centered"]
                state["centered"] = cc
                walk(c, cc)
                flush()
                state["centered"] = saved
            else:
                walk(c, centered)

    walk(root, False)
    flush()
    return blocks


def _text_keep(el: Tag) -> str:
    out = []
    for d in el.descendants:
        if isinstance(d, NavigableString) and not isinstance(d, Comment):
            out.append(re.sub(r"\s+", " ", str(d)))
        elif isinstance(d, Tag) and d.name == "br":
            out.append("\n")
    return "".join(out)


def blocks_from(root: Tag) -> list[Block]:
    out: list[Block] = []
    page_no = None
    pieces_all = []
    for kind, centered, raw in _linearize(root):
        # paragraphs set as <br><br>-separated runs inside one element are separate paragraphs
        parts = [raw] if kind == "h" else re.split(r"\n[ \t]*\n", raw)
        pieces_all += [(kind, centered, r) for r in parts]
    for kind, centered, raw in pieces_all:
        fnrefs: list[str] = []
        start_page = page_no
        pieces, pos = [], 0
        for m in _SENT.finditer(raw):
            pieces.append(raw[pos:m.start()])
            if m.group(1) == "P":
                if not "".join(pieces).strip():
                    start_page = m.group(2)
                page_no = m.group(2)
            else:
                fnrefs.append(m.group(2))
            pos = m.end()
        pieces.append(raw[pos:])
        text = _tidy("".join(pieces))
        if not text:
            continue
        out.append(Block("h" if kind == "h" else "p", text, centered=centered, page=start_page, fnrefs=fnrefs))
    return out


def ws_page(html: str, url: str, title: str = "") -> Page:
    root, notes, meta = prepare(html)
    return Page(url=url, title=title, blocks=blocks_from(root), footnotes=notes, meta=meta)


def plain_text(html: str) -> str:
    """Independent extraction for spot checks: all text of the rendered page (inline markup such as
    Müller's italic letters joined as printed), footnote marks removed."""
    soup = BeautifulSoup(html, "lxml")
    for t in soup.select("style, script, sup.reference, sup.mw-ref"):
        t.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    return soup.get_text("")


def poem_stanzas(html: str) -> tuple[list[tuple[int | None, list[str], list[str]]], list[str], dict[str, Footnote], dict]:
    """For poem-formatted pages (Griffith's Ṛgveda): [(verse number or None, lines, footnote ids)],
    the centered title lines before the first stanza, footnotes, meta."""
    root, notes, meta = prepare(html)
    stanzas = []
    for st in root.select("div.ws-poem-stanza"):
        vn = st.select_one(".ws-poem-versenum")
        n = None
        if vn:
            m = re.search(r"\d+", vn.get_text())
            n = int(m.group()) if m else None
            vn.decompose()
        lines, fns = [], []
        line_els = st.select(".ws-poem-line") or [st]
        for ln in line_els:
            raw = _text_keep(ln)
            fns += [m.group(2) for m in _SENT.finditer(raw) if m.group(1) == "F"]
            t = _tidy(_SENT.sub("", raw).replace("\n", " "))
            if t:
                lines.append(t)
        if lines or fns:
            stanzas.append((n, lines, fns))
    if not stanzas:
        # older pasted e-text: <div class="verse"><pre>1. BEAUTIFUL Vayu, come ...\n     Drink of them ...</pre>,
        # or (a few pages) the same text as plain paragraphs with <br> line breaks
        pres = root.select("pre")
        if pres:
            meta["format"] = "pre"
            lines_all = [ln for pre in pres for ln in pre.get_text().split("\n")]
        else:
            meta["format"] = "p"
            lines_all = [ln for b in blocks_from(root) if b.kind == "p" and not b.centered
                         for ln in b.text.split("\n")]
        cur = None
        for ln in lines_all:
            if not ln.strip():
                continue
            # '1. BEAUTIFUL Vayu', '1 YE Asvins'; irregular in the e-text: '2, Having', '1.AGNI', '2§ O'
            m = re.match(r"\s*(\d+)(\.\s+|\s+|[.,§]\s*)(\S.*)", ln)
            if m and (cur is None or not ln.startswith((" " * 3, "\t"))):   # verse 1 may be indented
                if not re.fullmatch(r"\.?\s+", m.group(2)):
                    meta.setdefault("odd_numbers", []).append(m.group(1) + m.group(2).strip())
                cur = (int(m.group(1)), [m.group(3).strip()], [])
                stanzas.append(cur)
            elif cur is not None:
                cur[1].append(ln.strip())
            else:
                cur = (None, [ln.strip()], [])
                stanzas.append(cur)
    else:
        meta["format"] = "poem"
    titles = []
    first = root.select_one("div.ws-poem")
    if first is not None:
        for el in first.find_all_previous(["p", "div", "span"]):
            if _centered(el) or (el.parent is not None and isinstance(el.parent, Tag) and _centered(el.parent)):
                t = _tidy(_SENT.sub("", el.get_text(" ")))
                if t and t not in titles and len(t) < 120:
                    titles.append(t)
        titles.reverse()
    return stanzas, titles, notes, meta
