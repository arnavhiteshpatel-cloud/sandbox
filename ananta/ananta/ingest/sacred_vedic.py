"""Public-domain English translations of Vedic, Upaniṣadic, Vedānta, yoga and bhakti texts
(Data Acquisition Team 2). See docs/ingest/SACRED_VEDIC.md.

Sources (sacred-texts.com, the original target, serves a bot challenge and its terms forbid scraping;
it is NOT accessed):
  * Project Gutenberg, official mirror gutenberg.pglaf.org (via `gutenberg_common`, ≥2 s/request):
      #16295 Thibaut, Vedānta-sūtras with Śaṅkara's commentary, Part I (SBE 34, 1890)
      #7297  Thibaut, Vedānta-sūtras with Rāmānuja's commentary (SBE 48, 1904)
      #2526  Charles Johnston, The Yoga Sutras of Patanjali (1912)
      #2388  Edwin Arnold, The Song Celestial (1885)
      #3283  Swami Paramananda, The Upanishads (Īśā, Kaṭha, Kena; 1919)
      #6519  Rabindranath Tagore, Songs of Kabīr (1915)
      #21918 Röer & Montriou, Yājñavalkya-smṛti (Book I selections, Book II; 1859)
      #34125 Cowell & Gough, Sarva-darśana-saṃgraha of Mādhava (1882)
      #72368 Swami Vivekananda, Jñāna Yoga Part II (New York, 1907)
  * English Wikisource (via `sacred_vedic_ws`, /wiki/<Title>?action=raw|render, ≥3 s/request):
      F. Max Müller, The Upanishads I–II (SBE 1, 1879; SBE 15, 1884): the Upaniṣads transcribed there
      R. T. H. Griffith, The Hymns of the Rigveda (2nd ed. 1896), with his notes where transcribed

Every edition is validated (structure counts, standard counts where known, 10 seeded spot checks of
passage text against the raw cached source, navigation/boilerplate checks) and written only if it
passes the quality gate. `run()` writes logs/sacred_vedic_report.json. Usage:
    python -m ananta.ingest.sacred_vedic [muller thibaut johnston arnold paramananda kabir
                                          yajnavalkya sarvadarshana vivekananda rigveda]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass

from ..corpus import Edition
from ..paths import logs_dir
from . import gutenberg_common as pg
from .sacred_vedic_text import (NAV_PASSAGE, Block, Built, Footnote, Item, Page, Spec, build_structured,
                                chunk_check, compare_counts, dcs_counts, number_value, ordinal_value,
                                write_edition)
from .sacred_vedic_ws import SOURCE_ID as WS_SOURCE, page_url, plain_text, poem_stanzas, subpages, ws_get, ws_page

INGESTER = "ananta.ingest.sacred_vedic"
REPORT: dict = {}

WS_NOTE = ("Transcription from English Wikisource; the transcribed text is a public-domain work "
           "(Wikisource site content is CC BY-SA 4.0).")


# ================================================================================================
# common: edition metadata, validation, writing


def ws_license(year: str) -> str:
    return f"Public domain in the US (published {year}); e-text: English Wikisource"


def pg_attr(who: str, book: str, year: str, ebook: int, tr: bool = True) -> str:
    return f"{who}{' (tr.)' if tr else ''}, {book}, {year}; e-text: Project Gutenberg (ebook #{ebook})"


def ws_attr(who: str, book: str, year: str, tr: bool = True) -> str:
    return f"{who}{' (tr.)' if tr else ''}, {book}, {year}; e-text: English Wikisource"


def finish(e: Edition, items: list[Item], sources: dict[str, str], checks: list[str], complete: bool,
           strict_ok: bool = True) -> bool:
    """Validate, set completeness/validated/validation_notes, write if the quality gate passes."""
    rep = REPORT.setdefault(e.edition_id, {})
    texts = [it.text for it in items]
    nav = [it.ref for it in items if NAV_PASSAGE.match(it.text) or len(it.text.strip()) < 2]
    boiler = pg.find_boilerplate(texts)
    ok, tried, fails = chunk_check(items, sources, e.edition_id)
    kinds = Counter(it.kind for it in items)
    notes = list(checks)
    notes.append(f"passages by kind {dict(kinds)}")
    notes.append(f"navigation-only passages: {len(nav)}{' ' + str(nav[:5]) if nav else ''}; "
                 f"PG/Wikisource boilerplate in passages: {len(boiler)}")
    notes.append(f"spot checks (10 seeded random passages, 8-word chunks vs the raw cached source): {ok}/{tried}"
                 + (f"; failed {fails}" if fails else ""))
    gate = not nav and not boiler and tried > 0 and ok >= tried - 1 and len(items) > 0
    e.validated = bool(gate and ok == tried and strict_ok)
    e.completeness = "complete" if complete else "partial"
    e.validation_notes = "; ".join(notes)
    rep.update(passages=len(items), kinds=dict(kinds), validation=e.validation_notes,
               completeness=e.completeness, validated=e.validated)
    if not gate:
        rep["status"] = "NOT WRITTEN: failed quality gate"
        print(f"GATE {e.edition_id}: {e.validation_notes}", flush=True)
        return False
    write_edition(e, items)
    rep["status"] = "written"
    print(f"ok   {e.edition_id} ({len(items)} passages, {e.completeness}, validated={e.validated})", flush=True)
    return True


def structure_checks(built: Built, expected: dict | None = None, name: str = "standard counts") -> tuple[list[str], bool]:
    gaps = [i for i in built.issues if i.startswith("gap")]
    notes = [f"numbered units {sum(built.counts.values())} in {len(built.counts)} sections; numbering gaps {built.gaps}"
             + (f" e.g. {gaps[:3]}" if gaps else "")]
    ok = built.gaps == 0
    if expected:
        bad = {k: (built.counts.get(k, 0), v) for k, v in expected.items() if built.counts.get(k, 0) != v}
        notes.append(f"all {len(expected)} sections match {name}" if not bad else
                     f"differences from {name} (found, expected): {dict(list(bad.items())[:10])}")
        ok = ok and not bad
    return notes, ok


# ================================================================================================
# Project Gutenberg plain text -> Page

# '[Footnote 12: text]' (DP style, mark '[12]') or '[FOOTNOTE 44:1. text]' (SBE e-texts, mark '[FOOTNOTE 44:1]')
_FN_DEF = re.compile(r"\[Footnote\s+([0-9A-Za-z]{1,4}(?::\d+)?)\s*[:.]\s", re.I)
_FN_MARK = re.compile(r"[ \t]*\[(?:Footnote\s+|FN#)?([0-9A-Za-z]{1,4}(?::\d+)?)\]", re.I)
_LABEL_ONLY = re.compile(r"[\W_]*|Notes?:|Footnotes?:", re.I)


def pg_body(n: int) -> tuple[str, str]:
    url, text = pg.fetch_text(n, prefer=("-0.txt", "-8.txt", ".txt"))
    return url, pg.split_pg(n, url, text).body


def unwrap(p: str) -> str:
    """`gutenberg_common.unwrap`, but a line ending in a single hyphen ('non-' / 'permanent') is joined
    without a space: these e-texts keep compound hyphens at line ends (no soft hyphenation)."""
    out = ""
    for ln in (x.strip() for x in p.split("\n")):
        if not ln:
            continue
        if not out:
            out = ln
        elif out.endswith(("--", "—")) or re.search(r"[^\W\d_]-$", out):
            out += ln
        else:
            out += " " + ln
    return out


def pg_page(text: str, url: str, poetry: bool = False) -> Page:
    """Plain text -> Page. '[Footnote N: ...]' blocks become footnotes, '[N]' marks become footnote ids
    of the paragraph (resolved to the next footnote with that label, as DP places notes after the
    paragraph or section), '_italics_' markup is dropped, prose lines are unwrapped."""
    text = pg.strip_italics(text)
    # a mark broken over two lines ('[FOOTNOTE 711:\n1]') must not look like a note definition
    text = re.sub(r"\[(FOOTNOTE)\s+(\d+)\s*:\s*(\d+)\]", r"[\1 \2:\3]", text, flags=re.I)
    # '[FN#3]  text' note paragraphs (older PG files) are read like '[Footnote 3: text]'
    text = re.sub(r"(?m)^\[FN#(\d+)\][ \t]+(.+(?:\n[ \t]*\S.*)*)", r"[Footnote \1: \2]", text)
    notes: dict[str, Footnote] = {}
    out, pos = [], 0
    for m in _FN_DEF.finditer(text):
        if m.start() < pos:
            continue
        depth, j = 0, m.start()
        while j < len(text):
            if text[j] == "[":
                depth += 1
            elif text[j] == "]":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        fid = f"fn{m.group(1)}@{m.start()}"
        notes[fid] = Footnote(fid, m.group(1), unwrap(text[m.end():j].strip()))
        out.append(text[pos:m.start()])
        out.append(f"\n\nD{fid}\n\n")
        pos = j + 1
    out.append(text[pos:])
    text = "".join(out)
    labels = {f.label for f in notes.values()}
    defs = [(m.start(), m.group(1)) for m in re.finditer("D([^]+)", text)]

    def resolve(label: str, at: int) -> str | None:
        after = [fid for p, fid in defs if p > at and notes[fid].label == label]
        if after:
            return after[0]
        before = [fid for p, fid in defs if p < at and notes[fid].label == label]
        return before[-1] if before else None

    blocks: list[Block] = []
    dropped: list[str] = []
    offset = 0
    for para in re.split(r"\n[ \t]*\n", text):
        start = text.find(para, offset)
        offset = start + len(para)
        if not para.strip() or re.fullmatch(r"\s*D[^]+\s*", para):
            continue
        fnrefs = []
        if labels:
            def mark(m):
                if m.group(1) in labels:
                    fid = resolve(m.group(1), start + m.start())
                    if fid:
                        fnrefs.append(fid)
                        return ""
                return m.group(0)
            para = _FN_MARK.sub(mark, para)
        lines = [ln for ln in para.split("\n") if ln.strip()]
        if not lines:
            continue
        if _LABEL_ONLY.fullmatch(para.strip()):
            dropped.append(para.strip())    # 'Notes:' labels of the e-text, stray '.' after a note
            continue
        width = max(len(ln.rstrip()) for ln in lines)
        centered = all(len(ln) - len(ln.lstrip()) >= 10 for ln in lines)
        indented = len(lines) > 1 and all(len(ln) - len(ln.lstrip()) >= 2 for ln in lines)
        # verse (and verse quotations, set indented) keeps its line breaks; prose is unwrapped
        body = pg.verse_lines(para) if (poetry or indented) else unwrap(para)
        body = re.sub(r"[ \t]{2,}", " ", body).strip()
        if body:
            blocks.append(Block("p", body, centered=centered, fnrefs=fnrefs, width=width))
    return Page(url=url, title="", blocks=blocks, footnotes=notes, meta={"dropped": dropped})


def pg_source_text(raw: str) -> str:
    """Independent text of a PG file for spot checks: footnote marks and italics markup removed."""
    return re.sub(r"\[(?:FOOTNOTE\s+|FN#)?\d{1,4}(?::\d+)?\]", " ", raw.replace("_", ""), flags=re.I)


def pg_edition(eid, work, title, year, ebook, url, ref_system, who, book, *, kind="translation", author=None,
               commentary_on=None, tr=True, notes="") -> Edition:
    return Edition(edition_id=eid, work_id=work, title=title, lang="en", kind=kind, source_id=pg.SOURCE_ID,
                   source_url=url, license=pg.license_text(year), rights_class="redistributable",
                   attribution=pg_attr(who, book, year, ebook, tr), ref_system=ref_system, author=author or who,
                   year=year, commentary_on=commentary_on, script="Latn", ingester=INGESTER,
                   notes=(notes + " " + pg.PG_LICENSE_NOTE).strip())


def ws_edition(eid, work, title, year, url, ref_system, who, book, *, kind="translation", author=None,
               commentary_on=None, tr=True, notes="") -> Edition:
    return Edition(edition_id=eid, work_id=work, title=title, lang="en", kind=kind, source_id=WS_SOURCE,
                   source_url=url, license=ws_license(year), rights_class="redistributable",
                   attribution=ws_attr(who, book, year, tr), ref_system=ref_system, author=author or who,
                   year=year, commentary_on=commentary_on, script="Latn", ingester=INGESTER,
                   notes=(notes + " " + WS_NOTE).strip())


# ================================================================================================
# 1. Müller's Upaniṣads (SBE 1, 15) from Wikisource


def _katha(vals, n):
    a, v = (vals + [None, None])[:2]
    if not a or not v:
        return f"{a or 0}.{v or 0}.{n}", {}
    local, consecutive = (v - 3, v) if (a == 2 and v > 3) else (v, v + 3 if a == 2 else v)
    return f"{a}.{local}.{n}", {"dcs": f"{consecutive}.{n}"}


def _aitareya_up(vals, n):
    ar, ad, kh = (vals + [None] * 3)[:3]
    if ar == 2 and ad in (4, 5, 6):
        return f"{ad - 3}.{kh or 1}.{n}", {"aitareya-aranyaka": f"2.{ad}.{kh or 1}.{n}"}
    return None


def _aitareya_ar(vals, n):
    ar, ad, kh = (vals + [None] * 3)[:3]
    if ar == 2 and ad in (4, 5, 6):
        return None
    return ".".join(str(x or 0) for x in (ar, ad, kh)) + f".{n}", {}


@dataclass
class Up:
    work: str
    ws: str
    name: str
    vol: int
    levels: list
    ref_system: str
    ref_fn: object = None
    expect_top: int | None = None   # number of top-level sections expected
    eid_suffix: str = "muller"
    dcs_key: str | None = None      # "alt:dcs" -> compare via alt_refs
    notes: str = ""
    verse_re: str | None = None
    renumber: dict | None = None
    expect_counts: dict | None = None   # verses per section (standard counts, which Müller follows)
    expect_khandas: dict | None = None  # sub-sections per top-level section


LENIENT_NUM = r"^(\d+)(?:,\s*(\d+))?\.?\s+(?=[A-Z‘'\"“(])"   # typed e-text: '2 On that day'

MULLER = "Müller's numbering as printed"
UPS = [
    Up("chandogya-upanishad", "Sacred Books of the East/Volume 1/Khândogya-upanishad", "Chāndogya Upaniṣad", 1,
       [("prapathaka", "prapathaka"), ("khanda", "khanda")], f"prapāṭhaka.khaṇḍa.verse ({MULLER})", expect_top=8,
       expect_khandas={"1": 13, "2": 24, "3": 19, "4": 17, "5": 24, "6": 16, "7": 26, "8": 15}),
    Up("kena-upanishad", "Sacred Books of the East/Volume 1/Talavakâra-upanishad", "Kena (Talavakāra) Upaniṣad", 1,
       [("khanda", "khanda")], f"khaṇḍa.verse ({MULLER})", expect_top=4,
       expect_counts={"1": 9, "2": 5, "3": 12, "4": 9}),
    Up("isha-upanishad", "Sacred Books of the East/Volume 1/Vâgasaneyi-samhitâ-upanishad",
       "Īśā (Vājasaneyi-saṃhitā) Upaniṣad", 1, [], "verse (1–18)", expect_counts={"": 18}),
    Up("aitareya-upanishad", "Sacred Books of the East/Volume 1/Aitareya-âranyaka", "Aitareya Upaniṣad", 1,
       [("aranyaka", "aranyaka"), ("adhyaya", "adhyaya"), ("khanda", "khanda")],
       "adhyāya.khaṇḍa.verse (= Aitareya Āraṇyaka II.4–6; alt_refs give the Āraṇyaka ref)", ref_fn=_aitareya_up,
       notes="The Wikisource page for the Aitareya-āraṇyaka is a typed e-text (not proofread against the "
             "scan; diacritics simplified, e.g. 'Mahavrata')."),
    Up("aitareya-aranyaka", "Sacred Books of the East/Volume 1/Aitareya-âranyaka", "Aitareya Āraṇyaka", 1,
       [("aranyaka", "aranyaka"), ("adhyaya", "adhyaya"), ("khanda", "khanda")],
       "āraṇyaka.adhyāya.khaṇḍa.verse (II.4–6 = Aitareya Upaniṣad, kept in aitareya-upanishad.en.muller)",
       ref_fn=_aitareya_ar, verse_re=LENIENT_NUM,
       notes="Müller translates Āraṇyakas I–III. The Wikisource page is a typed e-text (not proofread against "
             "the scan; diacritics simplified)."),
    Up("katha-upanishad", "Sacred Books of the East/Volume 15/Katha-upanishad", "Kaṭha Upaniṣad", 15,
       [("adhyaya", "adhyaya"), ("valli", "valli")],
       "adhyāya.vallī.verse (vallīs counted within each adhyāya; alt_refs.dcs = consecutive vallī 1–6 as in DCS)",
       ref_fn=_katha, dcs_key="alt:dcs",
       # the transcription numbers the last three verses of vallī I.3 '18.', '19.', '20.' (after 14.)
       renumber={("1.3", 18): 15, ("1.3", 19): 16, ("1.3", 20): 17},
       # (builder sections: Müller numbers the vallīs 1–6 straight through, 'FOURTH Vallî' under adhyāya II)
       expect_counts={"1.1": 29, "1.2": 25, "1.3": 17, "2.4": 15, "2.5": 15, "2.6": 19}),
    Up("mundaka-upanishad", "Sacred Books of the East/Volume 15/Mundaka-upanishad", "Muṇḍaka Upaniṣad", 15,
       [("mundaka", "mundaka"), ("khanda", "khanda")], f"muṇḍaka.khaṇḍa.verse ({MULLER})", expect_top=3,
       expect_counts={"1.1": 9, "1.2": 13, "2.1": 10, "2.2": 11, "3.1": 10, "3.2": 11}),
    Up("prashna-upanishad", "Sacred Books of the East/Volume 15/Prasña-upanishad", "Praśna Upaniṣad", 15,
       [("prasna", r"question|prasna")], f"praśna.verse ({MULLER})", expect_top=6,
       expect_counts={"1": 16, "2": 13, "3": 12, "4": 11, "5": 7, "6": 8}),
]


def _drop_closing_essay(built, work: str) -> str | None:
    """Müller follows the last verse of the Īśā with a long essay of his own (about 16,600 characters). Kept with
    the verse, it would be retrieved and cited as "Īśā 18". The verse is the first paragraph; the essay is dropped
    and the drop is recorded in the edition's validation notes."""
    if work != "isha-upanishad":
        return None
    for it in built.main:
        paras = it.text.split("\n\n")
        if it.ref == "18" and len(it.text) > 3000 and len(paras) > 1 and paras[1].startswith("This Upanishad"):
            dropped = len(it.text) - len(paras[0])
            it.text = paras[0]
            return (f"Müller's closing essay after verse 18 ({dropped} characters, beginning 'This Upanishad, though "
                    f"apparently simple…') is not part of the Upaniṣad and is not included")
    return None


