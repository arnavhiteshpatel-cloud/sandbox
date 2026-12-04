"""GRETIL — Göttingen Register of Electronic Texts in Indian Languages (SUB Göttingen)
https://gretil.sub.uni-goettingen.de/gretil.html

Ingests Sanskrit texts that the Digital Corpus of Sanskrit ingest (`ananta.ingest.dcs`) does not
cover: Upaniṣads (Īśā, Praśna, Māṇḍūkya + Gauḍapāda's Āgamaśāstra, Kaivalya, ...), Śaṅkara's
bhāṣyas, Brahmasūtra and Vedānta prakaraṇas, Rāmānuja / Yāmuna / Madhva, purāṇas DCS lacks,
stotras, Mīmāṃsā / Sāṃkhya sūtras, Pratyabhijñā and Trika works, Pāñcarātra saṃhitās, ...

Source format: GRETIL's 2020 TEI-XML corpus (``gretil/corpustei/sa_*.xml``); see
`ananta.ingest.gretil_tei` for the parsing.  Each TEI header carries GRETIL's licence statement,
which is copied verbatim per file into ``Edition.license``; the legacy (pre-2020) file header —
printed edition, input by, revision notes, structure of references — is kept in ``Edition.notes``.

Segmentation modes (per text, see TEXTS):
  marked     — GRETIL reference tokens ('BBs_1,1.2', 'IsUp_1', 'AP_12.3ab' ...) end each verse;
               half-verse tokens (a/b/ab/cd...) are joined into one verse passage.
  xmlid      — the reference is the xml:id of the <lg> (Nārāyaṇīyam).
  bare       — plain verse numbers ('// 12 //', '||12||'); chapters (if any) are counted at resets.
  commented  — mūla + commentary in one file: mūla verses become the original edition, the
               text following mūla N (up to mūla N+1) becomes commentary passage N.
  prose      — no reliable numbering: one passage per paragraph, refs 'p<n>' (never invented).

Unnumbered material between verses is kept as kind heading / colophon / prose with refs
'<previous ref>.h<k>' / '.c<k>' / '.p<k>' ('0.*' before the first verse).  GRETIL's own
title line at the top of the body (an editorial English/IAST label) is moved to the notes.

Validation (`validate`): verse counts against expectations; 10 random passages per edition are
checked against GRETIL's independently generated plain-text transformation (case-folded,
whitespace-free substring test); a boilerplate scan makes sure no header/licence text became a
passage.  Results are written into ``validated``/``validation_notes`` and logs/gretil_report.json.
"""
from __future__ import annotations

import json
import random
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir, logs_dir
from . import gretil_tei as T
from .fetch import get

SOURCE_ID = "gretil"
BASE = "https://gretil.sub.uni-goettingen.de/"
INDEX_URL = BASE + "gretil.html"
TEI_URL = BASE + "gretil/corpustei/{}.xml"
TXT_URL = BASE + "gretil/corpustei/transformations/plaintext/{}.txt"
INGESTER = "ananta.ingest.gretil"

# GRETIL's general statements (verified 2026-12-04):
#  * gretil.html (last update 10.09.2020) contains no licence statement of its own; licensing is
#    stated per file in the TEI header <availability>.
#  * every TEI file inspected for this ingest carries the same availability text and
#    <licence target="https://creativecommons.org/licenses/by-nc-sa/4.0/">; it is copied per file.
#  * legacy (pre-2020) HTML files, e.g. the Mahābhārata, instead say
#    "THIS GRETIL TEXT FILE IS FOR REFERENCE PURPOSES ONLY! COPYRIGHT AND TERMS OF USAGE AS FOR SOURCE FILE."
#  * robots.txt: none (HTTP 404) — no crawl restrictions published.
LEGACY_TERMS = "THIS GRETIL TEXT FILE IS FOR REFERENCE PURPOSES ONLY! COPYRIGHT AND TERMS OF USAGE AS FOR SOURCE FILE."

_EDITION_KW = re.compile(
    r"(?i)(based on|\bed\.|edition|edited|\beds?\b|text of|checked against|reprint|publ|\bvol\.|series|bibliotheca|"
    r"poona|pune|bombay|mumbai|delhi|calcutta|kolkata|varanasi|benares|madras|chennai|mysore|tokyo|leipzig|london|"
    r"wiesbaden|trivandrum|adyar|gorakhpur|ānandāśrama|anandasrama|nirnaya|nirṇaya|venkatesvara|veṅkaṭeśvara|"
    r"chowkhamba|motilal|srinagar|kashmir series|ksts|vrindaban|vṛndāvana|tirupati|kumbakonam|baroda|"
    r"\b1[89]\d\d\b|\b20[0-2]\d\b)")


# ==============================================================================================
# text configuration
# ==============================================================================================

def dotted(num: str) -> str:
    """'4,3.11' -> '4.3.11'; '1:2' -> '1.2'; strips a trailing pāda letter group handled elsewhere."""
    s = re.sub(r"[,:]", ".", num)
    s = re.sub(r"\.+", ".", s).strip(".")
    return s


_PADA = re.compile(r"^(?P<base>.*(?:\d|Mang))_?(?P<pada>[a-h]{1,2}|[a-h]-[a-h])$")


