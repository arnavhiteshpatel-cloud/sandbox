# Rāmānuja's Gītā-bhāṣya, tr. A. Govindacharya (Madras 1898): `ananta.ingest.govindacharya_gita`

Two editions from one Internet Archive scan. Both are in **study scope** (`retrieval=study`).

| edition | contents | spot check (30 random) |
|---|---|---|
| `bhagavad-gita.en.govindacharya` | Govindacharya's English rendering of the verses: 697 of 701 refs | 6/30 serious (20%), 6 minor |
| `bhagavad-gita.cm.en.ramanuja-govindacharya` | Rāmānuja's commentary in English: 623 passages (`<ch>.<v>`, `<ch>.0` = proem or chapter introduction) | 6/30 serious (20%), 6 minor |

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.govindacharya_gita
```
The run is re-runnable. The raw file is cached under `raw/archive.org/download/india.history.resource.74429/`, and
a second run fetches nothing.

## Source and legal basis
* The source is IA `india.history.resource.74429` (Asiatic Society of Mumbai copy), file `74429_djvu.txt` only.
* The title-page imprint is "(A. C.) 1898". The OCR reads it as "7898". The preface is dated "Mysore, 10th
  December 1898". `run()` checks the imprint in the scanned front matter.
* US: published in 1898, so it is public domain.
* India: Govindacharya's death year was **not verified** in this work. The meta licence says so. The book is PD
  in India if he died in 1965 or earlier.

## Refs
* Refs use the library's 701-verse count. Rāmānuja's recension has no Arjuna question at 13.1, so the book's
  chapter 13 is mapped as book 13.n → 13.(n+1). 13.1 is absent by nature of the source.
* 14.22 was not found.
* Verse numbers are chosen as the best increasing chain of printed numbers. The text of each candidate verse is
  cross-checked against Besant's translation (`bhagavad-gita.en.besant`), which is used only to choose between
  neighbouring numbers. No text is taken from it.

## Cleanup (deterministic; recorded in the meta notes)
* Removed: running heads and page numbers.
* Page-foot footnotes go to `extra.footnotes`. The OCR interleaves the two printed columns, and they are kept as
  read.
* The garbled Devanagari verse openings (pratīka lines ending "&c.") and other Devanagari debris are dropped and
  counted.
* Line-end hyphens are joined, except compounds attested in the book or in the reference vocabulary.
* Paragraphs are re-joined across page breaks.
* OCR errors are not corrected.

## Known defects
Of the 30 spot-checked verses, 6 are seriously defective:
* 3 are cut short at a page break;
* 1 has page-foot notes merged in;
* 2 have OCR debris inside the sentence.

The commentary has interleaved two-column footnotes in places.

Tests: `tests/test_ingest_govindacharya_gita.py`. Shared helpers: `ananta/ingest/ia_ocr.py`, tested in
`tests/test_ingest_ia_ocr.py`.
