# Project Gutenberg: epics, Purāṇas and story literature (English)

This ingester covers public-domain English translations of the Mahābhārata, the Rāmāyaṇa, the Purāṇas
and Hindu story literature from Project Gutenberg.

Code:

* `ananta/ingest/gutenberg_epics.py` holds the Ganguli Mahābhārata, the Griffith Rāmāyaṇa and the entry point.
* `ananta/ingest/gutenberg_dutt.py` holds M. N. Dutt's Rāmāyaṇa, Viṣṇu Purāṇa and Harivaṃśa.
* `ananta/ingest/gutenberg_stories.py` holds Tawney, Ryder, Arnold, Milman and Wortham.
* `ananta/ingest/gutenberg_common.py` holds the shared helpers: fetching, PG boilerplate, text and DOM helpers, and spot checks.

Vedic, Upaniṣad and darśana texts on Gutenberg are handled by another team and are out of scope here.

```
export ANANTA_HOME=/home/user/ananta-data
cd /home/user/sandbox/ananta
python3 -m ananta.ingest.gutenberg_epics                        # all jobs; rewrites logs/gutenberg_epics_report.json
python3 -m ananta.ingest.gutenberg_epics ganguli griffith       # selected jobs
```

There are 11 jobs:

* `ganguli`, `griffith`
* `dutt-ramayana`, `dutt-vishnu`, `dutt-harivamsha`
* `tawney-kathasaritsagara`, `ryder-goblins`, `arnold-hitopadesha`, `milman`, `wortham-markandeya`

The run is idempotent and works offline once `raw/` is filled; a full run takes about 25 s. The per-edition validation report is in `$ANANTA_HOME/logs/gutenberg_epics_report.json`.

## Source, fetching, licence

* **Mirror.** www.gutenberg.org was down for maintenance (2026-12-04), so every file comes from the official PGLAF mirror `https://gutenberg.pglaf.org/`.
  * The path is the digits of the ebook number except the last, then the number. For example, 15474 is at `/1/5/4/7/15474/`.
  * The ingester reads the directory listing and prefers `-0.txt` (UTF-8), then `.txt`, then `-8.txt`. The `-h/` HTML is used as the source (Tawney) or as an independent witness.
* **Downloads.** Every download goes through `ananta.ingest.fetch.get(url, min_interval=2.0)`, which caches files under `raw/gutenberg.pglaf.org/`. The mirror has no robots.txt (404), so all paths are allowed.
* **No sacred-texts.com.** Nothing was fetched from sacred-texts.com. Some PG e-texts were originally scanned there (Ganguli, Wortham); their credits are kept in `Edition.notes`.
* **PG boilerplate.** The header up to and including `*** START OF ...`, and everything from `*** END OF ...` / `End of (the) Project Gutenberg ...`, are cut off before parsing. This covers the licence, the "Produced by" lines and the transcriber's notes.
  * Every edition is scanned for PG/licence strings, with zero hits.
  * The essential PG statement ("This eBook is for the use of anyone anywhere at no cost ...") and the trademark caveat are quoted in `Edition.notes`.
* **Licence fields.** Every edition has:
  * `license`: "Public domain in the US (published <year>); e-text: Project Gutenberg, distributed under the Project Gutenberg License"
  * `rights_class`: `redistributable`
  * `attribution`: "<translator> (tr.), <year>; e-text: Project Gutenberg (ebook #N)"
  * `source_id`: `project-gutenberg`

## Editions

