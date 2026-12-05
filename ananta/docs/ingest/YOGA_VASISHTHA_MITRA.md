# Mitra, *The Yoga-Vásishtha Mahárámáyana* (1891–1899): `ananta.ingest.yoga_vasishtha_mitra`

Produces `yoga-vasishtha.en.mitra` (work `yoga-vasishtha`). It has 28,101 passages and every chapter of all six
books: I 33, II 20, III 122, IV 62, V 93, VI pūrvārdha 128, VI uttarārdha 216. Scope is **conversation**.

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.yoga_vasishtha_mitra [--offline]
```

## Sources and legal basis
* The text comes from seven Project Gutenberg e-texts on the PGLAF mirror (`pd_scan_common.pg_text`, ≥2.5 s
  apart, cached under `raw/gutenberg.pglaf.org/`):

  | ebook | contents |
  |---|---|
  | #71326 | I, II, III 1–50 |
  | #71063 | III 51–122 |
  | #71064 | IV, V 1–53 |
  | #71095 | V 54–93 |
  | #46531 | VI pūrvārdha |
  | #71248 | VI uttarārdha 1–105 |
  | #71249 | VI uttarārdha 106–216 |

  The meta notes give a sha256 checksum for each.
* Mitra's translation was published in Calcutta in 1891–99, so it is PD in the US. Distributed Proofreaders
  transcribed it from the 1999 LPP photographic reprint, using the 1978 Bharatiya reprint where the scan was poor.
  Neither reprint adds authorship.
* **Mitra's death year was not verified.** India and EU status is "likely PD", as in the plan.
* The transcribers made some edits. They corrected obvious misprints, normalised some Sanskrit accents, and
  inserted missing words in `<...>`. The ingester keeps all of these and records them in the meta notes.

## Refs
* The ref is `<book>.<chapter>.<verse>` in Mitra's vulgate numbering. Book VI is cited as `6.1.<ch>.<v>`
  (pūrvārdha) and `6.2.<ch>.<v>` (uttarārdha), the usual citation form of the vulgate.
* Mitra prints verse 1 of a chapter without a number, and those passages carry `extra.number_printed: false`.
* A range "2-3." is one passage, with `extra.covers`.
* Sub-verses ("43a.", "45<a>.") stay inside their verse.
* `mokshopaya.sa.gretil` is the Mokṣopāya critical text, and its numbering differs. The edition therefore has its
  own `ref_system` and is not aligned with it.

## Method (deterministic; no word changed)
* **Chapter headings.** Contents entries are recognised by page numbers or adjacent headings and skipped.
  Headings in variant forms ("Chapter LXX.", "CHAPTER. XV.", "CHAPTER XXXIII.[17]", a title on the next line)
  are accepted.
* **Chapter numbers.** The printed numeral is used when it continues the sequence. Otherwise the chapter takes
  the next number in sequence, and the printed numeral goes to `extra.printed_chapter`. This happened 4 times:
  V "LX"=40, VI.2 "CV"=115, "CLVIX"=159, "CCIL"=202.
* **Moved out of the verse text:**
  * Chapter titles go to `path` and `extra.chapter_title`.
  * Section headings go to `extra.section`.
  * Mitra's "Argument" summaries go to `extra.chapter_argument` on the chapter's first passage.
* **Moved to `extra.footnotes`** of the passage they belong to:
  * Footnotes, in both layouts: `[1] …`, and `Footnote 1:` + text.
  * Paragraphs that are wholly Mitra's bracketed explanations or headed "Gloss" or "Commentary".
  * His "NOTES:" after a chapter.
  * Tables.
  * Sanskrit lines printed between verses.
* **Kept in the verse text:**
  * Parenthetical glosses inside a verse, because they are part of his printed translation.
  * Devanagari words in his sentences.
* **Speaker lines.** A speaker line ("7. Agasti replied:--") and the paragraph after it form one passage.
* **Verse numbers:**
  * A number printed inside the previous paragraph is split off only when it is exactly the next number (5 cases).
  * Numbers supplied by the transcriber ("<21.>") are accepted and flagged.
  * Mitra's own skips and repeats (10) are listed in the ingest report. The one repeated number becomes `ref~2`.
* **Removed or dropped:** PG boilerplate, front matter (prospectus, preface, introduction, contents), italics
  underscores, closing essays ("CONCLUSION", genealogy), and the PG end notes.

## Quality and scope
* Verbatim check: 40/40 seeded passages were found in the PG text (8-word windows).
* Suspect-token rate is 1.60%. These are mostly Sanskrit names and archaic spellings.
* Hand spot check of 30 seeded passages (`logs/acq_b/yoga-vasishtha.en.mitra.spotcheck.txt`): **0/30
  transcription defects**. Mitra's English is archaic and dense, but it is accurately transcribed, so the edition
  is in conversation scope.

Tests: `tests/test_ingest_yoga_vasishtha_mitra.py`.