def ingest_muller() -> list[str]:
    made = []
    cache: dict[str, tuple[list[Page], dict[str, str]]] = {}
    for up in UPS:
        if up.ws not in cache:
            raw = ws_get(up.ws, "raw")
            if raw is None:
                REPORT[f"{up.work}.en.muller"] = {"status": f"skipped: Wikisource page '{up.ws}' does not exist"}
                continue
            titles = [t for t in subpages(raw, up.ws) if "/" in t[len(up.ws):]] or [up.ws]
            pages, sources = [], {}
            for t in titles:
                h = ws_get(t, "render")
                if h is None:
                    continue
                u = page_url(t)
                p = ws_page(h, u, t)
                p.blocks = [b for b in p.blocks if not re.fullmatch(r"layout \d+", b.text.strip())]
                pages.append(p)
                sources[u] = plain_text(h)
            cache[up.ws] = (pages, sources)
        pages, sources = cache[up.ws]
        vol = {1: ("The Upanishads, Part I (Sacred Books of the East, vol. 1)", "1879"),
               15: ("The Upanishads, Part II (Sacred Books of the East, vol. 15)", "1884")}[up.vol]
        spec = Spec(f"{up.name} (Müller)", levels=up.levels, ref_fn=up.ref_fn, renumber=up.renumber or {},
                    **({"verse_re": up.verse_re} if up.verse_re else {}))
        built = build_structured(spec, pages, "verse")
        essay_note = _drop_closing_essay(built, up.work)
        quality = sorted({q for p in pages for q in p.meta.get("page_quality", [])})
        checks, ok = structure_checks(built, up.expect_counts, "the verse counts of the printed book")
        renum = [i for i in built.issues if i.startswith("renumbered")]
        if renum:
            checks.append(f"misnumbered verses in the transcription read in sequence (printed number kept in "
                          f"extra.printed_number): {renum}")
        inline = sum(1 for it in built.main if it.extra.get("inline_number"))
        if inline:
            checks.append(f"{inline} verse numbers stand inside a paragraph in the source; split there")
        ranges = [it.ref for it in built.main if "verse_range" in it.extra]
        if ranges:
            checks.append(f"verses printed together ('1, 2.') kept as one passage at the first number, "
                          f"extra.verse_range: {ranges}")
        if essay_note:
            checks.append(essay_note)
        checks.insert(0, f"{len(pages)} Wikisource page(s); ProofreadPage quality of the transcluded scan pages: "
                         f"{quality or 'n/a (typed e-text, not scan-backed)'}")
        tops = {k.split(".")[0] for k in built.counts}
        if up.expect_khandas:
            found = Counter(k.split(".")[0] for k in built.counts)
            bad = {k: (found.get(k, 0), v) for k, v in up.expect_khandas.items() if found.get(k, 0) != v}
            checks.append(f"khaṇḍas per prapāṭhaka {dict(found)}: " + ("all match the standard division (154)"
                                                                       if not bad else f"differences {bad}"))
            ok = ok and not bad
        complete = ok
        if up.expect_top:
            checks.append(f"top-level sections found {len(tops)} (expected {up.expect_top})")
            complete = complete and len(tops) == up.expect_top
        dc = dcs_counts(up.work)
        if dc:
            if up.dcs_key == "alt:dcs":
                ours = Counter(it.extra["alt_refs"]["dcs"].rsplit(".", 1)[0] for it in built.main
                               if it.kind == "verse" and "alt_refs" in it.extra)
            else:
                ours = Counter(it.ref.rsplit(".", 1)[0] for it in built.main if it.kind == "verse")
            checks.append(compare_counts(ours, dc, "DCS") + " (informational: DCS counts sentences)")
        e = ws_edition(f"{up.work}.en.{up.eid_suffix}", up.work, f"{up.name} — tr. F. Max Müller ({vol[0]}, {vol[1]})",
                       vol[1], page_url(up.ws), up.ref_system, "F. Max Müller", vol[0], notes=up.notes +
                       " Müller's italic letters (his notation for ṭ, ḍ, ṇ, c, j etc.) appear as plain letters."
                       " Müller's explanatory sentences between verses are kept with the verse they follow.")
        if quality and min(quality) < 3:
            ok = False
            checks.append("some transcluded pages are not proofread (quality < 3)")
        if not quality:
            checks.append("not validated against the printed book: the Wikisource text is a typed e-text without "
                          "scan pages")
        if finish(e, built.main, sources, checks, complete, strict_ok=ok and bool(quality)):
            made.append(e.edition_id)
    return made


