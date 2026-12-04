# Data Acquisition Team 2: Vedic, Upaniṣad, darśana, dharma, yoga and bhakti texts

Date: 2026-12-04. Module: `ananta/ingest/sacred_vedic.py`, with helpers in `sacred_vedic_text.py` (structure,
validation, writing) and `sacred_vedic_ws.py` (Wikisource access and parsing).

Run it with:
`ANANTA_HOME=/home/user/ananta-data python -m ananta.ingest.sacred_vedic [step ...]`.
The steps are `muller thibaut johnston arnold paramananda kabir yajnavalkya sarvadarshana vivekananda
rigveda`. Re-runs are idempotent and read from the `raw/` cache. Each run writes `logs/sacred_vedic_report.json`.

## Sources: sacred-texts.com was not used

The brief named sacred-texts.com. Every content page there now answers with a Cloudflare bot challenge (HTTP
403, `cf-mitigated: challenge`), and the site's terms forbid scraping. The coordinator told us not to crawl it
or work around the challenge, so it was not accessed. The same public-domain translations were taken from:

* **Project Gutenberg**, through its official mirror `https://gutenberg.pglaf.org/`. Files are fetched by
  `gutenberg_common.fetch_text` with `fetch.get` at ≥2 s per request. UTF-8 or Latin-1 files are preferred over
  the ASCII `.txt`, so diacritics are kept.
  * `source_id` `project-gutenberg`.
  * Licence: `Public domain in the US (published <year>); e-text: Project Gutenberg, distributed under the
    Project Gutenberg License`, via `gutenberg_common.license_text`.
  * The PG header, footer and licence text are cut off and never become passages. `Edition.notes` carries
    `PG_LICENSE_NOTE`.
* **English Wikisource**.
  * robots.txt disallows `/w/`, so pages are read as `/wiki/<Title>?action=raw` (only to find sub-pages) and
    `?action=render` (parsed HTML with the proofread scan pages transcluded).
  * Requests go through `fetch.get` at ≥3 s each, with exponential back-off on 429/5xx (20 s·2^k, 5 tries,
    then skip and report).
  * `source_id` `wikisource-en`, as `regional_wiki` uses.
  * Licence: `Public domain in the US (published <year>); e-text: English Wikisource`. The notes add that site
    content is CC BY-SA 4.0.
* archive.org was not needed. No raw OCR was used anywhere.

All editions are `rights_class: redistributable`, `lang: en`, `script: Latn`.

## Editions written (26)

