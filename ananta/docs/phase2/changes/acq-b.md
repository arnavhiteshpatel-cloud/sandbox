# Corpus acquisition B: phase 2 changes (team acq-b)

This team worked on targets #4, #13, #8, #11, #15 and #5 of `docs/phase2/research/ACQUISITION_PLAN.md`. Seven
new editions are in `corpus/` (and copied to `/home/user/ananta-data/corpus/`). `library.db` was **not** rebuilt;
the integrator rebuilds it.

## 1. What changed

| edition | passages | refs | scope (hand spot check, 30 random passages) |
|---|---|---|---|
| `manusmriti.en.buhler` | 2649 | 2649/2684 ślokas in Bühler's numbering; the missing numbers are listed in the meta | study (12/30 = 40% defective) |
| `ramcharitmanas.en.growse` | 977 | Growse's dohā numbering (`<book>.<dohā>`, `<n>+`, `<book>.0`, `<book>.colophon`) | study (25/30 = 83%) |
| `yoga-vasishtha.en.mitra` | 28,101 | `b.ch.v` (VI as `6.1`/`6.2`); every chapter of all 6 books | **conversation** (0/30) |
| `narada-bhakti-sutra.en.sturdy` | 84 | 84/84 sūtras | study (11/30) |
| `narada-bhakti-sutra.cm.en.sturdy` | 118 | `<first sūtra>.p<n>`, `intro.p<n>`; kind `commentary` | study (19/30) |
| `shandilya-bhakti-sutra.en.cowell` | 98 | 98/100 aphorisms (26 and 76 not in the scan's markers) | study (25/30) |
| `shandilya-bhakti-sutra.cm.en.svapneshvara-cowell` | 525 | `<aphorism>.p<n>`; kind `commentary-translation` | study (22/30) |

**New code**
* `ananta/ingest/pd_scan_common.py` is a shared, polite fetcher for archive.org and the PGLAF mirror. It covers:
  * one request at a time, a pause of at least 2 s, and the honest User-Agent; a 403 or 429 stops the run
  * title-page and date checks
  * OCR digit candidates
  * hyphen joining with counts
  * a vocabulary-based suspect-token defect rate
  * seeded sampling and spot-check sheets
  * DjVu XML paragraph and line geometry, with body/note classification
* Four ingest modules, each re-runnable with `--offline` from the cached raw files:
  * `ananta/ingest/manu_buhler.py`
  * `ananta/ingest/growse_tulsidas.py`
  * `ananta/ingest/yoga_vasishtha_mitra.py`
  * `ananta/ingest/bhakti_sutras.py`
* Docs for each module: `docs/ingest/MANU_BUHLER.md`, `GROWSE_TULSIDAS.md`, `YOGA_VASISHTHA_MITRA.md`,
  `BHAKTI_SUTRAS.md`.
* `catalog/works/*.jsonl` has new English `known_digital_sources` entries for manusmriti, ramcharitmanas,
  yoga-vasishtha, narada-bhakti-sutra and shandilya-bhakti-sutra.
* `corpus/SOURCES.md` was regenerated with `tools/corpus_sources.py`. The diff is only the 7 new rows and the
  count (80 → 87).

## 2. Why (evidence)
* **Fidelity.** Cleanup is deterministic only: running heads, page numbers, hyphenation, foot-note separation and
  scan stamps. Each kind is counted in the meta.
  * Garbled Devanagari and transliteration OCR is dropped and counted. This applies to SBE italics in Manu and to
    Sturdy's quotation transliterations.
  * No word was changed; OCR errors stay in the text and are measured.
  * Each edition passed a verbatim check: 30–40 seeded random passages were found word-for-word in the raw OCR.
* **Scope.** Six editions go to study scope because the hand spot checks found 37–83% of passages with visible OCR
  damage (sheets in `logs/acq_b/*.spotcheck.txt`).
  * Mitra's Yoga-Vāsiṣṭha is a proofread PG transcription with 0/30 defects, so it is in conversation scope.
* **Manu.** The meta notes say it is a dharmaśāstra whose caste and gender prescriptions are historically
  situated and must be contextualised, not quoted as guidance. The edition is in study scope.
* **Alignment.** None of the editions are aligned to a Sanskrit/Awadhi edition. Each has its own `ref_system`:
  * Manu adhyāya counts differ from `manusmriti.sa.dcs` (1: 119 vs 145; 9: 336 vs 332; 11: 265 vs 266).
  * Growse's dohā counts differ from the Gītā Press numbering in Books I, II, III, VI and VII.
  * Mitra follows the vulgate, while `mokshopaya.sa.gretil` uses the critical numbering.
  * No Sanskrit edition of either bhakti-sūtra is held.
  * The mismatches are reported in each meta's `validation_notes`.
* **Licences.** The editions were published between 1878 and 1914 and are PD in the US. Two caveats are recorded
  in the meta:
  * Sturdy died in 1957, so his translation is not yet PD in life+70 countries.
  * Mitra's death year was not verified.

## 3. Tests added
All tests use synthetic fixtures and make no network calls. `tests/djvu_fixture.py` builds the fixtures.
* `tests/test_ingest_manu_buhler.py`
* `tests/test_ingest_growse_tulsidas.py`
* `tests/test_ingest_yoga_vasishtha_mitra.py`
* `tests/test_ingest_bhakti_sutras.py`

The 7 editions were loaded into a temporary library (`library.build` with a temporary ANANTA_HOME), with this
result:
* 32,552 passages in total
* scopes as above
* commentary editions linked with `commentary_on`

## 4. Caveat for the integrator
`ananta/validate.py` has a `manusmriti` outline (12 adhyāyas) with no `sources` restriction. Running
`validate_all` would therefore re-mark `manusmriti.en.buhler` as **complete**, although 2649 of 2684 ślokas were found. The
ingester's own value is `partial`. Consider adding a `verses` count or a `sources` restriction (not changed here;
not owned).

## 5. What remains
* **#15 Bühler dharmasūtras (SBE 2/14):** not done. Items: SBE 2 is `sacredlawsofry01oxfo`; the 1898 reprint
  `sacredlawsofarya00buhliala` has both parts.
* **#5 Subba Rau Bhāgavata (1928):** not done. Items: `in.ernet.dli.2015.272624` and `in.ernet.dli.2015.273815`.
* **Sinha's Nārada Bhakti-sūtra (1917):** not done. PD status not re-checked; translator's death year unknown.
* **Growse:** 2 of 7 book colophons were not found. Dohā gaps are listed per book in the meta.
* **Cowell:** aphorisms 26 and 76 are missing because the scan is damaged there.
