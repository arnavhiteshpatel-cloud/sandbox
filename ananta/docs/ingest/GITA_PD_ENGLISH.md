# Public-domain English Bhagavad Gītā translations (`ananta.ingest.gita_pd_english`)

Replaces in-copyright modern translations with public-domain ones, aligned to the corpus' Gītā refs
(work `bhagavad-gita`, refs `chapter.verse` in the 701-verse numbering where 13.1 is Arjuna's question
*prakṛtiṃ puruṣaṃ caiva*; ch. 13 passages carry `extra.alt_refs = {"700-verse": "13.(n-1)"}`, exactly as
`gita_dataset.py`).

```
cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m ananta.ingest.gita_pd_english
```

`run()` is idempotent: every download goes through `ananta.ingest.fetch.get` (robots.txt, per-host spacing, raw/
cache) with an extra exponential back-off on HTTP 429/5xx; it never retries a `BlockedError`. A re-run is offline.

## Editions produced

| edition | source | refs | passages | verses covered | validated |
|---|---|---|---|---|---|
| `bhagavad-gita.en.besant` | Annie Besant, *The Bhagavad-Gita*, 4th ed., G. A. Natesan, Madras, 1922: English Wikisource, proofread | verse | 701 | 701/701 | yes |
| `bhagavad-gita.en.swarupananda` | Swami Swarupananda, *Srimad-Bhagavad-Gita*, Advaita Ashrama, 4th ed. 1926 (1st ed. 1909): IA/DLI OCR | verse (+ groups) | 659 | 687/701 | no |
| `bhagavad-gita.en.mahadeva-sastri` | A. Mahadeva Sastri, *The Bhagavad-Gita with the commentary of Sri Sankaracharya*, 2nd ed., Mysore 1901 (1st ed. 1897): IA OCR | verse (+ groups) | 652 | 674/701 | no |
| `bhagavad-gita.cm.en.shankara-mahadeva-sastri` | same volume: Sastri's translation of Śaṅkara's bhāṣya (`commentary-translation`, `commentary_on: bhagavad-gita`) | verse | 599 | 617 | no |
| `bhagavad-gita.en.telang` | K. T. Telang, SBE vol. 8, Oxford 1882: IA OCR | `c.p<n>` (paragraph) | 74 | n/a | no |
| `bhagavad-gita.en.judge` | W. Q. Judge, *The Book of Devotion* (1890), 10th ed. 1920: IA OCR | `c.p<n>` (paragraph) + `c.colophon` | 126 | n/a | no |

All are `rights_class: redistributable`:
* Besant died in 1933 and the 1922 edition was published before 1930, so it is PD in the US and in life+70 countries.
* Swarupananda died in 1906. Sastri died in 1926. Telang died in 1893. Judge died in 1896.
* Every scan used was published before 1930. The IA metadata date was checked, and so was the imprint year on the
  OCR'd title page: Swarupananda 1926 and 1909, Sastri 1901, Telang 1882, Judge 1920.

The Besant–Das edition (1905; Bhagavan Das died 1958) was not needed. Besant's own 4th edition fills priority 3
and is fully public domain.

