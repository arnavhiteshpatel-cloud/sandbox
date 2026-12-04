"""GRETIL TEI parsing and passage segmentation (used by ananta.ingest.gretil).

GRETIL (Göttingen Register of Electronic Texts in Indian Languages) converted its whole Sanskrit
corpus to TEI-XML in 2020 ("mass conversion" by M. Mehner).  Every file has the same shape:

* ``teiHeader`` — title, author, respStmts (data entry, contribution, conversion), an
  ``availability`` statement + ``licence`` element, and ``notesStmt/note[@type=legacyheader]``
  which preserves the header of the pre-2020 plain-text/HTML file verbatim (printed edition,
  input by, revision notes, "STRUCTURE OF REFERENCES", ...).
* ``text/body`` — the e-text with light markup: ``p``, ``lg``/``l``, ``head``, ``trailer``,
  ``div``, ``lb``, ``note``, ``choice``(``orig``/``reg``), ``hi rend="bold"`` (often the mūla in
  commented texts), ``seg``, ``milestone``.  Citation markers of the legacy files are kept inline
  as plain text, e.g. ``... sviddhanam || IsUp_1 ||`` or ``... // BBs_1,1.2 //``.

This module turns a body into a flat list of *blocks* of *lines* and then cuts the line stream into
passages at those reference markers.  It never rewrites the Sanskrit: the only change to a line is
removing GRETIL's reference token (kept in ``extra.source_anchor``) and the doubled daṇḍa it leaves.
"""
from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Callable

TEI_NS = "{http://www.tei-c.org/ns/1.0}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"


def _local(tag) -> str:
    return tag.split("}", 1)[1] if isinstance(tag, str) and "}" in tag else (tag if isinstance(tag, str) else "")


def _norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


# ----------------------------------------------------------------------------------------------
# header
# ----------------------------------------------------------------------------------------------

def _text_with_lb(el) -> str:
    """itertext() but <lb/> becomes a newline (for the legacy header note).  When the note uses
    <lb/>, the source newlines that precede each <lb/> are ignored (they would double every line)."""
    out: list[str] = []
    has_lb = el.find(f".//{TEI_NS}lb") is not None

    def put(s):
        out.append(s.replace("\n", " ") if has_lb else s)

    def walk(e):
        if _local(e.tag) == "lb":
            out.append("\n")
        if e.text:
            put(e.text)
        for c in e:
            walk(c)
            if c.tail:
                put(c.tail)

    walk(el)
    s = "".join(out)
    lines = [ln.strip() for ln in s.split("\n")]
    # drop leading/trailing empties, collapse runs of empties
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return unicodedata.normalize("NFC", txt)


def parse_header(root) -> dict:
    h = root.find(f"{TEI_NS}teiHeader")
    fd = h.find(f"{TEI_NS}fileDesc")
    ts = fd.find(f"{TEI_NS}titleStmt")
    title = _norm_ws("".join(ts.find(f"{TEI_NS}title").itertext())) if ts.find(f"{TEI_NS}title") is not None else ""
    author_el = ts.find(f"{TEI_NS}author")
    author = _norm_ws("".join(author_el.itertext())) if author_el is not None else ""
    resp = []
    for rs in ts.findall(f"{TEI_NS}respStmt"):
        r = rs.find(f"{TEI_NS}resp")
        n = rs.find(f"{TEI_NS}name")
        resp.append((_norm_ws("".join(r.itertext())) if r is not None else "",
                     _norm_ws("".join(n.itertext())) if n is not None else ""))
    ps = fd.find(f"{TEI_NS}publicationStmt")
    publisher = avail = licence = licence_url = date = ""
    if ps is not None:
        pub = ps.find(f"{TEI_NS}publisher")
        publisher = _norm_ws("".join(pub.itertext())) if pub is not None else ""
        av = ps.find(f"{TEI_NS}availability")
        if av is not None:
            avail = " ".join(_norm_ws("".join(p.itertext())) for p in av.findall(f"{TEI_NS}p"))
            lic = av.find(f"{TEI_NS}licence")
            if lic is not None:
                licence = _norm_ws("".join(lic.itertext()))
                licence_url = lic.get("target", "")
        d = ps.find(f"{TEI_NS}date")
        if d is not None:
            date = d.get("when-iso", "") or _norm_ws("".join(d.itertext()))
    legacy = ""
    notes = []
    ns = fd.find(f"{TEI_NS}notesStmt")
    if ns is not None:
        for n in ns.findall(f"{TEI_NS}note"):
            if n.get("type") == "legacyheader":
                legacy = _text_with_lb(n)
            else:
                notes.append(_norm_ws("".join(n.itertext())))
    bibl = ""
    sd = fd.find(f"{TEI_NS}sourceDesc")
    if sd is not None:
        bibl = _norm_ws(" ".join(sd.itertext()))
    return {"title": unicodedata.normalize("NFC", title), "author": unicodedata.normalize("NFC", author),
            "resp": resp, "publisher": publisher,
            "availability": unicodedata.normalize("NFC", avail), "licence": licence, "licence_url": licence_url,
            "date": date, "legacy_header": legacy, "header_notes": notes,
            "source_bibl": unicodedata.normalize("NFC", bibl)}


