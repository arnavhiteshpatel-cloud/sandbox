# Bühler, *The Sacred Laws of the Āryas* (SBE 2 and 14): `ananta.ingest.buhler_dharmasutras`

One scan gives four editions, one per work:

| edition | work | ref | sūtras | passages (with notes) | sections found/DCS |
|---|---|---|---|---|---|
| `apastamba-dharmasutra.en.buhler` | `apastamba-dharmasutra` | praśna.khaṇḍa.sūtra | 1348 | 1917 | 61/61 |
| `gautama-dharmasutra.en.buhler` | `gautama-dharmasutra` | praśna.adhyāya.sūtra | 984 | 1564 | 28/28 |
| `vasishtha-dharmasutra.en.buhler` | `vasishtha-dharmasutra` | adhyāya.sūtra | 1019 | 1508 | 30/30 |
| `baudhayana-dharmasutra.en.buhler` | `baudhayana-dharmasutra` | praśna.kaṇḍikā.sūtra (III–IV: praśna.adhyāya.sūtra) | 1233 | 1830 | 57/57 |

* **Ref shapes** are those of the DCS Sanskrit editions already in the library (`*-dharmasutra.sa.dcs`).
* **Gautama.** Bühler's chapters I–XXVIII map onto the DCS division: praśna 1 holds adhyāyas 1–9, praśna 2
  holds 1–9, and praśna 3 holds 1–10. Bühler's own `chapter.sūtra` is kept in `extra.alt_refs`.
* **Notes.** Bühler's foot-notes are `kind: note` passages `<ref>.n<k>`.
* **Scope.** All four are **study** scope, for content: `quality_gate.STUDY_FOR_CONTENT` holds them for the
  same reasons acq-b gave for Manu. Every meta also carries a context note on varṇa, women and punishments.

```
cd /home/user/sandbox/ananta && flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.buhler_dharmasutras [--offline]
```

## Source and legal basis
* **Source.** Internet Archive `sacredlawsofarya00buhliala` (University of California Libraries). It is the
  American edition (New York: Christian Literature Company, 1898), with both parts in one volume. Part I is in
  its revised 2nd edition.
* **Date checks.** The IA date is 1898. The OCR'd title page reads "SACRED LAWS OF THE ARYAS … GEORG BÜHLER …
  1898". The ingester checks both.
* **Legal basis.** Published in 1898, so it is PD in the US. Bühler died in 1898, so it is PD in India and in
  life+70 countries.
* **Raw files.** `_djvu.txt` and `_djvu.xml`; their sha256 sums are in the meta notes. The XML (18.8 MB) was
  deleted after the build to save disk, so `--offline` re-runs need it fetched again.

## Method (deterministic; no word is changed)
1. **Body text vs. foot-notes.** `pd_scan_common.classify_page` separates them by type size and line pitch,
   helped by the sūtra sequence. A section heading resets the sequence. This includes a heading that the OCR
   ran into the first sūtra's paragraph, which is split off (5 cases).
2. **Section headings.**
   * The headings are "PRASNA I, PATALA 1, KHANDA 1.", "PRASNA II, ADHYAYA 4, KANDIKA 7." and "CHAPTER XIII.".
     They are read loosely and kept in step with the DCS section list.
   * The heading's own number is used when it lies 1–3 sections ahead. Otherwise the sequence decides (13
     cases).
   * One heading was misread: Āp. "KHANDA 16" stood for 15. Its sūtras are relabelled when the real heading
     repeats.
   * "CHAPTER XI I L" is read as XIII.
   * One unreadable heading is started by a sūtra-1 restart that the next two numbers confirm.
3. **Sūtra numbers.**
   * Read through the OCR digit-confusion map.
   * A gap of up to 3 is accepted from a clean number. A gap of up to 9 is accepted when the next two numbers
     confirm it.
   * Gaps are listed in the build report (`logs/acq_d/buhler_dharmasutras.report.json`).
   * 16 repeated numbers get a `~2` ref suffix.
4. **Notes** attach to the sūtra whose number they start with, among the sūtras on that page and the one
   before. The form "15. 3." (khaṇḍa, sūtra) is also understood.
   * Note text that cannot be attached is not output: 291 paragraphs, Bühler's comments only, counted in the
     report.
5. **Removed:** running heads (686) and scan specks (293). End-of-line hyphenation is joined (1363).
   Introductions and the index are excluded. OCR errors stay as printed, including SBE italic transliteration
   artefacts ('Brahma«a', 'Kr/sh»apa«/ita'), and the quality gate flags them.

## Results
* **Verbatim check.** Seeded sūtras were matched against the raw `_djvu.txt`:
  * Āpastamba: 30/30;
  * Gautama: 30/30;
  * Vasiṣṭha: 29/30;
  * Baudhāyana: 28/30.
* **Section counts.** Every DCS section is found in every work. Bühler's sūtra counts differ from the DCS
  sentence counts in some sections, mostly Āp. 1.1–1.10 and Gautama 1.1, 1.4 and 3.1. These differences are
  listed per section in `validation_notes`.
  * Refs share the DCS *shape* but carry Bühler's numbers. They are **not** claimed to align sūtra by sūtra.
  * All four editions are `completeness: partial`, because some numbers are not found.
* **Quality gate and hand check.** Unit `buhler-dharmasutras`; see `docs/ingest/QUALITY_GATE.md` and
  `docs/phase2/changes/acq-d.md`.

Tests: `tests/test_ingest_buhler_dharmasutras.py`, which uses synthetic DjVu pages from
`tests/djvu_fixture.py`; no network.