| Edition id | Passages (by kind) | Numbering (`ref`) | Completeness | Validated |
|---|---|---|---|---|
| `chandogya-upanishad.en.muller` | 916 (619 verse, 297 note) | prapāṭhaka.khaṇḍa.verse, e.g. 6.8.7 | complete | yes |
| `kena-upanishad.en.muller` | 47 (35 verse, 12 note) | khaṇḍa.verse | complete | yes |
| `isha-upanishad.en.muller` | 37 (18 verse, 19 note) | verse 1–18 | complete | yes |
| `katha-upanishad.en.muller` | 196 (120 verse, 76 note) | adhyāya.vallī.verse (1.1–1.3, 2.1–2.3); `alt_refs.dcs` = vallī 1–6 | complete | yes |
| `mundaka-upanishad.en.muller` | 106 (64 verse, 42 note) | muṇḍaka.khaṇḍa.verse | complete | yes |
| `prashna-upanishad.en.muller` | 126 (67 verse, 1 prose, 58 note) | praśna.verse | complete | yes |
| `aitareya-upanishad.en.muller` | 46 (45 verse, 1 prose) | adhyāya.khaṇḍa.verse (= Aitareya Āraṇyaka II.4–6, in `alt_refs`) | complete | **no** (typed e-text) |
| `aitareya-aranyaka.en.muller` | 556 (554 verse, 2 prose) | āraṇyaka.adhyāya.khaṇḍa.verse (I–III, without II.4–6) | partial | **no** (typed e-text) |
| `brahma-sutra.en.thibaut-shankara` | 216 sūtras | adhyāya.pāda.sūtra (Śaṅkara's division) | partial (1.1–2.2) | yes |
| `brahma-sutra.cm.en.thibaut-shankara` | 894 (507 commentary, 387 note) | `<sūtra>.p<n>`; `<a>.<p>.0.p<n>` before a pāda's first sūtra | partial (1.1–2.2) | yes |
| `brahma-sutra.en.thibaut-ramanuja` | 545 sūtras | adhyāya.pāda.sūtra (Rāmānuja's division) | complete | yes |
| `brahma-sutra.cm.en.thibaut-ramanuja` | 1053 (1009 commentary, 44 note) | `<sūtra>.p<n>` | complete | yes |
| `yoga-sutra.en.johnston` | 195 sūtras | pāda.sūtra (51/55/55/34) | complete | yes |
| `yoga-sutra.cm.en.johnston` | 330 commentary | `<sūtra>.p<n>`; `<book>.0.p<n>` = introduction | complete | yes |
| `bhagavad-gita.en.arnold` | 292 (237 verse paragraphs, 37 note, 18 colophon) | chapter.p<n> (not aligned with ślokas) | complete | yes |
| `isha-upanishad.en.paramananda` + `.cm.` | 20 + 22 | verse; `shanti` = peace chant; comment `<ref>.p<n>`, `intro.p<n>`, `afterword.p<n>` | complete | yes |
| `katha-upanishad.en.paramananda` + `.cm.` | 122 + 62 | adhyāya.vallī.verse (his Parts 1–6), `alt_refs.dcs` | complete | yes |
| `kena-upanishad.en.paramananda` + `.cm.` | 36 + 26 | khaṇḍa.verse (his numbering: 8/5/12/9) | complete | yes |
| `songs-of-kabir.en.tagore` | 100 poems | poem 1–100; `extra.sen_ref`, `extra.incipit` | complete | yes |
| `yajnavalkya-smriti.en.roer-montriou` | 702 (333 verse, 369 note) | adhyāya.śloka (Book I selected ślokas, Book II 1–307) | partial | yes |
| `sarvadarshana-sangraha.en.cowell-gough` | 1692 (1229 prose, 463 note) | chapter.p<n>, `prologue.p<n>` | complete | yes |
| `vivekananda-jnana-yoga-2.en.vedanta-society` | 88 prose | lecture.p<n> (0 = Introduction, 1–7) | complete | yes |
| `rigveda-shakala.en.griffith` | 10532 (10505 verse, 27 note) | maṇḍala.sūkta.ṛc, e.g. 10.90.1; notes `<verse>.n<k>` | partial | **no** (unproofread e-text) |

Ingested in total: 26 editions and 18,957 passages (8,425 without the Ṛgveda).

Edition details:

* **Müller** (*The Upanishads* I, SBE 1, 1879; II, SBE 15, 1884) comes from Wikisource transcriptions that
  transclude proofread scan pages: quality 4 (validated) for SBE 1, quality 3–4 for SBE 15.
  * Müller's explanatory sentences between verses stay with the verse they follow.
  * His italic letters (his notation for ṭ, ḍ, ṇ, c, j) appear as plain letters, as Wikisource renders them.
  * Translator footnotes are `note` passages `<ref>.n<k>`, with `extra.anchor_ref` and `extra.note_label`.
  * `extra.page` gives the printed page.
* **Thibaut** (*Vedānta-sūtras*, SBE 34 = PG #16295; SBE 48 = PG #7297).
  * Each sūtra is a verse passage in the main edition. The commentary paragraphs and Thibaut's notes go in a
    separate `kind: commentary-translation` edition (`commentary_on: brahma-sutra`, author "Śaṅkara, tr.
    G. Thibaut" or "Rāmānuja, tr. G. Thibaut").
  * The e-texts write the book's italic letters between slashes (`Sa/m/hitâ`) and `@n` for ṅ. This is kept as
    in the source and recorded in `notes`.
* **Johnston** (PG #2526, 1912): the commentary edition is `kind: commentary` (Johnston's own comment).
* **Arnold** (PG #2388, *The Song Celestial*, 1885): a free blank-verse rendering, flagged as such in `notes`.
  Passages are Arnold's verse paragraphs per chapter and do not match śloka numbers. The PG file is ASCII.
* **Paramananda** (PG #3283, 1919): Īśā, Kaṭha and Kena, each split into a translation edition and his
  comment (`kind: commentary`).
* **Kabīr**: Tagore's *Songs of Kabīr* (PG #6519, 1915). New work id `songs-of-kabir`, an anthology of
  100 poems. Underhill's introduction is not included.
* **Yājñavalkya**: Röer & Montriou, *Hindu Law and Judicature* (PG #21918, Calcutta 1859). Book I is a
  selection (ślokas 1–7, 9, 10, 14, 39, 116, 326–367). Book II (vyavahāra) is complete. Book III was not
  translated.
* **Sarva-darśana-saṃgraha**: Cowell & Gough (PG #34125, 1882), chapters I–XV and the prologue. Mādhava's
  chapter XVI is a two-line reference at the end of XV. Cowell's "Note on the Yoga" and Appendix are
  translator's essays and are excluded. Their notes are kept only where the main text references them.
* **Vivekananda**: *Jñāna Yoga, Part II* (PG #72368; lectures given 1896, published New York 1907). New work
  id `vivekananda-jnana-yoga-2`, `kind: original`.
* **Griffith, Ṛgveda** (Wikisource, *The Hymns of the Rigveda*, 2nd ed. 1896): see the Ṛgveda section below.

## Ṛgveda (Griffith)

* **Source.** English Wikisource, *The Hymns of the Rigveda* (R. T. H. Griffith, 2nd ed., 1896): one page per
  hymn, `Book N/Hymn M`, found through each Book page's sub-page links. All 1,028 hymn pages (including the
  Vālakhilya, VIII.49–59) were read, with no 404s.
* **Page formats.** `extra.ws_format` records the format of each page.
  * `pre` (1,023 pages): an older pasted plain e-text. It has no diacritics and none of Griffith's notes, and
    gives the first word of each hymn in capitals.
  * `poem` (4 pages, e.g. I.1 and I.32): transcribed from the 1896 scans. Griffith's notes there are `note`
    passages (`<verse>.n<k>`, or `<hymn>.n<k>` for hymn-level notes).
  * `p` (1 page, X.90, the Puruṣa-sūkta): the same e-text as plain paragraphs.
* **Refs.** Griffith's own numbering, which is the standard Śākala maṇḍala.sūkta.ṛc, so refs align with
  `rigveda-shakala.sa.dcs`. There is one exception: Griffith numbers the dvipadā hymns I.65–70 by paired
  stanzas (5/5/5/5/5/6 against the ṛc counts 10/10/10/10/10/11), and refs there follow Griffith.
  * Verse 1 is often unnumbered (it opens with a drop capital) and is taken as 1.
  * `path` gives Book, hymn and verse. `extra.source_url` gives the hymn page.
* **Counts against the standard.** Hymns per maṇḍala match the standard 191/43/62/58/87/75/104/103/114/191,
  except that I.179 is missing. Verses per maṇḍala match the standard Śākala counts (10,552 in all) in
  maṇḍalas 2, 3, 4, 6, 7 and 8. Every difference is explained:
  * **I: 1,970 of 2,006.** The dvipadā pairing accounts for −30. I.179 (6 verses) is absent: the Wikisource
    page has only J. B. Hare's note that the hymn was "only found in the Appendix, with certain lines translated
    in Latin", and that note is not taken as text.
  * **V: 726 of 727.** V.55.8 has no number in the e-text, so it stays inside 5.55.7.
  * **IX: 1,107 of 1,108.** IX.7.9 has no number, so it stays inside 9.7.8.
  * **X: 1,745 of 1,754.** X.61.5–9 and X.86.16–17 are absent from the e-text. These are probably verses Griffith
    left untranslated, but this was not checked against the printed book. X.48.7 and X.132.5 have no number, so
    they stay inside the preceding verse.
  * DCS refs for the Ṛgveda are half-verse sentences (1.1 has 10, 1.2 has 16), so there was no per-hymn DCS
    comparison.
* **Irregular numbers in the e-text**, recorded in `validation_notes`:
  * misprints read in sequence and kept in `extra.printed_number`: I.91 "16" for 18, V.44 "11" for 14,
    VIII.82 "2§" for 29;
  * numbers printed as "2,", "6,", "12," or "1.AGNI" (II.10, II.28, III.8, V.32, VIII.48), read as numbers.
* **Unnumbered verses are flagged.** Verses with at least twice their hymn's usual number of lines are listed
  in `validation_notes`, because they may contain an unnumbered verse. There are 8, and the only false
  positives are X.106.5–8 (Wilson's long-lined rendering).
* **Text quirks.** OCR slips such as "1 have", "1ndra" and "Fbr" are kept as in the e-text. Griffith's Latin
  rendering of I.126.6–7 is kept.
* **Completeness and validation.** `completeness: partial` (I.179 and the verses above are missing), and
  `validated: false`: almost all pages are an unproofread pasted e-text, and some scan pages are at
  ProofreadPage quality 1–2.
  * Spot checks: 10/10 in the ingester, and 20/20 in a strict independent check (exact characters,
    whitespace ignored) against the cached pages.
  * No navigation or boilerplate passages, no duplicate refs.

## Granularity and text handling

* One passage per verse or sūtra (Upaniṣads, sūtras, Yājñavalkya, Ṛgveda, Kabīr poems). Prose and commentary
  are one passage per paragraph, ref `<base>.p<n>`.
* Translator footnotes become `kind: note`.
* Text is as in the source, with whitespace tidied:
  * prose lines are unwrapped, and a line ending in `-` is joined without a space because these e-texts keep
    compound hyphens at line ends;
  * verse and indented verse quotations keep their line breaks.
* Removed as artifacts, never as text:
  * PG header, footer and licence text, and `_italic_` markup;
  * footnote marks (`[12]`, `[FOOTNOTE 44:1]`, `[FN#3]`) and the e-texts' `Notes:` labels;
  * stray `.` lines, the translators' initials closing chapters (`E. B. C.`, `A. E. G.`), and centred
    `* * *` lines;
  * Wikisource headers, navigation, AuxTOC, layout switches, maintenance boxes ("A scan-backed, verifiable
    version …"), page-number spans (kept as `extra.page`) and reference lists (kept as notes).
* Unnumbered titles such as "KHÂNDOGYA-UPANISHAD." are used only as context in `path`.
* No generated text anywhere.
* Verses printed together ("1, 2.") are one passage at the first number, with `extra.verse_range` (Chāndogya
  2.13.1, Yājñavalkya 2.135).
* A verse number that stands inside a paragraph ("… 7. 'Fire enters …'") is split there and marked
  `extra.inline_number`.

## Validation (in each edition's `validation_notes`)

1. **Structure counts against independent standards.**
   * Chāndogya: khaṇḍas per prapāṭhaka 13/24/19/17/24/16/26/15 (154), all present, no verse-number gaps.
   * Verses per section match the standard counts for Kena (9/5/12/9), Īśā (18), Kaṭha (29/25/17/15/15/18,
     plus Müller's 19th verse in 2.3, the peace chant), Muṇḍaka (9/13/10/11/10/11) and Praśna (16/13/12/11/7/8).
   * Śaṅkara's sūtras per pāda match the standard 31/32/43/28/37/45.
   * Rāmānuja: 16 pādas, 545 sūtras (his known total).
   * Johnston: 51/55/55/34.
   * Yājñavalkya Book II: 307 ślokas, equal to DCS adhyāya 2.
   * Arnold: 18 chapters and 18 colophons. Paramananda: Kaṭha has the standard counts. Kabīr: poems 1–100.
   * DCS counts are reported for information only. For prose Upaniṣads and the Ṛgveda, DCS refs are not
     verse-level.
2. **Spot checks.** In the ingester, 10 seeded random passages per edition have every 8-word chunk compared
   (`textutil.quote_key`) with the raw cached source: all 10/10. I also ran an independent strict check, with
   exact characters and whitespace ignored, on 10 other random passages per edition against the raw files:
   250/250 matched.
3. **No navigation-only passages, no PG or Wikisource boilerplate** (`gutenberg_common.find_boilerplate`), no
   empty passages, no duplicate refs.
4. **Quality gate.** An edition is written only if (2) and (3) pass. `validated: true` additionally needs no
   unexplained numbering gaps and, for Wikisource, scan-backed proofread pages.

## Problems found and how they were handled

* **Misnumbering in the sources.** The printed or e-text number is kept in `extra.printed_number`, and each
  case is recorded in the validation notes.
  * Thibaut/Rāmānuja: the e-text numbers 2.2.32–42 as 33–43, though no sūtra is missing (31 "Not so, on
    account of the impossibility in one" is followed by "And likewise non-entireness of the Self"). These were
    renumbered so the pāda has Rāmānuja's 42.
  * Thibaut/Śaṅkara: 2.2.11 is printed "II." (letters) and was read as 11.
  * Müller Kaṭha: the transcription numbers I.3.15–17 as 18–20. They were read in sequence (Kaṭha I.3 has 17).
  * Johnston 2.5 and 3.34 and Yājñavalkya 2.129–132 have no period after the number, and Yājñavalkya
    2.151 and 2.175 have no space after it. A lenient pattern was used for these two texts.
  * Griffith (Ṛgveda): see the Ṛgveda section for misprinted and unnumbered verses.
* **Aitareya (Müller)**: the Wikisource page is a pasted, typed e-text, not scan-backed. Diacritics are
  simplified and some verse numbers are missing: Āraṇyaka 1.3.3.1, 3.2.3.3 and 3.2.4.5 have no number in
  the e-text, so their text stays with the preceding verse or becomes `.p<n>` prose. Both editions are
  therefore `validated: false`, and the Āraṇyaka is marked `partial`.
* **Footnote conventions differ between e-texts**: DP `[Footnote N: …]` with `[N]` marks, SBE-style
  `[FOOTNOTE 44:1. …]`, and `[FN#n]`. All are parsed, including marks broken across lines. Each note is
  anchored to the passage that carries its mark.
* "Elventh Khanda." (a Wikisource typo) is read as 11.

## Skipped, with reasons

| Item | Reason |
|---|---|
| sacred-texts.com (all) | Cloudflare challenge and terms forbid scraping; coordinator instruction |
| Telang: Bhagavad Gītā, Sanatsujātīya, Anugītā (SBE 8) | not on Project Gutenberg; no proofread Wikisource transcription found |
| Bühler: Manusmṛti (SBE 25) | not on PG; Wikisource has only chapter 1 transcribed |
| Thibaut/Śaṅkara Part II (SBE 38) | not on PG and not transcribed; so the Śaṅkara editions cover 1.1–2.2 only |
| Müller: Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Maitrāyaṇa, Kauṣītaki | no Wikisource transcription pages (Māṇḍūkya is not in Müller) |
| Dharmasūtras, gṛhyasūtras, Viṣṇu/Nārada/Bṛhaspati smṛtis, Śatapatha, Keith's TS, Bloomfield's AV | not on PG, not transcribed on Wikisource; raw OCR not used |
| Griffith: Atharvaveda, Sāmaveda, White Yajurveda | not done in this run (time and the rate-limited shared IP). Whether Wikisource has them was not checked; there is no page titled "The Texts of the White Yajurveda". Next candidates. |
| Yoga-Vāsiṣṭha, V. L. Mitra (PG #71326, 71063, 71064, 71095, 46531, 71248, 71249) | available but not done: 7 e-books (6.5 MB) with many irregular roman chapter numbers (CLXXXX, CCIL, CCLVIX) and a numbering restart in Book VI; needs its own parser |
| Aṣṭāvakra-gītā, Sāṅkhya-kārikā, Nārada-bhakti-sūtra, Tiruvācakam, Kural | no PG or proofread Wikisource e-text found |
| Gospel of Sri Ramakrishna (1942) | not public domain in the US; skipped as instructed |
| Mahābhārata, Rāmāyaṇa, Purāṇas | out of scope (another team) |

## Changes needed in shared files (not made by this team)

* `catalog/`: works `songs-of-kabir` and `vivekananda-jnana-yoga-2` are new. `catalog/sources.json` has
  `wikisource` but not `wikisource-en`; `regional_wiki` already uses `wikisource-<lang>`, so add an alias or an
  entry.
* `gutenberg_common.fetch_text` prefers `.txt` (often ASCII) over `-8.txt` (Latin-1). This team passes
  `prefer=("-0.txt", "-8.txt", ".txt")` to keep diacritics, and the default may want the same order.
* `gutenberg_common.unwrap` adds a space after a line-final hyphen (`non- permanent`). This team uses a local
  variant that joins such lines without a space.