@dataclass
class Stream:
    """One mūla (+ commentary) stream inside a commented file."""
    prefixes: list[str]
    comm_prefixes: list[str]
    work: str
    title: str
    edition_id: str | None = None
    comm_title: str = ""
    comm_author: str | None = None
    comm_edition_id: str | None = None
    emit_mula: bool = True
    ref: Callable[[str], str] = dotted
    ref_system: str = ""
    expect: int | None = None
    author: str | None = None
    mula_bold: bool = False
    expect_note: str = ""


@dataclass
class Text:
    key: str                     # GRETIL TEI file name without .xml
    work: str                    # work id
    title: str                   # title of the work (IAST)
    mode: str = "marked"         # marked | xmlid | bare | commented | prose
    prefixes: list[str] = field(default_factory=list)       # mūla reference prefixes
    strip_prefixes: list[str] = field(default_factory=list)  # other tokens to remove from the text
    alt_prefixes: dict = field(default_factory=dict)        # prefix -> alt_refs key
    ref: Callable[[str], str] = dotted
    ref_system: str = ""
    author: str | None = None
    kind: str = "original"
    commentary_on: str | None = None
    edition_id: str | None = None   # default "<work>.sa.gretil"
    expect: int | None = None       # expected number of verse/sūtra passages
    expect_note: str = ""
    tradition: str = ""
    category: str = ""
    retrieval: str = "conversation"
    notes: str = ""
    edition_note: str = ""          # printed edition, when the legacy header is not explicit
    completeness: str = "complete"
    attribution_extra: str = ""
    # commented mode
    comm_prefixes: list[str] = field(default_factory=list)
    comm_work: str | None = None    # work id of the commentary (for its title/notes)
    comm_title: str = ""
    comm_author: str | None = None
    comm_edition_id: str | None = None
    comm_alt: Callable[[str], dict] | None = None
    mula_bold: bool = False         # mūla lines are bold in commented files
    emit_mula: bool = True          # write the mūla edition (False when DCS already has it and refs agree)
    # bare mode
    bare_levels: int = 1            # 1: 'n'; 2: '<chapter>.n' with chapter counted at resets
    bare_chapter_start: int = 1
    bare_danda_lines: bool = False
    ref_fix: dict = field(default_factory=dict)   # {"8~2": "86"}: obvious marker typos (documented in notes)
    passage_kind: str = "verse"
    prose_refs: str | None = None      # regex on refs whose numbered units are prose        # kind for numbered units (prose works with numbered paragraphs)
    footnote_rx: str | None = None      # bare mode: lines that are printed-edition footnotes -> notes
    stop_at: str | None = None          # regex: stop segmenting at this line (appended other work)
    # alt refs (callable on the mūla Mark number)
    alt: Callable[[str], dict] | None = None
    drop_first_block: bool | None = None   # GRETIL editorial title line; None = auto-detect
    padas: bool = False             # join half-verse tokens (a/b/ab/cd...)
    fn_prefix: str | None = "FN:"   # paragraphs starting with this go to extra.notes (Sansknet footnotes)
    extra_streams: list = field(default_factory=list)   # further Stream()s in a commented file


# ---- ref helpers -------------------------------------------------------------------------------

def ref_before_slash(num: str) -> str:
    return dotted(num.split("/")[0])


def ref_roman_part(num: str) -> str:
    return dotted(num)


def katha_alt(num: str) -> dict:
    if "/" in num:
        return {"adhyaya.valli.mantra": dotted(num.split("/")[1])}
    return {}


# ==============================================================================================
# segmentation
# ==============================================================================================

@dataclass
class Unit:
    ref: str
    kind: str
    lines: list[str]
    anchor: str = ""
    extra: dict = field(default_factory=dict)
    alt_refs: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


_GRETIL_TITLE_HINT = re.compile(r"(?i)(\bwith\b|\bcomm\.?\b|commentary|upanisad\b|\bed\.|\binput\b|\(attrib\.\)|\[|\]|: )")


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def _is_title_block(block: T.Block, hdr: dict) -> bool:
    if len(block.lines) != 1:
        return False
    t = block.lines[0].text
    if len(t) > 200 or re.search(r"(\|\||//|\|)\s*$", t):
        return False
    ft, fh = _fold(t), _fold(hdr.get("title", ""))
    if fh and (fh in ft or ft in fh) and len(ft) >= 5:
        return True
    return bool(_GRETIL_TITLE_HINT.search(t)) and len(t) < 160 and ":" in t


_NUM_COLOPHON = re.compile(r"^it(?:i|y|ī|e)\s?\S.{0,70}(?:prakaraṇam|adhyāyaḥ|sargaḥ|paṭalaḥ|samāptam|samāptaḥ|"
                           r"samāptā|khaṇḍaḥ|vallī)\s*(?:[|/]+\s*)?$")
_HEADLIKE = re.compile(r"^iti\s+śrīmad|(?:adhyāyaḥ|nirṇaye|viracite|viracitaḥ|samāptaḥ)\s*\)?\s*$")
_CUE = re.compile(r"^(?:(?:START|END)\s+[A-Za-z]+[\s_]?[0-9IVX][0-9.,:/a-z]*|[_\-=*~\s]{4,}|\(?[A-Z][A-Z0-9 .,:\-]{3,}\)?)\s*$")