# ================================================================================================
# 2. Thibaut: Vedānta-sūtras with Śaṅkara (SBE 34, PG #16295) and Rāmānuja (SBE 48, PG #7297)

SHANKARA_COUNTS = {"1.1": 31, "1.2": 32, "1.3": 43, "1.4": 28, "2.1": 37, "2.2": 45, "2.3": 53, "2.4": 22,
                   "3.1": 27, "3.2": 41, "3.3": 66, "3.4": 52, "4.1": 19, "4.2": 21, "4.3": 16, "4.4": 22}


def _thibaut_text(body: str) -> str:
    """The translation proper: from the last 'VEDÂNTA-SÛTRAS' title before sūtra I.1.1 up to the indexes."""
    first = re.search(r"^1\. Then therefore the enquiry into Brahman", body, re.M)
    if not first:
        raise ValueError("sūtra I.1.1 not found")
    titles = [m.start() for m in re.finditer(r"^VED[ÂA]NTA-S[ÛU]TRAS\.?\s*$", body[:first.start()], re.M)]
    start = titles[-1] if titles else 0
    end = re.search(r"^(INDEX OF SANSKRIT WORDS|GENERAL INDEX|INDEX OF QUOTATIONS|INDEX)\b", body[first.start():], re.M)
    return body[start:first.start() + end.start()] if end else body[start:]


def renumber(built: Built, sec: str, first: int, delta: int) -> int:
    """Shift printed sūtra numbers >= first in section sec by delta (refs of the sūtras, their
    commentary and notes); the printed number is kept in extra.printed_number. Returns items changed."""
    pref, changed = sec + ".", 0
    for it in built.main + built.cm:
        if not it.ref.startswith(pref):
            continue
        head, *rest = it.ref[len(pref):].split(".")
        if not head.isdigit() or int(head) < first:
            continue
        old = it.ref
        it.ref = f"{pref}{int(head) + delta}" + "".join("." + r for r in rest)
        it.label = re.sub(rf"(?<![\d.]){re.escape(old)}(?![\d])", it.ref, it.label)
        if it.extra.get("anchor_ref", "").startswith(pref + head):
            it.extra["anchor_ref"] = it.ref.rsplit(".n", 1)[0]
        if it.kind == "verse":
            it.extra["printed_number"] = int(head)
            it.path[-1] = f"{it.path[-1].rsplit(' ', 1)[0]} {int(head) + delta} (printed {head})"
        changed += 1
    built.issues = [i for i in built.issues if not i.startswith(f"gap: {sec} ")]
    built.gaps = len([i for i in built.issues if i.startswith("gap")])
    return changed