# ----------------------------------------------------------------------------------------------
# body -> blocks of lines
# ----------------------------------------------------------------------------------------------

@dataclass
class Line:
    text: str
    bold: bool = False
    block: int = 0          # index of the block this line belongs to
    tag: str = ""           # tag of the block (p, lg, l, head, trailer, ...)
    xmlid: str | None = None


@dataclass
class Block:
    tag: str
    lines: list[Line]
    notes: list[str] = field(default_factory=list)
    xmlid: str | None = None
    target: str | None = None      # for <note type="commentary" target="#...">
    corresp: str | None = None     # @corresp of an <lg> (parallel numbering, e.g. Rājataraṅgiṇī)


_BREAKING = {"l", "lb", "lg", "p", "head", "trailer", "div", "ab", "item", "list", "sp", "speaker", "label"}
_BLOCK_TAGS = {"p", "lg", "l", "head", "trailer", "ab", "list", "sp", "quote", "cit", "q", "seg", "hi", "byline",
               "closer", "opener", "table", "note"}


class _LineBuilder:
    def __init__(self):
        self.lines: list[Line] = []
        self.cur: list[tuple[str, bool]] = []
        self.cur_id: str | None = None
        self.notes: list[str] = []

    def add(self, s: str, bold: bool):
        if not s:
            return
        parts = s.split("\n")
        for i, part in enumerate(parts):
            if i:
                self.brk()
            if part:
                self.cur.append((part, bold))

    def brk(self):
        if self.cur:
            txt = "".join(t for t, _ in self.cur)
            txt = re.sub(r"[ \t ]+", " ", txt).strip()
            if txt:
                nb = sum(len(t.strip()) for t, b in self.cur if b)
                na = sum(len(t.strip()) for t, b in self.cur)
                self.lines.append(Line(text=unicodedata.normalize("NFC", txt), bold=na > 0 and nb >= 0.6 * na,
                                       xmlid=self.cur_id))
        self.cur = []
        self.cur_id = None


def _walk(el, lb: _LineBuilder, bold: bool):
    tag = _local(el.tag)
    rend = el.get("rend", "") or ""
    b = bold or ("bold" in rend)
    if tag == "note":
        lb.notes.append(unicodedata.normalize("NFC", _norm_ws("".join(el.itertext()))))
        return  # tail handled by caller
    if tag == "choice":
        pick = None
        for pref in ("reg", "corr", "expan", "orig", "sic", "abbr"):
            pick = el.find(f"{TEI_NS}{pref}")
            if pick is not None:
                break
        if pick is not None:
            if pick.text:
                lb.add(pick.text, b)
            for c in pick:
                _walk(c, lb, b)
                if c.tail:
                    lb.add(c.tail, b)
        return
    if tag == "ref":
        # an encoder's cross-reference to a quoted source, e.g. <cit><q>..</q> <ref>(BĀU 4,3.32)</ref></cit>
        lb.notes.append("source of quotation: " + unicodedata.normalize("NFC", _norm_ws("".join(el.itertext()))))
        return
    if tag == "orig":
        # a free-standing <orig> holds characters of the contributed file that are NOT part of GRETIL's
        # normalized IAST text (accents, original punctuation, line-end hyphens): skip, as GRETIL's own
        # plain transformation does
        return
    if tag in ("milestone", "pb", "gap", "anchor", "ptr"):
        return
    if tag == "lb":
        lb.brk()
        return
    breaking = tag in _BREAKING
    if breaking:
        lb.brk()
        if el.get(XML_ID):
            lb.cur_id = el.get(XML_ID)
    if el.text:
        lb.add(el.text, b)
    for c in el:
        _walk(c, lb, b)
        if c.tail:
            lb.add(c.tail, b)
    if breaking:
        if el.get(XML_ID) and lb.cur_id is None and lb.cur:
            lb.cur_id = el.get(XML_ID)
        lb.brk()