class Segmenter:
    """Turns a list of blocks into Units for one or two editions."""

    def __init__(self, cfg: Text, hdr: dict, blocks: list[T.Block]):
        # free-standing <note> blocks (pada-pāṭha versions, apparatus notes) go to the preceding block
        merged: list[T.Block] = []
        for b in blocks:
            if b.tag == "note" and merged:
                merged[-1].notes.extend(ln.text for ln in b.lines)
            else:
                merged.append(b)
        # Sansknet editorial cue lines such as 'START PrUp 1.1' are not text
        self.dropped_cues = 0
        self.stopped_at: str | None = None
        for b in merged:
            keep = [ln for ln in b.lines if not _CUE.match(ln.text)]
            self.dropped_cues += len(b.lines) - len(keep)
            b.lines = keep
        blocks = [b for b in merged if b.lines or b.notes]
        self.cfg, self.hdr, self.blocks = cfg, hdr, blocks
        self.title_lines: list[str] = []
        self.units: list[Unit] = []
        self.comm_units: list[Unit] = []
        self.last_ref = "0"
        self.loose_k: dict[tuple[str, str], int] = {}
        b0 = 0
        drop = cfg.drop_first_block
        if blocks and (drop or (drop is None and _is_title_block(blocks[0], hdr))):
            self.title_lines = [ln.text for ln in blocks[0].lines]
            b0 = 1
        self.start = b0

    # -- helpers
    def _loose(self, lines: list[T.Line], target: list[Unit] | None = None):
        if not lines:
            return
        target = self.units if target is None else target
        groups: list[list[T.Line]] = []
        for ln in lines:
            if groups and groups[-1][-1].block == ln.block:
                groups[-1].append(ln)
            else:
                groups.append([ln])
        for g in groups:
            txts = [ln.text for ln in g]
            notes = []
            if self.cfg.fn_prefix and txts and txts[0].startswith(self.cfg.fn_prefix):
                if target and target[-1] is not None:
                    target[-1].notes.extend(txts)
                    continue
            kind = T.classify_loose(g)
            tag = {"heading": "h", "colophon": "c", "prose": "p", "note": "n"}[kind]
            key = (self.last_ref, tag)
            self.loose_k[key] = self.loose_k.get(key, 0) + 1
            target.append(Unit(ref=f"{self.last_ref}.{tag}{self.loose_k[key]}", kind=kind, lines=txts, notes=notes))

    def _split_pada(self, num: str) -> tuple[str, str]:
        if self.cfg.padas:
            m = _PADA.match(num)
            if m:
                return m.group("base"), m.group("pada")
        return num, ""

    # -- modes
    def run(self) -> None:
        mode = self.cfg.mode
        if mode == "marked":
            self._marked()
        elif mode == "xmlid":
            self._xmlid()
        elif mode == "bare":
            self._bare()
        elif mode == "commented":
            self._commented()
        elif mode == "prose":
            self._prose()
        elif mode == "teicomm":
            self._teicomm()
        else:
            raise ValueError(mode)
        self._postprocess()

    def _postprocess(self) -> None:
        cfg = self.cfg
        if cfg.ref_fix:
            seen: dict[str, int] = {}
            for u in self.units:
                seen[u.ref] = seen.get(u.ref, 0) + 1
                key = u.ref if seen[u.ref] == 1 else f"{u.ref}~{seen[u.ref]}"
                if key in cfg.ref_fix:
                    u.extra["source_ref"] = u.ref
                    u.notes.append(f"GRETIL marker reads {u.ref!r} (occurrence {seen[u.ref]}); corrected to "
                                   f"{cfg.ref_fix[key]!r} from the running sequence")
                    u.ref = cfg.ref_fix[key]
        for u in self.units:      # numbered chapter-end colophons ("iti ...prakaraṇam // X_1 //")
            if u.kind == "verse" and _NUM_COLOPHON.match(" ".join(u.lines)):
                u.kind = "colophon"
        prx = re.compile(cfg.prose_refs) if cfg.prose_refs else None
        for u in self.units:
            if u.kind == "verse" and (cfg.passage_kind != "verse" or (prx and prx.match(u.ref))):
                u.kind = "prose" if prx and prx.match(u.ref) else cfg.passage_kind

    def _lines(self):
        for b in self.blocks[self.start:]:
            if b.tag == "note":
                continue
            for ln in b.lines:
                yield b, ln

    def _marked(self):
        cfg = self.cfg
        rx = T.marker_regex(cfg.prefixes + cfg.strip_prefixes + list(cfg.alt_prefixes))
        idrx = re.compile(r"^(?P<pre>" + "|".join(map(re.escape, cfg.prefixes)) + r")_(?P<num>[0-9IVX].*)$")
        self._pending: list[T.Line] = []
        self._cur: Unit | None = None
        for b in self.blocks[self.start:]:
            if b.tag == "note":
                continue
            found = False
            for ln in b.lines:
                for piece, marks in T.split_after_marks(ln, rx):
                    main = [m for _, _, m in marks if m.prefix in cfg.prefixes]
                    if not main:
                        self._pending.append(piece)
                        continue
                    found = True
                    text = T.strip_marks(piece.text, [(a, e) for a, e, _ in marks])
                    self._emit(piece.block, text, main[0], [m for _, _, m in marks], b.notes)
            # GRETIL's well-structured files carry the reference as <lg xml:id="GpK_1.1">
            m = idrx.match(b.xmlid or "")
            if not found and m and b.lines:
                bi = b.lines[0].block
                if any(p.block == bi for p in self._pending):
                    mk = T.Mark(prefix=m.group("pre"), num=m.group("num"), raw=b.xmlid)
                    self._emit(bi, None, mk, [mk], b.notes)
        self._loose(self._pending)

    def _emit(self, block_idx: int, text: str | None, mk: T.Mark, marks: list[T.Mark], notes: list[str]):
        cfg = self.cfg
        base, _pada = self._split_pada(mk.num)
        ref = cfg.ref(base)
        pending = self._pending
        # same-block pending lines belong to this verse; earlier blocks are loose material,
        # except speaker lines immediately preceding the verse
        same = [p for p in pending if p.block == block_idx]
        earlier = [p for p in pending if p.block != block_idx]
        lead: list[str] = []
        while earlier and T.is_speaker(earlier[-1].text) and len(lead) < 2:
            lead.insert(0, earlier.pop().text)
        lines = lead + [p.text for p in same] + ([text] if text else [])
        self._pending = []
        cur = self._cur
        if cur is not None and cur.ref == ref and not earlier:
            cur.lines.extend(lines)
            if mk.raw not in cur.anchor:
                cur.anchor += " " + mk.raw
            return
        self._loose(earlier)
        alt = {}
        for m in marks:
            if m.prefix in cfg.alt_prefixes:
                alt[cfg.alt_prefixes[m.prefix]] = dotted(self._split_pada(m.num)[0])
        if cfg.alt:
            alt.update(cfg.alt(mk.num))
        self._cur = Unit(ref=ref, kind="verse", lines=lines, anchor=mk.raw, alt_refs=alt, notes=list(notes))
        self.units.append(self._cur)
        self.last_ref = ref

    def _xmlid(self):
        cfg = self.cfg
        rx = re.compile(r"^(?:" + "|".join(map(re.escape, cfg.prefixes)) + r")_(?P<num>[0-9][0-9.,]*)$")
        pending: list[T.Line] = []
        for b in self.blocks[self.start:]:
            m = rx.match(b.xmlid or "")
            if not m:
                pending.extend(b.lines)
                continue
            self._loose(pending)
            pending = []
            ref = cfg.ref(m.group("num"))
            self.units.append(Unit(ref=ref, kind="verse", lines=[ln.text for ln in b.lines], anchor=b.xmlid,
                                   notes=list(b.notes)))
            self.last_ref = ref
        self._loose(pending)

    def _bare(self):
        cfg = self.cfg
        pending: list[T.Line] = []
        chapter = cfg.bare_chapter_start
        prev_n = None
        stop = re.compile(cfg.stop_at) if cfg.stop_at else None
        for b, ln in self._lines():
            if stop and stop.search(ln.text):
                self.stopped_at = ln.text
                break
            m = T.BARE_RX.search(ln.text)
            if not m:
                pending.append(ln)
                continue
            num = m.group("num")
            if "." in num:                       # explicit chapter.verse number
                ref = ".".join(x.lstrip("0") or "0" for x in num.split("."))
                chapter = int(num.split(".")[0])
                prev_n = int(re.match(r"\d+", num.split(".")[-1]).group(0))
            else:
                n = int(re.match(r"\d+", num).group(0))
                if cfg.bare_levels == 2 and prev_n is not None and n <= prev_n and not num.endswith("*"):
                    if n == 1:
                        chapter += 1
                prev_n = n if not num.endswith("*") else prev_n
                ref = num if cfg.bare_levels == 1 else f"{chapter}.{num}"
            text = ln.text[:m.start()].rstrip() + " " + m.group("open")
            same = [p for p in pending if p.block == ln.block]
            earlier = [p for p in pending if p.block != ln.block]
            foot = []
            if cfg.footnote_rx:
                frx = re.compile(cfg.footnote_rx)
                foot = [p.text for p in same if frx.search(p.text)]
                same = [p for p in same if not frx.search(p.text)]
            if cfg.bare_danda_lines:
                # one long <p>: the verse is everything since the previous number except a leading run of
                # colophon/heading lines (iti ... adhyāyaḥ / atha ... / title lines)
                k = 0
                for i, p in enumerate(same):
                    if _HEADLIKE.search(p.text) and not T.is_speaker(p.text):
                        k = i + 1
                if k:
                    while k < len(same) - 1 and "|" not in same[k].text and "/" not in same[k].text:
                        k += 1      # chapter title lines following the colophon
                earlier, same = earlier + same[:k], same[k:]
            lead = []
            while earlier and T.is_speaker(earlier[-1].text) and len(lead) < 2:
                lead.insert(0, earlier.pop().text)
            self._loose(earlier)
            self.units.append(Unit(ref=ref, kind="verse", lines=lead + [p.text for p in same] + [text.strip()],
                                   anchor=m.group(0).strip(),
                                   notes=list(b.notes) + [f"[printed-edition footnote preceding this verse] {f}"
                                                          for f in foot]))
            self.last_ref = ref
            pending = []
        self._loose(pending)

    def _teicomm(self):
        """TEI-structured mūla (<p|lg xml:id="TaittU_1.1.1">) + <note type="commentary" target="#...">."""
        cfg = self.cfg
        idrx = re.compile(r"^(?:" + "|".join(map(re.escape, cfg.prefixes)) + r")_(?P<num>[0-9].*)$")
        pending: list[T.Line] = []
        self.stream_units, self.stream_comm = [[]], [[]]
        for b in self.blocks[self.start:]:
            if b.tag == "commnote":
                targets = re.findall(r"#[A-Za-z]+_([0-9][0-9.,]*)", b.target or "")
                if targets and b.xmlid:
                    ref = cfg.ref(targets[0])
                elif targets:      # avataraṇikā placed before the mūla it introduces
                    ref = cfg.ref(targets[0]) + ".intro"
                else:
                    ref = "intro" if not self.units else "end"
                u = Unit(ref=ref, kind="commentary", lines=[ln.text for ln in b.lines], anchor=b.xmlid or "",
                         notes=list(b.notes))
                if len(targets) > 1:
                    u.extra["covers"] = [cfg.ref(t) for t in targets]
                self.stream_comm[0].append(u)
                continue
            m = idrx.match(b.xmlid or "")
            if not m:
                pending.extend(b.lines)
                continue
            self._loose(pending)
            pending = []
            ref = cfg.ref(m.group("num"))
            self.units.append(Unit(ref=ref, kind="verse", lines=[ln.text for ln in b.lines], anchor=b.xmlid))
            self.last_ref = ref
        self._loose(pending)
        self.stream_units[0] = self.units
        self.comm_units = self.stream_comm[0]

    def _prose(self):
        n = 0
        for b in self.blocks[self.start:]:
            if not b.lines:
                continue
            n += 1
            kind = "verse" if b.tag == "lg" else ("heading" if b.tag == "head" else
                                                  ("colophon" if b.tag == "trailer" else "prose"))
            self.units.append(Unit(ref=f"p{n}", kind=kind, lines=[ln.text for ln in b.lines], notes=list(b.notes)))

    def _streams(self) -> list[Stream]:
        cfg = self.cfg
        main = Stream(prefixes=cfg.prefixes, comm_prefixes=cfg.comm_prefixes, work=cfg.work, title=cfg.title,
                      edition_id=cfg.edition_id or f"{cfg.work}.sa.gretil", comm_title=cfg.comm_title,
                      comm_author=cfg.comm_author, comm_edition_id=cfg.comm_edition_id, emit_mula=cfg.emit_mula,
                      ref=cfg.ref, ref_system=cfg.ref_system, expect=cfg.expect, author=cfg.author,
                      mula_bold=cfg.mula_bold)
        return [main] + list(cfg.extra_streams)

    def _commented(self):
        """mūla verses carry a stream's `prefixes`; everything between mūla N and the next mūla (of any
        stream) is that stream's commentary on N."""
        cfg = self.cfg
        streams = self._streams()
        allp = [p for st in streams for p in st.prefixes + st.comm_prefixes]
        rx = T.marker_regex(allp + cfg.strip_prefixes + list(cfg.alt_prefixes))
        which = {p: i for i, st in enumerate(streams) for p in st.prefixes}
        cwhich = {p: i for i, st in enumerate(streams) for p in st.comm_prefixes}
        self.stream_units: list[list[Unit]] = [[] for _ in streams]
        self.stream_comm: list[list[Unit]] = [[] for _ in streams]
        pending: list[T.Line] = []
        cur = (0, "0")
        comm: dict[tuple[int, str], Unit] = {}
        order: list[tuple[int, str]] = []

        def comm_add(lines: list[T.Line]):
            lines = [ln for ln in lines if ln.text.strip()]
            if not lines:
                return
            u = comm.get(cur)
            if u is None:
                u = Unit(ref=cur[1] if cur[1] != "0" else "intro", kind="commentary", lines=[], anchor="")
                comm[cur] = u
                order.append(cur)
            prev_block = None
            for ln in lines:
                if cfg.fn_prefix and ln.text.startswith(cfg.fn_prefix):
                    u.notes.append(ln.text)
                    prev_block = ("fn", ln.block)
                    continue
                if prev_block is not None and prev_block == ("fn", ln.block):
                    u.notes[-1] += "\n" + ln.text
                    continue
                if prev_block is not None and prev_block != ln.block and u.lines:
                    u.lines.append("")
                u.lines.append(ln.text)
                prev_block = ln.block

        for b, ln in self._lines():
            for piece, marks in T.split_after_marks(ln, rx):
                main = [m for _, _, m in marks if m.prefix in which]
                cm = [m for _, _, m in marks if m.prefix in cwhich]
                text = T.strip_marks(piece.text, [(a, e) for a, e, _ in marks])
                if main:
                    mk = main[0]
                    si = which[mk.prefix]
                    st = streams[si]
                    base, _pada = self._split_pada(mk.num)
                    ref = st.ref(base)
                    same = [p for p in pending if p.block == piece.block]
                    if st.mula_bold and piece.bold:
                        # only the contiguous bold lines right before the marker are mūla
                        k = len(same)
                        while k > 0 and same[k - 1].bold:
                            k -= 1
                        mula_prev, rest_same = same[k:], same[:k]
                    else:
                        mula_prev, rest_same = same, []
                    earlier = [p for p in pending if p.block != piece.block]
                    lead = []
                    while earlier and T.is_speaker(earlier[-1].text) and len(lead) < 2 and not rest_same:
                        lead.insert(0, earlier.pop())
                    comm_add(earlier + rest_same)
                    units = self.stream_units[si]
                    vlines = [p.text for p in lead + mula_prev] + ([text] if text else [])
                    if units and units[-1].ref == ref and cur == (si, ref):
                        units[-1].lines.extend(vlines)
                        if mk.raw not in units[-1].anchor:
                            units[-1].anchor += " " + mk.raw
                    else:
                        alt = cfg.alt(mk.num) if (cfg.alt and si == 0) else {}
                        units.append(Unit(ref=ref, kind="verse", lines=vlines, anchor=mk.raw, alt_refs=alt,
                                          notes=list(b.notes)))
                    cur = (si, ref)
                    pending = []
                elif cm:
                    pending.append(T.Line(text, piece.bold, piece.block, piece.tag))
                    comm_add(pending)
                    if cur not in comm:
                        comm[cur] = Unit(ref=cur[1] if cur[1] != "0" else "intro", kind="commentary", lines=[])
                        order.append(cur)
                    u = comm.get(cur)
                    if u is not None:
                        u.anchor = (u.anchor + " " + " ".join(m.raw for m in cm)).strip()
                    pending = []
                else:
                    pending.append(piece)
        comm_add(pending)
        for key in order:
            u = comm[key]
            while u.lines and u.lines[-1] == "":
                u.lines.pop()
            if u.lines or u.notes:
                if not u.lines:
                    u.lines = ["—"]
                self.stream_comm[key[0]].append(u)
        self.units, self.comm_units = self.stream_units[0], self.stream_comm[0]