| edition | work | translator, date | PG ebook(s) | passages | words | completeness | validated |
|---|---|---|---|---:|---:|---|---|
| `mahabharata.en.ganguli` | mahabharata | K. M. Ganguli, 1883–1896 (prose) | 15474–15477 | 11,383 | 2,577,155 | complete | yes |
| `ramayana-valmiki.en.griffith` | ramayana-valmiki | R. T. H. Griffith, 1870–1874 (verse) | 24869 | 3,304 | 399,586 | partial (Books I–VI) | yes |
| `ramayana-valmiki.en.dutt` | ramayana-valmiki | M. N. Dutt, 1891–1894 (prose) | 57265, 57826, 60188, 62496 | 2,016 | 583,864 | complete | yes |
| `vishnu-purana.en.dutt` | vishnu-purana | M. N. Dutt, 1896 | 66208 | 971 | 146,993 | complete | yes |
| `harivamsha.en.dutt` | harivamsha | M. N. Dutt, 1897 | 61937 | 1,568 | 305,389 | complete | yes |
| `kathasaritsagara.en.tawney` | kathasaritsagara | C. H. Tawney, 1880–1884 | 40588 (HTML) | 4,812 | 618,044 | complete | yes |
| `vetala-panchavimshati.en.ryder` | vetala-panchavimshati | A. W. Ryder, 1917 | 52309 (witness 2290) | 672 | 39,558 | partial | yes |
| `hitopadesha.en.arnold` | hitopadesha | Edwin Arnold, 1861 (repr. 1900) | 13268 (Hitopadeśa part) | 1,086 | 29,079 | partial (abridged by Arnold) | yes |
| `mahabharata.en.milman` | mahabharata | H. H. Milman, 1835 (verse) | 19529 | 252 | 37,545 | partial (3 episodes) | yes |
| `ramayana-valmiki.en.milman` | ramayana-valmiki | H. H. Milman, 1835 (verse) | 19529 | 15 | 3,486 | partial (1 episode) | yes |
| `markandeya-purana.en.wortham` | markandeya-purana | B. Hale Wortham, 1881 (verse) | 7169 | 9 | 7,210 | partial (adhyāyas 7–8) | yes |
| **total** | | | | **26,088** | **4,747,909** | | |

* Words are counted with `textutil.word_count` over all passages, including notes.
* "Validated" means the edition-specific checks below passed. It does not mean every word was proofread.
* All are translations, not retellings.

## Validation method (all editions)

* **Structure.** The printed division numbering is checked for presence, gaps, duplicates and order.
  * It is compared with an independent list: the file's own contents list, PG's HTML edition, or an older transcription of the same book.
* **Footnotes.** Footnote markers are checked against footnotes: every note anchored, every marker resolved.
* **Spot checks.** 10 random passages (seed 108, text longer than 40 characters) must occur in an independent rendering.
  * The comparison uses `textutil.quote_key`: case, punctuation and whitespace are ignored.
  * Passages over 300 characters are checked as head, middle and tail windows.
  * Tawney uses a folded comparison because the witness drops diacritics.
* **Clean passages.** No empty passages, and no PG boilerplate in any passage.
* **Result.** `completeness`, `validated`, `validation_notes` and `stats.words` are written into each `<edition>.meta.json`.
  * `python -m ananta.validate` is compatible. It leaves the epic editions alone because their outlines are restricted to the critical-edition sources. It confirms Dutt's Viṣṇu Purāṇa as 126/126 adhyāyas.

## Mahābhārata — Ganguli (`mahabharata.en.ganguli`)

**Refs.** Refs are `<book>.<section>.p<n>`, with sections numbered as printed: "SECTION XXXIII" becomes 33, and the bare "33" headings of books 8–11 and 16–18 likewise.

* The ref system is "ganguli book.section.paragraph (Calcutta/vulgate sectioning; NOT critical-edition numbering)".
* Path: `["Book 5 — Udyoga Parva", <sub-parva if printed under the heading>, "Section XXXIII"]`. When no sub-parva is printed under the heading, the last printed sub-parva is kept in `extra.subparva_last_printed`.
* Prose paragraphs are kind `prose`.
* Footnotes are kind `note` with ref `<b>.<s>.n<k>`, where k is the printed number. Each note is filed under the section where its marker "[k]" first appears, with `extra.anchor_refs`.
* Colophons ("So ends …", "The end of … Parva") are `.c<n>`.
* Bracketed remarks of the e-text editor J. B. Hare are `.e<n>`, kind note, with `note_by`.
* The translator's preface is `preface.p<n>`.
* Bhagavad Gītā chapters: Bhīṣma sections XXV–XLII carry the e-text editor's label "[(Bhagavad Gita Chapter N)]". This is kept as `extra.etext_label` plus `extra.alt_refs`, and the ref stays 6.25 … 6.42.

