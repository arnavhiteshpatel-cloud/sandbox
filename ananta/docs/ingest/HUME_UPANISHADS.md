# Hume, *The Thirteen Principal Upanishads* (Oxford 1921): `ananta.ingest.hume_upanishads`

This module produces thirteen editions, `<work>.en.hume`. All are in **study scope** (`retrieval=study`). In a
spot check of 30 random passages across the 13 editions:
* 4/30 (13%) were seriously defective: a footnote or topic heading run into the text, or garbled key words;
* 17/30 had minor OCR damage, mostly in parenthesised Sanskrit terms;
* 9/30 were clean.

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.hume_upanishads
```

## Source and legal basis
* The source is IA `thirteenprincip00humegoog` (Google scan, NOT_IN_COPYRIGHT), file `_djvu.txt` only.
* `run()` checks the first edition:
  * the title page must read `OXFORD UNIVERSITY PRESS LONDON … 1921`;
  * the front matter must contain no "SECOND EDITION" or "REVISED". The 1931 revision is not used.
* US: published in 1921, so it is PD. India: Hume died in 1948, so it is PD.

## Refs and counts (Hume's own numbering; compared with the Sanskrit edition already in the library)
| edition | passages | compared with | count mismatches |
|---|---|---|---|
| brihadaranyaka | 429 | `.sa.gretil` | 7 sections |
| chandogya | 619 | `.sa.gretil` | 17 sections |
| taittiriya | 38 | `.sa.gretil` | 3 |
| aitareya | 32 | `.sa.gretil` | 1 |
| kaushitaki | 47 | `.sa.dcs` (not comparable: DCS counts sentences) | — |
| kena | 34 | none in library | — |
| katha | 119 | `.sa.dcs` | 1 (vallī 2: 25 vs 26) |
| isha | 18 | `.sa.gretil` | 0 |
| mundaka | 63 | `.sa.dcs` (not comparable) | — |
| prashna | 67 | `.sa.gretil` | 0 |
| mandukya | 12 | `.sa.gretil` | 0 |
| shvetashvatara | 112 | `.sa.dcs` (not comparable) | — |
| maitri | 72 | none in library | — |

Each mismatch is listed in the edition's `validation_notes`. Nothing is re-aligned.

How refs are formed:
* Refs are `<division>.<subdivision>.<paragraph>`, per the Upanishad's own levels (see `ref_system`).
* A Sanskrit ref deeper than Hume's is compared at Hume's depth.
* Aitareya adhyāyas 2–3 are flat (`FLAT_L1`).
* Kena "9 (1)." uses the inner number. Kauṣītaki uses the outer number.

## Method (deterministic)
* Line events (headings, numbers, topics, footnote zones) are grouped into sections.
* Printed paragraph numbers are accepted as the best increasing chain (`ia_ocr.number_chain`). It allows a
  one-digit misread only between its neighbours, and fills gaps by sequence only when the count fits exactly.
* Inline "[n]" markers are split.
* Hume's italic topic headings go to `extra.topic`, and page-foot notes to `extra.footnotes`.
* Verse line breaks are kept.
* Hyphenation is joined using the book's vocabulary and the reference vocabulary.
* All counts are in the meta notes. OCR errors are left as they are.

Tests: `tests/test_ingest_hume_upanishads.py`.