def body_blocks(root) -> list[Block]:
    body = root.find(f"{TEI_NS}text/{TEI_NS}body")
    blocks: list[Block] = []

    def visit(el):
        for c in el:
            tag = _local(c.tag)
            if tag in ("div", "body", "front", "back", "group", "text"):
                visit(c)
                continue
            if tag in ("milestone", "pb"):
                continue
            lb = _LineBuilder()
            if tag == "note" and c.get("type") == "commentary":
                # TEI-structured commentary (Taittirīya file): its paragraphs are text, not notes
                for cc in c:
                    _walk(cc, lb, False)
                    lb.brk()
                blocks.append(Block(tag="commnote", lines=lb.lines, notes=lb.notes, xmlid=c.get(XML_ID),
                                    target=c.get("target")))
                continue
            _walk(c, lb, False)
            lb.brk()
            if tag == "note" and not lb.lines:
                # a free-standing note: keep as its own block of kind note
                blocks.append(Block(tag="note", lines=[Line(text=n) for n in lb.notes if n], notes=[]))
                continue
            if lb.lines or lb.notes:
                blk = Block(tag=tag, lines=lb.lines, notes=lb.notes, xmlid=c.get(XML_ID), corresp=c.get("corresp"))
                blocks.append(blk)
            # text directly inside a div (tail of a child) is rare; keep it as a p block
            if c.tail and c.tail.strip():
                t = _norm_ws(c.tail)
                blocks.append(Block(tag="p", lines=[Line(text=unicodedata.normalize("NFC", t))]))

    if body is not None:
        if body.text and body.text.strip():
            blocks.append(Block(tag="p", lines=[Line(text=_norm_ws(body.text))]))
        visit(body)
    for i, b in enumerate(blocks):
        for ln in b.lines:
            ln.block = i
            ln.tag = b.tag
    return blocks


def parse(xml_text: str) -> tuple[dict, list[Block]]:
    root = ET.fromstring(xml_text.encode("utf-8"))
    hdr = parse_header(root)
    body = root.find(f"{TEI_NS}text")
    if body is not None:
        n_orig = sum(1 for _ in body.iter(f"{TEI_NS}orig"))
        n_in_choice = sum(1 for ch in body.iter(f"{TEI_NS}choice") for _ in ch.findall(f"{TEI_NS}orig"))
        hdr["orig_dropped"] = n_orig - n_in_choice
    return hdr, body_blocks(root)


# ----------------------------------------------------------------------------------------------
# reference markers
# ----------------------------------------------------------------------------------------------

_DANDA = r"(?:\|\||//|\||/)"


def marker_regex(prefixes: list[str]) -> re.Pattern:
    """Regex matching GRETIL reference tokens such as 'IsUp_1', 'BBs_4,3.11', 'KaU_1.1/1,1.1',
    'SamUpad_I,1.1', 'AP_12.3ab', 'AP_221ā.001ab' (an inserted chapter in the Agni e-text) for the given
    prefixes (longest first)."""
    alts = "|".join(re.escape(p) for p in sorted(prefixes, key=len, reverse=True))
    return re.compile(r"(?<![A-Za-z0-9])(?P<id>(?P<pre>" + alts + r")_(?P<num>\*?(?:[0-9IVX](?:[0-9A-Za-z.,:\-]|/(?=[0-9IVX])|(?<=[0-9])ā)*[0-9A-Za-z]|[0-9IVX])\*?))")


@dataclass
class Mark:
    prefix: str
    num: str          # raw number part, e.g. '1,1.2', '12.3ab'
    raw: str          # raw token, e.g. 'BBs_1,1.2'


def find_marks(line: str, rx: re.Pattern) -> list[tuple[int, int, Mark]]:
    out = []
    for m in rx.finditer(line):
        num = m.group("num").rstrip("/|.,-")
        out.append((m.start(), m.end(), Mark(prefix=m.group("pre"), num=num, raw=f"{m.group('pre')}_{num}")))
    return out


_TAIL_PUNCT = re.compile(r"^[\s|/=;,.:\-]*$")
_LEAD_DANDA = re.compile(r"(\|\||//|\||/)")