**Book boundaries** come from the "BOOK n" title blocks inside each of the four volumes:

* #15474: books 1–3
* #15475: books 4–7
* #15476: books 8–12
* #15477: books 13–18

Bare-number section headings are accepted only when they equal the expected next number.

**All 18 books present.** Sections per book (as headed in the e-text) against the independent list:

| book | sections | highest | numbering gaps | independent list | note |
|---|---:|---:|---|---|---|
| 1 Ādi | 236 | 236 | — | HTML: identical (236) | 175–177 out of order and scrambled (see below); the HTML TOC omits 64 |
| 2 Sabhā | 79 | 80 | 67 | HTML: identical (79) | heading LXVII missing in e-text and HTML |
| 3 Vana | 313 | 313 | — | HTML: identical | |
| 4 Virāṭa | 72 | 72 | — | HTML: identical | |
| 5 Udyoga | 199 | 199 | — | HTML: identical | |
| 6 Bhīṣma | 124 | 124 | — | HTML: identical | |
| 7 Droṇa | 200 | 203 | 54, 55, 189 | HTML: identical (200) | headings missing in e-text and HTML; the HTML TOC omits 105, 151, 182 |
| 8 Karṇa | 96 | 96 | — | 2005 release: identical | |
| 9 Śalya | 65 | 65 | — | 2005: identical | |
| 10 Sauptika | 18 | 18 | — | 2005: identical | |
| 11 Strī | 27 | 27 | — | 2005: 26 | the 2005 release lacks heading 13 (text present) |
| 12 Śānti | 363 | 365 | 35, 364 | 2005: identical | "SECTION XXXIV-XXXV" printed as one; no CCCLXIV in the source |
| 13 Anuśāsana | 168 | 168 | — | 2005: 168 | 2005 prints 168 twice instead of 163 |
| 14 Aśvamedhika | 92 | 92 | — | 2005: 92 | 2005 prints 5 twice instead of 10 |
| 15 Āśramavāsika | 39 | 39 | — | 2005: identical | |
| 16 Mausala | 8 | 8 | — | 2005: identical | |
| 17 Mahāprasthānika | 3 | 3 | — | 2005: identical | |
| 18 Svargārohaṇa | 6 | 6 | — | 2005: identical | |

* Total: 2,108 sections.
* Volumes 1–2 are compared with the section headings in the body of PG's HTML edition. Volumes 3–4 have no HTML on PG, so they are compared with PG's 2005 release (`old/20050326-*.txt`).
* No section of either witness is missing here.
* Footnotes 3,820 = markers 3,820 in every book. Books 8–11 and 16–18 have no footnotes in this e-text.
* Kinds: 7,495 prose, 3,836 note (footnotes, the preface and 2 editor notes), 52 colophon.
* Spot checks: 10/10. Empty passages: 0. Boilerplate: 0.

**Quality flags** (`extra.quality`, 57 passages):

* 1.175–1.177: the text is scrambled in the scan, and CLXXVII is printed before CLXXVI.
* 2.66, 7.53, 7.188: the following heading is missing, so their text presumably also covers 2.67, 7.54–55 and 7.189.
* 12.34 covers XXXIV–XXXV.
* 12.363: there is no 364.
* Passages that contain JBH remarks are flagged.

## Rāmāyaṇa — Griffith (`ramayana-valmiki.en.griffith`)

**Refs.** Cantos are `<book>.<canto>.p<n>`, kind `verse`, one passage per stanza group as printed.