# ==============================================================================================
# editions
# ==============================================================================================

def _edition_lines(hdr: dict) -> str:
    """Printed-edition statement extracted from the legacy header / sourceDesc."""
    out = []
    if hdr.get("source_bibl"):
        out.append(hdr["source_bibl"])
    paras = re.split(r"\n\s*\n", hdr.get("legacy_header", ""))
    for p in paras:
        p1 = " ".join(x.strip() for x in p.split("\n") if x.strip())
        if not p1 or re.match(r"(?i)^(input by|\[gretil|revision|structure of ref|markup|text converted|this gretil)", p1):
            continue
        if _EDITION_KW.search(p1) and not re.search(r"(?i)structure of references|=\s*\w+_", p1):
            out.append(p1)
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return " | ".join(res)


def _people(hdr: dict, what: str) -> str:
    names = [n for r, n in hdr["resp"] if what in r.lower() and n]
    return ", ".join(dict.fromkeys(names))


_RIGHTS_WORDS = re.compile(r"(?i)(copyright|licen[cs]e|permission|scholarly purposes|academic|reference purposes|"
                           r"written consent|for profit|all rights|terms of)")


def contributor_terms(hdr: dict) -> str:
    """Rights statements of the original contributor preserved in the legacy header (verbatim)."""
    paras = re.split(r"\n\s*\n", hdr.get("legacy_header", ""))
    keep = [" ".join(x.strip() for x in p.split("\n") if x.strip()) for p in paras if _RIGHTS_WORDS.search(p)]
    return " ".join(keep)


