# Corpus acquisition D: phase 2 changes (team acq-d)

This team worked on targets #6 (Pargiter, *Mārkaṇḍeya Purāṇa*) and #15 (Bühler, *Sacred Laws of the Āryas*)
of `docs/phase2/research/ACQUISITION_PLAN.md`. Target #9 (Sitarama Sastri & Jha, Upaniṣads with Śaṅkara) was
**not started**, for lack of time.

Six new editions are in `corpus/` and in `/home/user/ananta-data/corpus/`. `library.db` was **not** rebuilt; the
integrator rebuilds it.

## 1. What changed

| edition | passages | refs | gate admits | hand-checked precision (admitted) | scope |
|---|---|---|---|---|---|
| `devi-mahatmya.en.pargiter` | 561 (379 verse passages, 147 notes, 13 headings, 13 arguments) | `chapter.verse`, chapters 1–13 = cantos 81–93, all present; Purāṇa ref in `extra.alt_refs` | 69/378 | **49/60 = 0.817** | study |
| `markandeya-purana.en.pargiter` | 4911 | `canto.verse` (GRETIL shape); 123/124 cantos (CXXXIV heading lost in the OCR) | 604/3407 | **44/60 = 0.733** | study |
| `apastamba-dharmasutra.en.buhler` | 1917 (1348 sūtras) | `praśna.khaṇḍa.sūtra`, 61/61 DCS sections | 1054/1917* | unit `buhler-dharmasutras`: **55/60 = 0.917** | study (content) |
| `gautama-dharmasutra.en.buhler` | 1564 (984 sūtras) | `praśna.adhyāya.sūtra`, 28/28 (Bühler chapter in `alt_refs`) | 799/1564* | (same unit) | study (content) |
| `vasishtha-dharmasutra.en.buhler` | 1508 (1019 sūtras) | `adhyāya.sūtra`, 30/30 | 722/1508* | (same unit) | study (content) |
| `baudhayana-dharmasutra.en.buhler` | 1830 (1233 sūtras) | `praśna.kaṇḍikā.sūtra`, 57/57 | 732/1830* | (same unit) | study (content) |

\* All passages, notes included. For the sampling unit the gate admits 2854 of 4584 chunkable sūtra passages.

**Why the scopes are what they are.**
* All six editions are below acq-c's target of 0.97 precision on admitted passages, so all are study.
* The Pargiter OCR comes from the Digital Library of India and has real-word substitutions that the gate
  cannot see. The hand check found 'bad' for 'had', 'hit' for 'his', 'hound' for 'bound', 'month' for 'mouth'
  and 'Tama' for 'Yama'.
* The dharmasūtras stay study for content whatever their precision. They are in `STUDY_FOR_CONTENT`, for the
  same reasons acq-b gave for Manu, and a context note is in every meta.
* `REF_CONSUMERS_HONOUR_GATE` was left unchanged.

**Refs.**
* **Pargiter refs** follow Pargiter's printed verse numbers.
  * His DM highest numbers per chapter are within 0–4 of GRETIL's: 77/78, 68/70, 41/44, 36/38, 76/79, 20/20,
    25/26, 61/61, 39/39, 27/27, 49/51, 37/38 and 17/17.
  * Per-canto counts are in `validation_notes`, and no verse-by-verse alignment is claimed.
  * Pargiter numbers the *line* in which a śloka begins. A passage is therefore always made of whole sentences,
    and a śloka that begins mid-sentence shares the passage before it (`extra.covers`).
* **Bühler refs** take the DCS *shape* but carry Bühler's numbers. They are not claimed to align with the DCS
  sentence numbering: Āp. 1.1–1.10 and Gautama 1.1, 1.4, 2.1 and 3.1 differ by a lot, and the differences are
  listed in `validation_notes`.

**New code**
* `ananta/ingest/pargiter_markandeya.py` handles:
  * the page layout from the IA djvu XML, reduced to a small `_lines.json.gz`; the XML was deleted;
  * margin verse numbers;
  * 13 re-shot duplicate leaves;
  * canto detection, including 5 cantos whose heading the OCR lost;
  * sentence-safe verse segmentation;
  * foot-notes anchored by mark or page;
  * a verbatim check that ignores margin numbers.
