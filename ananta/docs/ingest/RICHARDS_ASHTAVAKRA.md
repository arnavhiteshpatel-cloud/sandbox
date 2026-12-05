# Aṣṭāvakra Gītā, tr. John Richards (2nd ed. 1996): `ananta.ingest.richards_ashtavakra`

Edition `ashtavakra-gita.en.richards` has 298 verses plus the translator's introduction (`intro`). It is in
**conversation scope**. In a spot check of 30 random verses:
* none was seriously defective;
* 1 had a minor defect (the PDF's hyphen glyph), which is now handled.

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.richards_ashtavakra
```

## Source and legal basis
* The source is IA `AshtavakraGita_201904`, file `AshtavakraGita_djvu.txt`. This is ABBYY OCR over a born-digital
  PDF. The uploader's details are not recorded.
* The text is **PD by dedication**, not by age. The introduction says the translation "is presented to the public
  domain with his affection". The plan verified the same dedication on realization.org ("donated by him to the
  public domain").
* `run()` refuses to ingest unless:
  * the dedication is in the introduction;
  * the title line reads "JOHN RICHARDS 1996".

## Refs and validation
* Refs are Richards' own `chapter.verse`, printed after each verse. The printed number moves to the ref.
* Speaker lines ("Janaka said:", "Ashtavakra said:") are carried forward into `extra.speaker`.
* Compared with `ashtavakra-gita.sa.dcs` (303 verses), 5 chapters differ by one verse:
  * ch. 5: 4 vs 5;
  * ch. 8: 4 vs 5;
  * ch. 9: 8 vs 9;
  * ch. 17: 20 vs 21;
  * ch. 19: 8 vs 9.
* The numbering is not re-aligned, and `validated` is false.

## Cleanup
* Line ends are re-joined.
* The PDF's line-end hyphen glyph `¬` is read as a line-end hyphen (2 cases).
* Known OCR error kept: "1" for the pronoun "I" in chapters 12–14 (13 lines, e.g. 12.1 "which is why 1 am now
  established").

Tests: `tests/test_ingest_richards_ashtavakra.py`.