**Edwin Arnold (*The Song Celestial*, PG #2388)** already exists as `bhagavad-gita.en.arnold`, written by
`ananta.ingest.sacred_vedic`. It has stanza passages `c.p<n>`, a non-aligned `ref_system`, and validated notes. It is
deliberately **not** rewritten here, so the corpus never has two writers for one edition id.

## Sources and how each edition is built

### Besant, 1922 (Wikisource)
* **Source:** `Bhagavad-Gita (Besant 4th)/Discourse N`. robots.txt disallows `/w/`, so each page is read as
  `/wiki/<page>?action=render` at ≥3 s spacing.
* **Text and notes:** Each English paragraph with its "(N)" marker is one verse. Besant's footnotes go to
  `extra.footnotes` (`after` = the word that carries the mark). Speakers go to `extra.speaker`. The scan page and its
  ProofreadPage quality go to `extra.source_page` and `extra.wikisource_page_quality`.
* **Numbering check:** The verse number comes from the Sanskrit `॥ N ॥` and is cross-checked with the English
  marker. There are 4 disagreements, all printing slips: 10.31, 11.8, 17.19 and 18.14. The Sanskrit number is used.

### Swarupananda, 1926 4th edition (with the 1909 first edition as a witness)
* **Why 1926:** The 1909 DLI scan is damaged (2.10–2.13 are missing, among others), and the 1967 impression is
  post-1930 (its IA metadata is misdated). So the text comes from the 1926 OCR. Its Devanagari did not survive
  OCR, so every verse is located by two independent kinds of evidence:
  1. **The printed verse marker** ("II. 47.", "I. 21. 22."). Garbled markers are restored from the sequence, and
     lost markers attach their verses to the preceding unit.
  2. **Similarity to the 1909 rendering.** The 1909 OCR keeps the Devanagari, and its ślokas are anchored to
     `bhagavad-gita.sa.supersite` by trigram containment plus a monotone chain DP. The 1909 rendering after a
     recognised śloka is that verse's witness.
* **Choosing the rendering:** Within each marker unit, a per-chapter DP picks the English rendering, as opposed to
  the word-for-word gloss or the bracketed notes. It uses layout (the rendering is a solid paragraph, the gloss is
  one-line fragments), OCR debris and witness similarity.
* **Groups:**
  * Printed verse groups give one passage under the first ref, with `extra.covers` and a range label.
  * Swarupananda sometimes prints several ślokas with their glosses and then one joint rendering (e.g. 6.20–23).
    Such verses are attached to that rendering (`extra.alignment.covers_inferred`), but only when no candidate
    rendering stands between them and the 1909 edition gives none of them a separate rendering.
* **Cross-check against Besant:** Every attribution is compared with Besant's rendering of the same verse and of
  its neighbours, using content-word overlap (a check only, never a text source). Five attributions that clearly
  belonged to a neighbour, without 1909 support, were **dropped**: 1.34, 5.19, 11.15, 14.23 and 18.39.
* **Evidence per passage:**

  | evidence | passages |
  |---|---|
  | marker + 1909 witness | 498 |
  | marker only | 159 |
  | 1909 only | 2 |

  Each passage records it in `extra.alignment`.
* **Missing (14):** 1.11, 1.34, 4.33, 5.19, 6.16, 7.25, 11.15, 14.13, 14.22, 14.23, 14.24, 17.16, 18.39 and 18.54.

### Mahadeva Sastri, 1901
* **Footnotes:** Page-foot footnote blocks (151–158 blocks) are cut. Each block runs from a note mark at the start
  of a paragraph down to the next running head, or at most 45 lines.
* **Verses:** A verse is a paragraph beginning with its printed number ("15. That wise man…", "13-14. He who…",
  "I — 2."). OCR alternatives are tried (S = 5/8, g = 9, I = 1 …).
* **Sequence:** A number is accepted only in sequence. A jump is accepted only if one of these holds:
  * the paragraph's content words agree with Besant's rendering of that verse, or
  * the next printed number continues from it.
* **Chapter 13:** Śaṅkara's text has no Arjuna question. Sastri's ch. 13 is numbered in the 700-verse way and is
  mapped to 701-verse refs (Sastri 13.n = 13.n+1). **13.1 is absent by nature of the source.**
* **Commentary:** The commentary on a verse is the text printed between it and the next verse.
  * A short introductory remark printed just before a verse moves to that verse's passage. This means a remark
    ending in ":" or "—", or "Listen.". It is counted in `extra.introduction_paragraphs`.
  * Section headings go to `extra.headings`.
  * Śaṅkara does not comment on ch. 1 and 2.1–10.
* **Missing (27):** 1.37, 2.33, 3.41, 4.11, 4.33, 4.37, 6.3, 6.37, 6.41, 7.9, 9.8, 10.33, 10.38, 10.39, 10.41,
  10.42, 11.37, 12.19, 13.1, 13.34, 14.17, 17.6, 17.27, 18.2, 18.27, 18.28 and 18.73.
  * Some verse numbers were lost in OCR.
  * The 18.27–28 page is illegible OCR.
* **Flagged:** The Besant cross-check flags 7.12 and 11.25 as possibly closer to a neighbouring verse. They are kept,
  with `extra.besant_overlap_own_vs_neighbour`.

### Telang, 1882 and Judge, 1920 (paragraph editions)
Neither prints verse numbers, so they are **not** verse-aligned. Each has its own `ref_system`, with one passage per
printed paragraph (`<chapter>.p<n>`). Speaker lines go to `extra.speaker`.

* **Footnotes:** Page-foot footnotes are separated by their smaller type (longer OCR lines) and by note marks, and
  go to `extra.footnotes`.
* **Page breaks:** Paragraphs cut by page breaks and double-spaced OCR pages are re-joined.
* **Telang:** `extra.page_heads` keeps the running heads ("CHAPTER II, 27.") exactly as OCR'd, as a finding aid
  only. The Introduction, Sanatsugātīya and Anugītā are not included.
* **Judge:** Chapter colophons are `kind: colophon`. The "Antecedent Words" preface is not included.

## Validation

* **Coverage:** Per-chapter verse coverage is compared with 47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 35, 27,
  20, 24, 28, 78. The result is in each `validation_notes`.
* **Spot checks (21 refs):**
  * **Refs:** 1.1, 2.1, 2.20, 2.47, 3.35, 4.7, 5.18, 6.5, 7.19, 9.22, 10.20, 11.32, 12.13, 13.1, 13.2, 14.5, 15.7,
    16.21, 17.3, 18.66, 18.78.
  * **Test:** A Sanskrit phrase must be found (folded) at that ref in `bhagavad-gita.sa.supersite`. The English
    passage at the same ref must contain the words that render it, for example *fruit* for 2.47 and
    *refuge/shelter* for 18.66.
  * **Widened patterns:** After the first run, two patterns were widened to synonyms actually used by the
    translators: 12.13 *ill-will* (Besant) and 15.7 *ray* (Sastri).

| edition | spot checks | validated |
|---|---|---|
| Besant | 21/21 | **true** (complete, proofread) |
| Swarupananda | 21/21 | false (uncorrected OCR; 159 marker-only attributions) |
| Sastri | 20/21 (13.1 absent by nature of the source) | false |
| Telang / Judge | n/a (not verse-aligned) | false |

## Known issues

* **OCR is not corrected** (Swarupananda, Sastri, Telang, Judge).
  * `extra.quality.suspect_tokens` lists tokens that are not in a vocabulary built from Besant's text.
  * Telang's SBE italics come out as "/", ";/", "^" inside names, e.g. *Dhr/tarash/ra*.
  * Judge's decorated initials are lost ("ELL me"). These are flagged as `extra.quality.drop_cap_lost` and not
    repaired.
* **Swarupananda:** A marker-only passage may occasionally carry a fragment of the word-for-word gloss or of a note
  instead of the rendering. Some renderings keep trailing Sanskrit debris where OCR merged the next śloka.
* **Footnote leakage:** A few Telang paragraphs still begin with leaked footnote text (2 contain "Cf./Scil./p. N").
  A few Sastri verses carry two-column footnote fragments or are cut at a page break (11.55, 18.46).
* **Wikisource Telang page:** The English Wikisource page "The Bhagavad Gita (Telang translation)" is not Telang's
  SBE text and was not used. Wikisource also has an *Index:Sacred Books of the East - Volume 8.djvu*, whose
  transcription status was not checked (it would need hundreds of `Page:` requests). A future ingester could
  replace the Telang OCR with it if it is proofread.
* **IA 1967 impression:** in.ernet.dli.2015.237563 is a 1967 impression (misdated in its metadata). It was
  inspected, not used, and deleted from raw/.