def strip_marks(line: str, spans: list[tuple[int, int]]) -> str:
    """Remove reference tokens from a line, keeping the daṇḍa punctuation of the text.

    '... sviddhanam || IsUp_1 ||'  -> '... sviddhanam ||'
    '... vadasva me // Dg_1.1 = DbhP_7,31.1 //' -> '... vadasva me //'
    '... yataḥ | BBs_1,1.2 |' -> '... yataḥ |'
    """
    if not spans:
        return line
    spans = sorted(spans)
    pieces, last = [], 0
    for a, b in spans:
        pieces.append(line[last:a])
        pieces.append("\x00")
        last = b
    pieces.append(line[last:])
    s = "".join(pieces)
    # everything from the first marker to the end that is only punctuation collapses into one daṇḍa group
    first = s.find("\x00")
    head, tail = s[:first], s[first:].replace("\x00", " ")
    if _TAIL_PUNCT.match(tail):
        head_r = head.rstrip()
        m_head = re.search(r"(\|\||//|\||/)\s*$", head_r)
        if m_head:
            return head_r
        m = _LEAD_DANDA.search(tail)
        return (head_r + (" " + m.group(1) if m else "")).strip()
    # marker in the middle of a line: drop the token (and an '=' joining two tokens)
    s = s.replace("\x00 = \x00", "\x00").replace("\x00", "")
    s = re.sub(r"(\|\||//)\s*(\|\||//)", r"\1", s)
    s = re.sub(r"(?<![|/])\|\s+\|(?![|/])", "|", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def split_after_marks(line: Line, rx: re.Pattern) -> list[tuple[Line, list[Mark]]]:
    """Split a line after every reference token that is followed by more text (prose files that put
    several numbered units on one physical line).  Returns [(line_piece, marks_in_piece)]."""
    ms = find_marks(line.text, rx)
    if not ms:
        return [(line, [])]
    out = []
    start = 0
    i = 0
    text = line.text
    while i < len(ms):
        a, b, mk = ms[i]
        group = [ms[i]]
        # tokens joined by '=' belong together (e.g. 'Dg_1.1 = DbhP_7,31.1')
        while i + 1 < len(ms) and re.fullmatch(r"\s*=\s*", text[group[-1][1]:ms[i + 1][0]]):
            i += 1
            group.append(ms[i])
        end = group[-1][1]
        m = re.match(r"\s*(\|\||//|\||/)?", text[end:])
        end2 = end + (m.end() if m else 0)
        piece = text[start:end2]
        rest = text[end2:]
        if rest.strip() and not _TAIL_PUNCT.match(rest):
            out.append((Line(piece.strip(), line.bold, line.block, line.tag, line.xmlid),
                        [(g[0] - start, g[1] - start, g[2]) for g in group]))
            start = end2
        else:
            out.append((Line(text[start:].strip(), line.bold, line.block, line.tag, line.xmlid),
                        [(g[0] - start, g[1] - start, g[2]) for g in group] +
                        [(x[0] - start, x[1] - start, x[2]) for x in ms[i + 1:]]))
            start = len(text)
            break
        i += 1
    if start < len(text) and text[start:].strip():
        out.append((Line(text[start:].strip(), line.bold, line.block, line.tag, line.xmlid), []))
    return out


# bare verse numbers: '// 12 //', '||12||', '|| 14* ||', '॥ १२ ॥'
BARE_RX = re.compile(r"(?P<open>\|\||//|\|)\s*(?P<num>\d+(?:\.\d+){0,2}[a-z*]?)\s*(?P<close>\|\||//|\|)"
                     r"(?:\s*\((?P<alt>\d+)\))?\s*$")


# ----------------------------------------------------------------------------------------------
# classification of unnumbered material
# ----------------------------------------------------------------------------------------------

_SPEAKER = re.compile(r"^(?=.{4,64}$)[\wāīūṛṝḷṅñṭḍṇśṣṃḥ'\-\s]{1,60}?(?:\suvāca|ovāca|āvūcatuḥ|\sūcuḥ|\sūcatuḥ|"
                      r"\sprāha|\sabravīt)\s*[|/:\-–—]*\s*$")
_COLOPHON = re.compile(r"(?:^|\s)(?:iti|ity|ityārṣe|ity ārṣe|itī)\b|\b(?:adhyāyaḥ|sargaḥ|samāptaḥ|samāptam|samāptā|"
                       r"paṭalaḥ|prakaraṇam|daśakaḥ|skandhaḥ|khaṇḍaḥ|vallī|praśnaḥ|ullāsaḥ|parvaṇi)\b")


def is_speaker(s: str) -> bool:
    return bool(_SPEAKER.match(s.strip()))


def classify_loose(lines: list[Line]) -> str:
    """Kind of an unnumbered run of lines: heading | colophon | prose."""
    txt = " ".join(ln.text for ln in lines).strip()
    tag = lines[0].tag if lines else ""
    if tag == "trailer":
        return "colophon"
    if tag == "head":
        return "heading"
    if _COLOPHON.search(txt) and (txt.startswith(("iti", "ity", "|| iti", "// iti", "atha ")) or len(txt) < 200):
        if txt.startswith("atha "):
            return "heading"
        return "colophon"
    if len(txt) < 60 and not re.search(r"[|/]\s*$", txt):
        return "heading"
    return "prose"
