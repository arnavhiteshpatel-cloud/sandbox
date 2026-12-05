# Vivekacūḍāmaṇi, tr. Swami Madhavananda (Mayavati 1921): `ananta.ingest.madhavananda_viveka`

Edition `vivekachudamani.en.madhavananda` has 900 passages:
* 567 verse passages covering Madhavananda's verses 1–580. None are missing; 12 passages print 2–3 verses
  together, and `extra.covers` lists them.
* 333 translator's notes, `<verse>.n<k>` (kind `note`, `extra.anchor_ref`).

It is in **study scope**. In a spot check of 30 random passages:
* 3/30 (10%) were seriously defective;
* 12/30 had minor OCR errors;
* 15 were clean.

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.madhavananda_viveka
```

## Source and legal basis
* The source is IA `vivekachudamanio00sankrich` (University of California copy, NOT_IN_COPYRIGHT), file
  `_djvu.txt` only.
* `run()` checks the title page `MADHAVANANDA … MAYAVATI … 1921`.
* US: published in 1921, so it is PD.
* India: Madhavananda died in 1965. The 60-year term ran out at the end of 2025, so the book has been PD since
  2026-01-01.

## Refs and validation
* Refs are Madhavananda's verse numbers, 1–580.
* The Sanskrit `vivekachudamani.sa.gretil` has 578 numbered verses (1–580, without 241 and 411). The numbering is
  not re-aligned; the difference is reported in `validation_notes`.

## Method (deterministic)
* **Removed and counted:**
  * running heads ("VIVEKACHUDAMANI 23", matched fuzzily);
  * Devanagari verse text garbled by the OCR (the Sanskrit is in the GRETIL edition);
  * margin marks (`*2_`, `rv`).
* **Verse numbers:**
  * They are accepted as the best increasing chain of printed numbers. These forms are accepted: `198-9.` (a
    range), `93 — 94.`, `195-`, `260/`, and `20  A firm` (no period, accepted only as the next number).
  * A number garbled beyond reading (`fi^S.`, `A-4-7 .`) is filled by sequence, only when the paragraphs between
    two accepted numbers are exactly as many as the missing numbers.
* **Notes:**
  * A note opens with `[`, `{`, or the OCR form `\` / `\_`. A note closed with `]` but whose opening bracket was
    lost is also detected.
  * A note printed directly under a verse is split off.
  * A false `[` inside an unfinished sentence (`[i^ense^`) is re-joined to the verse.
* **Joining:**
  * Verses split by a page break are re-joined.
  * Line-end hyphens are joined using the book's vocabulary.
* Every count is in the meta notes, and every number read by sequence is listed in `validation_notes`.
* OCR errors are not corrected (e.g. 401 "hi the One Entity perfectly hill").

Tests: `tests/test_ingest_madhavananda_viveka.py`.
