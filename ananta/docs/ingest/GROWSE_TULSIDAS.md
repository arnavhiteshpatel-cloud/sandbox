# Growse, *The Rámáyana of Tulsi Dás* (6th ed., 1914): `ananta.ingest.growse_tulsidas`

Produces `ramcharitmanas.en.growse` (work `ramcharitmanas`). Scope is **study** (`retrieval=study`).

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.growse_tulsidas [--offline]
```

## Source and legal basis
* Internet Archive `rmyanaoftuls00tulauoft` (University of Toronto), files `_djvu.txt` and `_djvu.xml`. The IA
  date is 1914. The title page reads "SIXTH EDITION, REVISED AND CORRECTED … RAM NARAIN LAL, ALLAHABAD", and no
  printed year was found in the OCR.
* Growse died in 1893. The work was first published 1876–83, and this printing is from 1914. It is PD in the US
  (pre-1931) and PD in India and in life+70 countries. The unnamed reviser of the 6th edition does not change the
  US status of a 1914 publication.

## Refs and passages
* One passage per **dohā group**: the caupāīs, chands and sorathās that lead up to a dohā, together with that
  dohā. The ref is `<book>.<dohā number>` in **Growse's printed numbering**.
* A printed range ("Dohá 34-36") is a single passage, with `extra.covers`.
* Special refs:
  * `<book>.0` is the opening Sanskrit invocation and sorathās.
  * `<book>.<n>+` holds the verses after the book's last dohā.
  * `<book>.colophon` is the "[Thus endeth …]" colophon, found for 5 of the 7 books.
* The unit labels ("Chaupái 3.", "Dohá 12.") are not part of the text. They go to `extra.units`.
* Growse's dohā counts differ from the Gītā Press numbering used by `ramcharitmanas.awa.wikisource-belvedere`
  (Bāla 367/361, Ayodhyā 313/326, Araṇya 41/46, Laṅkā 118/121, Uttara 127/130). The edition therefore has its own
  `ref_system`, and no alignment is claimed.

## Method (deterministic)
* Body text and page-foot notes are separated by type size, using the same `pd_scan_common` classifier as Manu.
  Notes go to `extra.page_notes` of the group they appear in.
* Running heads, scan specks and book-title lines under the BOOK heading are removed.
* Dohā numbers:
  * The anchors are the longest increasing chain of cleanly printed labels.
  * Each other label takes the smallest of its OCR readings that fits between its anchors (`read`), or the only
    number that fits (`forced`), or else the previous number + 1 (`guess`; 12 in all).
  * Every non-printed number is listed in `validation_notes`.
* End-of-line hyphenation is joined, and foot-note marks glued to words are removed. Each kind of change is
  counted in the meta's `extra.quality`.

## Results
* 977 passages. Dohā numbers per book: I 331/367, II 293/313, III 34/41, IV 30/30, V 59/60, VI 111/118,
  VII 112/127. The missing numbers are listed in `validation_notes`.
* Verbatim check: 39/40 seeded passages were found word-for-word (6-word windows) in the raw OCR.
* Suspect tokens: 1.46%.
* Hand spot check of 30 passages: 25 (83%) have visible damage, mostly the accented vowels of names ("Rdma",
  "R^ma", "Sitd") and stray marks. That is why the edition is study scope. The translation is useful for study
  and for finding passages, but it should not be quoted verbatim to a person.

Tests: `tests/test_ingest_growse_tulsidas.py`.