def ingest_thibaut() -> list[str]:
    made = []
    for ebook, who, sbe, year, eid, part, expected in [
        (16295, "shankara", "SBE 34", "1890", "thibaut-shankara",
         "Part I (Adhyāya I and II.1–2; Part II, SBE 38, is not on Project Gutenberg)",
         {k: v for k, v in SHANKARA_COUNTS.items() if k in ("1.1", "1.2", "1.3", "1.4", "2.1", "2.2")}),
        (7297, "ramanuja", "SBE 48", "1904", "thibaut-ramanuja", "complete", None),
    ]:
        url, body = pg_body(ebook)
        text = _thibaut_text(body)
        fixes = []
        if ebook == 16295 and "\nII. Or (the world may originate" in text:
            # sūtra II.2.11 is printed 'II.' (letter I) in the e-text; the number is not part of the passage text
            text = text.replace("\nII. Or (the world may originate", "\n11. Or (the world may originate")
            fixes.append("the e-text prints sūtra 2.2.11 as 'II.' (letters); read as 11")
        page = pg_page(text, url)
        if who == "shankara":
            book = "The Vedânta-Sûtras with the Commentary by Śaṅkarâkârya, Part I (Sacred Books of the East, vol. 34)"
            cm_title, cm_author, cm_label = ("Śaṅkara's Brahmasūtra-bhāṣya — tr. G. Thibaut (SBE 34, 1890)",
                                             "Śaṅkara, tr. G. Thibaut", "Śaṅkara, Brahmasūtra-bhāṣya (Thibaut)")
            division = "Śaṅkara's sūtra division (555 sūtras)"
        else:
            book = "The Vedânta-Sûtras with the Commentary by Râmânuja (Sacred Books of the East, vol. 48)"
            cm_title, cm_author, cm_label = ("Rāmānuja's Śrībhāṣya — tr. G. Thibaut (SBE 48, 1904)",
                                             "Rāmānuja, tr. G. Thibaut", "Rāmānuja, Śrībhāṣya (Thibaut)")
            division = "Rāmānuja's sūtra division (differs from Śaṅkara's in places)"
        spec = Spec(f"Brahma-sūtra (Thibaut/{'Śaṅkara' if who == 'shankara' else 'Rāmānuja'})",
                    levels=[("adhyaya", "adhyaya"), ("pada", "pada")], skip_preamble=True, cm_label=cm_label,
                    unit="Sūtra")
        built = build_structured(spec, [page], "sutra")
        if ebook == 7297 and "gap: 2.2 expected 32, found 33" in built.issues:
            # the e-text numbers 'evaṃ cātmākārtsnyam' (Rāmānuja 2.2.32, directly after 2.2.31
            # 'naikasminn asambhavāt') as 33 and continues 34..43; no sūtra is missing
            n = renumber(built, "2.2", 33, -1)
            fixes.append(f"the e-text's sūtra numbers 2.2.33–43 skip 32 (no text missing: 31 'Not so, on account "
                         f"of the impossibility in one' is followed by 'And likewise non-entireness of the Self'); "
                         f"renumbered 32–42 so the pāda has Rāmānuja's 42 sūtras ({n} passages; printed number in "
                         f"extra.printed_number)")
        checks, ok = structure_checks(built, expected, "the standard (Śaṅkara) sūtra counts" if expected else "")
        checks += fixes
        unanch = sum(1 for i in built.cm if i.extra.get("unanchored"))
        note_line = (f"translator's notes {sum(1 for i in built.cm if i.kind == 'note')} of {len(page.footnotes)} "
                      f"in the e-text ({unanch} without a resolvable mark, attached to the preceding passage)")
        if page.meta.get("dropped"):
            checks.append(f"e-text label/punctuation-only paragraphs dropped: {Counter(page.meta['dropped'])}")
        padas = sorted(built.counts)
        checks.insert(0, f"Project Gutenberg #{ebook} ({sbe}); pādas found: {padas}; sūtras per pāda: "
                         f"{dict(built.counts)}")
        long_sutras = [it.ref for it in built.main if len(it.text) > 600]
        checks.append(f"sūtra passages longer than 600 characters (possible sūtra+commentary merge): {len(long_sutras)}"
                      + (f" {long_sutras[:5]}" if long_sutras else ""))
        complete_main = ok and (who == "ramanuja" and len(padas) == 16)
        src = {url: pg_source_text(body)}
        common_notes = (f"{part}. Diacritics follow the e-text's transcriber's convention: letters printed in "
                        "italics in the book are enclosed in slashes (Sa/m/hitâ, Brahma/n/a) and '@' before 'n' marks ṅ.")
        e = pg_edition(f"brahma-sutra.en.{eid}", "brahma-sutra",
                       f"Brahma-sūtra (Vedānta-sūtras) as read by {'Śaṅkara' if who == 'shankara' else 'Rāmānuja'}"
                       f" — tr. G. Thibaut ({sbe}, {year})", year, ebook, url, f"adhyāya.pāda.sūtra ({division})",
                       "George Thibaut", book, notes=common_notes)
        if finish(e, built.main, src, checks, complete_main, strict_ok=ok and not long_sutras):
            made.append(e.edition_id)
        cm = pg_edition(f"brahma-sutra.cm.en.{eid}", "brahma-sutra", cm_title, year, ebook, url,
                        f"adhyāya.pāda.sūtra.p<n> in {division}: paragraphs of the commentary on each sūtra; "
                        "<adhyāya>.<pāda>.0.p<n> = before the first sūtra of a pāda (e.g. the adhyāsa-bhāṣya); "
                        ".n<k> = translator's notes", "George Thibaut", book, kind="commentary-translation",
                        author=cm_author, commentary_on="brahma-sutra", notes=common_notes)
        if finish(cm, built.cm, src, checks[:1] + fixes + [note_line],
                  complete_main, strict_ok=ok):
            made.append(cm.edition_id)
    # Part II (SBE 38, 2.3–4.4, Internet Archive OCR): re-extend the sūtra edition just rewritten and write the
    # Part II commentary edition (ananta.ingest.sbe38_thibaut; uses the cached IA text, no request if cached).
    if "brahma-sutra.en.thibaut-shankara" in made:
        from . import sbe38_thibaut
        try:
            sbe38_thibaut.run()
            made.append(sbe38_thibaut.CM2_ED)
        except Exception as exc:   # network refusal / missing cache: Part I stays as written
            print(f"SBE 38 extension skipped: {exc}", flush=True)
    return made


# ================================================================================================
# 3. Johnston's Yoga Sūtras (PG #2526)

YS_STANDARD = {"1": 51, "2": 55, "3": 55, "4": 34}


def ingest_johnston() -> list[str]:
    url, body = pg_body(2526)
    page = pg_page(body, url)
    # two sūtra numbers lack their period in the e-text ('5 The darkness of ignorance', '34 By perfectly')
    spec = Spec("Yoga Sūtra (Johnston)", levels=[("pada", r"book")], skip_preamble=True,
                verse_re=r"^(\d+)\.?\s+(?=[A-Z‘“'\"(])",
                cm_label="Johnston, comment on the Yoga Sūtra", unit="Sūtra")
    built = build_structured(spec, [page], "sutra")
    checks, ok = structure_checks(built, YS_STANDARD, "the common 195-sūtra count (51/55/55/34)")
    checks.insert(0, f"Project Gutenberg #2526; sūtras per book: {dict(built.counts)}")
    dc = dcs_counts("yoga-sutra")
    if dc:
        checks.append(compare_counts(dict(built.counts), dc, "DCS"))
    book = "The Yoga Sutras of Patanjali: The Book of the Spiritual Man"
    made = []
    e = pg_edition("yoga-sutra.en.johnston", "yoga-sutra", "Yoga Sūtras of Patañjali — tr. Charles Johnston (1912)",
                   "1912", 2526, url, "pāda.sūtra (Johnston's numbering; books I–IV = pādas)", "Charles Johnston", book)
    if finish(e, built.main, {url: pg_source_text(body)}, checks, sum(built.counts.values()) >= 190 and built.gaps == 0,
              strict_ok=built.gaps == 0):
        made.append(e.edition_id)
    cm = pg_edition("yoga-sutra.cm.en.johnston", "yoga-sutra", "Charles Johnston's comment on the Yoga Sūtras (1912)",
                    "1912", 2526, url, "pāda.sūtra.p<n> (paragraphs of Johnston's comment on each sūtra; "
                    "<book>.0.p<n> = Johnston's introduction to the book)", "Charles Johnston", book,
                    kind="commentary", commentary_on="yoga-sutra", tr=False)
    if finish(cm, built.cm, {url: pg_source_text(body)}, checks[:1], built.gaps == 0):
        made.append(cm.edition_id)
    return made


