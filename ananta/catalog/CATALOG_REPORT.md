# Catalog report

As of 2026-12-04. Inputs: `catalog/works/{a,b,c,d}_*.jsonl`, `catalog/same_as.json` and `catalog/crosswalk.json`. The corpus has 400 editions under 314 corpus work_ids. `library.db` was rebuilt at 02:08 from the same editions.

## How counting works

- **A work is one catalog entry, counted once.** Editions, translations, commentary editions and chapters in the library are never works.
- **Commentaries are works of their own.** 174 entries have `commentary_on`. A commentary is never counted as its root text.
- **Sections and embedded texts count only when the catalog lists them as distinct.** 353 entries keep a `parent_work_id`, and the parent is counted too. A section is never mapped to its whole.
- **Duplicates are merged before counting.**
  - Identical work_ids across files are merged by the loader; the first file wins. There are 75 such ids.
  - The same work under different ids is folded through `same_as.json`: 62 duplicates. References, digital sources and alt titles are merged.
- **Status is computed from the library's original and translation editions**, in this order:
  - *partial*: a partial edition and no complete one;
  - *acquired-validated*: a complete, validated edition;
  - *acquired-unvalidated*: any other edition;
  - with no edition: lost or fragmentary → *attested-unavailable*; uncertain → *uncertain*; everything else (including "partially-extant") → *cataloged-not-acquired*.

## Totals

**1,905 works**, none of them corpus-only. *(Updated after the final build of 2026-12-04, which added the
Amṛtanāda Upaniṣad from DCS: 314 in the library, 146 unvalidated, 1,422 not acquired.)* By file: a 582, b 953, c 354, d 16.

| Status | Works |
|---|---|
| acquired-validated | 138 |
| acquired-unvalidated | 146 |
| partial | 30 |
| **in the library** | **314** |
| cataloged-not-acquired | 1,422 |
| uncertain | 112 |
| attested-unavailable | 57 |

The statuses were recomputed directly from the corpus `*.meta.json` files, with the same rules and the same id resolution. They match the `library.db` figures exactly.

**By category** (66 labels): upanishad 180, vedanta-prakarana 100, stotra 88, other 87, darshana-prakarana 70, devotional-poetry 68, darshana-bhashya 63, darshana-subcommentary 57, gita 54, tantra-shakta 54, vedanga 52, agama-shaiva 49. The other 54 labels hold 983 works.

**By original language:**

| Language | Works | In library |
|---|---|---|
| sa | 1,487 | 218 |
| ta | 122 | 35 |
| sa-vedic | 97 | 35 |
| mr | 24 | 5 |
| te | 20 | 2 |
| kn | 20 | 3 |
| bra | 20 | 0 |
| bn | 20 | 0 |
| ta-x-manipravalam | 20 | 0 |
| gu | 19 | 12 |
| 13 others | 56 | 3 |

**By tradition** (124 raw labels, not normalized): vedic 261, vaishnava 125, shaiva 97, general 90, kashmir-shaivism 73, dharmashastra 68, sri-vaishnava 68, vedanta 64, shaiva-siddhanta 63, advaita-vedanta 58. The other 114 labels hold 938 works.

A rough keyword grouping, made for this report only:

| Group | Works |
|---|---|
| Vaiṣṇava | 649 |
| Śaiva | 354 |
| Vedic | 261 |
| Darśana / Vedānta / yoga | 204 |
| Śākta | 134 |
| General / other | 128 |
| Dharmaśāstra / smārta | 90 |
| Itihāsa / purāṇic | 81 |
| Unassigned | 4 |

## Duplicates folded

- **Exact-id merges: 75** (previously 76). One clear error was fixed. C's `setubandha` (Pravarasena's Prakrit poem) shared an id with B's `setubandha` (Bhāskararāya's Śrīvidyā commentary), so C's entry was renamed `setubandha-pravarasena`. No other a/b/c entry was edited.
- **`same_as.json`: 62 folds**, each with a reason.
  - 9 dharmasūtras catalogued in both A and B;
  - 11 C→A pairs: regional Rāmāyaṇas, Tulsīdās works and the Jñāneśvarī;
  - 34 C↔B pairs: stotras, Meykaṇḍa śāstras and Gauḍīya texts;
  - 8 A↔B pairs: commentaries and Gītās.
  - `gajendra-stuti` and `bharata-gita` are medium-confidence folds.