def license_text(hdr: dict) -> str:
    parts = []
    if hdr.get("availability"):
        parts.append(f"GRETIL TEI header <availability>: \"{hdr['availability']}\"")
    if hdr.get("licence"):
        parts.append(f"<licence target=\"{hdr.get('licence_url', '')}\">: \"{hdr['licence']}\"")
    if not parts:
        parts.append("No licence statement in the GRETIL file header; GRETIL terms unclear — treated as personal-use.")
    extra = contributor_terms(hdr)
    if extra:
        parts.append(f"Contributor's statement preserved in the legacy file header: \"{extra}\"")
    return " ".join(parts)


def rights_for(hdr: dict) -> str:
    # CC BY-NC-SA permits only non-commercial redistribution, and GRETIL states it has not verified the
    # rights in the underlying printed editions ("provided ... in good faith") -> personal-use.
    # A contributor statement forbidding any use without written consent -> restricted.
    if re.search(r"(?i)requires written consent|no modification", contributor_terms(hdr)):
        return "restricted"
    return "personal-use"


def make_edition(cfg: Text, hdr: dict, *, kind: str, edition_id: str, work_id: str, title: str,
                 author: str | None, ref_system: str, commentary_on: str | None, extra_notes: list[str],
                 completeness: str) -> Edition:
    entry = _people(hdr, "data entry") or "not stated"
    contrib = _people(hdr, "contribution")
    conv = _people(hdr, "conversion")
    printed = cfg.edition_note or _edition_lines(hdr) or "not stated in the GRETIL file header"
    attribution = (f"{title} — e-text input by {entry}"
                   + (f" (contributed by {contrib})" if contrib and contrib != entry else "")
                   + f"; GRETIL, SUB Göttingen{(' (TEI conversion: ' + conv + ')') if conv else ''}"
                   + f"; printed edition: {printed}"
                   + (f"; {cfg.attribution_extra}" if cfg.attribution_extra else ""))
    notes = [
        f"category={cfg.category}; tradition={cfg.tradition}; retrieval={cfg.retrieval}",
        f"GRETIL file: {cfg.key}.xml (TEI title: {hdr['title']}; TEI author: {hdr['author'] or '—'}; "
        f"GRETIL version date {hdr['date'] or '?'})",
        f"Printed edition: {printed}",
        "Encoding: Unicode IAST as delivered by GRETIL (TEI <choice> resolved to <reg>, i.e. GRETIL's "
        "IAST-normalised reading; no transliteration performed by Ananta).",
    ]
    if hdr.get("header_notes"):
        notes.append("GRETIL TEI notes: " + " ".join(hdr["header_notes"]))
    if hdr.get("legacy_header"):
        notes.append("GRETIL legacy file header (verbatim):\n" + hdr["legacy_header"])
    notes.extend(n for n in extra_notes if n)
    if cfg.notes:
        notes.append(cfg.notes)
    return Edition(
        edition_id=edition_id, work_id=work_id, title=title, lang="sa", kind=kind, source_id=SOURCE_ID,
        source_url=TEI_URL.format(cfg.key), license=license_text(hdr), rights_class=rights_for(hdr),
        attribution=attribution, ref_system=ref_system, author=author, commentary_on=commentary_on,
        script="Latn", completeness=completeness, ingester=INGESTER, notes="\n\n".join(notes),
    )