# ================================================================================================
# 4. Arnold, The Song Celestial (PG #2388)


def ingest_arnold() -> list[str]:
    url, body = pg_body(2388)
    page = pg_page(body, url, poetry=True)
    spec = Spec("Bhagavad Gītā (Arnold)", levels=[("chapter", "chapter")], skip_preamble=True, poetry=True,
                colophon_re=r"^HERE END(?:ETH|S)\b")
    built = build_structured(spec, [page], "prose")
    chapters = sorted({int(it.ref.split(".")[0]) for it in built.main if it.ref.split(".")[0].isdigit()})
    colophons = sum(1 for it in built.main if it.kind == "colophon")
    checks = [f"Project Gutenberg #2388; chapters found {len(chapters)} (expected 18); colophons {colophons}; "
              f"Arnold's notes {sum(1 for i in built.main if i.kind == 'note')} of {len(page.footnotes)} (kind 'note')"]
    e = pg_edition("bhagavad-gita.en.arnold", "bhagavad-gita", "The Song Celestial (Bhagavad Gītā) — Sir Edwin Arnold (1885)",
                   "1885", 2388, url, "chapter.p<n> (Arnold's verse paragraphs; NOT aligned to śloka numbers)",
                   "Sir Edwin Arnold", "The Song Celestial, or Bhagavad-Gîtâ", author="Sir Edwin Arnold",
                   notes="A free poetic rendering in blank verse, not a close translation: never quote it as the Gītā's "
                         "wording without saying so. The Project Gutenberg file is plain ASCII (no diacritics).")
    return [e.edition_id] if finish(e, built.main, {url: pg_source_text(body)}, checks,
                                    len(chapters) == 18 and colophons == 18) else []


# ================================================================================================
# 5. Paramananda, The Upanishads (PG #3283): Īśā, Kaṭha, Kena — translation + his commentary

_PART = re.compile(r"^Part (\w+)$")
_NUM = re.compile(r"^([IVXL]+)$")
_UPN = re.compile(r"^(Isa|Katha|Kena)-Upanishad$", re.I)


def ingest_paramananda() -> list[str]:
    url, body = pg_body(3283)
    page = pg_page(body, url)
    works = {"isa": ("isha-upanishad", "Īśā Upaniṣad"), "katha": ("katha-upanishad", "Kaṭha Upaniṣad"),
             "kena": ("kena-upanishad", "Kena Upaniṣad")}
    seen: Counter = Counter()
    data = {k: {"tr": [], "cm": [], "counts": Counter()} for k in works}
    cur_up, part, verse, phase = None, None, None, None
    para_k: Counter = Counter()
    issues = []

    def ref_of(n):
        if cur_up == "katha" and part:
            a, v = (1, part) if part <= 3 else (2, part - 3)
            return f"{a}.{v}.{n}", {"dcs": f"{part}.{n}"}
        if cur_up == "kena" and part:
            return f"{part}.{n}", {}
        return f"{n}", {}

    for b in page.blocks:
        t = b.text.strip()
        m = _UPN.match(t)
        if m and (b.centered or t.isupper()):
            cur_up = m.group(1).lower()
            seen[cur_up] += 1
            part, verse, phase = None, None, "intro"
            continue
        if cur_up is None:
            continue
        d = data[cur_up]
        name = works[cur_up][1]
        if t.lower() == "peace chant":
            verse, phase = ("shanti" if not any(i.ref == "shanti" for i in d["tr"]) else "shanti-end"), "chant"
            d["tr"].append(Item(verse, "verse", "", [f"{name} (Paramananda)", "Peace Chant"],
                                f"{name} (Paramananda), Peace Chant", {"source_url": url}))
            continue
        mp = _PART.match(t)
        if mp and b.centered and ordinal_value(mp.group(1)):
            part, verse, phase = ordinal_value(mp.group(1)), None, None
            continue
        mn = _NUM.match(t)
        if mn and not b.centered and number_value(mn.group(1)):
            n = number_value(mn.group(1))
            ref, alt = ref_of(n)
            verse, phase = ref, "verse"
            sec = ref.rsplit(".", 1)[0] if "." in ref else "-"
            if d["counts"][sec] + 1 != n:
                issues.append(f"{cur_up} {ref}: expected {d['counts'][sec] + 1}")
            d["counts"][sec] = n
            path = [f"{name} (Paramananda)"] + ([f"Part {part}"] if part else []) + [f"Verse {n}"]
            d["tr"].append(Item(ref, "verse", "", path, f"{name} (Paramananda) {ref}",
                                {"source_url": url, **({"alt_refs": alt} if alt else {})}))
            continue
        if t.lower().startswith("here ends this upanishad"):
            d["tr"].append(Item(f"{verse or 'end'}.colophon", "colophon", t, [f"{name} (Paramananda)", "Colophon"],
                                f"{name} (Paramananda), colophon", {"source_url": url}))
            verse, phase = None, "after"
            continue
        last = d["tr"][-1] if d["tr"] else None
        # layout of the book: the verse is the single paragraph after its numeral; the peace chant runs to
        # 'OM! PEACE! PEACE! PEACE!'; everything else is Paramananda's comment
        if phase == "verse" and last is not None and last.ref == verse and not last.text:
            last.text = t
            phase = "comment"
            continue
        if phase == "chant" and last is not None and last.ref == verse:
            last.text = (last.text + "\n\n" + t).strip()
            if re.fullmatch(r"OM!\s+PEACE!\s+PEACE!\s+PEACE!", t):
                phase = "comment"
            continue
        base = verse or {"intro": "intro", "after": "afterword"}.get(phase) or (f"{part}.0" if part else "0")
        para_k[(cur_up, base)] += 1
        k = para_k[(cur_up, base)]
        d["cm"].append(Item(f"{base}.p{k}", "commentary", t, [f"{name} (Paramananda)", f"Comment {base} ¶{k}"],
                            f"Paramananda on {name} {base} ¶{k}", {"source_url": url}))
    made = []
    src = {url: pg_source_text(body)}
    expected = {"isa": {"-": 18}, "katha": {"1.1": 29, "1.2": 25, "1.3": 17, "2.1": 15, "2.2": 15, "2.3": 18},
                "kena": None}
    for key, (work, name) in works.items():
        d = data[key]
        empty = [it.ref for it in d["tr"] if not it.text]
        d["tr"] = [it for it in d["tr"] if it.text]
        unended = [it.ref for it in d["tr"] if it.kind == "verse" and not re.search(r"[.?!:;\"')]\s*$", it.text)]
        first_cm = {}
        for it in d["cm"]:
            first_cm.setdefault(it.ref.rsplit(".p", 1)[0], it)
        lower = [r for r, it in first_cm.items() if it.text[:1].islower()]
        checks = [f"Project Gutenberg #3283; verses per section {dict(d['counts'])}; numbering issues "
                  f"{[x for x in issues if x.startswith(key)] or 0}",
                  "verse = the single paragraph after each verse numeral (the book's layout), the peace chant runs "
                  "to 'OM! PEACE! PEACE! PEACE!', all other paragraphs = Paramananda's comment; checks: numerals "
                  f"without a verse paragraph {empty or 0}, verses not ending in punctuation {unended or 0}, comments "
                  f"starting in lower case (possible verse continuation) {lower or 0}"]
        sep_ok = not empty and not unended and not lower
        exp = expected[key]
        good = not [i for i in issues if i.startswith(key)]
        if exp:
            bad = {s: (d["counts"].get(s, 0), v) for s, v in exp.items() if d["counts"].get(s, 0) != v}
            checks.append("verse counts match the usual counts" if not bad else f"verse-count differences {bad}")
            good = good and not bad
        book = "The Upanishads (Isa, Katha, Kena), translated and commentated by Swami Paramananda"
        rs = {"isa": "verse (1–18); 'shanti' = peace chant",
              "katha": "adhyāya.vallī.verse (Paramananda's Parts 1–6 = vallīs; alt_refs.dcs = part.verse)",
              "kena": "khaṇḍa.verse (Paramananda's Parts = khaṇḍas)"}[key]
        e = pg_edition(f"{work}.en.paramananda", work, f"{name} — tr. Swami Paramananda (1919)", "1919", 3283, url, rs,
                       "Swami Paramananda", book)
        if key == "kena":
            checks.append("Paramananda's own verse numbering: khaṇḍa 1 has 8 verses (his 1.3 = Śaṅkara's 1.3–1.4), "
                          "khaṇḍas 2–4 have 5, 12, 9")
        if finish(e, d["tr"], src, checks, good, strict_ok=sep_ok):
            made.append(e.edition_id)
        cm = pg_edition(f"{work}.cm.en.paramananda", work, f"Swami Paramananda's comment on the {name} (1919)", "1919",
                        3283, url, rs + "; comment paragraphs <verse ref>.p<n>; 'intro.p<n>' = his introduction, "
                        "'afterword.p<n>' = his closing summary",
                        "Swami Paramananda", book, kind="commentary", commentary_on=work, tr=False)
        if finish(cm, d["cm"], src, checks[:2], good, strict_ok=sep_ok):
            made.append(cm.edition_id)
    return made


