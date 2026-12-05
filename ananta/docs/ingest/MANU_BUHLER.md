# Bühler, *The Laws of Manu* (SBE 25, 1886): `ananta.ingest.manu_buhler`

Produces `manusmriti.en.buhler` (work `manusmriti`). It has one passage per śloka, ref `adhyāya.śloka`, and
Bühler's foot-notes go to `extra.notes`. Scope is **study** (`retrieval=study`).

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.manu_buhler [--offline]
```

Downloads go through `pd_scan_common.polite_get`: one request at a time, at least 2.5 s apart, with the
User-Agent `Ananta-research/0.2 (personal offline library)`, and cached under `raw/archive.org/`. A 401/403/429
or a bot challenge raises `Blocked` and is never retried. `--offline` uses only the cache.

## Source and legal basis
* Internet Archive `lawsofmanu00bh` (Princeton Theological Seminary copy), files `_djvu.txt` and `_djvu.xml`.
  The IA date is 1886, and the OCR'd title page reads "THE LAWS OF MANU … G. BÜHLER … CLARENDON PRESS 1886".
* It was published in 1886, so it is PD in the US. Bühler died in 1898, so it is PD in India (life+60) and in
  life+70 countries. `rights_class: redistributable`. The sha256 checksums of both raw files are in the meta notes.

## Content warning carried in the meta
The meta notes say that the Manusmṛti is a *dharmaśāstra*. They say its caste, gender and punishment
prescriptions are historically situated and were contested inside and outside the tradition, and that they are
not guidance for anyone today. Quote it only as a historical witness.

## Method (deterministic)
1. **Body text vs. notes.** Parsed from the `_djvu.xml` layout. SBE foot-notes are set at about 80% of body size,
   and `pd_scan_common.classify_page` picks one body→notes split per page from the line pitch and word heights.
   A content bias helps it: a chapter heading pulls a paragraph towards body, and a number lower than the
   running verse number or a note-like opening ("Medh.", "Kull.", "Gaut.") pulls it towards notes. Note lines
   glued to a verse paragraph are split off by their content.
2. **Running heads** ("IV, 145. THE HOUSEHOLDER.", "LAWS OF MANU.") and scan specks are removed. The printed
   page number goes to `extra.printed_page` and the scan leaf to `extra.leaf`.
3. **Verse numbers.** Read with an OCR digit-confusion map (`num_candidates`). A reading is accepted when it is
   the expected next number, or a clean jump of at most 12 that the following numbers confirm. A number that
   cannot be read is inferred from the sequence (44 cases), and each inference is listed in `validation_notes`.
   When a verse is missing (36 of 2684), the verse before it carries `extra.quality.may_include_text_of`.
4. **Notes** are attached by the verse number they start with, including a chapter prefix ("II. 5.").
5. End-of-line hyphenation is joined. Nothing else is changed. OCR errors stay in place and are counted in
   `extra.quality.suspect_tokens`, using a vocabulary built from the proofread PD editions in the corpus.

## Results
* 2649/2684 ślokas are present (`completeness: partial`, `validated: false`), with 1656 note paragraphs.
* Verbatim check: 40/40 seeded passages were found word-for-word in the raw OCR text.
* Suspect tokens: 2.35% of tokens, and 1200/2649 passages contain at least one.
* Hand spot check of 30 seeded passages (`logs/acq_b/manusmriti.en.buhler.spotcheck.txt`): 12 (40%) have
  damage a reader would notice, such as italic transliterations ("Brahma;^a", "^udra") and stray marks. That
  is why the edition is study scope.
* **Alignment.** The edition has its own `ref_system`, because Bühler prints Kullūka's vulgate numbering
  (12 adhyāyas, 2684 ślokas). `manusmriti.sa.dcs` counts sentences, not ślokas, and its counts differ in
  adhyāyas 1 (145 vs 119), 9 and 11. A hand comparison found refs that coincide (2.6, 3.222, 8.314, 10.88, 11.23,
  11.241, 12.100) and refs that do not (9.81, 9.234, 11.55 are off by 1–4). No alignment is claimed.
* Note: `ananta/validate.py` has a Manu outline (12 adhyāyas) with no source restriction. Running `validate_all`
  could therefore mark this edition complete by adhyāya count. This ingester does not do that.

Tests: `tests/test_ingest_manu_buhler.py`. They use synthetic DjVu pages from `tests/djvu_fixture.py`.
