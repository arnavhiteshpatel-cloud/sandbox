# Thibaut, SBE 38 (Śaṅkara on Brahma-sūtra 2.3–4.4, Oxford 1896): `ananta.ingest.sbe38_thibaut`

This module extends the Project Gutenberg Part I editions (SBE 34) with Part II from IA OCR.

| edition | change | scope |
|---|---|---|
| `brahma-sutra.en.thibaut-shankara` | +336 Part II sūtras (2.3.1–4.4.22), 552 passages in all; title now "(SBE 34, 1890; SBE 38, 1896)" | conversation (Part II sūtra spot check 0/30 serious, 7 minor) |
| `brahma-sutra.cm.en.thibaut-shankara-sbe38` | **new**: Part II commentary, 991 passages; page-foot notes as `<para ref>.n<k>` | study (4/30 = 13% serious) |

The Part I commentary edition `brahma-sutra.cm.en.thibaut-shankara`, a clean Gutenberg e-text, is **not touched**.

The OCR commentary is a separate edition because retrieval scope is decided per edition. Merging it into Part I
would have demoted the clean Part I text to study scope.

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.sbe38_thibaut
```
`ananta.ingest.sacred_vedic.ingest_thibaut` calls `sbe38_thibaut.run()` after it rebuilds the Part I editions.
Without that call, re-ingesting Part I would silently drop Part II. A failure is printed and skipped.

## Source and legal basis
* The source is IA `mlbd.sacredbooksofeas0038unse`, file `_djvu.txt`. This is the Motilal Banarsidass facsimile
  reprint of the 1896 Clarendon Press volume. Only the 1896 text is used, not the reprint's own front matter.
* `run()` checks:
  * the IA metadata date (1896);
  * the half-title `VEDANTA-SŪTRAS PART II … GEORGE THIBAUT`.
* Thibaut died in 1914, so the text is PD in the US and in India.

## Counts
Sūtras per pāda, compared with Śaṅkara's division (`COUNTS`):
* 336 of 339 found.
* 3.4.50, 4.1.5 and 4.1.13 were not found. Their printed numbers are lost in the OCR. Their text stays inside the
  preceding sūtra's commentary.
* The edition is marked `partial` and `validated: false`, with every numbering issue listed.

## Cleanup (deterministic)
Removed and counted:
* running heads (`VEDĀNTA-SŪTRAS`, `II ADHYĀYA, 3 PĀDA, 2.`);
* signature marks (`(38) R`);
* page-top OCR debris;
* the "Reverence to the highest Self" lines.

Separated:
* Page-foot notes are separated and anchored to the paragraph in which the page ends. They become note passages
  `<ref>.n<k>`, with `extra.note_label` and `extra.anchor_ref`.

Joined:
* Sūtras printed over several OCR blocks are joined.
* Paragraphs are re-joined across pages.
* Line-end hyphens are joined using the book's vocabulary.

Numbers and errors:
* Sūtra numbers come from `ia_ocr.number_chain`, plus gap fill by sequence when the count fits.
* OCR errors are not corrected. Diacritics stay as OCR'd (á/â), unlike Part I's slash convention.

Tests: `tests/test_ingest_sbe38_thibaut.py`.