# ================================================================================================
# 6. Tagore, Songs of Kabīr (PG #6519)


def ingest_kabir() -> list[str]:
    url, body = pg_body(6519)
    i = body.find("KABIR'S POEMS")
    text = pg.strip_italics(body[i:] if i >= 0 else body)
    poems: list[Item] = []
    cur = None
    for para in re.split(r"\n[ \t]*\n", text):
        if not para.strip() or para.strip() == "KABIR'S POEMS":
            continue
        t = para.strip()
        m = re.fullmatch(r"([IVXLC]+)", t)
        if m and number_value(m.group(1)):
            n = number_value(m.group(1))
            cur = Item(str(n), "verse", "", ["Songs of Kabīr (Tagore)", f"Poem {m.group(1)}"],
                       f"Songs of Kabīr (Tagore) {m.group(1)}", {"source_url": url})
            poems.append(cur)
            continue
        m = re.fullmatch(r"([IVX]+)\.\s*(\d+)\.\s*(.+)", t, re.S)
        if m and cur is not None and not cur.text:
            cur.extra.update(sen_ref=f"{m.group(1)}.{m.group(2)}", incipit=re.sub(r"\s+", " ", m.group(3)).strip())
            continue
        if cur is None:
            continue
        lines: list[str] = []
        for ln in para.split("\n"):
            if not ln.strip():
                continue
            ln = re.sub(r"(?<=\S)[ \t]{2,}", " ", ln)
            if ln.startswith("    ") and lines:
                lines[-1] += " " + ln.strip()     # typographic run-over line
            else:
                lines.append(ln.strip())
        cur.text = (cur.text + "\n\n" + "\n".join(lines)).strip()
    nums = [int(p.ref) for p in poems]
    checks = [f"Project Gutenberg #6519; poems {len(poems)} numbered {nums[:1]}…{nums[-1:]}; "
              f"continuous {nums == list(range(1, len(nums) + 1))}; with Kshitimohan Sen reference "
              f"{sum(1 for p in poems if 'sen_ref' in p.extra)}"]
    e = pg_edition("songs-of-kabir.en.tagore", "songs-of-kabir", "Songs of Kabīr — tr. Rabindranath Tagore (1915)", "1915",
                   6519, url, "poem number (I–C as in Tagore's book; extra.sen_ref = Kshitimohan Sen's collection ref)",
                   "Rabindranath Tagore", "Songs of Kabîr (introduction by Evelyn Underhill)",
                   notes="Sant poetry (nirguṇa bhakti): an anthology of 100 poems; Evelyn Underhill's introduction is not "
                         "included.")
    ok = nums == list(range(1, 101))
    return [e.edition_id] if finish(e, poems, {url: pg_source_text(body)}, checks, ok, strict_ok=ok) else []


# ================================================================================================
# 6b. Yājñavalkya-smṛti, Röer & Montriou (PG #21918) and Sarva-darśana-saṃgraha, Cowell & Gough (PG #34125)

_SIGNATURE = re.compile(r"(E\. B\. C\.|A\. E\. G\.)")   # translators' initials closing a chapter


def ingest_yajnavalkya() -> list[str]:
    url, body = pg_body(21918)
    a = body.index("SELECTED SLOKAS OF THE FIRST BOOK.")
    z = re.search(r"^Index\s*$", body[a:], re.M)
    page = pg_page(body[a:a + z.start()] if z else body[a:], url)
    # Book I is a selection (ślokas 1–7, 9, 10, 14, 39, 116, 326–367), hence the wide gap allowance;
    # some numbers lack the period ('129 (iv) ...', '151.--these', '175.Any')
    spec = Spec("Yājñavalkya-smṛti (Röer & Montriou)", levels=[("book", "book")], skip_preamble=True,
                max_gap=250, verse_re=r"^(\d+)(?:,\s*(\d+))?\.?(?:\s+|--|(?=[A-Z]))", unit="Śloka")
    built = build_structured(spec, [page], "verse")
    b1 = sorted(int(it.ref.split(".")[1]) for it in built.main if it.kind == "verse" and it.ref.startswith("1."))
    gaps2 = [i for i in built.issues if i.startswith("gap: 2 ")]
    checks = [f"Project Gutenberg #21918; Book I: {len(b1)} selected ślokas {b1[:12]}…; Book II: "
              f"{built.counts.get('2', 0)} ślokas (DCS adhyāya 2 has 307), numbering gaps in Book II {gaps2 or 0}"]
    dc = dcs_counts("yajnavalkya-smriti")
    if dc:
        checks.append(f"DCS: adhyāya 2 = {dc.get('2')} ślokas; Book I numbers are the Calcutta-edition śloka numbers "
                      f"of adhyāya 1 (DCS adhyāya 1 = {dc.get('1')})")
    ranges = [it.ref for it in built.main if "verse_range" in it.extra]
    if ranges:
        checks.append(f"ślokas printed together kept as one passage at the first number (extra.verse_range): {ranges}")
    notes_n = sum(1 for it in built.main if it.kind == "note")
    checks.append(f"translators' notes {notes_n} of {len(page.footnotes)} (kind 'note')")
    ok2 = built.counts.get("2", 0) == 307 and not gaps2
    e = pg_edition("yajnavalkya-smriti.en.roer-montriou", "yajnavalkya-smriti",
                   "Yājñavalkya-smṛti (Book I selections, Book II) — tr. E. Röer & W. A. Montriou (1859)", "1859",
                   21918, url, "adhyāya.śloka (Calcutta-edition numbering as printed: Book I = ācāra, selected "
                   "ślokas; Book II = vyavahāra, complete); notes <ref>.n<k>",
                   "Edward Röer and W. A. Montriou", "Hindu Law and Judicature from the Dharma-Śástra of Yájnavalkya",
                   notes="Book I is a selection of ślokas (on conduct and on the king); Book III (prāyaścitta) is not "
                         "translated. The translators' bracketed insertions are part of the printed translation.")
    return [e.edition_id] if finish(e, built.main, {url: pg_source_text(body)}, checks, False, strict_ok=ok2) else []


def ingest_sarvadarshana() -> list[str]:
    url, body = pg_body(34125)
    a = body.index("THE PROLOGUE.")
    z = body.index("THE END.", a)
    page = pg_page(body[a:z], url)
    # chapter XV's notes stand after Cowell's 'Note on the Yoga' and Appendix: parse the whole range, then
    # drop those two essays and the notes that only they reference
    cut = next(i for i, b in enumerate(page.blocks) if b.text.strip() == "NOTE ON THE YOGA.")
    dropped_refs = {f for b in page.blocks[cut:] for f in b.fnrefs}
    page.blocks = page.blocks[:cut]
    kept_refs = {f for b in page.blocks for f in b.fnrefs}
    page.footnotes = {k: v for k, v in page.footnotes.items() if k in kept_refs or k not in dropped_refs}
    sig = [b.text for b in page.blocks if _SIGNATURE.fullmatch(b.text.strip())]
    page.blocks = [b for b in page.blocks if not _SIGNATURE.fullmatch(b.text.strip())]
    spec = Spec("Sarva-darśana-saṃgraha (Cowell & Gough)", levels=[("chapter", "chapter")])
    built = build_structured(spec, [page], "prose")
    for it in built.main:                     # paragraphs before chapter I = Mādhava's prologue
        if it.ref.startswith("0.") or re.match(r"^p\d+", it.ref):
            it.ref = "prologue." + it.ref.split(".", 1)[-1] if it.ref.startswith("0.") else "prologue." + it.ref
            it.label = f"Sarva-darśana-saṃgraha (Cowell & Gough) {it.ref}"
        if it.kind == "note" and it.extra.get("anchor_ref", "").startswith("0."):
            it.extra["anchor_ref"] = "prologue." + it.extra["anchor_ref"][2:]
    chapters = sorted({int(it.ref.split(".")[0]) for it in built.main if it.ref.split(".")[0].isdigit()})
    checks = [f"Project Gutenberg #34125; prologue + chapters found {chapters} (expected I–XV; chapter XVI, on "
              f"Śaṅkara's Vedānta, is a two-line reference in Mādhava and closes chapter XV here)",
              f"translators' initials closing chapters dropped: {len(sig)}; notes {sum(1 for i in built.main if i.kind == 'note')} "
              f"of {len(page.footnotes)}",
              "Cowell's 'Note on the Yoga' and Appendix (translator's essays) are not included"]
    e = pg_edition("sarvadarshana-sangraha.en.cowell-gough", "sarvadarshana-sangraha",
                   "Sarva-darśana-saṃgraha of Mādhava — tr. E. B. Cowell & A. E. Gough (1882)", "1882", 34125, url,
                   "chapter.p<n> (chapters I–XV as in the translation; 'prologue.p<n>' = the prologue verses); "
                   "notes <ref>.n<k>", "E. B. Cowell and A. E. Gough",
                   "The Sarva-darśana-saṃgraha, or Review of the Different Systems of Hindu Philosophy",
                   notes="Doxography of sixteen systems from the Advaita standpoint (14th c.). Paragraph-level "
                         "passages; indented verse quotations keep their line breaks.")
    ok = chapters == list(range(1, 16))
    return [e.edition_id] if finish(e, built.main, {url: pg_source_text(body)}, checks, ok, strict_ok=ok) else []