def _passages(units: list[Unit], title: str) -> list[Passage]:
    out = []
    for u in units:
        extra: dict = dict(u.extra)
        if u.anchor:
            extra["source_anchor"] = u.anchor
        if u.alt_refs:
            extra["alt_refs"] = u.alt_refs
        if u.notes:
            extra["notes"] = u.notes
        text = "\n".join(u.lines)
        path = [title] + _path_of(u.ref)
        label = f"{title} {u.ref}" if u.kind in ("verse", "commentary") else f"{title} ({u.kind}) {u.ref}"
        out.append(Passage(ref=u.ref, text=text, path=path, kind=u.kind, ref_label=label, lang="sa",
                           translit=None, extra=extra))
    return out


def _path_of(ref: str) -> list[str]:
    parts = ref.split(".")
    if len(parts) <= 1:
        return [ref]
    return [".".join(parts[:i]) for i in range(1, len(parts))] + [ref]


# ==============================================================================================
# validation
# ==============================================================================================

_BOILER = re.compile(r"(?i)(gretil|input by|creative commons|licen[cs]e|copyright|proof-?read|e-text|"
                     r"this file|data entry|sansknet|\bunicode\b|transliteration intended)")


def _key(s: str) -> str:
    s = unicodedata.normalize("NFC", s).casefold()
    return re.sub(r"[\W_]+", "", s)


