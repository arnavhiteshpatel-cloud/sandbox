# Corpus acquisition A: phase 2 changes (team acq-a)

This team worked on targets #3, #2, #1, #14 and #12 of `docs/phase2/research/ACQUISITION_PLAN.md`. Target #7
(Woods) was **not done**. There are 18 new editions and 1 extended edition. They are in `corpus/` and in
`/home/user/ananta-data/corpus/`. `library.db` was **not** rebuilt.

## 1. What changed

| edition | passages | refs aligned / expected | scope (30-passage hand spot check) |
|---|---|---|---|
| `bhagavad-gita.en.govindacharya` (#3) | 697 | 699/701 verse refs (13.1 absent in Rāmānuja's recension; 14.22 not found) | study (6/30 = 20% serious) |
| `bhagavad-gita.cm.en.ramanuja-govindacharya` (#3) | 623 | per verse + `<ch>.0` | study (6/30 = 20%) |
| 13 × `<upanishad>.en.hume` (#2) | 1,662 | Hume's numbering; count mismatches vs Sanskrit in validation_notes (BAU 7, ChU 17, Taitt 3, Ait 1, Kaṭha 1; Īśā, Praśna, Māṇḍūkya 0) | study (4/30 = 13%, sampled across all 13) |
| `brahma-sutra.en.thibaut-shankara` (#1, extended) | 216 → 552 | Part II 336/339 sūtras (3.4.50, 4.1.5, 4.1.13 not found) | conversation (Part II sūtras 0/30 serious) |
| `brahma-sutra.cm.en.thibaut-shankara-sbe38` (#1, new) | 991 | commentary + page-foot notes `<ref>.n<k>` | study (4/30 = 13%) |
| `vivekachudamani.en.madhavananda` (#14) | 900 (567 verses + 333 notes) | 580/580 of Madhavananda's numbers; GRETIL has 578 | study (3/30 = 10%; 12 minor) |
| `ashtavakra-gita.en.richards` (#12) | 299 (298 verses + intro) | 298; DCS has 303 (5 chapters differ by one) | **conversation** (0/30) |

**New code**
* `ananta/ingest/ia_ocr.py` holds the shared helpers:
  * a polite archive.org fetch: cached, one request at a time, a pause of at least 2 s, the honest User-Agent,
    and a stop on 403/429 or a bot challenge;
  * a title-page imprint check;
  * hyphen joining against the book's vocabulary and the reference vocabulary;
  * detection of Devanagari OCR debris;
  * suspect-token flags;
  * `number_chain`, a deterministic best increasing chain over OCR'd printed numbers, with one-digit misreads
    allowed only between neighbours.
* Ingest modules:
  * `ananta/ingest/govindacharya_gita.py`
  * `ananta/ingest/hume_upanishads.py`
  * `ananta/ingest/sbe38_thibaut.py`
  * `ananta/ingest/madhavananda_viveka.py`
  * `ananta/ingest/richards_ashtavakra.py`
* Docs for each module: `docs/ingest/GOVINDACHARYA_GITA.md`, `HUME_UPANISHADS.md`, `SBE38_THIBAUT.md`,
  `MADHAVANANDA_VIVEKA.md`, `RICHARDS_ASHTAVAKRA.md`.
* Tests:
  * `tests/test_ingest_ia_ocr.py`
  * `test_ingest_govindacharya_gita.py`
  * `test_ingest_hume_upanishads.py`
  * `test_ingest_sbe38_thibaut.py`
  * `test_ingest_madhavananda_viveka.py`
  * `test_ingest_richards_ashtavakra.py`

  All use synthetic fixtures and need no network.
* `catalog/works/a_…jsonl` and `b_…jsonl` have new English `known_digital_sources` (Internet Archive) entries for:
  * bhagavad-gita, gita-bhashya-ramanuja and the 13 Upaniṣads;
  * brahma-sutra and brahma-sutra-shankara-bhashya;
  * vivekacudamani and ashtavakra-gita.

  Lines were rewritten only for those works; every other line round-trips byte-identically.
* `corpus/SOURCES.md` was regenerated with `tools/corpus_sources.py` (87 → 105 editions). The diff is the 18 new
  rows plus the changed Thibaut row.

**Edit outside this team's ownership (minimal).** In `ananta/ingest/sacred_vedic.py`, `ingest_thibaut()` now calls
`sbe38_thibaut.run()` after it rebuilds the Part I Thibaut editions. Without this call, re-running that ingester
would silently drop the 336 Part II sūtras. The call is wrapped in try/except, and a failure is printed and
skipped.

## 2. Why (evidence)
* **Legal basis.** The legal basis of every edition is in its meta licence. `run()` re-checks the scanned title
  page before ingesting:
  * Govindacharya: '(A. C.) 1898' (OCR '7898').
  * Hume: Oxford 1921, with no "second edition/revised" in the front matter.
  * SBE 38: the 1896 half-title.
  * Madhavananda: Mayavati 1921.
  * Richards: the in-text dedication "presented to the public domain" and "JOHN RICHARDS 1996".
* **Death dates and India status.**
  * Hume (d. 1948), Thibaut (d. 1914) and Madhavananda (d. 1965) are PD in India. Madhavananda has been PD in India
    since 2026-01-01.
  * Govindacharya's death date is **unverified** and stated as such. The book is PD in the US (1898).
* **Raw files.** Only `_djvu.txt` and metadata were fetched, cached under `raw/archive.org/`. The sha256 of each raw
  file is in the meta notes.
* **Separate SBE 38 commentary edition.** Retrieval scope is decided per edition. Appending OCR commentary (13%
  serious defects) to the clean Gutenberg Part I commentary would have demoted Part I to study scope. The Part II
  sūtras are clean (0/30 serious), so they extend the conversation-scope sūtra edition.
* **Scope decisions.** Scope comes from 30-passage seeded spot checks, recorded in each meta's notes. An edition is
  in study scope when more than about 1 in 10 passages is seriously defective, or when OCR errors are pervasive.
* **Fidelity.** No text was generated or corrected:
  * Devanagari OCR debris is dropped and counted.
  * Numbers that were misread or read by sequence are listed in `validation_notes`.
  * Mismatches with the Sanskrit editions are reported, not forced.
* **Validation.** The editions were checked with `ananta.validate.validate_all` and `ananta.library.build` on a
  temporary `ANANTA_HOME` holding only these editions. All loaded, giving 5,724 passages. Scopes as in the table.

## 3. What remains
* **#7 Woods, *Yoga-System of Patañjali* (1914): not started.** The raw text is cached
  (`raw/archive.org/download/yogasystemofpata00wooduoft/`).
* Verify Govindacharya's death year, which decides PD status in India.
* Hume and Govindacharya are study-only. A cleaner witness, or manual proofreading, would be needed to quote
  them.
* Three SBE 38 sūtra numbers were not found in the OCR.
* `knowledge/speakers.json` has no Aṣṭāvakra rules yet. Each passage has `extra.speaker`, but the speakers table
  does not use it.
* The integrator must rebuild `library.db` to pick up these editions.
