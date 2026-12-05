"""Aṣṭāvakra Gītā, English translation by John Richards ("The Heart of Awareness", 2nd ed. 1996), from the
Internet Archive text of item `AshtavakraGita_201904` (a born-digital PDF; IA ran ABBYY OCR over it).

Edition `ashtavakra-gita.en.richards`: one passage per verse, ref = Richards' own 'chapter.verse' (printed after
each verse, e.g. '... Tell me this, sir. 1.1'). The speaker ('Janaka said:' / 'Ashtavakra said:') is carried
forward into extra.speaker. See docs/ingest/RICHARDS_ASHTAVAKRA.md.

Deterministic cleanup only: the printed verse number is moved from the text to the ref; lines re-joined; the
repeated book title, contents and introduction are not passages (the introduction is kept as one 'prose' passage
'intro'). OCR errors ('which is why 1 am now established') stay and are counted by the spot check.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from . import ia_ocr

INGESTER = "ananta.ingest.richards_ashtavakra"
IDENT = "AshtavakraGita_201904"
FNAME = "AshtavakraGita_djvu.txt"
EID = "ashtavakra-gita.en.richards"
SA_ED = "ashtavakra-gita.sa.dcs"
DEDICATION = re.compile(r"presented\s+to\s+the\s+public\s+domain")
LICENSE = ("Public domain by dedication. John Richards, The Heart of Awareness: Ashtavakra Gita, 2nd ed. 1996; the "
           "translator's introduction says the translation 'is presented to the public domain with his affection' "
           "(the realization.org copy reads 'Text copyright 1994 and 1997 John Henry Richards; donated by him to the "
           "public domain'). Not public domain by age: the dedication is the legal basis, in the US and in India.")
ATTRIBUTION = ("John Richards (tr.), The Heart of Awareness: Ashtavakra Gita (2nd ed., 1996), dedicated to the public "
               "domain; text from the Internet Archive item AshtavakraGita_201904.")
SPOT_CHECK = ("Spot check (2026-12-05, 30 random verses, ia_ocr.sample default seed): 0/30 serious defects, 1/30 "
              "minor (3.9 'self¬ nature', the PDF hyphen glyph, now read as a line-end hyphen), 29/30 clean. Known "
              "OCR error kept: the pronoun 'I' read as '1' in chapters 12–14 (e.g. 12.1 'which is why 1 am now "
              "established'; 13 lines). Clean enough to quote: conversation scope.")

_CHAPTER = re.compile(r"^Chapter\s+(\d{1,2})\s+(.+?)\s*$")
_SPEAKER = re.compile(r"^(Janaka|Ashtavakra)\s+said:?\s*$")
_REF = re.compile(r"(?:^|\s)(\d{1,2})\.(\d{1,3})\s*$")
_TITLE = re.compile(r"^The Heart of Awareness: Ashtavakra Gita\s*$")
SPEAKERS = {"Janaka": "Janaka", "Ashtavakra": "Aṣṭāvakra"}


def parse(text: str) -> dict:
    st: Counter = Counter()
    L = []
    for x in text.splitlines():
        x = ia_ocr.nfc(x).strip()
        if x.endswith("¬"):   # the PDF's line-end hyphen glyph ('self¬ / nature'): an ordinary line-end hyphen
            x = x[:-1] + "-"
            st["line_end_hyphen_glyphs"] += 1
        L.append(x)
    issues: list[str] = []
    i_intro = next(i for i, s in enumerate(L) if s.startswith("Translator’s Introduction")
                   or s.startswith("Translator's Introduction"))
    i_cont = next(i for i in range(i_intro, len(L)) if L[i] == "Contents")
    intro = [s for s in L[i_intro + 1:i_cont] if s and not _TITLE.match(s)]
    start = next(i for i, s in enumerate(L) if _CHAPTER.match(s) and _CHAPTER.match(s).group(1) == "1"
                 and i > i_cont + 25)
    verses: list[dict] = []
    chapters: dict[int, str] = {}
    ch, speaker, buf, buf_line = 0, None, [], None
    for i in range(start, len(L)):
        s = L[i]
        if not s:
            continue
        if _TITLE.match(s):
            st["running_titles"] += 1
            continue
        if (m := _CHAPTER.match(s)) and not buf:
            ch = int(m.group(1))
            chapters[ch] = m.group(2)
            continue
        if (m := _SPEAKER.match(s)) and not buf:
            speaker = SPEAKERS[m.group(1)]
            st["speaker_lines"] += 1
            continue
        if buf_line is None:
            buf_line = i
        m = _REF.search(s)
        if m:
            body = s[:m.start()].strip()
            if body:
                buf.append(body)
            c, v = int(m.group(1)), int(m.group(2))
            if c != ch:
                issues.append(f"line {i + 1}: printed {c}.{v} inside chapter {ch}")
            prev = [x["v"] for x in verses if x["c"] == c]
            if prev and v != prev[-1] + 1 or not prev and v != 1:
                issues.append(f"line {i + 1}: printed {c}.{v} after {c}.{prev[-1] if prev else 0}")
            if not buf:
                issues.append(f"line {i + 1}: verse {c}.{v} without text")
            verses.append({"c": c, "v": v, "lines": buf, "speaker": speaker, "line": buf_line})
            buf, buf_line = [], None
            continue
        buf.append(s)
    if buf:
        issues.append(f"text after the last numbered verse not kept: {' '.join(buf)[:80]!r}")
    return {"intro": intro, "verses": verses, "chapters": chapters, "stats": st, "issues": issues}


def build(text: str, url: str, sha: str, out_dir: Path | None = None, sanskrit_dir: Path | None = None,
          ref_vocab: set | None = None) -> dict:
    P = parse(text)
    st, verses = P["stats"], P["verses"]
    vocab = ia_ocr.Vocab(text.splitlines(), ref_vocab)
    counts = Counter(x["c"] for x in verses)
    sa_p = (sanskrit_dir or corpus_dir()) / f"{SA_ED}.jsonl.gz"
    sa = Counter(r["ref"].split(".")[0] for r in iter_passages(sa_p)
                 if re.fullmatch(r"\d+\.\d+", r["ref"])) if sa_p.exists() else Counter()
    diff = [f"ch.{c}: {counts.get(c, 0)} vs {sa.get(str(c), 0)}" for c in range(1, 21)
            if sa and counts.get(c, 0) != sa.get(str(c), 0)]
    vnotes = (f"{len(verses)} verses in {len(counts)} chapters (Richards' own chapter.verse numbers, printed after "
              f"each verse). Compared with {SA_ED}: "
              + (f"{sum(sa.values())} verses; chapter counts differ in {len(diff)} chapters ({'; '.join(diff)}) — "
                 "Richards' recension/numbering is kept, not re-aligned" if sa else "not in library")
              + f". Numbering issues {len(P['issues'])}" + (f": {'; '.join(P['issues'])}" if P["issues"] else ""))
    ed = Edition(edition_id=EID, work_id="ashtavakra-gita", title="Aṣṭāvakra Gītā — tr. John Richards (1996)",
                 lang="en", kind="translation", source_id="internet-archive", source_url=url, license=LICENSE,
                 rights_class="redistributable", attribution=ATTRIBUTION,
                 ref_system="chapter.verse as printed by Richards; 'intro' = translator's introduction",
                 author="John Richards", year="1996", script="Latn", completeness="complete",
                 validated=not P["issues"] and not diff, validation_notes=vnotes, ingester=INGESTER, notes="")
    passages = [Passage(ref="intro", text=ia_ocr.join_lines(P["intro"]), kind="prose",
                        path=["Aṣṭāvakra Gītā (Richards)", "Translator's Introduction"],
                        ref_label="Aṣṭāvakra Gītā, translator's introduction (Richards)")]
    for x in verses:
        c, v = x["c"], x["v"]
        txt = ia_ocr.join_lines(x["lines"], vocab, st)
        ex = {"source_line": x["line"] + 1, **({"speaker": x["speaker"]} if x["speaker"] else {})}
        passages.append(Passage(ref=f"{c}.{v}", text=txt, kind="verse",
                                path=["Aṣṭāvakra Gītā (Richards)", f"Chapter {c}: {P['chapters'].get(c, '')}".rstrip(": ")],
                                ref_label=f"Aṣṭāvakra Gītā {c}.{v} (Richards)", extra=ex))
    ed.notes = (f"IA text of the 1996 second edition (IA {IDENT}; raw text sha256 {sha}); born-digital PDF, IA's ABBYY "
                f"OCR layer. Mechanical cleanup only: the printed verse number moved from the end of each verse to "
                f"the ref; repeated book title removed ({st['running_titles']}); speaker lines ({st['speaker_lines']}) "
                f"carried into extra.speaker; the PDF's line-end hyphen glyph '¬' read as '-' ({st['line_end_hyphen_glyphs']}); "
                f"line ends re-joined (hyphens joined {st['hyphen_joined']}, compound hyphens kept {st['hyphen_kept']}). OCR errors "
                f"left as they are. " + SPOT_CHECK)
    with EditionWriter(ed, out_dir) as w:
        for p in passages:
            w.add(p)
    return {"passages": len(passages), "verses": len(verses), "per_chapter": dict(counts), "vs_sanskrit": diff,
            "issues": P["issues"], "stats": dict(st)}


def run() -> dict:
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    if not DEDICATION.search(text[:5000]):
        raise ValueError(f"{IDENT}: the public-domain dedication was not found in the introduction")
    if not re.search(r"JOHN RICHARDS\s+1996", text[:2000]):
        raise ValueError(f"{IDENT}: title page '... JOHN RICHARDS 1996' not found")
    return build(text, url, sha, ref_vocab=ia_ocr.reference_vocab())


if __name__ == "__main__":
    print({k: v for k, v in run().items() if k != "issues"})