def plaintext_key(key: str) -> str | None:
    try:
        txt = get(TXT_URL.format(key))
    except Exception:
        return None
    i = txt.find("\n# Text")
    body = txt[i:] if i >= 0 else txt
    # the plaintext transformation keeps GRETIL's reference tokens; drop them before comparing
    body = re.sub(r"(?<![a-z0-9])[a-z][a-z0-9]{0,15}_[0-9ivx][0-9a-z.,:/\-]*", " ", body.casefold())
    return _key(body)


def validate(cfg: Text, edition: Edition, passages: list[Passage], expect: int | None, plain: str | None,
             extra_msgs: list[str]) -> tuple[bool, str, dict]:
    msgs = list(extra_msgs)
    ok = True
    n_verse = sum(1 for p in passages if p.kind in ("verse", "commentary")
                  or (p.kind == "prose" and not re.search(r"(?:^|\.)p\d+(?:~\d+)?$", p.ref)))
    kinds: dict[str, int] = {}
    for p in passages:
        kinds[p.kind] = kinds.get(p.kind, 0) + 1
    if expect:
        ratio = n_verse / expect
        msgs.append(f"{n_verse} numbered passages vs {expect} expected ({cfg.expect_note or 'expected count'}): "
                    f"{ratio:.1%}")
        if not 0.97 <= ratio <= 1.03:
            ok = False
    boiler = [p.ref for p in passages if _BOILER.search(p.text)]
    if boiler:
        msgs.append(f"boilerplate-like words in {len(boiler)} passages (refs {boiler[:5]}) — inspected: "
                    f"{'source text' if len(boiler) < 3 else 'CHECK'}")
        if len(boiler) >= 3:
            ok = False
    rnd = random.Random(edition.edition_id)
    cands = [p for p in passages if p.kind in ("verse", "commentary", "prose")]
    sample = rnd.sample(cands, min(10, len(cands))) if cands else []
    spot = {"checked": len(sample), "found": 0, "refs": [p.ref for p in sample], "missing": []}
    if plain is None:
        msgs.append("spot check skipped: GRETIL plain-text transformation unavailable")
    else:
        for p in sample:
            k = _key(p.text.replace("—", ""))
            # the plaintext transformation lowercases and may re-join lines; compare per line
            lines_ok = all(_key(l) in plain for l in p.text.split("\n") if _key(l))
            if k and (k in plain or lines_ok):
                spot["found"] += 1
            else:
                spot["missing"].append(p.ref)
        msgs.append(f"spot check: {spot['found']}/{spot['checked']} random passages found verbatim (case-folded, "
                    f"whitespace/punctuation-insensitive) in GRETIL's independent plain-text transformation"
                    + (f"; not found: {spot['missing']}" if spot["missing"] else ""))
        if spot["found"] < spot["checked"] - 1:
            ok = False
    msgs.append("passage kinds: " + ", ".join(f"{k}={v}" for k, v in sorted(kinds.items())))
    return ok, "; ".join(msgs), {"kinds": kinds, "numbered": n_verse, "spot": spot}