# ================================================================================================
# 6c. Swami Vivekananda, Jñāna Yoga Part II (PG #72368; New York 1907)

VIVEK_LECTURES = ["INTRODUCTION", "THE SÂNKHYA COSMOLOGY", "PRAKRITI AND PURUSHA", "SÂNKHYA AND ADVAITA",
                  "THE FREE SOUL", "ONE EXISTENCE APPEARING AS MANY", "UNITY OF THE SELF",
                  "THE HIGHEST IDEAL OF JNÂNA YOGA"]


def ingest_vivekananda() -> list[str]:
    url, body = pg_body(72368)
    a = body.index("\nINTRODUCTION\n", body.index("THE HIGHEST IDEAL OF JNÂNA YOGA"))
    z = body.index("_ADVERTISEMENTS_", a)
    page = pg_page(body[a:z], url)
    items: list[Item] = []
    lec, k, seen = None, 0, []
    for b in page.blocks:
        t = b.text.strip()
        if t in VIVEK_LECTURES:
            lec, k = VIVEK_LECTURES.index(t), 0
            seen.append(lec)
            continue
        if lec is None or re.fullmatch(r"[IVX]+\.?", t):   # the lecture's roman numeral, set above its title
            continue
        k += 1
        head = "Introduction" if lec == 0 else f"Lecture {gp_roman(lec)}. {VIVEK_LECTURES[lec].title()}"
        items.append(Item(f"{lec}.p{k}", "prose", t, ["Jñāna Yoga, Part II (Vivekananda)", head, f"¶{k}"],
                          f"Vivekananda, Jñāna Yoga II {lec}.p{k}", {"source_url": url}))
    checks = [f"Project Gutenberg #72368; lectures found {seen} (expected 0–7: Introduction and lectures I–VII); "
              f"paragraphs per lecture {dict(Counter(i.ref.split('.')[0] for i in items))}",
              "the editor's preface and the publisher's advertisements are not included"]
    e = pg_edition("vivekananda-jnana-yoga-2.en.vedanta-society", "vivekananda-jnana-yoga-2",
                   "Jñāna Yoga, Part II: Seven Lectures — Swami Vivekananda (New York, 1907)", "1907", 72368, url,
                   "lecture.p<n> (0 = Introduction; 1–7 = lectures I–VII)", "Swami Vivekananda",
                   "Jnâna Yoga, Part II (Vedânta Society, New York)", kind="original", tr=False,
                   notes="Lectures delivered in New York in 1896, published 1907. English original (not a translation).")
    ok = seen == list(range(8))
    return [e.edition_id] if finish(e, items, {url: pg_source_text(body)}, checks, ok, strict_ok=ok) else []


def gp_roman(n: int) -> str:
    return pg.int_to_roman(n)


# ================================================================================================
# 7. Griffith, The Hymns of the Rigveda (Wikisource)

RV_BASE = "The Hymns of the Rigveda"
# standard Śākala counts (Vālakhilya = VIII.49–59 included)
RV_HYMNS = {1: 191, 2: 43, 3: 62, 4: 58, 5: 87, 6: 75, 7: 104, 8: 103, 9: 114, 10: 191}
RV_VERSES = {1: 2006, 2: 429, 3: 617, 4: 589, 5: 727, 6: 765, 7: 841, 8: 1716, 9: 1108, 10: 1754}


