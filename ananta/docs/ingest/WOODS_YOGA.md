# Woods, *The Yoga-System of Patañjali* (HOS 17, 1914): `ananta.ingest.woods_yoga`

This module produces three editions from one book. All three are in **study scope**.

| edition | passages | refs | gate pass | hand-checked precision of passing passages | scope |
|---|---|---|---|---|---|
| `yoga-sutra.en.woods` (sūtras) | 194 | `pāda.sūtra`, 194/195 (3.20 is not printed as a sūtra) | 134 | **59/60 = 0.983** (recall ≈ 0.86) | study (qualifies for passage gating; held, see below) |
| `yoga-sutra.cm.en.vyasa-woods` (Vyāsa's Comment) | 300 | `pāda.sūtra.p<n>` | 102 | 48/52 = 0.92 | study |
| `yoga-sutra.cm.en.vacaspati-woods` (Vācaspati's Explanation) | 303 | `pāda.sūtra.p<n>` | 23 | not validated | study |

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.woods_yoga
ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.quality_gate apply woods-sutra woods-vyasa woods-vacaspati
```
Re-running the ingester drops the gate annotation, so run `apply` after it.

## Source and legal basis
* IA `yogasystemofpata00wooduoft` (University of Toronto copy, NOT_IN_COPYRIGHT). Two files are used:
  `_djvu.txt` (title page, synopsis) and `_djvu.xml` (line boxes, 14.9 MB). Both are cached under
  `raw/archive.org/download/yogasystemofpata00wooduoft/`. No PDFs or images were downloaded.
* `run()` checks the following:
  * IA marks the item NOT_IN_COPYRIGHT;
  * the IA date is ≤ 1929;
  * the title page reads `YOGA-SYSTEM OF PATANJALI … 1914`.
* US: published in 1914, so it is PD. India: Woods died in 1935, so it is PD (60 years p.m.a.).

## How the layers are separated
Woods prints the three layers in three type sizes. The plain `_djvu.txt` loses these sizes, so the module reads
the `_djvu.xml` line boxes:

| layer | word height | line pitch |
|---|---|---|
| sūtra | ~46 px | ~70 px |
| Comment (Vyāsa) | ~49 px | ~78 px |
| Explanation (Vācaspati) | ~39 px | ~66 px |
| foot-notes | ~36 px | ~56 px, two columns |

The rules are:
* **Lines.** Each line is scored by word height and pitch. Each OCR `PARAGRAPH` then takes the layer of the sum of
  its lines' scores.
* **Sūtra start.** A sūtra begins at a line in sūtra-size type that carries the next number. Its opening words must
  share at least two words with that sūtra in Woods' synopsis in the introduction (`read_synopsis`). This rejects
  numbered items in the Comment, such as `2. [Perfection] by drugs`.
* **Sūtra end.** The sūtra runs on across OCR paragraphs until a stop where the line is short or the next line is
  in Comment type (word height ≥ 48.5 px, or the smaller of the top and base gaps ≥ 75 px). A two-sentence sūtra
  (3.17) stays whole, and a Comment that starts mid-line is split off.
* **Explanation.** Vācaspati opens his Explanation by repeating the sūtra with its number. That paragraph and the
  small-type text after it go to the Explanation.
* **Lead-ins.** Comment text after an Explanation block, such as `Furthermore,` or `Now what means…?`, is Vyāsa's
  lead-in to the next sūtra and is filed under it.
* **Paragraphs** follow the OCR paragraphs. A paragraph without a closing stop is joined to the next one in the same
  segment, which covers page breaks. Indented verse quotations stay together. Paragraphs are never joined across a
  sūtra.
* **Dropped:**
  * running heads (347);
  * binder's sheet signatures `G [H.O.S. 17]` (28);
  * foot-notes (1019 lines). The OCR interleaves the two columns line by line, so they are unreadable.
* **Removed:** footnote reference digits glued to words (314).
* **Hyphenation:** line-end hyphens are joined unless the book prints the compound (Woods hyphenates heavily:
  `presented-idea`).
* All counts are in the meta `notes`.

## Validation
* **Sūtra count:** 194/195 found. 3.20 is not printed in sūtra type (Woods' foot-note: "This sutra is omitted by
  Vijñāna Bhikṣu"). Its text, printed after Vācaspati's repetition of 3.19 with the number `20.`, is filed as Comment
  passage `3.19.p2`.
* **Cross-checks:**
  * the sūtra is echoed in Vācaspati's explanation for 149/194;
  * the wording agrees with the synopsis (a second OCR reading) at word similarity ≥ 0.8 for 179/194. The rest
    are the synopsis' own paraphrases or places where it breaks off.
* **Numbering** is Woods' (= `yoga-sutra.en.johnston`, 195). `yoga-sutra.sa.dcs` has 186.
* `ananta.validate` re-marks the sūtra edition as `complete` (4 pādas present), but the ingester's own value is
  `partial`.
* **Hand checks** (protocol in `QUALITY_GATE.md`; logs in `$ANANTA_HOME/logs/acq_c/woods-*.json`). A calibration
  round on the first segmentation (80 sūtras, 15 Comment passages) found segmentation errors. These were fixed, and
  then fresh samples were drawn with those passages held out:
  * **Sūtras:** 59 of 60 passing sūtras are fit. The unfit one is 2.41, whose closing dash was read as a hyphen.
    7/20 rejected sūtras are fit, mostly Woods' rare words (`usurious`, `discarnate`). All 60 sampled texts are
    unchanged in the final output.
  * **Comment:** 48/52 fit. Three of the four faults were fixed after the round (a sentence cut at a page break, a
    lead-in joined across a sūtra, a verse split line by line). The fourth is a layer error: Vācaspati's sentence
    filed as Vyāsa (4.8.p2). Faults of that kind remain and are invisible to the gate, so the Comment stays study.
  * **Explanation:** the OCR of the small type is poor (spaced full stops, `« »` for Woods' quotation marks,
    foot-note text). Only 8% pass, so it was not validated.

## Scope
The sūtra edition meets the 0.97 target. It is still held in study scope by `quality_gate.REF_CONSUMERS_HONOUR_GATE`
until the ref-based passage pickers in `ananta/search` and `ananta/guide` honour the per-passage gate (see
`QUALITY_GATE.md`). Without that, a rejected sūtra such as `npon a presented-idea` could be quoted when a person cites
3.19. Once they do, set the flag and re-run `apply`. The 134 passing sūtras then enter conversation scope.

## Tests
`tests/test_ingest_woods_yoga.py` builds a synthetic `_djvu.xml` with the book's geometry and checks the following:
* running head, sheet signature and foot-note dropping;
* a two-sentence sūtra;
* the synopsis check against a numbered Comment line;
* the Explanation echo;
* lead-in filing;
* verse joining;
* the stop rules;
* the synopsis parser;
* the three written editions.