# ==============================================================================================
# driver
# ==============================================================================================

def load(key: str) -> tuple[dict, list[T.Block]]:
    xml = get(TEI_URL.format(key))
    return T.parse(xml)


def ingest(cfg: Text, out_dir: Path | None = None, check: bool = True) -> list[dict]:
    hdr, blocks = load(cfg.key)
    seg = Segmenter(cfg, hdr, blocks)
    seg.run()
    plain = plaintext_key(cfg.key) if check else None
    results = []
    title_note = (f"GRETIL editorial title line at the top of the body (not a passage): {seg.title_lines[0]!r}"
                  if seg.title_lines else "")
    jobs = []
    if cfg.mode not in ("commented", "teicomm"):
        eid = cfg.edition_id or f"{cfg.work}.sa.gretil"
        jobs.append(dict(units=seg.units, kind=cfg.kind, edition_id=eid, work_id=cfg.work,
                         title=f"{cfg.title} — Sanskrit (GRETIL)", author=cfg.author,
                         ref_system=cfg.ref_system or "GRETIL reference markers", commentary_on=cfg.commentary_on,
                         expect=cfg.expect, ptitle=cfg.title))
    else:
        for si, st in enumerate(seg._streams()):
            if st.emit_mula:
                jobs.append(dict(units=seg.stream_units[si], kind="original", edition_id=st.edition_id,
                                 work_id=st.work, title=f"{st.title} — Sanskrit (GRETIL)", author=st.author,
                                 ref_system=st.ref_system or "GRETIL reference markers", commentary_on=None,
                                 expect=st.expect, ptitle=st.title))
            if st.comm_edition_id:
                jobs.append(dict(units=seg.stream_comm[si], kind="commentary", edition_id=st.comm_edition_id,
                                 work_id=st.work, title=f"{st.comm_title} — Sanskrit (GRETIL)", author=st.comm_author,
                                 ref_system=(st.ref_system or "GRETIL reference markers")
                                 + "; commentary passage N = the commentary text following mūla N up to the next "
                                   "mūla; 'intro' = text before the first mūla",
                                 commentary_on=st.work, expect=None, ptitle=st.comm_title))
    for job in jobs:
        units = job.pop("units")
        expect = job.pop("expect")
        ptitle = job.pop("ptitle")
        if not units:
            results.append({"edition_id": job["edition_id"], "error": "no passages"})
            continue
        cue_note = (f"{seg.dropped_cues} Sansknet editorial cue lines ('START <ref>') dropped" if seg.dropped_cues else "")
        stop_note = (f"segmentation stopped at the line {seg.stopped_at!r}: the rest of the file (a different, "
                     f"appended work) is not part of this edition" if seg.stopped_at else "")
        e = make_edition(cfg, hdr, extra_notes=[title_note, f"segmentation mode: {cfg.mode}", cue_note, stop_note],
                         completeness=cfg.completeness, **job)
        ps = _passages(units, ptitle)
        ok, vnotes, vstats = validate(cfg, e, ps, expect, plain, [])
        e.validated = ok
        e.validation_notes = vnotes
        with EditionWriter(e, out_dir) as w:
            for p in ps:
                w.add(p)
        results.append({"edition_id": e.edition_id, "work_id": e.work_id, "kind": e.kind, "file": cfg.key,
                        "passages": e.stats.get("passages"), "duplicate_refs": e.stats.get("duplicate_refs"),
                        "validated": ok, "validation_notes": vnotes, "license": e.license,
                        "attribution": e.attribution, "completeness": e.completeness, **vstats})
    return results


def run(only: list[str] | None = None, out_dir: Path | None = None, check: bool = True) -> list[str]:
    from .gretil_texts import TEXTS, EXTRA_INGESTERS
    made, report = [], []
    for cfg in TEXTS:
        if only and cfg.key not in only and cfg.work not in only:
            continue
        try:
            res = ingest(cfg, out_dir, check)
            for r in res:
                report.append(r)
                if "error" in r:
                    print("FAILED", r["edition_id"], r["error"], flush=True)
                else:
                    made.append(r["edition_id"])
                    print("ok" if r["validated"] else "ok(unvalidated)", r["edition_id"], r["passages"], flush=True)
        except Exception as ex:  # keep going; report
            report.append({"file": cfg.key, "error": repr(ex)})
            print("FAILED", cfg.key, repr(ex), flush=True)
    for name, fn in EXTRA_INGESTERS:
        if only and name not in only:
            continue
        try:
            for r in fn(out_dir, check):
                report.append(r)
                made.append(r["edition_id"])
                print("ok", r["edition_id"], r["passages"], flush=True)
        except Exception as ex:
            report.append({"file": name, "error": repr(ex)})
            print("FAILED", name, repr(ex), flush=True)
    if not only:
        (logs_dir() / "gretil_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")
    return made


if __name__ == "__main__":  # pragma: no cover
    import sys
    run(sys.argv[1:] or None)