- **Checked and not folded** (listed in `kept_distinct`):
  - the umbrella entries `yama-gita` and `shiva-sahasranama`;
  - Mokṣopāya vs Yogavāsiṣṭha;
  - recensions and sections;
  - same-title works by different authors.
- **Effect.** Before this pass, the loader reported 2,027 works against the same database: 1,950 researched plus 77 corpus-only. It showed 322 works in the library, 9 of them double counts.

## Corpus → catalog mapping

- **The 314 corpus work_ids resolve to 313 catalog works.** *(Final build of 2026-12-04: library.db holds 314 work_ids, and 314 catalog works have an edition.)*
  - 181 are catalog ids already, including the 16 supplement entries.
  - 133 go through `crosswalk.json`: 72 reviewed earlier plus 61 added here.
  - The 61 added are 24 Divya Prabandham compositions, 17 regional and bhakti works, 14 Purāṇa/Āgama/darśana works and 6 Vedic/Upaniṣad/itihāsa works.
  - `brahmabindu-upanishad` and `shira-upanishad-dcs` were mapped only after reading their texts.
- **Commentary and section rules held.** Commentary editions map to commentary entries, and section editions to section entries.
- **`d_corpus_supplement.jsonl` adds 16 works** that no catalog file described. Each is based on the edition metadata and the text, and each has a reference. The Nāṭyaśāstra is `adjacent-literature`; the Bhramarāṣṭaka is `subhashita` (anyokti verse, not a stotra as DCS says).
- **The suggester agrees.** `tools/crosswalk_suggest.py` reports 0 of 314 corpus works needing an entry.
- **Catalogue links fixed.** Rows now link to the library by corpus work_id (`library_work_id`). Before, crosswalked works linked to catalog ids the library does not have, and the page returned 404.

## Known gaps and uncertainties

- **Preservation "uncertain": 112 entries, 103 of them in B.** Most are upapurāṇas, saṃhitās, smṛtis, āgamas and tantras known only from lists.
- **46 B entries say "extant status not verified from consulted sources".** Notes also say "doubt" 18 times and "disputed" 11 times.
- **930 entries name no known digital source.**
- **Up to 2 works may be over-counted** through the umbrella entries.
- **Supplement entries that may not be separate works:**
  - `vriddha-yama-smriti` may be one of the versions `yama-smriti` groups together.
  - `songs-of-kabir` is Tagore's selection, held as an English translation only, and its overlap with the Bījak is unknown.
  - `amaraugha-shasana-commentary` is identified by its DCS label only.
  - `mahacina-tantra` has 40 verses, and its identity is unestablished.
- **Corpus labelling error.** `amritabindu-upanishad.sa.dcs` actually contains the opening of the Amṛtanāda Upaniṣad. As a result, Amṛtabindu is over-credited and Amṛtanāda shows as not acquired. This needs fixing in the ingester.
- **Labels are inconsistent across teams.**
  - Categories: `dharmasutra`/`dharma-sutra`, `stotra`/`ashtakam`.
  - Traditions: `pushti-marga`/`pushtimarg`, `gaudiya`/`gaudiya-vaishnava`.
  - Language: `sa-vedic`/`sa`.
  - The breakdowns above inherit this.
- **Revākhaṇḍa transmission unchecked.** Whether the DCS Revākhaṇḍa follows the Skanda or the Vāyu ("RKV") transmission was not checked.
- **The corpus is still growing.** Re-run the suggester after each ingest.

## What these numbers do not mean

- **1,905 is not the size of the literature.** It is what three research teams recorded, plus 16 library works. Regional-language literature outside Tamil and the very large commentarial literature are only sampled.
- **"In the library" does not mean complete or proofread.** Only 138 works have a complete, validated edition. Many "unvalidated" editions are excerpts of unknown completeness, such as single DCS chapters.
- **"Cataloged-not-acquired" means only that the library has no text yet.** It says nothing about availability elsewhere.
- **"Uncertain" and "attested-unavailable" describe the evidence the teams consulted,** not the state of the manuscripts.
- **The counts are not weighted.** A four-verse stotra and the Mahābhārata each count as one.
- **Categories are descriptive, not judgments of authority.** `adjacent-literature`, `kavya`, `katha`, `niti` and `subhashita` entries are literature, not scripture.