* The Invocation is `0.inv.p<n>`.
* Footnotes "(k)" are numbered through the work and filed as `<b>.<c>.n<k>`.
* The Appendix and Additional Notes are kind note (`app.p<n>`, `addnotes.p<n>`). The Latin, Italian and French extracts there have `lang` set.

**Cantos per book:** 1:75, 2:119, 3:76, 4:67, 5:55, 6:101, total 493. This is identical to the book's own contents.

* Griffith himself omitted cantos, absent from his contents too:
  * Book I: 37–38
  * Book V: 5, 28–29, 39–40, 59–64
  * Book VI: 55–58, 76–92, 94–95, 97–99, 104–105, 107
* There is no Uttarakāṇḍa translation, so completeness is partial.
* Spot checks: 10/10 against PG's HTML edition.

## M. N. Dutt: Rāmāyaṇa, Viṣṇu Purāṇa, Harivaṃśa

**Refs.** Refs are `<division>.<section>.p<n>` with the printed numbering.

* Obvious misprinted numerals are numbered from their position, and the printed heading is kept in `extra.printed_heading`. Examples: "Section CXI" where XCI belongs, "LIXVIII", "SECTI0N".
* Superscript or "[n]" markers stay in the text. Notes are `.n<k>`.

**Rāmāyaṇa** (#57265, #57826, #60188, #62496): 656 sections.

* Sections per kāṇḍa against the book's contents:
  * Bāla 76/75
  * Ayodhyā 118/118
  * Araṇya 76/76
  * Kiṣkindhā 67/67
  * Sundara 67/67
  * Yuddha 129/129
  * Uttara 123/122
* Printed numbering gaps: Bāla 43, Yuddha 72, Uttara 42.
* Araṇya 56 is printed twice, so one ref becomes `~2`.
* Some paragraphs are very long (up to about 28k characters), as printed.

**Viṣṇu Purāṇa** (#66208): 126 sections. Parts I–VI have 22, 16, 18, 24, 38 and 8 sections. That is 126/126 adhyāyas of the vulgate.

**Harivaṃśa** (#61937): 185 chapters in division 1 (with "The Prelude" as chapter 0) and 49 in the Bhaviṣya Parva.

* The printed numbering jumps from CXXVII to CCXVIII, and the book's contents agree. This is a numbering slip, not lost text: the narrative and the footnote sequence run on.
* 3 duplicate refs come from printed duplicates.

All three: spot checks 10/10 against PG's HTML edition.

## Story literature and episodes (`gutenberg_stories.py`)

### Kathāsaritsāgara — Tawney (`kathasaritsagara.en.tawney`)

**Source file.** The source is PG's TEI-based HTML of #40588, not the plain text. The plain-text file strips the print's diacritics: about 9,000 ś/ṭ/ḍ/ṇ/ṛ are lost there, and Greek is transliterated. The HTML keeps them. It also:

* keeps chapter-wise footnotes;
* integrates Tawney's addenda and corrigenda;
* marks 826 transcriber corrections, whose source readings are kept in `extra.corrections`.

**Refs.**

* Paragraphs are `<book>.<chapter>.p<n>`, using Tawney's continuous chapter (taraṅga) number I–CXXIV.
* Text before a book's first chapter is `<book>.0.p<n>`.
* Story sections (the HTML's div2) are headings `.h<n>`, and the story title goes into `extra.story` and the path. The "(Vetála n.)" sub-headings are also headings.
* Tawney's "Note" sections are `.tn<n>`, kind note.
* Footnotes are `.n<k>`, numbered per chapter. Each marker links to its note by HTML id, so repeated markers ("pseudo-notes") resolve too.

**Validation.**

* 18 books and 124 chapters, continuous. Chapters per book are identical to the contents list of the plain-text rendering.
* 376 story headings and 26 translator's Note sections.
* Footnotes 1,624, all referenced and all resolved.
* Spot checks 10/10 against the plain-text rendering. Both sides are compared with diacritics, digits and "[n]" markers folded away, because that file differs exactly there.

### Twenty-two Goblins — Ryder (`vetala-panchavimshati.en.ryder`)

* **Source.** The 1917 Dent illustrated edition (#52309). The older independent transcription (#2290) is the witness.
* **Refs.** `intro.p<n>`, `<1–22>.p<n>`, and `concl.p<n>`. Each riddle title is `<n>.h1`.
* **Section breaks.** "* * *" breaks are recorded as `extra.section_break_before`.
* **Not ingested.** Illustration captions.
* **Validation.** All 22 titles are identical to #2290's contents. Spot checks: 10/10.
* **Completeness: partial.** The e-text does not name Ryder's Sanskrit recension. Its frame speaks of "twenty-two … puzzle-stories", while other recensions (e.g. Kathāsaritsāgara chs. 75–99) have 25.

### Hitopadeśa — Arnold (`hitopadesha.en.arnold`)

* **Source.** "The Book of Good Counsels" (1861), as reprinted in "Hindu Literature" (New York: Colonial Press, 1900, PG #13268). Only the Hitopadeśa part of that anthology is ingested.
* **Refs.**
  * `0.p<n>` for the Introduction (the frame story).
  * `1`–`4` for The Winning of Friends, The Parting of Friends, War and Peace.
  * Story titles are headings, carried in `extra.story` and the path.
  * Indented ślokas are kind `verse`.
  * Footnotes "[n]" (21 of them) are `.n<k>`.
  * The translator's preface is kind note.
* **Validation.**
  * Every story in the anthology's contents was found.
  * One titled story, "The Story of the Tiger and the Traveller", is not listed in the contents.
  * Spot checks: 10/10 against the HTML.
* **Completeness: partial.** Arnold says he abridged the ślokas ("a condensed but faithful transcript").

### Milman, *Nala and Damayanti and other poems* (1835, #19529)

**`mahabharata.en.milman`** holds three Mahābhārata episodes:

* Nala: books I–XXVI, `nala.<book>.p<n>`, all present.
* The Brahmin's Lament: `brahmins-lament.p<n>`. Only "THIRD SONG." is headed in the source, and it is kept as a heading.
* The Deluge: `deluge.p<n>`.

Common to both Milman editions:

* Milman's introductions are kind note (`<episode>.intro.p<n>`), and his Preface is `preface.p<n>`.
* Verse lines are kept. Over-long lines that the e-text wraps onto an indented continuation line are re-joined.
* Omission marks "* * *" are recorded as `extra.omission_before`.
* Footnotes ("[Footnote n: p. x. l. y. …]") are filed as `.n<k>`: 146 + 12, all resolved.

**`ramayana-valmiki.en.milman`** holds "The Death of Yajnadatta" (Ayodhyā Kāṇḍa). The poem is a single unbroken verse block in the source.

The volume's essay "The Descent of the Ganges" (a Quarterly Review article quoting translations) is not ingested.

Spot checks: 10/10 for both editions.

### Mārkaṇḍeya Purāṇa VII–VIII — Wortham (`markandeya-purana.en.wortham`)

* **Source.** The Hariścandra episode in blank verse, from JRAS n.s. XIII (1881) (#7169).
* **Refs.** `7.p<n>` and `8.p<n>`. The closing running title is `8.c1`.
* **Spelling.** The e-text's transliteration ("Pa.n.du", "Harišchandra") is kept. Its `__emphasis__` markup is removed.
* **Validation.** Spot checks: 8/8. Only 8 passages are longer than 40 characters.

## Problems and known limitations

* **Ganguli e-text defects.**
  * The scrambled Ādi 175–177.
  * Four missing section headings (2.67, 7.54, 7.55, 7.189), whose text is merged into the preceding section.
  * Śānti XXXIV–XXXV printed as one section.
  * These are flagged in `extra.quality` and not repaired.
* **Ganguli footnotes.** Books 8–11 and 16–18 of Ganguli have no footnotes in the PG e-text.
* **Ganguli numbering.** The section numbering is Ganguli's Calcutta/vulgate numbering. It is not aligned to critical-edition adhyāyas, and no concordance is attempted.
* **Dutt.** Misprinted section numerals are repaired positionally. Each one is listed in `validation_notes`, with the printed form in `extra.printed_heading`. Printed duplicates remain as `~2` refs: Dutt Rāmāyaṇa 1, Harivaṃśa 3.
* **Long passages.**
  * Some Dutt paragraphs reach about 28k characters.
  * Milman's "Death of Yajnadatta" is a single verse block of about 3,000 words.
  * Both are kept as printed.
* **Tawney.**
  * One plain-text artefact is avoided by using the HTML.
  * The HTML's transcriber corrections are applied, with the source reading kept in `extra.corrections`.
  * Footnote numbers follow the HTML (per chapter), not the plain text's per-volume numbering.
* **Arnold.** The Hitopadeśa text is the 1900 anthology reprint. Its footnotes may be the anthology editor's rather than Arnold's (the e-text does not distinguish), so `note_by` says so.
* **Ryder.** The Sanskrit source recension is not stated in the e-text.

## Skipped items, with reasons

* **Retellings, adaptations and studies, not translations:**
  * Burton, *Vikram and the Vampire* (#2400, #48511). Burton calls it "adapted"; it is a free adaptation of 11 of the 25 Vetāla tales.
  * Oman, *The Great Indian Epics* (#73417).
  * Mackenzie, *Indian Myth and Legend* (#47228).
  * Mitra & D'Anvers, *Hindu Tales from the Sanskrit* (#11310).
  * Dutta, *Tales from the Hindu Dramatists* (#18285).
  * Toru Dutt, *Ancient Ballads and Legends of Hindustan* (#23245).
  * Barnett, *Hindu Gods and Heroes* (#22885).
  * *Tales of Ind* (#11096).
  * Sorabji, *Indian Tales of the Great Ones* (#69647).
  * James, *The Magic Bed* (#37708).
  * Jacobs and Stokes, *Indian Fairy Tales* (#7128, #31209), and Frere, *Old Deccan Days* (#36696): folk-tale collections.
  * Sinha, *A Study of the Bhāgavata Purāṇa* (#39442): a study.
  * Arnold, *Indian Poetry* (#25965): free renderings.
* **Duplicates:**
  * The earlier partial Ganguli releases (#7864, #7965, #11894, #12058, #12333) are superseded by #15474–15477.
  * The Rāmāyaṇa extracts in #13268 are Griffith's (ingested in full from #24869).
  * The Nala in #13268 is an abridged Arnold selection (Milman's complete Nala is ingested).
* **Outside this team's scope:**
  * Bhagavad Gītā translations (#2388) and the Yoga-Vāsiṣṭha (#46531, #71063–71326): darśana / Gītā.
  * Vedānta-sūtras, Upaniṣads and Yoga-sūtras: the Vedic/darśana team.
  * Yājñavalkya law (#21918).
  * *Sarva-darśana-saṃgraha* (#34125).
  * Kālidāsa's kāvya and drama: Monier-Williams' *Śakoontalā* (#12169 and in #13268), Ryder's Kālidāsa (#16659), and Griffith's *Birth of the War-God* (#31968). These are classical poetry and drama, not epic, purāṇa or story literature. They are left for a classical-literature pass.
  * Jātaka collections (#7518, #51880, #62514): Buddhist.
  * Vidyāpati (#38174).
  * Kabir (#6519).
* **Not on PG:**
  * No PD English Garuḍa, Devī-Bhāgavata, Bhāgavata or Śiva Purāṇa translation.
  * No Ryder *Panchatantra*.
  * No Tulsīdās translation was found in the catalogue.