* `ananta/ingest/buhler_dharmasutras.py` handles:
  * body vs. notes, using `pd_scan_common.classify_page` with a sūtra-sequence bias;
  * the four works in one volume;
  * loosely read section headings, kept in step with the DCS section list, including a relabel for a misread
    heading, a heading glued to sūtra 1 and "CHAPTER XI I L";
  * sūtra numbers, with gap jumps confirmed by look-ahead;
  * notes.
* `ananta/ingest/quality_gate.py` was edited minimally:
  * units `pargiter-devi`, `pargiter-markandeya` and `buhler-dharmasutras`;
  * their `VALIDATION` entries;
  * four `STUDY_FOR_CONTENT` entries.
* Catalog: an Internet Archive English `known_digital_sources` entry was added to `markandeya-purana`,
  `devi-mahatmya` (both catalog lines) and the four dharmasūtra works. No other line changed.
* Docs: `docs/ingest/PARGITER_MARKANDEYA.md` and `docs/ingest/BUHLER_DHARMASUTRAS.md`. Rows were added to the
  results table in `docs/ingest/QUALITY_GATE.md`. `corpus/SOURCES.md` was regenerated.

## 2. Evidence
* **Hand checks.** Samples and per-passage judgments are in
  `/home/user/ananta-data/logs/acq_d/<unit>.qg3-validation[.judgments].json`. The seed is 20261209, with 60
  admitted passages each, judged by the QUALITY_GATE.md standard. For sūtras, a short sūtra that is a whole
  sūtra is not counted as a fragment. The rejected stratum was not hand-checked, so recall is not estimated.
* **Verbatim checks** (seeded passages found word-for-word in the raw `_djvu.txt`):
  * Bühler: 30/30, 30/30, 29/30 and 28/30;
  * Pargiter: 32/40, ignoring margin numbers. All 8 misses were inspected; each is a hyphenated word split by a
    page break or a margin number in the raw text.
* **Build reports:** `logs/acq_d/pargiter.report.json` and `logs/acq_d/buhler_dharmasutras.report.json`.
* **Legal.**
  * Pargiter, 1904 (d. 1927), and Bühler, 1898 (d. 1898), are both PD in the US and India.
  * The title pages and IA dates were checked by the ingesters.
  * archive.org was the only host used: one request at a time, 2 s or more apart, with the brief's User-Agent.
* **Loader check.** The 6 new editions and their 6 Sanskrit counterparts were loaded with `library.build` into a
  temporary `ANANTA_HOME`. The real `library.db` was not touched. Results:
  * 21,667 passages, with no duplicate pids;
  * all six new editions are `retrieval = study`;
  * chunks built: DM 106, MP 1244, Āp 209, Gaut 129, Vas 173, Baudh 240.

## 3. Tests added
* `tests/test_ingest_pargiter_markandeya.py` uses synthetic layout pages. It covers:
  * the head, margin-number and foot-note split;
  * `split_point`;
  * cantos, verses and `covers`;
  * note anchoring;
  * the joins;
  * the verbatim check.
* `tests/test_ingest_buhler_dharmasutras.py` uses synthetic DjVu pages from `tests/djvu_fixture.py`. It covers:
  * section headings, including the misread-heading relabel and the heading glued to its sūtra;
  * the Āpastamba→Gautama switch;
  * notes kept out of the text;
  * the heading patterns.

## 4. What remains
* **#9** (Sitarama Sastri & Jha) was not started.
* **Pargiter, MP.** Canto CXXXIV's text sits under canto 133. 7 DM verse numbers were not read; their text is
  presumed inside the passage before them, as listed in `validation_notes`.
* **Bühler.**
  * 291 unattached note paragraphs, Bühler's comments only, are not output.
  * 16 repeated sūtra numbers carry `~2` refs.
  * The raw `_djvu.xml` was deleted to save disk, so a re-run downloads it again.
* **Integrator.**
  * `ananta/validate.py` has no outlines for these works, so `validate_all` will not re-mark their completeness.
  * The `markandeya-purana` work now has an English edition, but only in study scope.