def ingest_rigveda(books: range = range(1, 11)) -> list[str]:
    items: list[Item] = []
    sources: dict[str, str] = {}
    counts: dict[str, int] = {}
    issues: list[str] = []
    missing: list[str] = []
    quality: Counter = Counter()
    formats: Counter = Counter()
    renumbered: list[str] = []
    editor_notes: list[str] = []
    odd_numbers: list[str] = []
    for bk in books:
        braw = ws_get(f"{RV_BASE}/Book {bk}", "raw")
        if braw is None:
            missing.append(f"Book {bk}")
            continue
        hymns = [t for t in subpages(braw, f"{RV_BASE}/Book {bk}") if re.search(r"/Hymn \d+$", t)]
        if not hymns:
            hymns = [f"{RV_BASE}/Book {bk}/Hymn {n}" for n in
                     sorted({int(x) for x in re.findall(r"Hymn (\d+)", braw)})]
        for ht in hymns:
            hn = int(ht.rsplit(" ", 1)[1])
            h = ws_get(ht, "render")
            if h is None:
                missing.append(ht)
                continue
            u = page_url(ht)
            sources[u] = plain_text(h)
            stanzas, titles, notes, meta = poem_stanzas(h)
            quality.update(meta.get("page_quality", []))
            fmt = meta.get("format", "?")
            formats[fmt] += 1
            title = " ".join(t for t in titles if not re.match(r"THE HYMNS OF THE RIGVEDA|BOOK THE", t))[:160]
            prefix = f"{bk}.{hn}"
            odd_numbers += [f"{prefix} '{t}'" for t in meta.get("odd_numbers", [])]
            cur, exp = None, 1
            used = set()
            note_k: Counter = Counter()
            editorial = [st for st in stanzas if any(re.search(r"--\s*JBH\.?\)?\s*$", ln) for ln in st[1])]
            if editorial:
                # a note by the e-text's editor (J. B. Hare), not Griffith's text: not a passage
                stanzas = [st for st in stanzas if st not in editorial]
                editor_notes.append(f"{prefix}: " + " ".join(editorial[0][1])[:120])
            for si, (n, lines, fns) in enumerate(stanzas):
                if n is None and cur is None:
                    n = 1          # Griffith's first verse carries no number (drop capital)
                printed = None
                nxt = stanzas[si + 1][0] if si + 1 < len(stanzas) else None
                if n is not None and not (exp <= n <= exp + 1) and nxt == exp + 1:
                    printed, n = n, exp    # misprinted number between two correct ones ('16' for 18)
                    renumbered.append(f"{prefix}.{n} (printed {printed})")
                # a larger jump is accepted when the numbering continues from it (verses absent from the e-text)
                if n is not None and (exp <= n <= exp + 1 or (n > exp and nxt in (None, n + 1))):
                    if n > exp:
                        issues.append(f"gap {prefix}: expected {exp}, found {n}")
                    exp = n + 1
                    cur = Item(f"{prefix}.{n}", "verse", "\n".join(lines),
                               ["Ṛgveda (Griffith)", f"Book {bk}", title or f"Hymn {hn}", f"Verse {n}"],
                               f"Ṛgveda (Griffith) {prefix}.{n}",
                               {"source_url": u, "ws_format": fmt, **({"hymn_title": title} if title else {}),
                                **({"printed_number": printed} if printed else {})})
                    items.append(cur)
                    counts[prefix] = counts.get(prefix, 0) + 1
                elif cur is not None:
                    cur.text += "\n" + "\n".join(lines)
                    if n is not None:
                        issues.append(f"unexpected number {n} in {prefix}")
                anchor = cur.ref if cur else prefix
                for fid in fns:
                    fn = notes.get(fid)
                    if fn and fn.text and fid not in used:
                        used.add(fid)
                        note_k[anchor] += 1
                        items.append(Item(f"{anchor}.n{note_k[anchor]}", "note", fn.text,
                                          ["Ṛgveda (Griffith)", f"Book {bk}", title or f"Hymn {hn}", "Note"],
                                          f"Ṛgveda (Griffith) {anchor}, note", {"source_url": u, "anchor_ref": anchor}))
            for fid, fn in notes.items():
                if fid not in used and fn.text:
                    note_k[prefix] += 1
                    items.append(Item(f"{prefix}.n{note_k[prefix]}", "note", fn.text,
                                      ["Ṛgveda (Griffith)", f"Book {bk}", title or f"Hymn {hn}", "Note"],
                                      f"Ṛgveda (Griffith) {prefix}, note", {"source_url": u, "anchor_ref": prefix,
                                                                             "note_on": "hymn"}))
            if cur is None:
                missing.append(f"{prefix} (no hymn text on the Wikisource page)")
    # an unnumbered verse (e.g. the last one of a hymn) stays with the verse before it: flag verses with at
    # least twice the hymn's usual number of lines
    by_hymn: dict[str, list[Item]] = {}
    for it in items:
        if it.kind == "verse":
            by_hymn.setdefault(it.ref.rsplit(".", 1)[0], []).append(it)
    long_verses = []
    for its in by_hymn.values():
        nl = sorted(t.text.count("\n") + 1 for t in its)
        med = nl[len(nl) // 2]
        long_verses += [t.ref for t in its if t.text.count("\n") + 1 >= max(4, 2 * med)]
    per_book_h = Counter(k.split(".")[0] for k in counts)
    per_book_v = Counter()
    for k, v in counts.items():
        per_book_v[k.split(".")[0]] += v
    bad_h = {b: (per_book_h.get(str(b), 0), n) for b, n in RV_HYMNS.items() if b in books and per_book_h.get(str(b), 0) != n}
    bad_v = {b: (per_book_v.get(str(b), 0), n) for b, n in RV_VERSES.items() if b in books and per_book_v.get(str(b), 0) != n}
    checks = [f"Wikisource hymn pages read {len(sources)}; missing {len(missing)} {missing[:5]}; page formats "
              f"{dict(formats)} ('poem' = transcribed from the scans, with Griffith's notes; 'pre' = older pasted "
              f"plain e-text without diacritics or notes); ProofreadPage quality of the scan pages {dict(quality)}",
              f"verses {sum(counts.values())} in {len(counts)} hymns; numbering issues {len(issues)} {issues[:6]}",
              "hymns per maṇḍala " + ("match the standard (1,028 incl. Vālakhilya)" if not bad_h else
                                      f"differ from the standard (found, expected): {bad_h}"),
              "verses per maṇḍala " + ("match the standard Śākala counts (10,552)" if not bad_v else
                                       f"differ from the standard Śākala counts (found, expected): {bad_v}"),
              "DCS rigveda-shakala refs are not verse-level for comparison (e.g. 1.1 has 10, 1.2 has 16 refs), so "
              "no per-hymn DCS comparison"]
    if renumbered:
        checks.append(f"misprinted verse numbers read in sequence (extra.printed_number): {renumbered}")
    if long_verses:
        checks.append(f"verses with at least twice their hymn's usual number of lines, which may contain an "
                      f"unnumbered verse (kept as in the e-text) ({len(long_verses)}): {long_verses[:30]}")
    if odd_numbers:
        checks.append(f"irregularly printed verse numbers in the e-text read as numbers: {odd_numbers}")
    if editor_notes:
        checks.append(f"e-text editor's notes (J. B. Hare) not taken as text: {editor_notes}")
    dvipada = {f"1.{h}": counts.get(f"1.{h}") for h in range(65, 71) if f"1.{h}" in counts}
    if dvipada:
        checks.append(f"Griffith numbers the dvipadā hymns 1.65–1.70 by paired stanzas {dvipada} where the "
                      "standard ṛc count is 10/10/10/10/10/11: refs there follow Griffith, not the ṛc numbering")
    complete = not missing and not bad_h and not bad_v and not issues
    strict = (complete and not formats.get("pre") and not quality.get(1) and not quality.get(0))
    if formats.get("pre") or quality.get(1):
        checks.append("not validated against the printed book: most hymn pages are an unproofread pasted e-text "
                      "(and some scan pages are at quality 1, not proofread)")
    e = ws_edition("rigveda-shakala.en.griffith", "rigveda-shakala", "Ṛgveda — tr. R. T. H. Griffith (2nd ed., 1896)",
                   "1896", page_url(RV_BASE), "mandala.sukta.rc", "Ralph T. H. Griffith",
                   "The Hymns of the Rigveda, translated with a popular commentary (2nd ed.)",
                   notes="Wikisource gives most hymns as an older pasted plain e-text (no diacritics, no notes; the "
                         "first word of a hymn in capitals as there; extra.ws_format='pre'); hymns already transcribed "
                         "from the scans of the 1896 edition (extra.ws_format='poem') carry Griffith's notes. "
                         "Griffith's notes ('popular commentary') are kind 'note' passages '<verse ref>.n<k>'. "
                         "Griffith follows the standard maṇḍala/sūkta/ṛc numbering of the Śākala text (Vālakhilya "
                         "hymns as VIII.49–59), so refs align with rigveda-shakala.sa.dcs; verse counts per maṇḍala "
                         "are compared with the standard counts in validation_notes.")
    return [e.edition_id] if finish(e, items, sources, checks, complete, strict_ok=strict) else []


# ================================================================================================
# driver

SKIPPED = {
    "sacred-texts.com (all targets)": "serves a Cloudflare bot challenge (HTTP 403, cf-mitigated: challenge) and its "
        "terms prohibit scraping; not accessed (coordinator instruction)",
    "Bhagavad Gītā, Sanatsujātīya, Anugītā — Telang (SBE 8, 1882)": "not on Project Gutenberg; no proofread "
        "Wikisource transcription found",
    "Manusmṛti — Bühler (SBE 25, 1886)": "not on Project Gutenberg; Wikisource has only chapter 1 transcribed",
    "Brahma-sūtra with Śaṅkara, Part II (SBE 38, 1896)": "not on Project Gutenberg; no Wikisource transcription; "
        "so brahma-sutra.*.thibaut-shankara cover 1.1–2.2 only",
    "Müller: Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Maitrāyaṇa, Kauṣītaki (SBE 1, 15)": "no Wikisource "
        "transcription pages (Māṇḍūkya is not in Müller's translation)",
    "Dharmasūtras, gṛhyasūtras, Viṣṇu/Nārada/Bṛhaspati smṛtis, Śatapatha, Keith's Taittirīya Saṃhitā, Bloomfield's "
    "Atharvaveda (SBE 2, 7, 12, 14, 26, 29, 30, 33, 41–44, 42; HOS 18–19)": "not on Project Gutenberg and not transcribed "
        "on Wikisource; raw OCR (archive.org) not used",
    "Griffith: Atharvaveda, Sāmaveda, White Yajurveda": "not ingested in this run (time; rate-limited shared IP); "
        "Wikisource availability not surveyed (no page titled 'The Texts of the White Yajurveda')",
    "Yoga-Vāsiṣṭha — V. L. Mitra (1891–99; PG #71326, 71063, 71064, 71095, 46531, 71248, 71249)": "available, not "
        "ingested in this run: 7 e-books (6.5 MB) whose chapter numbering has many irregular/misprinted roman numerals "
        "and restarts in Book VI; needs its own careful parser",
    "Aṣṭāvakra-gītā, Sāṅkhya-kārikā, Nārada-bhakti-sūtra, Tiruvācakam (Pope 1900), Kural": "no Project Gutenberg or "
        "proofread Wikisource e-text found",
    "Gospel of Sri Ramakrishna (1942)": "not public domain in the US; skipped as instructed",
}

STEPS = {"muller": ingest_muller, "thibaut": ingest_thibaut, "johnston": ingest_johnston, "arnold": ingest_arnold,
         "paramananda": ingest_paramananda, "kabir": ingest_kabir, "yajnavalkya": ingest_yajnavalkya,
         "sarvadarshana": ingest_sarvadarshana, "vivekananda": ingest_vivekananda, "rigveda": ingest_rigveda}


def run(only: list[str] | None = None) -> list[str]:
    made: list[str] = []
    for name, fn in STEPS.items():
        if only and name not in only:
            continue
        try:
            made.extend(fn())
        except Exception as ex:  # keep going; report
            REPORT[f"step:{name}"] = {"status": f"FAILED: {type(ex).__name__}: {ex}"}
            print(f"FAIL {name}: {type(ex).__name__}: {ex}", flush=True)
    REPORT["skipped"] = SKIPPED
    p = logs_dir() / "sacred_vedic_report.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    old.update(REPORT)
    p.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    return made


if __name__ == "__main__":
    for x in run(sys.argv[1:] or None):
        print(x)
