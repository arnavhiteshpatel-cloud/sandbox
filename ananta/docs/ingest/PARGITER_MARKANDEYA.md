# Pargiter, *The Mārkaṇḍeya Purāṇa* (1904): `ananta.ingest.pargiter_markandeya`

This ingester produces two editions from one scan:

* **`devi-mahatmya.en.pargiter`** (work `devi-mahatmya`) covers cantos LXXXI–XCIII, which make up the Devī
  Māhātmya. Its ref is `chapter.verse`, where chapter = canto − 80; this is the chapter numbering of the
  library's Devī Māhātmya. Each passage carries its Purāṇa ref in `extra.alt_refs`
  (`"markandeya-purana canto.verse (Pargiter)": "81.1"`).
* **`markandeya-purana.en.pargiter`** (work `markandeya-purana`) holds the other cantos, 1–80 and 94–137, plus
  the opening invocation (`0.1`). Its ref is `canto.verse`, the same shape as `markandeya-purana.sa.gretil`.

Both editions also contain:

* a heading passage per canto (`<c>.h`, Pargiter's canto title);
* Pargiter's argument (`<c>.0`, kind `summary`);
* the foot-notes, as `kind: note` passages `<ref>.n<k>` (`extra.note_on`, `extra.anchor`), never inside verse
  text.

Scope is **study**: the meta notes carry `retrieval=study`, and the passage gate is recorded on every passage
(see Results).

```
cd /home/user/sandbox/ananta && flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.pargiter_markandeya [--offline]
```

## Source and legal basis
* The source is the Internet Archive item `dli.bengal.10689.924` (Digital Library of India). Its IA date is
  1904, and the OCR'd title page reads "MARKANDEYA PURANA … PARGITER … BAPTIST MISSION PRESS … 1904". The
  ingester checks both before it parses.
* It was published in 1904, so it is PD in the US. F. E. Pargiter died in 1927, so it is PD in India
  (life+60) and in life+70 countries.
* The files used are `10689.924_djvu.txt` (raw text, sha256 in the meta) and `_djvu.xml` (layout). The XML is
  reduced once to `10689.924_lines.json.gz` (left, top, word height and text per line), its sha256 is kept,
  and the 17.6 MB XML is then deleted to save disk.
* Downloads go through `pd_scan_common.polite_get`: one request at a time, at least 2 s apart, User-Agent
  `Ananta-research/0.2 (personal offline library)`.

## Method (deterministic; no word is changed)
1. **Page layout** (`split_page`).
   * Removed from each page: the head band (running head and page number), scan specks and binder's
     signatures.
   * The foot-note block is the topmost wide gap after which the type is mostly smaller, or after which a
     marked line (`*`, `†`) in small type opens the block.
   * Margin verse numbers are recognised by their left edge, compared with the text column and with the lines
     around them, and detached from the text.
2. **Re-shot leaves.** The DLI scan photographs 13 leaves twice. `dedupe` finds them by word overlap and keeps
   the copy with more dictionary words.
3. **Cantos** (`stream`). A canto starts at its centred heading ("Canto LXXXI."). The heading is read loosely,
   and the sequence decides when it is garbled.
   * Where the OCR lost the heading, a canto is still started at the next restart of the verse count, but only
     when a title line is pending or a speaker line follows Pargiter's margin-set argument. This happened 5
     times, at cantos 4, 45, 49, 50 and 110, all listed in the report.
   * Other centred lines, such as running heads that the head band missed, are dropped and counted.
4. **Verses** (`verses_of`). Margin numbers are chained with the OCR digit-confusion map (`ia_ocr.number_chain`).
   * Pargiter numbers the *line* in which a śloka begins. The passage therefore begins at that line when the
     line opens a sentence, otherwise after the line's first sentence end.
   * If the line has no sentence end, the śloka begins mid-sentence and stays in the passage before, and
     `extra.covers` lists every śloka a passage holds. Every passage is therefore whole sentences.
   * Missing numbers are listed in `extra.quality.may_include_text_of`.
5. **Notes** are anchored by the order of the footnote marks on the page (`anchor: mark`). Failing that, a note
   goes to the verse at the foot of the page (`anchor: page`).
6. **Text cleanup.**
   * ABBYY soft hyphens (`¬`) are joined.
   * Line-end hyphens are joined unless the book's own vocabulary shows a compound.
   * Footnote marks are removed from the verse text.
   * Text is NFC-normalised.

   Every kind of change is counted in the meta notes. OCR errors stay ('tho', 'aud', 'C'apdika'), and the
   quality gate flags them. The book has no Devanagari to drop.

## Results
* **`devi-mahatmya.en.pargiter`.**
  * 561 passages: 379 verse passages (kind `prose`, because Pargiter translates into prose), 147 notes,
    13 headings and 13 arguments.
  * All 13 chapters are present (`completeness: complete`). Seven verse numbers were not read; their text is
    presumed inside the passage before them, and they are listed in `validation_notes`.
  * Highest verse per chapter against GRETIL's highest śloka (the editions differ by 0–4 verses per canto):
    77/78, 68/70, 41/44, 36/38, 76/79, 20/20, 25/26, 61/61, 39/39, 27/27, 49/51, 37/38, 17/17.
  * Refs follow Pargiter's numbering and are not forced onto GRETIL or onto `devi-mahatmya.sa.dcs`, which is
    DCS sentence-numbered and holds chapter 1 only.
* **`markandeya-purana.en.pargiter`.**
  * 4911 passages. 123 of 124 cantos are present; canto CXXXIV's heading is not in the OCR, so its text sits
    under canto 133 (`completeness: partial`).
  * Per-canto counts against GRETIL (cantos 1–93; GRETIL lacks 66–68) are in `validation_notes`.
* **Counts** (`logs/acq_d/pargiter.report.json`):
  * passage starts: 1641 at a line, 2130 after a sentence end; 2091 ślokas merged mid-sentence;
  * notes: 817 anchored by mark, 605 by page;
  * 166 verse numbers read through a one-digit OCR confusion.
* **Verbatim check.** Seeded passages were matched against the raw `_djvu.txt`, ignoring margin numbers:
  32/40 were found. All 8 misses were checked by hand. In each, a window spans a word whose hyphen halves the
  raw text separates by a page break, foot-notes or a margin number ('tbe be- / 4 wildorn icnts'). None is a
  text difference.
* **Quality gate and hand check.** See `docs/ingest/QUALITY_GATE.md` (units `pargiter-devi` and
  `pargiter-markandeya`) and `docs/phase2/changes/acq-d.md`.

Tests: `tests/test_ingest_pargiter_markandeya.py`, which builds synthetic layout pages; no network.
