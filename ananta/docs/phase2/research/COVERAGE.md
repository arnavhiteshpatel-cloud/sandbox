# Scripture coverage matrix

*Phase II, wave 0. Two measurements are recorded here. **Phase I**: measured on 2026-12-05 against
`/home/user/ananta-data/library.db` (built 2026-12-04T03:44:37, build id `2270f47c…`), the 397 `corpus/*.meta.json`
files then beside it, and `catalog/` as committed (§1–§6 as first written). **Phase II**: measured on 2026-12-05
13:10 UTC against `/home/user/ananta-p2/library.db` (built 2026-12-05T11:54:28, build id `a8cbc043…`), its 431
`corpus/*.meta.json` files and the updated `catalog/` (§0, plus cells and sentences marked "(Phase II)" in §2–§5;
the Phase I values of every changed number are kept in §0). Every number below was produced by the queries in §6
and can be re-run. Nothing was modified.*

Companion: `ACQUISITION_PLAN.md` (what to fetch next, with licence reasoning).

## 0. Phase II update (measured 2026-12-05 13:10 UTC, library.db built 2026-12-05T11:54:28)

Measured against `/home/user/ananta-p2/library.db` (build id `a8cbc043…`; `meta.stats`: 714,197 passages,
72,254 chunks, 318 works), the 431 `corpus/*.meta.json` files beside it and `catalog/` as it stands now, by
re-running every query of §6 with `ANANTA_HOME=/home/user/ananta-p2 PYTHONPATH=.` (databases opened read-only).
The Phase I column is the record of §1–§3. The same queries re-run today on `/home/user/ananta-data/library.db`
reproduce every Phase I number of §1–§3 (the catalog statuses too, with today's `catalog/`), except one slip in
§2 (0.3, item 4) and the Advaita catalogued count of the §3.1 school table, which a re-derived rule puts at 72
against the printed 73 (§6.4).

**Headline counts (§1) and retrieval scope (§2)**

| Quantity | Phase I | Phase II | Change |
|---|---|---|---|
| Works in the master catalog | 1,905 (75 exact-id merges, 62 `same_as` folds, 0 corpus-only) | 1,905 (75 / 62 / 0) | none |
| Works in the library | 314 | 318 | +4 |
| … complete and validated | 138 | 138 | 0 |
| … unvalidated | 146 | 145 | −1 |
| … partial | 30 | 35 | +5 |
| Catalogued, not acquired | 1,422 | 1,418 | −4 |
| … uncertain / attested-unavailable | 112 / 57 | 112 / 57 | 0 |
| Editions (= `.meta.json` files, set-equal, no orphan either way) | 397 | 431 | +34 |
| Passages (`count(*)` = `sum(n_passages)`) | 663,049 | 714,197 | +51,148 |
| Redistributable (bundled) editions / works / passages | 80 / 47 / 82,634 | 114 / 64 / 133,782 | +34 / +17 / +51,148 |
| Licence/source records in `catalog/sources.json` | 58 | 58 | 0 |
| Editions by completeness/validated: complete/1, complete/0, partial/1, partial/0, unknown/0 | 172, 14, 27, 20, 164 | 175, 30, 26, 36, 164 | +3, +16, −1, +16, 0 |
| Chunks (all languages) / English chunks / Sanskrit chunks | 57,211 / 29,781 / 0 | 72,254 / 44,824 / 0 | +15,043 / +15,043 / 0 |
| conversation · en: editions / passages | 39 / 32,083 | 42 / 61,013 | +3 / +28,930 |
| conversation · sa: editions / passages | 172 (155 originals, 17 commentaries) / 397,310 | 172 (155, 17) / 397,310 | 0 |
| study · en: editions / passages | 6 / 18,413 | 37 / 40,631 | +31 / +22,218 |
| study · ta, gu, mr, kn, te, awa: editions / passages | 58 / 57,096 (printed as 57,146 in §2; see 0.3) | 58 / 57,096 | 0 |
| study · sa: editions / passages | 122 / 158,147 | 122 / 158,147 | 0 |
| English conversation works / editions / chunk words (§6.2) | 21 / 39 / 5,065,131 | 23 / 42 / 6,156,986 | +2 / +3 / +1,091,855 |
| Share of English conversation words: Mahābhārata / Rāmāyaṇa / Brahmasūtra | 52.9 % / 19.6 % / 9.1 % | 43.5 % / 16.1 % / 7.6 % | −9.4 / −3.5 / −1.5 pt |
| Share: Yoga Vāsiṣṭha (Mitra) | 0 % | 17.5 % | +17.5 pt |
| Share: Harivaṃśa / Bhagavad Gītā / Viṣṇu Purāṇa | 6.2 % / 3.4 % / 3.0 % | 5.1 % / 2.8 % / 2.5 % | −1.1 / −0.6 / −0.5 pt |
| Share: 7 Upaniṣads + Aitareya Āraṇyaka / everything else | 1.4 % / 4.4 % | 1.2 % / 3.8 % | −0.3 / −0.6 pt |

(Share changes are computed from unrounded shares.)

**Matrix totals of §3 per branch** (same columns and branch rules as §3; one row per column that changed,
one row per branch whose columns are all unchanged)

| Quantity | Phase I | Phase II | Change |
|---|---|---|---|
| Vedic Saṃhitās (+ padapāṭhas): all §3 columns | unchanged | unchanged | none |
| Brāhmaṇas: all §3 columns | unchanged | unchanged | none |
| Āraṇyakas: all §3 columns | unchanged | unchanged | none |
| Upaniṣads — principal: in library (valid./unval./partial) | 12 (10/2/0) | 13 (10/3/0) | held +1, unval. +1 |
| Upaniṣads — principal: not acquired | 1 | 0 | −1 |
| Upaniṣads — principal: editions | 36 | 49 | +13 |
| Upaniṣads — principal: passages | 7,652 | 9,314 | +1,662 |
| Upaniṣads — principal: edition languages | sa 23, en 13 | en 26, sa 23 | en +13 |
| Upaniṣads — minor: all §3 columns | unchanged | unchanged | none |
| Vedāṅgas, kalpa-sūtras, ancillary: all §3 columns | unchanged | unchanged | none |
| Vedic bhāṣyas (Sāyaṇa etc.): all §3 columns | unchanged | unchanged | none |
| Itihāsa (MBh, Rām, Harivaṃśa, sections): all §3 columns | unchanged | unchanged | none |
| Gītās (Bhagavad Gītā and other Gītās): editions | 23 | 26 | +3 |
| Gītās (Bhagavad Gītā and other Gītās): passages | 13,725 | 15,344 | +1,619 |
| Gītās (Bhagavad Gītā and other Gītās): edition languages | sa 16, en 7 | sa 16, en 10 | en +3 |
| Gītās (Bhagavad Gītā and other Gītās): English works usable in conversation (eds / passages) | 1 (5 / 1,792) | 2 (6 / 2,091) | works +1, eds +1, passages +299 |
| Mahāpurāṇas: editions | 21 | 22 | +1 |
| Mahāpurāṇas: passages | 140,822 | 145,733 | +4,911 |
| Mahāpurāṇas: edition languages | sa 19, en 2 | sa 19, en 3 | en +1 |
| Upapurāṇas & māhātmyas: all §3 columns | unchanged | unchanged | none |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra): in library (valid./unval./partial) | 16 (1/14/1) | 16 (1/10/5) | unval. −4, partial +4 |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra): editions | 17 | 22 | +5 |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra): passages | 19,329 | 28,797 | +9,468 |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra): edition languages | sa 16, en 1 | sa 16, en 6 | en +5 |
| Śaiva Āgama / Tantra: all §3 columns | unchanged | unchanged | none |
| Vaiṣṇava Āgama (Pāñcarātra, Vaikhānasa): all §3 columns | unchanged | unchanged | none |
| Śākta Tantra / Śrīvidyā: all §3 columns | unchanged | unchanged | none |
| Yoga texts & Nātha/haṭha (incl. Mokṣopāya): all §3 columns | unchanged | unchanged | none |
| Darśana — Śaiva philosophy (Pratyabhijñā, Siddhānta): all §3 columns | unchanged | unchanged | none |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā: editions | 18 | 21 | +3 |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā: passages | 9,166 | 9,963 | +797 |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā: edition languages | sa 16, en 2 | sa 16, en 5 | en +3 |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā: English works usable in conversation (eds / passages) | 1 (2 / 525) | 1 (3 / 719) | works +0, eds +1, passages +194 |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography): editions | 27 | 29 | +2 |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography): passages | 27,973 | 30,200 | +2,227 |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography): edition languages | sa 21, en 6 | sa 21, en 8 | en +2 |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography): English works usable in conversation (eds / passages) | 3 (6 / 4,488) | 3 (6 / 4,824) | works +0, eds +0, passages +336 |
| Stotra / sahasranāma / embedded hymns (incl. Devī Māhātmya): editions | 25 | 26 | +1 |
| Stotra / sahasranāma / embedded hymns (incl. Devī Māhātmya): passages | 1,458 | 2,019 | +561 |
| Stotra / sahasranāma / embedded hymns (incl. Devī Māhātmya): edition languages | sa 25 | sa 25, en 1 | en +1 |
| Bhakti, sectarian & regional literature: in library (valid./unval./partial) | 68 (44/5/19) | 71 (44/7/20) | held +3, unval. +2, partial +1 |
| Bhakti, sectarian & regional literature: not acquired | 257 | 254 | −3 |
| Bhakti, sectarian & regional literature: editions | 71 | 77 | +6 |
| Bhakti, sectarian & regional literature: passages | 66,622 | 96,525 | +29,903 |
| Bhakti, sectarian & regional literature: edition languages | ta 34, gu 12, sa 11, mr 5, kn 3, en 3, te 2, awa 1 | ta 34, gu 12, sa 11, en 9, mr 5, kn 3, te 2, awa 1 | en +6 |
| Bhakti, sectarian & regional literature: English works usable in conversation (eds / passages) | 2 (3 / 2,740) | 3 (4 / 30,841) | works +1, eds +1, passages +28,101 |
| Kāvya, kathā, subhāṣita, drama, other: all §3 columns | unchanged | unchanged | none |
| **Total**: catalogued | 1,905 | 1,905 | none |
| **Total**: in library (valid./unval./partial) | 314 (138/146/30) | 318 (138/145/35) | held +4, unval. −1, partial +5 |
| **Total**: not acquired | 1,422 | 1,418 | −4 |
| **Total**: uncertain / unavailable | 112 / 57 | 112 / 57 | none |
| **Total**: editions / passages | 397 / 663,049 | 431 / 714,197 | +34 / +51,148 |
| **Total**: English works usable in conversation (eds / passages) | 21 (39 / 32,083) | 23 (42 / 61,013) | works +2, eds +3, passages +28,930 |

