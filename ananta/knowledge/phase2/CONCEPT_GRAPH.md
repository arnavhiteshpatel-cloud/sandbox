# Concept graph — overview

File: `knowledge/concept_relations.jsonl` (402 relations, status `draft`, `checked_by: null`).
New concepts used by the graph: `knowledge/concepts.phase2.jsonl` (21 entries, same format as `concepts.jsonl`).

## Record format

SPEC §3 fields (`from`, `to`, `relation`, `note`, `schools`, `source`) plus:

- `claim_type`: one of `text_says`, `commentator`, `tradition`, `application`, `contested`.
- `loci`: `[{work_id, ref, ref_end}]` for every library passage cited. `check_locus.py --file` checks these and reports `missing: 0`.
- `source`: a human-readable string. It is null when the relation rests on general tradition only.

Gītā chapter 13 uses the library's numbering (Besant and Śaṅkara/Mahadeva Sastri), which is **one higher** than the common numbering. The `source` string says so.

Brahma Sūtra loci in adhyāyas 2.3, 3 and 4 use Rāmānuja's numbering (Thibaut), because the library's Śaṅkara text stops at 2.2.9.

## Counts

| relation | n |
|---|---|
| part_of | 151 |
| depends_on | 47 |
| leads_to | 43 |
| disputed_between | 38 |
| means_to | 37 |
| contrasts_with | 32 |
| remedy_for | 29 |
| often_confused_with | 25 |

| claim_type | n |
|---|---|
| text_says | 215 |
| tradition | 124 |
| contested | 43 |
| commentator | 12 |
| application | 8 |

- 316 relations cite at least one library locus.
- 345 relations have a `source` string.

## Main chains (text_says)

- **Gītā 2.62–63:** viṣaya → saṅga → kāma → krodha → moha → smṛti-vibhrama → buddhi-nāśa. The way back runs through pratyāhāra, vairāgya and dhyāna to śānti (2.58–71).
- **Guṇas:** rajas → kāma, krodha, lobha (3.37; 14.17); tamas → moha; sattva → jñāna, but sattva also → saṅga (14.6).
- **Kleśas (YS 2.3–13):** avidyā is the field of the other kleśas; kleśa → karma → punarjanma.
- **Karma kinds:** prārabdha is the begun part of sañcita. Jñāna removes sañcita and āgāmin but not prārabdha (Gītā 4.37; Muṇḍaka 2.2.8; BS 4.1.13–15, 4.1.19; Chāndogya 6.14.2).
- **Remedies:**
  - kṣamā for krodha (MBh 3.29; Kuṟaḷ 151)
  - santoṣa for lobha
  - maitrī–karuṇā–muditā–upekṣā for dveṣa and mātsarya
  - abhyāsa and vairāgya for vṛtti and manas (YS 1.12; Gītā 6.35)
  - jñāna for moha and śoka (Īśa 7)

## Main disputed nodes (`disputed_between`; positions per school in `note`)

| node | schools |
|---|---|
| mokṣa ↔ jīva (what liberation is) | 11 |
| ātman ↔ Brahman | 10 (incl. bhedābheda/Nimbārka, acintya-bhedābheda, śuddhādvaita, Śaiva Siddhānta, Pratyabhijñā) |
| Īśvara ↔ Brahman (personal, impersonal, or no creator) | 10 |
| jñāna ↔ mokṣa (means of liberation) | 9 |
| avidyā ↔ saṃsāra (what binds) | 8 |
| grace ↔ mokṣa (Vaḍakalai/Teṅkalai, Dvaita, Puṣṭimārga, Siddhānta, Pratyabhijñā) | 7 |
| karma ↔ Īśvara (who gives the fruit: apūrva vs God) | 6 |
| māyā ↔ Brahman | 6 |
| varṇa ↔ guṇa (birth or quality) | 6 |
| adhikāra ↔ jñāna | 6 |
| saṃnyāsa ↔ gṛhastha | 6 |
| jīvanmukti | 6 |

Other disputed nodes:

- svadharma–varṇa
- ahiṃsā–dharma-yuddha
- ahiṃsā–yajña
- kartṛtva
- ahaṃkāra–ātman
- the Gītā 18.66 reading (prapatti–dharma)
- puruṣottama (15.16–18)
- kṣetrajña (13.3)
- līlā
- vivarta/pariṇāma
- avatāra
- jñāna-karma-samuccaya
- nitya-karma
- upāsanā
- svarūpa-yogyatā
- purusārtha ranking
- Vedic authority

## Notes for the checker

- Readings are marked `verified_in_library`-style in the notes as follows:
  - **Checked against the library commentary:** Śaṅkara on Gītā 2.18, 2.54–55, 2.63, 3.3, 3.4, 5.2, 12.12, 13.2 (library 13.3), 15.16, 18.41, 18.55, 18.66; Śaṅkara on BS 1.1.0, 1.1.1, 1.3.38, 2.1.33–34; Rāmānuja on BS 1.1.1, 2.1.33, 4.1.15.
  - **Flagged "not verified in library":** Rāmānuja's and Madhva's Gītā readings (2.55, 13.2, 15.16, 18.66).
- Some relations cite texts that are not in the library and therefore have empty `loci`: Manu, Yājñavalkya 1.122, Bṛhadāraṇyaka, Taittirīya, Jābāla, Bhāgavata, Bhaktirasāmṛtasindhu. These are typed `tradition`.
- Historically situated nodes (varṇa, strī-dharma, adhikāra, Gītā 9.32) carry the caution that Ananta never assigns anyone a varṇa and never limits anyone by birth or gender.
- Karma and theodicy relations (BS 2.1.34, YS 2.13) carry the caution that they are never a verdict on why a particular person suffers.
