# Bhakti-sūtras (Sturdy 1896; Cowell 1878): `ananta.ingest.bhakti_sutras`

This module produces four editions. All four are in **study scope** (`retrieval=study`) because the OCR is too
damaged to quote in conversation.

| edition | work | contents | hand spot check (30 random) |
|---|---|---|---|
| `narada-bhakti-sutra.en.sturdy` | narada-bhakti-sutra | 84/84 sūtras | 11/30 defective |
| `narada-bhakti-sutra.cm.en.sturdy` | narada-bhakti-sutra (commentary) | Introduction + commentary, 118 paragraphs | 19/30 |
| `shandilya-bhakti-sutra.en.cowell` | shandilya-bhakti-sutra | 98/100 aphorisms (26 and 76 not found) | 25/30 |
| `shandilya-bhakti-sutra.cm.en.svapneshvara-cowell` | shandilya-bhakti-sutra (commentary-translation) | Svapneśvara's commentary, 525 paragraphs; Cowell's foot-notes in `extra.footnotes` | 22/30 |

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.bhakti_sutras [--offline]
```
`--offline` re-parses the cached raw files and fetches nothing. The run report is written to
`logs/acq_b/bhakti_sutras.report.json`, and the spot-check sheets to `logs/acq_b/<edition>.spotcheck.txt`.

## Sources and legal basis
* **Sturdy, *Nárada Sútra: An Inquiry into Love*** (London: Longmans, Green, 1896). The source is IA
  `nradastraaninqu00sturgoog`, a Google scan of a Harvard copy marked NOT_IN_COPYRIGHT. The title page was read
  from the OCR (NARADA; STURDY; LONGMANS; 1896).
  * It is PD in the US. Sturdy died in 1957, so it is PD in India (life + 60) but **not yet in life + 70
    countries (until 2028)**. The meta license says so.
* **Cowell, *The Aphorisms of Śáṇḍilya, with the commentary of Swapneśwara*** (Calcutta: Asiatic Society of
  Bengal, Bibliotheca Indica, 1878). The source is IA `aphorismsilyawi00svapgoog`. Cowell died in 1903, so it is
  PD everywhere. The title page was read the same way.
* Only the `_djvu.txt` and `_djvu.xml` files were fetched, one request at a time with a ≥2 s pause, and they are
  cached under `raw/archive.org/`. Their sha256 checksums are in the meta notes. The Google front page and the
  "Digitized by Google" stamps are dropped and counted.
* **Sinha's Nārada translation (1917) was not ingested.** Its PD status was not re-checked.

## Refs
* Sturdy sūtras use `1`…`84`, Sturdy's numbering (the usual count).
* Sturdy's commentary is cited as `<first sūtra of the group>.p<n>`. He comments on groups of sūtras, and
  `extra.covers` lists the group. `intro.p<n>` is his Introduction.
* Cowell aphorisms use `1`…`100`, the numbering of Cowell and Ballantyne.
* The Svapneśvara commentary is cited as `<aphorism>.p<n>`, for the paragraphs that follow aphorism N.
  `0.p<n>` comes before aphorism 1.
* No Sanskrit edition of either work is held, so the numbering could not be cross-checked. Each edition has its
  own `ref_system`.

## Method (deterministic; no word changed)
* **Layout.** Pages come from the DjVu XML with line geometry (`pd_scan_common.djvu_lines`).
* **Text margin.** Each page's margin is the smallest left edge where at least three body-type lines cluster.
  If a page has no such cluster, the margin of the previous page of the same parity is used.
* **Sturdy sūtras.** Sturdy sets the sūtras in smaller type with a hanging indent. A sūtra is a line indented
  more than 120 px, in type smaller than 0.95 × body height, whose leading number is the next expected one.
  * OCR digit variants are allowed through `num_candidates`.
  * One number misread as `8L` (for 31) was accepted because it fits the sequence and has the right token length.
    It is recorded in the issues.
  * Continuation lines are joined to their sūtra, including across a page break.
* **Sturdy quotations.** Sturdy prints the Sanskrit of each quotation in italic transliteration above the
  English, and the OCR made garbage of it. Those lines are dropped when half or more of their words are not
  words: 41 lines in total. The English is kept.
* **Cowell aphorisms.** Cowell ends each aphorism with `(N).`.
  * The number markers are chosen in two passes with look-ahead. A marker misread as the next number is accepted
    when the following marker confirms it: `(16)` for 15, `(36)` for 35, and likewise for 45 and 55.
  * Numbers that have no marker in the scan are skipped and reported: 26 and 76 sit on damaged pages.
  * An aphorism runs from the previous sentence end to its marker. It can therefore include a short
    introductory clause of the commentary, as the validation notes say.
* **Common cleanup.** The following are removed and counted in `extra.quality`/stats:
  * running heads, including inline ones such as "28 The Aphomma"
  * page numbers and specks
  * hyphenation across line breaks (joined)
  * foot-notes, which are separated by type size
* **Checks.**
  * Verbatim: 30/30 random passages per edition were found word-for-word in the raw OCR text.
  * Suspect-token rate against the corpus vocabulary: 2.5–6.6%.
  * The hand spot checks are in the table above.

## Tests
`tests/test_ingest_bhakti_sutras.py` uses synthetic DjVu line fixtures and makes no network calls. It covers:
* Sturdy sūtra detection, continuation and commentary grouping
* the garbled-transliteration filter
* Cowell's marker choice with OCR digit confusion