### 0.1 Editions added in Phase II

The 34 editions in `ananta-p2/library.db` that are not in the Phase I `library.db` `editions` table (none was
removed). All 34 are English, all have `rights_class = redistributable` in their `meta.json` (and all 34 are in
the repo's `corpus/` bundle, which now holds exactly the 114 redistributable editions); 33 come from Internet
Archive scans, 1 from Project Gutenberg. Only 3 are in conversation scope; the other 31 are `study` (uncorrected
OCR below the quality gate's target, or, for the dharma texts, kept out of guidance by a content decision).
Together they add 50,812 passages; the other +336 is the one changed edition (below).

| Branch (§3 row) | Edition | Passages | Completeness / validated | Retrieval | Licence basis (from `meta.json`; all `redistributable`) |
|---|---|---|---|---|---|
| Upaniṣads — principal | `isha-upanishad.en.hume` | 18 | complete / 1 | study | Public domain: R. E. Hume (1877–1948), *The Thirteen Principal Upanishads*, Oxford 1921 (US: pre-1930; India: author died 1948) |
| | `kena-upanishad.en.hume` | 34 | complete / 0 | study | same |
| | `katha-upanishad.en.hume` | 119 | complete / 0 | study | same |
| | `prashna-upanishad.en.hume` | 67 | complete / 1 | study | same |
| | `mundaka-upanishad.en.hume` | 63 | complete / 0 | study | same |
| | `mandukya-upanishad.en.hume` | 12 | complete / 1 | study | same |
| | `taittiriya-upanishad.en.hume` | 38 | complete / 0 | study | same |
| | `aitareya-upanishad.en.hume` | 32 | complete / 0 | study | same |
| | `chandogya-upanishad.en.hume` | 619 | complete / 0 | study | same |
| | `brihadaranyaka-upanishad.en.hume` | 429 | complete / 0 | study | same |
| | `shvetashvatara-upanishad.en.hume` | 112 | complete / 0 | study | same |
| | `kaushitaki-upanishad.en.hume` | 47 | complete / 0 | study | same |
| | `maitrayaniya-upanishad.en.hume` | 72 | complete / 0 | study | same (first edition of this work in the library) |
| Gītās | `ashtavakra-gita.en.richards` | 299 | complete / 0 | **conversation** | Public domain *by the translator's dedication* (J. Richards, 1996), not by age |
| | `bhagavad-gita.en.govindacharya` | 697 | partial / 0 | study | PD in the US (Madras 1898); India status unverified (translator's death date not verified) |
| | `bhagavad-gita.cm.en.ramanuja-govindacharya` | 623 | partial / 0 | study | same (Rāmānuja's Gītā-bhāṣya in English) |
| Mahāpurāṇas | `markandeya-purana.en.pargiter` | 4,911 | partial / 0 | study | PD: F. E. Pargiter (1852–1927), Bibliotheca Indica 1888–1904 (US, India, life+70) |
| Dharma | `manusmriti.en.buhler` | 2,649 | partial / 0 | study | PD: G. Bühler (d. 1898), SBE 25, Oxford 1886 (US, India, life+70) |
| | `apastamba-dharmasutra.en.buhler` | 1,917 | partial / 0 | study | PD: Bühler, SBE 2/14, American ed. 1898 (US, India, life+70) |
| | `gautama-dharmasutra.en.buhler` | 1,564 | partial / 0 | study | same |
| | `baudhayana-dharmasutra.en.buhler` | 1,830 | partial / 0 | study | same |
| | `vasishtha-dharmasutra.en.buhler` | 1,508 | partial / 0 | study | same |
| Darśana — other | `yoga-sutra.en.woods` | 194 | partial / 0 | **conversation** (passage-gated: 134 of 194 passages admitted to chunks) | PD: J. H. Woods (1864–1935), HOS 17, 1914 (US, India) |
| | `yoga-sutra.cm.en.vyasa-woods` | 300 | partial / 0 | study | same |
| | `yoga-sutra.cm.en.vacaspati-woods` | 303 | partial / 0 | study | same |
| Vedānta | `brahma-sutra.cm.en.thibaut-shankara-sbe38` | 991 | partial / 0 | study | PD: G. Thibaut (d. 1914), SBE 38, Oxford 1896 (US, India) |
| | `vivekachudamani.en.madhavananda` | 900 | complete / 0 | study | PD: Madhavananda (1888–1965), Mayavati 1921 (US: pre-1930; India: PD since 2026-01-01) |
| Stotra (Devī Māhātmya) | `devi-mahatmya.en.pargiter` | 561 | complete / 0 | study | PD: Pargiter, as above |
| Bhakti, sectarian & regional | `yoga-vasishtha.en.mitra` | 28,101 | complete / 0 | **conversation** | PD in the US (Calcutta 1891–99); translator's death year not verified (India/EU "likely PD"); Project Gutenberg e-texts, PG header/licence removed |
| | `narada-bhakti-sutra.en.sturdy` | 84 | complete / 0 | study | PD in the US (London 1896) and India; **not** PD in life+70 countries until 2028 (Sturdy d. 1957) |
| | `narada-bhakti-sutra.cm.en.sturdy` | 118 | complete / 0 | study | same |
| | `shandilya-bhakti-sutra.en.cowell` | 98 | partial / 0 | study | PD: E. B. Cowell (d. 1903), Bibliotheca Indica 1878 (US, India, life+70) |
| | `shandilya-bhakti-sutra.cm.en.svapneshvara-cowell` | 525 | partial / 0 | study | same (Svapneśvara's commentary) |
| | `ramcharitmanas.en.growse` | 977 | partial / 0 | study | PD: F. S. Growse (d. 1893), Allahabad 1914 printing (US, India, UK/EU) |

By branch: principal Upaniṣads 13 editions / 1,662 passages; Gītās 3 / 1,619; Mahāpurāṇas 1 / 4,911; Dharma
5 / 9,468; Darśana — other 3 / 797; Vedānta 2 / 1,891; Stotra 1 / 561; Bhakti 6 / 29,903. No edition was added
to the Vedic rows (Saṃhitās to Vedic bhāṣyas), minor Upaniṣads, Itihāsa, Upapurāṇas, the four Āgama/Tantra/Yoga
rows, Śaiva darśana or Kāvya, and none in a language other than English.

**One Phase I edition changed:** `brahma-sutra.en.thibaut-shankara` (the sūtra text of Thibaut's Śaṅkara
volumes, conversation scope) grew from 216 to 552 passages (the sūtras of 2.3–4.4 appended from the SBE 38
OCR), and its `validated` flag went from 1 to 0. This is the +336 passages in the Vedānta row's
conversation column. Every other Phase I edition is identical in the compared `editions` columns (work, language, kind, rights
class, licence, completeness, validated, retrieval, passages, title) and in its chunk count and chunk words.

**Works newly in the library (4):** `maitrayaniya-upanishad` (Hume's English only, no Sanskrit),
`narada-bhakti-sutra`, `shandilya-bhakti-sutra` (status `partial`), `yoga-vasishtha` (catalogued as
`ramayana-retelling`, so it falls in the Bhakti row, not the Yoga/Mokṣopāya row). **Status changes among works
already held:** `apastamba-`, `baudhayana-`, `gautama-` and `vasishtha-dharmasutra` went from
`acquired-unvalidated` to `partial`. Nothing was lost: the status rule returns `partial` when a work has a
partial main edition and no complete one, and Bühler's partial English now sits beside DCS Sanskrit of
`unknown` completeness. So 4 of the 5 extra "partial" works are this rule artefact.

### 0.2 What changed, in short

* **Breadth barely moved, depth in English did.** +4 works held (314 → 318), +34 editions, +51,148 passages.
  English editions rose from 45 to 79, but 31 of the 34 new ones are study scope, so conversation-usable
  English grew by only 3 editions and 2 works (Aṣṭāvakra Gītā, Yoga Vāsiṣṭha).
* **The conversational corpus is now 23 works / 42 editions / ~6.16 M words, and still lopsided.** Mitra's
  Yoga Vāsiṣṭha alone is 17.5 % of conversation words, second only to the Mahābhārata (43.5 %). Mahābhārata,
  Rāmāyaṇa and Harivaṃśa plus Yoga Vāsiṣṭha are 82.2 % (Phase I: the three epics, 78.6 %).
* **Study-scope English now exists for most Phase I "no English" gaps:** all 13 principal Upaniṣads (Hume),
  Manu and four dharmasūtras (Bühler), Devī Māhātmya and the rest of the Mārkaṇḍeya (Pargiter), Rāmcaritmānas
  (Growse), Rāmānuja's Gītā-bhāṣya (Govindacharya), Śaṅkara's Brahmasūtra-bhāṣya 2.3–4.4 (Thibaut SBE 38),
  Vyāsa and Vācaspati on the Yoga-sūtra (Woods), Vivekacūḍāmaṇi (Madhavananda), the Nārada and Śāṇḍilya
  bhakti-sūtras. None of these reaches the guide; they are readable and searchable only.
* **Unchanged:** the Vedic, Āgama/Tantra, Yoga/Nātha, Śaiva-darśana, Upapurāṇa, Itihāsa, Kāvya and minor-Upaniṣad rows; all
  non-English holdings; catalogued and uncertain/unavailable counts; `catalog/sources.json` (the two sources
  used, `internet-archive` and `project-gutenberg`, were already listed).

### 0.3 The §1 discrepancies, rechecked

1. **Still holds, and the gap widened.** `catalog/CATALOG_REPORT.md` line 3 still says "The corpus has 400 editions under 314
   corpus work_ids"; Phase II has 431 editions under 318. New in the same vein: `/home/user/ananta-data/corpus`
   now holds the same 431 `.meta.json` files as `ananta-p2/corpus` (identical set, e.g. the 552-passage
   `brahma-sutra.en.thibaut-shankara` meta), while `ananta-data/library.db` still has 397 editions. So §1's
   "397 = 397 `.meta.json` files; no orphan either way" is no longer true of the Phase I data directory (34 meta
   files without an edition); it was true when measured. The Phase II data directory is consistent (431 = 431).
2. **Still holds.** All 16 commentary works listed in §1 are still `cataloged-not-acquired`. Phase II adds
   English for two of them, again stored under the root work: Śaṅkara's Brahmasūtra-bhāṣya 2.3–4.4
   (`brahma-sutra.cm.en.thibaut-shankara-sbe38`) and Rāmānuja's Gītā-bhāṣya
   (`bhagavad-gita.cm.en.ramanuja-govindacharya`). Woods' Vyāsa and Vācaspati do not add to the count, because
   `yoga-sutra-vyasa-bhashya` and `tattvavaisharadi` were already credited through DCS Sanskrit; Svapneśvara's
   and Sturdy's commentaries have no catalog entry of their own. Under-count still "at least 16".
3. **Still holds, partly eased, with new cases.** `skanda-purana`, `shiva-purana` and `tukaram-gatha` are
   unchanged. `devi-mahatmya` still has only the 15 DCS verses in Sanskrit, but now also a complete English
   translation (Pargiter, 13 cantos, 561 passages, study scope). `ramcharitmanas` now has Growse's English for
   all seven kāṇḍas (977 passages, partial, study scope) beside the 443-passage Awadhi. New works that count as
   held on study-only uncorrected OCR: `maitrayaniya-upanishad` (no Sanskrit), `narada-bhakti-sutra`,
   `shandilya-bhakti-sutra` (both no Sanskrit). And the partial count (30 → 35) is inflated by the four
   dharmasūtras' rule artefact described in 0.1.
4. **New (a Phase I slip):** §2 printed 57,146 passages for the study editions in ta/gu/mr/kn/te/awa. The query
   gives 57,096 on both databases (32,094 + 10,367 + 10,342 + 3,257 + 593 + 443), and only 57,096 makes the five
   §2 rows add up to the 663,049 total. Corrected in §2; nothing else in §1–§3 changes.

**§4 (five biggest gaps):** the same five gaps, in the same order, for *conversation*. What changed is that
three of them (Upaniṣads, dharma/Yoga-bhāṣya, Śākta/devotional English) and part of the first (Śaṅkara BS
2.3–4.4, Rāmānuja Gītā) are now held as study-scope OCR, so for those the next step is cleaning or a cleaner
edition rather than acquisition. Marked "(Phase II)" in §4.

## 1. Headline counts: reproduced

*Phase I record (397 editions). Phase II values and changes: §0.*

| Quantity | EXECUTIVE_SUMMARY.md | Measured today | Match |
|---|---|---|---|
| Works in the master catalog | 1,905 | 1,905 (75 exact-id merges, 62 `same_as` folds, 0 corpus-only) | yes |
| Works in the library | 314 | 314 | yes |
| … complete and validated | 138 | 138 | yes |
| … unvalidated | 146 | 146 | yes |
| … partial | 30 | 30 | yes |
| Catalogued, not acquired | (1,422 in CATALOG_REPORT) | 1,422 (+112 uncertain, 57 attested-unavailable) | yes |
| Editions | 397 | 397 (= 397 `.meta.json` files; no orphan either way) | yes |
| Passages | 663,049 | 663,049 (`count(*)` and `sum(n_passages)` agree) | yes |
| Bundled redistributable editions | 80 editions, 47 works, 82,634 passages | 80 / 47 / 82,634 | yes |
| Licence/source records | 58 | 58 entries in `catalog/sources.json` | yes |

**Discrepancies found**

1. `catalog/CATALOG_REPORT.md` line 3 says "The corpus has **400** editions". The corpus and `library.db` hold
   **397**. (The four files in `ananta-data/excluded-modern/` — Sivananda ×2, Purohit, chapter summaries — are
   not in the library; 400 is probably a pre-exclusion count.) `docs/AUDIT.md` also quotes "400 editions,
   654,637 passages" for an earlier build; that is historical and labelled as such. (Phase II: still holds,
   431 editions vs "400"; see §0.3.)
2. **Commentary works are under-credited by the catalog.** The status rule (`ananta/catalog.py:Catalog.status`)
   looks only at a work's own *original/translation* editions. Commentary editions are stored under the root
   work's id (`work_id = bhagavad-gita`, `kind = commentary`), so the catalog's separate commentary entries stay
   `cataloged-not-acquired` although the text is in the library. At least **16** catalogued commentary works are
   held but counted as not acquired:
   * `brahma-sutra-shankara-bhashya` (Sanskrit complete via GRETIL; English 1.1–2.2 via Thibaut),
   * `shri-bhashya` (complete English, Thibaut SBE 48),
   * Śaṅkara on 8 Upaniṣads: `upanishad-bhashya-shankara-{isha,aitareya,chandogya,brihadaranyaka,prashna,taittiriya,mandukya}`, `kathopanishad-bhashya-shankara`,
   * Gītā: `gita-bhashya-shankara`, `gita-bhashya-ramanuja`, `gita-bhashya-madhva`, `gitarthasangraha-abhinavagupta`,
     `subodhini-shridhara`, `gudharthadipika` (Sanskrit, from the gita/gita dataset).

   The headline "314 in the library" is therefore an *under*-count of roughly 16 works by the catalog's own
   counting rules. This is a bookkeeping bug, not a data gap; fixing it needs a `commentary_on`/author mapping
   from commentary editions to commentary work ids (a crosswalk entry per edition), not new text. (Phase II:
   still holds, still at least 16; two of them now also have English editions filed under the root work; see §0.3.)
3. **"In the library" overstates some works.** `devi-mahatmya` counts as acquired on 15 DCS verses (one chapter
   fragment); `skanda-purana` on 25 DCS chapters; `shiva-purana` on books 1 and 7 only; `ramcharitmanas` on
   Bālakāṇḍa + part of Ayodhyākāṇḍa (443 passages); `tukaram-gatha` on abhaṅgas 1–600 of ~4,600. The status
   rules call these "unvalidated" or "partial", which is correct but easy to misread as coverage. (Phase II:
   still holds; Devī Māhātmya and Rāmcaritmānas now also have study-scope English, and three new works are held
   only through study-scope OCR English; see §0.3.)

## 2. What "usable in conversation" means here

`ananta/library.py:_retrieval_scope` decides which editions feed the guide. In the built database:

| retrieval | lang | editions | passages |
|---|---|---|---|
| conversation | en | 42 (Phase II: + Richards' Aṣṭāvakra, Woods' Yoga-sūtra, Mitra's Yoga Vāsiṣṭha) | 61,013 (Phase II) |
| conversation | sa | 172 (155 originals, 17 commentaries) | 397,310 |
| study | en | 37 (Phase II: the 6 of Phase I, i.e. Griffith ṚV, Swarupananda, Mahadeva Sastri verses, Tawney, Arnold Hitopadeśa, Ryder, + 31 Phase II editions, §0.1) | 40,631 (Phase II) |
| study | all other languages (ta, gu, mr, kn, te, awa) | 58 | 57,096 (corrected: Phase I text printed 57,146; the query gives 57,096 on both builds, §0.3) |
| study | sa | 122 | 158,147 |

The 172 Sanskrit "conversation" editions carry an explicit `retrieval=conversation` note from their ingesters,
which overrides the language rule. In practice they do not reach the model through dense/BM25 chunk retrieval:
`chunks` holds **no Sanskrit rows** (chunk languages: en 44,824 (Phase II), ta 16,205, te 4,636, kn 3,237,
mr 2,281, gu 619, awa 452). So the effective conversational corpus is the **23 works / 42 English editions /
~6.16 M words (Phase II)** in English conversation chunks — and it is lopsided. (Phase II: `yoga-sutra.en.woods`
is passage-gated, so only 134 of its 194 passages are in chunks; the edition-level counts include all 194.)

| Work | share of English conversation-chunk words |
|---|---|
| Mahābhārata (Ganguli, Milman) | 43.5 % (Phase II) |
| Yoga Vāsiṣṭha (Mitra) (Phase II) | 17.5 % (Phase II) |
| Rāmāyaṇa (Dutt, Griffith, Milman) | 16.1 % (Phase II) |
| Brahmasūtra (Thibaut: Śaṅkara commentary 1.1–2.2 and sūtras 1.1–4.4 (Phase II), Rāmānuja complete) | 7.6 % (Phase II) |
| Harivaṃśa (Dutt) | 5.1 % (Phase II) |
| Bhagavad Gītā (Besant, Telang, Judge, Arnold, Śaṅkara/Mahadeva Sastri) | 2.8 % (Phase II) |
| Viṣṇu Purāṇa (Dutt) | 2.5 % (Phase II) |
| all 7 Upaniṣads + Aitareya Āraṇyaka together | 1.2 % (Phase II) |
| everything else (Sarvadarśana, Kural, Yoga-sūtra (Johnston; Woods, Phase II), Vivekananda, Yājñavalkya, Kabīr, Mārkaṇḍeya 7–8, Aṣṭāvakra Gītā (Richards, Phase II)) | 3.8 % (Phase II) |

The 23 works (Phase II: + ashtavakra-gita, yoga-vasishtha): aitareya-aranyaka, aitareya-upanishad,
ashtavakra-gita, bhagavad-gita, brahma-sutra, chandogya-upanishad, harivamsha, isha-upanishad, katha-upanishad,
kena-upanishad, mahabharata, markandeya-purana (Wortham, 9 passages), mundaka-upanishad, prashna-upanishad,
ramayana-valmiki, sarvadarshana-sangraha, songs-of-kabir, tirukkural, vishnu-purana, vivekananda-jnana-yoga-2,
yajnavalkya-smriti, yoga-sutra, yoga-vasishtha.

**No English in conversation scope at all for:** the Bhāgavata Purāṇa, any Śākta text (Devī Māhātmya, Lalitā,
Devī Bhāgavata, Saundaryalaharī), Manusmṛti and the dharmasūtras, any Āgama/Tantra, any Nyāya/Vaiśeṣika/
Mīmāṃsā/Sāṃkhya text, the Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara and Māṇḍūkya Upaniṣads, any Dvaita,
Śuddhādvaita, Dvaitādvaita or Gauḍīya text, the Rāmcaritmānas, the Ālvārs, Nāyanmārs, Vacanas, and the Marathi
and Gujarati saints. Kabīr (Tagore) and the Kural are the only bhakti/regional English. (Phase II: the Yoga
Vāsiṣṭha left this list — Mitra's translation is in conversation scope. Study-scope English, not usable in
conversation, now exists for the Devī Māhātmya, Manusmṛti and four dharmasūtras, the Bṛhadāraṇyaka, Taittirīya,
Śvetāśvatara and Māṇḍūkya, the Rāmcaritmānas, Rāmānuja's Gītā-bhāṣya and the Nārada/Śāṇḍilya bhakti-sūtras;
see §0.1.)

## 3. The matrix

Branches are assigned from catalog `category`, `tradition` and `upanishad_class` (rules in §6.3); each of the
1,905 catalog works is in exactly one row. "English works usable in conversation" = works with at least one
English edition whose `retrieval='conversation'` (number of such editions / their passages).

| Branch | Catalogued | In library (valid./unval./partial) | Not acq. | Uncertain / unavailable | Editions | Passages | Edition languages | English works usable in conversation (eds / passages) |
|---|---|---|---|---|---|---|---|---|
| Vedic Saṃhitās (+ padapāṭhas) | 32 | 9 (2/7/0) | 10 | 4 / 9 | 10 | 63,358 | sa 9, en 1 | 0 (0 / 0) |
| Brāhmaṇas | 47 | 10 (0/10/0) | 11 | 0 / 26 | 10 | 29,727 | sa 10 | 0 (0 / 0) |
| Āraṇyakas | 5 | 4 (0/3/1) | 0 | 1 / 0 | 5 | 4,506 | sa 4, en 1 | 1 (1 / 556) |
| Upaniṣads — principal | 13 | 13 (10/3/0) (Phase II) | 0 (Phase II) | 0 / 0 | 49 (Phase II) | 9,314 (Phase II) | en 26, sa 23 (Phase II) | 7 (13 / 1,762) |
| Upaniṣads — minor | 167 | 8 (3/5/0) | 159 | 0 / 0 | 8 | 800 | sa 8 | 0 (0 / 0) |
| Vedāṅgas, kalpa-sūtras, ancillary | 123 | 37 (0/37/0) | 82 | 2 / 2 | 37 | 43,048 | sa 37 | 0 (0 / 0) |
| Vedic bhāṣyas (Sāyaṇa etc.) | 34 | 2 (0/2/0) | 32 | 0 / 0 | 2 | 133 | sa 2 | 0 (0 / 0) |
| Itihāsa (MBh, Rām, Harivaṃśa, sections) | 46 | 3 (3/0/0) | 43 | 0 / 0 | 9 | 117,033 | en 6, sa 3 | 3 (6 / 18,538) |
| Gītās (Bhagavad Gītā and other Gītās) | 54 | 3 (2/1/0) | 51 | 0 / 0 | 26 (Phase II) | 15,344 (Phase II) | sa 16, en 10 (Phase II) | 2 (6 / 2,091) (Phase II) |
| Mahāpurāṇas | 66 | 15 (7/5/3) | 51 | 0 / 0 | 22 (Phase II) | 145,733 (Phase II) | sa 19, en 3 (Phase II) | 2 (2 / 980) |
| Upapurāṇas & māhātmyas | 80 | 5 (2/3/0) | 45 | 30 / 0 | 6 | 13,984 | sa 6 | 0 (0 / 0) |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra) | 75 | 16 (1/10/5) (Phase II) | 39 | 17 / 3 | 22 (Phase II) | 28,797 (Phase II) | sa 16, en 6 (Phase II) | 1 (1 / 702) |
| Śaiva Āgama / Tantra | 88 | 17 (7/8/2) | 53 | 18 / 0 | 18 | 16,312 | sa 17, ta 1 | 0 (0 / 0) |
| Vaiṣṇava Āgama (Pāñcarātra, Vaikhānasa) | 75 | 7 (4/1/2) | 51 | 17 / 0 | 8 | 16,966 | sa 8 | 0 (0 / 0) |
| Śākta Tantra / Śrīvidyā | 77 | 4 (0/4/0) | 56 | 17 / 0 | 4 | 1,073 | sa 4 | 0 (0 / 0) |
| Yoga texts & Nātha/haṭha (incl. Mokṣopāya) | 34 | 6 (1/5/0) | 24 | 3 / 1 | 6 | 28,044 | sa 6 | 0 (0 / 0) |
| Darśana — Śaiva philosophy (Pratyabhijñā, Siddhānta) | 67 | 14 (8/6/0) | 45 | 2 / 6 | 17 | 4,078 | sa 17 | 0 (0 / 0) |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā | 97 | 16 (4/12/0) | 78 | 0 / 3 | 21 (Phase II) | 9,963 (Phase II) | sa 16, en 5 (Phase II) | 1 (3 / 719) (Phase II) |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography) | 205 | 19 (17/2/0) | 181 | 0 / 5 | 29 (Phase II) | 30,200 (Phase II) | sa 21, en 8 (Phase II) | 3 (6 / 4,824) (Phase II) |
| Stotra / sahasranāma / embedded hymns (incl. Devī Māhātmya) | 113 | 23 (19/4/0) | 89 | 0 / 1 | 26 (Phase II) | 2,019 (Phase II) | sa 25, en 1 (Phase II) | 0 (0 / 0) |
| Bhakti, sectarian & regional literature | 326 | 71 (44/7/20) (Phase II) | 254 (Phase II) | 1 / 0 | 77 (Phase II) | 96,525 (Phase II) | ta 34, gu 12, sa 11, en 9 (Phase II), mr 5, kn 3, te 2, awa 1 | 3 (4 / 30,841) (Phase II) |
| Kāvya, kathā, subhāṣita, drama, other | 81 | 16 (4/10/2) | 64 | 0 / 1 | 19 | 37,240 | sa 16, en 3 | 0 (0 / 0) |
| **Total** | **1,905** | **318** (138/145/35) (Phase II) | 1,418 (Phase II) | 112 / 57 | 431 (Phase II) | 714,197 (Phase II) | | 23 (42 / 61,013) (Phase II) |

### 3.1 Notes per branch (what is held, how good, biggest gaps)

**Vedic Saṃhitās.** Held: Ṛgveda Śākala (DCS, complete, validated; Griffith English 10,532 verses but
*study* scope because unproofread), Ṛgveda Khilāni, Sāmaveda Kauthuma (GRETIL, complete; rights class
`restricted` because the 1998 contributor's notice forbids modification), Atharvaveda Śaunaka and Paippalāda,
Vājasaneyi Mādhyandina, Taittirīya, Maitrāyaṇī and Kāṭhaka Saṃhitās (all DCS, completeness unknown). Gaps:
Kāṇva Saṃhitā, Jaiminīya Sāmaveda, padapāṭhas; **no conversational English for any Veda** (Griffith ṚV is
study-only; Griffith AV/SV/YV, Whitney AV, Keith TS absent). Recitation/accent is not represented.

**Brāhmaṇas / Āraṇyakas.** Ten Brāhmaṇas and four Āraṇyakas in DCS Sanskrit (unvalidated). Only English:
Müller's Aitareya Āraṇyaka (partial). Gap: Eggeling's Śatapatha (SBE 12–44), Keith's Aitareya/Kauṣītaki
(HOS 25). 26 Brāhmaṇas are catalogued as lost/fragmentary.

**Principal Upaniṣads.** 13 of 13 held (Phase II: Maitrāyaṇīya now held, in Hume's English only; Kena still
held only in English, no Sanskrit edition). Conversation English (Müller SBE 1/15 and
Paramananda 1919) for Īśā, Kena, Kaṭha, Praśna, Muṇḍaka, Chāndogya, Aitareya. **Missing English in conversation:
Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Māṇḍūkya (+Kārikā), Kauṣītaki, Maitrī.** (Phase II: Hume's 1921
translation of all 13 is now held, 1,662 passages, but every Hume edition is study scope — uncorrected OCR, 4 of
30 sampled passages seriously defective — so these six still have no conversation English; no English Kārikā.) Śaṅkara's Sanskrit
bhāṣyas held for 8 Upaniṣads (GRETIL; several marked "not proofread" by GRETIL); none in English except
Paramananda's own comments. No Madhva or Rāmānuja-school Upaniṣad commentary in any language.

**Minor Upaniṣads.** 8 of 167 (Kaivalya, Garbha, Amṛtabindu*, Amṛtanāda, Atharvaśiras, Nādabindu,
Śivasaṅkalpa, Śiva). *`amritabindu-upanishad.sa.dcs` actually contains the Amṛtanāda opening (catalog report).
The 108-Upaniṣad Muktikā canon is essentially absent; the main open sources (sanskritdocuments.org) are
`do-not-ingest`.

**Vedāṅgas / kalpa.** 37 DCS texts (14 śrauta-, 15 gṛhya-sūtras, Aṣṭādhyāyī, Kāśikā fragment, Nirukta,
Vedāṅga-jyotiṣa …), all Sanskrit, all study scope. Low guidance value; Oldenberg's SBE 29/30 English absent.

**Itihāsa.** Mahābhārata (DCS critical edition complete + Ganguli complete), Rāmāyaṇa (DCS CE + Dutt complete +
Griffith partial), Harivaṃśa (DCS + Dutt). This is the strongest branch. 43 "sections" catalogued separately
(e.g. Sanatsujātīya, Anugītā, Vidura-nīti, Viṣṇu-sahasranāma) are *physically present inside* the epics but
counted not-acquired because no section editions exist; the alignment between Ganguli's vulgate sections and
CE adhyāyas is not built, so a section cannot be cited in both.

**Gītās.** Bhagavad Gītā: Sanskrit + 13 Sanskrit commentaries (gita/gita, study scope, not validated) + 6
English translations (Besant complete/validated; Telang, Judge, Arnold, Mahadeva Sastri, Swarupananda partial or
OCR) + Śaṅkara's bhāṣya in English (Mahadeva Sastri 1901, uncorrected OCR). (Phase II: + Govindacharya's 1898
English translation and his English of Rāmānuja's bhāṣya, both partial, study-scope OCR.) Devī Gītā (GRETIL)
Sanskrit only; Aṣṭāvakra Gītā DCS Sanskrit (Phase II: + Richards' English, 299 passages, conversation scope). 51 other Gītās (Uddhava, Anu, Avadhūta, Ribhu, Śiva, Gaṇeśa …) not held.

**Mahāpurāṇas.** 15 of 18 held in Sanskrit, with real gaps: Śiva (books 1, 7 only), Skanda (25 chapters),
Vāmana (partial), Mārkaṇḍeya (chs. 1–93), Varāha (39 passages), Liṅga (DCS only; GRETIL file not fetched).
Not held: Padma, Brahmavaivarta, Bhaviṣya, Vāyu and the Nepalese-recension Skandapurāṇa (as catalogued). **English: only Viṣṇu
(Dutt) and 9 passages of Mārkaṇḍeya (Wortham). No English Bhāgavata** — the most-quoted Purāṇa in living
practice. (Phase II: Pargiter's Mārkaṇḍeya (123 of the 124 cantos outside the Devī Māhātmya, 4,911 passages) is now
held but study scope; conversation English unchanged; still no Bhāgavata.)

**Upapurāṇas / māhātmyas.** Revākhaṇḍa, Saromāhātmya, Narasiṃha, Kālikā, Gokarṇa — Sanskrit only. Devī
Bhāgavata (Vijñānānanda English 1921–22 exists, PD) absent; 30 upapurāṇas are "uncertain".

**Dharma.** Manusmṛti (DCS, complete, validated) and 4 dharmasūtras, Yājñavalkya, Nārada, Parāśara, Viṣṇu,
Kātyāyana smṛtis (DCS, unvalidated) in Sanskrit. English: only Röer & Montriou's Yājñavalkya (Book II +
selections, 1859). **Bühler's Manu (SBE 25) and dharmasūtras (SBE 2, 14), Jolly's Viṣṇu/Nārada (SBE 7, 33)
absent.** (Phase II: Bühler's Manu, 2,649 passages, and Āpastamba, Gautama, Baudhāyana, Vasiṣṭha, 6,819
passages, are now held — partial, study scope by content decision and OCR quality; their four dharmasūtra works
moved from unvalidated to partial, see §0.1. Jolly still absent.) Commentaries (Medhātithi, Kullūka, Mitākṣarā) absent except Parāśara-Mādhavīya (DCS).

**Āgamas/Tantras.** Śaiva: 17 works (Svacchanda, Mālinīvijayottara, Kubjikāmata, Vijñānabhairava,
Parātrīśikā, Kiraṇa (partial), Mṛgendra, Tantrāloka (DCS excerpt, 2,726 passages), Tantrasāra …), plus
Tirumantiram (Tamil, partial). Vaiṣṇava: Pauṣkara (partial), Jñānāmṛtasāra, Viṣvaksena, Prakāśa, Sātvata,
Brahma-saṃhitā (partial), Bhṛgu (Vaikhānasa). Śākta: Mātṛkābheda, Toḍala, Paraśurāma-kalpasūtra, Mahācīna —
all DCS, all study scope. **No English for any Āgama or Tantra.** Muktabodha (the main Śaiva/Śākta
e-text library) is manual-only by its terms.

**Darśanas.** Sūtras held in Sanskrit for all six (Sāṃkhya-kārikā and -sūtra, Yoga-sūtra, Nyāya-sūtra,
Vaiśeṣika-sūtra, Mīmāṃsā-sūtra, Brahma-sūtra), with Vyāsa, Vātsyāyana (86 passages only), Śabara (1,754),
Gauḍapāda, Tattvakaumudī (20), Vācaspati (17), Bhoja (75) as DCS excerpts. English only for Yoga-sūtra
(Johnston 1912, a theosophical rendering) and the Sarvadarśana-saṃgraha (Cowell & Gough). Gaps: Woods (HOS 17,
Yoga with Vyāsa and Vācaspati), Jha's Nyāya-sūtra with Vātsyāyana, Sinha's Vaiśeṣika, Colebrooke/Wilson
Sāṃkhya-kārikā — all PD. (Phase II: Woods is now held — the sūtras, 194 passages, in conversation scope,
passage-gated with 134 admitted; Vyāsa and Vācaspati, 603 passages, study scope. The other gaps remain.)

**Vedānta by school** (overlay; counts by catalog `tradition`, then commentary editions added by hand because
of discrepancy 2):

| School | Catalogued | In library (catalog) | Also held as commentary editions under root works | English usable in conversation |
|---|---|---|---|---|
| Advaita | 73 | 11 (Phase II) (Māṇḍūkya-kārikā, Upadeśasāhasrī, Vivekacūḍāmaṇi, Brahmasiddhi, Siddhāntabindu, Bodhasāra, Paramārthasāra (Ādiśeṣa), Aṣṭāvakra Gītā, Sarvadarśana, Vivekananda; Phase II: + Yoga Vāsiṣṭha) | Śaṅkara BSBh (sa complete; en 1.1–2.2; Phase II: + en 2.3–4.4, Thibaut SBE 38, study-scope OCR), Śaṅkara on 8 Upaniṣads (sa), on the Gītā (sa; en Mahadeva Sastri OCR), Ānandagiri, Madhusūdana, Śrīdhara, Nīlakaṇṭha, Dhanapati on the Gītā (sa) | Thibaut/Śaṅkara BS 1.1–2.2 (sūtras alone 1.1–4.4, Phase II); Mahadeva Sastri Gītā-bhāṣya; Sarvadarśana; Vivekananda; Phase II: + Yoga Vāsiṣṭha (Mitra), Aṣṭāvakra Gītā (Richards). Madhavananda's Vivekacūḍāmaṇi (Phase II) is study scope |
| Viśiṣṭādvaita / Śrīvaiṣṇava | 59 | 8 (Yāmuna's Ātmasiddhi, Īśvarasiddhi, Saṃvitsiddhi, Gītārthasaṃgraha, Stotraratna, Catuḥślokī; Vedārthasaṃgraha; Haṃsasandeśa) + 24 Divya Prabandham works (Tamil, study) | Rāmānuja's Śrībhāṣya (en, Thibaut, complete), Rāmānuja and Vedānta Deśika on the Gītā (sa; Phase II: + Rāmānuja in English, Govindacharya 1898, study-scope OCR) | Śrībhāṣya (Thibaut) only |
| Dvaita (Mādhva) | 55 | 3 (Anuvyākhyāna, MBh-tātparya-nirṇaya, Kṛṣṇāmṛta-mahārṇava) | Madhva and Jayatīrtha on the Gītā (sa) | **none** |
| Śuddhādvaita (Puṣṭimārga) | 24 | 0 | "Vallabha" and Puruṣottama's Amṛtataraṅgiṇī on the Gītā (sa) | **none** |
| Dvaitādvaita (Nimbārka) | 14 | 1 (Kramadīpikā) | — | **none** |
| Acintya-bhedābheda (Gauḍīya) | 41 | 5 (Ṣaṭ-sandarbha, Bhakti-rasāmṛta-sindhu, Laghu-bhāgavatāmṛta, Rādhākṛṣṇārcana-dīpikā, Caitanya-candrāmṛta) | Jīva on the Brahma-saṃhitā (sa) | **none** |
| Bhedābheda (Bhāskara) / Śivādvaita / Vīraśaiva | 4 / 8 | 0 / 0 | — | none |

Biggest Vedānta gaps: Śaṅkara BSBh 2.3–4.4 in English (Thibaut SBE 38; Phase II: held, study-scope OCR only);
Śaṅkara's Upaniṣad bhāṣyas in English; Rāmānuja's Gītā-bhāṣya in English (Phase II: held, study-scope OCR only); anything Mādhva, Vallabha, Nimbārka or Gauḍīya in English; Sanskrit
Śrībhāṣya (GRETIL file 404), Madhva's BS-bhāṣya, Vallabha's Aṇubhāṣya, Nimbārka's Vedānta-pārijāta-saurabha,
Baladeva's Govinda-bhāṣya, Śrīkaṇṭha's bhāṣya.

**Bhakti and regional** (overlay by original language; works / in library (val./unval./partial) / passages /
English works in conversation):

| Language | Catalogued | In library | Passages | English in conversation |
|---|---|---|---|---|
| Tamil | 122 | 35 (26/0/9) | 34,734 | 1 (Kural, Pope + Drew–Lazarus, 2,640 passages; both partial) |
| Marathi | 24 | 5 (3/0/2) | 10,367 | 0 |
| Kannada | 20 | 3 (0/0/3) | 3,257 | 0 |
| Telugu | 20 | 2 (0/0/2) | 10,342 | 0 |
| Gujarati | 19 | 12 (9/0/3) | 593 | 0 |
| Awadhi | 9 | 1 (0/0/1) | 1,420 (Phase II: + Growse's English, 977, study) | 0 |
| Hindi (Kabīr, via Tagore's English) | 7 | 1 | 100 | 1 |
| Braj, Bengali, Maṇipravāḷam, Malayalam, Oriya, Assamese, others | 75 | 0 | 0 | 0 |

Held: 24 Divya Prabandham compositions incl. Tiruvāymoḻi (complete, validated), Tēvāram (3 saints, partial),
Tiruvācakam, Tiruppukaḻ, Periya Purāṇam (partial), Kamba Rāmāyaṇam (partial), Tirumantiram (partial),
Tirukkuṟaḷ; Jñāneśvarī (unchecked), Tukārām 1–600, Manāce Ślok, Karuṇāṣṭake, Cāṅgdev Pāsaṣṭī; Basavaṇṇa,
Akka Mahādevī, Allama vacanas (partial); Pōtana Bhāgavatamu (partial), Vēmana; Narsinh Mehtā, Premānand,
Akho, Dayārām (small); Rāmcaritmānas (first 1½ kāṇḍas in Awadhi; Phase II: + Growse's English of all seven
kāṇḍas, study scope). **All regional originals are study scope (no English in conversation),**
so the guide cannot cite the Ālvārs, Nāyanmārs, Vacanakāras, Jñāneśvar, Tukārām, Tulsīdās, Narsinh Mehtā or
Mīrābāī (Mīrā: nothing held at all) in conversation. Braj (Sūrdās), Bengali (Caitanya-caritāmṛta,
Rāmprasād), Assamese (Śaṅkaradeva) are entirely absent. (Phase II: the branch row also gained three Sanskrit
works held only in English — the Yoga Vāsiṣṭha (Mitra, conversation scope, 28,101 passages; catalogued as a
Rāmāyaṇa retelling, hence in this row) and the Nārada and Śāṇḍilya bhakti-sūtras (Sturdy, Cowell/Svapneśvara;
study scope).)

**Śākta** (overlay: tradition contains `shakta`/`sri-vidya`, or category `tantra-shakta`/`sri-vidya`):
137 catalogued, 10 in library (Devī Gītā, Devī Māhātmya [15-verse fragment], Kālikā Purāṇa, Saundaryalaharī,
Śyāmalā-daṇḍaka, Abhirāmi Antāti [Tamil], Mātṛkābheda, Toḍala, Paraśurāma-kalpasūtra, Mahācīna), 2,692
passages (Phase II), **0 English in conversation** (Phase II: Pargiter's complete Devī Māhātmya English, 561
passages, is held in study scope). The Sanskrit Devī Māhātmya is in fact present inside `markandeya-purana.sa.gretil`
(chs. 1–93) but not carved out as the `devi-mahatmya` work. Not held: Lalitā Sahasranāma (+Bhāskararāya),
Lalitopākhyāna, Devī Bhāgavata, Tripurā-rahasya, Kulārṇava, Mahānirvāṇa, Śākta Upaniṣads.

## 4. The five biggest gaps (for guidance)

1. **English for the core Vedānta commentaries.** Only Thibaut's two Brahmasūtra volumes (Śaṅkara half-done)
   and a garbled OCR of Śaṅkara's Gītā-bhāṣya. Nothing in English from Mādhva, Vallabha, Nimbārka or Gauḍīya
   schools, and nothing of Śaṅkara on the Upaniṣads — yet the guide's stated aim is to show schools side by
   side. (Phase II: Śaṅkara BS 2.3–4.4 (SBE 38) and Rāmānuja's Gītā-bhāṣya (Govindacharya) are now held, but
   only as study-scope OCR; in conversation Śaṅkara's commentary is still 1.1–2.2. The rest is unchanged.)
2. **The Bhāgavata Purāṇa (and Purāṇas generally) in English.** 0 English passages for the Bhāgavata; Purāṇic
   English is Dutt's Viṣṇu Purāṇa and 9 passages of Mārkaṇḍeya. (Phase II: still 0 for the Bhāgavata; Pargiter's
   Mārkaṇḍeya, 4,911 passages, and Devī Māhātmya, 561, were added in study scope only.)
3. **Upaniṣads in English beyond Müller's seven.** Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Māṇḍūkya, Kauṣītaki,
   Maitrī have no English; the Upaniṣads are 1.4 % of conversational words. (Phase II: Hume's English of all 13
   is held but study scope, so these six still have no conversation English; the Upaniṣads are now 1.2 % of
   conversational words.)
4. **Śākta and devotional/regional literature in English.** Devī Māhātmya, Lalitā, Rāmcaritmānas, Ālvārs,
   Nāyanmārs, Marathi/Gujarati/Hindi saints: none usable in conversation. (Phase II: still none in conversation;
   Devī Māhātmya (Pargiter), Rāmcaritmānas (Growse) and the Nārada/Śāṇḍilya bhakti-sūtras are now held as
   study-scope English.)
5. **Dharma and darśana in English with classical commentary.** No Manu (Bühler), no dharmasūtras, no Woods
   Yoga-bhāṣya, no Nyāya/Vaiśeṣika/Mīmāṃsā — and most Sanskrit darśana commentaries are short DCS excerpts.
   (Phase II: Bühler's Manu and four dharmasūtras and Woods' Vyāsa/Vācaspati are held, study scope only — the
   dharma texts by content decision as well as OCR; Woods' bare sūtras are in conversation. Nyāya/Vaiśeṣika/
   Mīmāṃsā English: still none.)

The list and its order are unchanged in Phase II (§0.3): every gap is still a gap for conversation, but for 3, 4,
5 and half of 1 the text is now in the library, so the remedy is a clean e-text or OCR correction rather than a
new acquisition.

## 5. Quality caveats on what is held

* 164 editions have `completeness = unknown` and `validated = 0` — almost all DCS (Phase II: still 164). DCS files are lemmatised
  excerpts chosen for the treebank; "unknown" frequently means "a few chapters".
* Sanskrit commentaries from gita/gita (13) are study scope and unvalidated; several GRETIL Śaṅkara
  commentaries carry GRETIL's own "not proofread" warning.
* Known e-text defects: Ganguli (4 missing headings, Ādi 175–177 scrambled), Mahadeva Sastri OCR, Griffith ṚV
  (1,023 hymn pages are an older plain e-text without notes; I.179 absent), Tirukkuṟaḷ Pope (671–680 missing),
  Tukārām 601+ refused as garbled.
* (Phase II) 33 of the 34 Phase II editions are text layers of Internet Archive scans (Richards' Aṣṭāvakra from a
  born-digital PDF, the other 32 uncorrected OCR of printed books); only Mitra's Yoga Vāsiṣṭha is a hand-made
  transcription (Project Gutenberg; 0/30 defects in the ingester's spot check). 31 are study scope because of OCR
  damage found in the ingesters' 30-passage hand checks or the quality gate (e.g. Hume 4/30 seriously defective,
  Govindacharya 6/30, Sturdy 11/30, Growse 25/30, Cowell 25/30 with visible damage) or by content decision
  (Bühler's dharma texts). Only Woods' Yoga-sūtra is passage-gated (134/194 admitted).
* (Phase II) `brahma-sutra.en.thibaut-shankara`, in conversation scope, now joins the proofread Project Gutenberg
  e-text (1.1–2.2) to uncorrected SBE 38 OCR sūtras (2.3–4.4), and lost its `validated` flag.

## 6. Queries and method

### 6.1 Headline counts

```sql
-- library.db, opened read-only
SELECT count(*) FROM editions;                                   -- 397
SELECT count(*) FROM passages;                                   -- 663049
SELECT sum(n_passages) FROM editions;                            -- 663049
SELECT count(DISTINCT work_id) FROM editions;                    -- 314
SELECT count(*), count(DISTINCT work_id), sum(n_passages)
  FROM editions WHERE rights_class='redistributable';            -- 80 | 47 | 82634
SELECT completeness, validated, count(*) FROM editions GROUP BY 1,2;
  -- complete/1 172, complete/0 14, partial/1 27, partial/0 20, unknown/0 164
SELECT retrieval, lang, count(*), sum(n_passages) FROM editions GROUP BY 1,2;   -- §2 table
SELECT lang, count(*) FROM chunks GROUP BY 1;                    -- no 'sa' rows
SELECT * FROM meta;                                              -- built_at 2026-12-04T03:44:37
```

```python
# work-level statuses: the catalog's own code, pointed at the data directory
# ANANTA_HOME=/home/user/ananta-data python3 -c "from ananta.catalog import Catalog; print(Catalog().summary())"
# -> works 1905, by_status {acquired-validated 138, acquired-unvalidated 146, partial 30,
#    cataloged-not-acquired 1422, uncertain 112, attested-unavailable 57}, duplicate_ids_merged 75, duplicates_folded 62
```

Meta files: `glob('/home/user/ananta-data/corpus/*.meta.json')` = 397, set-equal to `editions.edition_id`.

### 6.2 English conversation share

```sql
SELECT e.work_id, sum(c.words) FROM chunks c JOIN editions e USING(edition_id)
 WHERE e.lang='en' AND e.retrieval='conversation' GROUP BY 1 ORDER BY 2 DESC;   -- total 5,065,131 words
```

### 6.3 Branch assignment (exclusive, applied in this order)

Script used: a 120-line Python file run with `ANANTA_HOME=/home/user/ananta-data` from the repo root
(kept outside the repository). It loads `ananta.catalog.Catalog`, resolves every edition's `work_id`
with `Catalog.resolve`, and assigns each catalog work by `category` (then `tradition`):

| Row | Rule |
|---|---|
| Saṃhitās | `veda-samhita`, `padapatha` |
| Brāhmaṇas / Āraṇyakas | `brahmana` / `aranyaka` |
| Upaniṣads | `upanishad`; principal iff `upanishad_class == 'principal'` |
| Vedāṅgas | `vedanga`, `shrauta-sutra`, `grihya-sutra`, `shulba-sutra`, `pratishakhya`, `anukramani`, or `other` with tradition `vedic` |
| Vedic bhāṣyas | `vedic-commentary` with tradition `vedic` |
| Itihāsa | `itihasa`, `itihasa-section`, `embedded-dialogue`, `other`+`itihasa` |
| Gītās | `gita` |
| Mahāpurāṇas / Upapurāṇas | `purana-maha`, `purana-maha-section` / `purana-upa`, `mahatmya`, `purana-sthala` |
| Dharma | `dharmasutra`, `dharma-sutra`, `smriti`, `dharma-commentary`, `dharma-digest`, `arthashastra` |
| Āgama/Tantra | Śaiva `agama-shaiva`, `tantra-shaiva`, `agama-shaiva-tamil-shastra`; Vaiṣṇava `pancharatra-samhita`, `vaikhanasa`; Śākta `tantra-shakta`, `sri-vidya`; Yoga/Nātha `nath`, `yoga-text` |
| Darśana | `darshana-*`, `vedanta-*`, or `other`/`vedic-commentary` with a Vedānta tradition (= tradition contains `vedanta`, `dvaita` (so also `advaita`) or `madhva`; made explicit in Phase II, §6.4); split into Śaiva (tradition kashmir/krama/shaiva/pashupata/virashaiva), Vedānta (vedanta/dvaita/madhva/vaishnava/gaudiya/pushti/nimbarka/bhedabheda/shakta or category `vedanta-*`), else the other darśanas |
| Stotra | `stotra`, `ashtakam`, `sahasranama`, `embedded-text` |
| Bhakti & regional | devotional/kirtana/abhang/vachana/akhyana/philosophical-poem/hagiography/ramayana-retelling/regional-epic/regional-purana/bhakti-sutra/niti, and remaining `other` |
| Kāvya etc. | everything else (`kavya`, `drama`, `katha`, `subhashita`, `adjacent-literature`) |

Overlays (§3.1) are not exclusive: Vedānta schools by `tradition` substring, Śākta by `tradition`/category,
regional by `original_language`. Category labels are inherited from the catalog with its known
inconsistencies (CATALOG_REPORT "Labels are inconsistent"), so row boundaries are approximate by a few works;
totals are exact.

### 6.4 Phase II re-run (2026-12-05 13:10 UTC)

All SQL of §6.1 and §6.2 ran unchanged against `/home/user/ananta-p2/library.db` (opened with `?mode=ro`); no query
needed fixing. Results:

```sql
SELECT count(*) FROM editions;                                   -- 431
SELECT count(*) FROM passages;                                   -- 714197
SELECT sum(n_passages) FROM editions;                            -- 714197
SELECT count(DISTINCT work_id) FROM editions;                    -- 318
SELECT count(*), count(DISTINCT work_id), sum(n_passages)
  FROM editions WHERE rights_class='redistributable';            -- 114 | 64 | 133782 (= the 114 editions in repo corpus/)
SELECT completeness, validated, count(*) FROM editions GROUP BY 1,2;
  -- complete/1 175, complete/0 30, partial/1 26, partial/0 36, unknown/0 164
SELECT retrieval, lang, count(*), sum(n_passages) FROM editions GROUP BY 1,2;
  -- conversation en 42/61013, sa 172/397310; study en 37/40631, sa 122/158147, ta 35/32094, mr 5/10367,
  -- te 2/10342, kn 3/3257, gu 12/593, awa 1/443 (the last six: 58/57096, also on the Phase I database)
SELECT lang, count(*) FROM chunks GROUP BY 1;                    -- en 44824, ta 16205, te 4636, kn 3237, mr 2281, gu 619, awa 452; no 'sa'
SELECT * FROM meta;                                              -- built_at 2026-12-05T11:54:28, build_id a8cbc043…
-- §6.2: 23 works, total 6,156,986 words (yoga-vasishtha 1,074,497; brahma-sutra 466,832; yoga-sutra 32,854;
--       ashtavakra-gita 8,032; all other works as in Phase I)

-- Phase II additions and changes (run on the Phase II db with the Phase I db attached read-only)
ATTACH 'file:/home/user/ananta-data/library.db?mode=ro' AS p1;
SELECT edition_id, work_id, n_passages, completeness, validated, retrieval, rights_class FROM editions
 WHERE edition_id NOT IN (SELECT edition_id FROM p1.editions);   -- 34 rows, 50,812 passages (§0.1)
SELECT count(*) FROM p1.editions WHERE edition_id NOT IN (SELECT edition_id FROM main.editions);   -- 0
SELECT e.edition_id FROM editions e JOIN p1.editions o USING(edition_id)
 WHERE e.n_passages<>o.n_passages OR e.validated<>o.validated OR e.retrieval<>o.retrieval
    OR e.completeness<>o.completeness OR e.rights_class<>o.rights_class OR e.work_id<>o.work_id;
  -- brahma-sutra.en.thibaut-shankara only (216 -> 552 passages, validated 1 -> 0)
```

```python
# ANANTA_HOME=/home/user/ananta-p2 PYTHONPATH=. python3 -c "from ananta.catalog import Catalog; print(Catalog().summary())"
# -> works 1905, by_status {acquired-validated 138, acquired-unvalidated 145, partial 35,
#    cataloged-not-acquired 1418, uncertain 112, attested-unavailable 57}, duplicate_ids_merged 75, duplicates_folded 62
# The same call with ANANTA_HOME=/home/user/ananta-data still gives the Phase I figures (138/146/30/1422/112/57).
```

Meta files: `glob('/home/user/ananta-p2/corpus/*.meta.json')` = 431, set-equal to `editions.edition_id`, and each
file's `rights_class`, `completeness`, `validated`, `work_id`, `kind` and `stats.passages` agree with its row.
`/home/user/ananta-data/corpus` now holds the same 431 files (so it no longer matches its own 397-edition
`library.db`; §0.3). Per-edition licence text was read from `ananta-p2/corpus/<edition_id>.meta.json` (`license`).

**Branch script (§6.3).** The Phase I script was kept outside the repository and is no longer available, so it was
re-created from the rule table (about 80 lines, run from the repo root with `PYTHONPATH=.`; outside the repo
again). Checked by running it against the Phase I data directory first: it reproduces every cell of the Phase I §3
matrix exactly, provided the darśana catch for `other`/`vedic-commentary` reads "tradition contains `vedanta`,
`dvaita` or `madhva`" (now written into the rule table). Run against the Phase II data directory, it gives the
"(Phase II)" cells of §3 and the per-branch rows of §0.

**Overlays (§3.1).** Śākta (tradition contains `shakta`/`sri-vidya`, or category `tantra-shakta`/`sri-vidya`) and
the Tamil-to-Hindi rows of the regional-language table (catalog `original_language`; passages = all editions of
those works, English included) reproduce Phase I's catalogued, held and passage counts exactly (the "others" row
was not re-derived; no Phase II edition is in those languages). Phase II changes there: Śākta passages 2,131 → 2,692, Awadhi 443 → 1,420.
For the Vedānta-school table, Advaita was re-derived as "tradition contains `advaita`, excluding Viśiṣṭādvaita and
traditions mixed with shaiva/kashmir/natha/shakta/yoga": that gives exactly the 10 Phase I works in the library
(11 in Phase II, + `yoga-vasishtha`, tradition `advaita vedanta`) but 72 catalogued against the 73 printed; since
the catalog still has 1,905 works and no new Advaita entry, 73 is left as printed. No Phase II work or edition carries a Viśiṣṭādvaita,
Dvaita, Śuddhādvaita, Dvaitādvaita, Gauḍīya, Bhedābheda, Śivādvaita or Vīraśaiva tradition, so those rows'
counts were not re-derived; only the commentary and English columns were updated from the edition list.
