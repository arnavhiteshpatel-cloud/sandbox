# Review: knowledge/concept_relations.jsonl

Checker: check-cg. Every relation was read against its cited loci in the library: Gītā (Besant, plus Śaṅkara/Mahadeva Sastri), Yoga Sūtra (Johnston), Upaniṣads (Müller/Paramananda), Brahma Sūtra (Thibaut Śaṅkara and Rāmānuja), Ganguli MBh sections (searched for the quoted lines), Tirukkuṟaḷ, Yājñavalkya, Sarvadarśanasaṅgraha, and the Sanskrit commentaries of Rāmānuja, Madhva and Śaṅkara on the Gītā and Chāndogya. `check_locus.py --file` reports `missing: 0` after the edits.

## Summary

- Relations checked: 402. All are now `status: checked`, `checked_by: check-cg`.
- Corrected: 20.
- Readings removed: 0.
- Rejected: 0.
- Readings that were flagged "not verified in library" and are now verified against the library's Sanskrit commentaries: 4. They are Rāmānuja on Gītā 2.53–55, 13.2, 15.16 and 18.66, and Madhva on 15.16.
- Commentator claims confirmed in the library text with no change needed:
  - Śaṅkara on Gītā 2.18, 2.54–55, 2.63, 3.3, 3.4, 5.2, 12.12, 13.3 (library numbering), 15.16, 18.41, 18.55 and 18.66.
  - Śaṅkara on BS 1.1.0, 1.1.1, 1.3.38, 2.1.33 and 2.1.34.
  - Rāmānuja on BS 1.1.1 (bhakti as steady remembrance; the released self appearing as "I"), 2.3.40–42, 3.2.37–38, 3.4.26–27 and 4.1.13–19.
  - Sarvadarśanasaṅgraha 4.p21–22, 5.p4, 5.p74, 5.p76, 7.p6, 7.p8, 8.p1, 8.p20, 8.p43, 11.p1, 11.p4 and 14.p3–p6.
- Ganguli quotations confirmed:
  - 3.2 (Śaunaka, contentment)
  - 3.4 (Vidura, the three aims)
  - 3.28 (Prahlāda on forgiveness and punishment)
  - 3.29 (Kāśyapa's verses)
  - 5.33 (the three gates of hell)
  - 8.69 (Kauśika)
  - 12.109 (dharma defined)
  - 12.188 (Bhṛgu)
  - 13.6 (seed and field)
  - 13.115 (non-injury)
  - 13.143 (conduct)

## Changes

| # (line) | Edge | Problem | Fix |
|---|---|---|---|
| 18 | sthitaprajna–jivanmukti | Rāmānuja's reading was marked unverified and was slightly imprecise. | Checked against the library's Sanskrit Gītābhāṣya 2.53–55: karma-yoga leads to steady wisdom (jñāna-niṣṭhā), which leads to vision of the self. Note, source and loci (2.53–2.55) rewritten. |
| 42 | kshama → krodha | Called the passage "Yudhiṣṭhira's hymn". In Ganguli 3.29 Yudhiṣṭhira is quoting verses of Kāśyapa. | Attribution corrected. |
| 108 | samskara → vritti | Vyāsa's Yogabhāṣya reading was typed `tradition`. | Retyped as `commentator`. |
| 114 | ahara-shuddhi → dhyana | The loci (Gītā 6.16–17) are about moderation in eating and sleep, not purity. Without a caution the edge could support restrictive eating. | Note says the Gītā's emphasis is moderation. Caution added: never a warrant for fasting or restrictive eating. |
| 134 | purushakara ↔ kripa | Named only the Teṅkalai side of the grace debate. Called the Yogavāsiṣṭha's teaching of effort over fate an effort-versus-grace position. | Added the Vaḍakalai view and school. Rephrased the Yogavāsiṣṭha as exalting self-effort over fate. |
| 157 | yajna depends_on karma-yoga | Direction was reversed. Gītā 3.9 says karma-yoga rests on acting as sacrifice. | Edge flipped to karma-yoga depends_on yajna, with the note reworded. |
| 161 | jñāna-karma-samuccaya | The sentence about Rāmānuja's opponent in Śrībhāṣya 1.1.1 was confused and sat under the Advaita position. Śaṅkara's explicit statement on 3.3 was not cited. | Rāmānuja's own view (knowledge of works precedes the enquiry into Brahman) moved under viśiṣṭādvaita. Added Śaṅkara on 3.3 to the note and loci. |
| 214 | ahimsa ↔ yajna | The Mīmāṃsā claim rested only on Müller's gloss "sacrifices" for tīrtha in Chāndogya 8.15.1. Müller's own note and Śaṅkara read tīrtha differently. | Added Rāmānuja on BS 3.1.25 (library), which says sacrificial killing "is not of the nature of harm". Chāndogya now gives both glosses (Müller: sacrifices; Śaṅkara: what scripture permits). New locus brahma-sutra 3.1.25. |
| 257 | varna ↔ guna | The claim that Śiva says conduct makes a śūdra a brāhmaṇa (Ganguli 13.143) is accurate, but that chapter also affirms birth-status. | Added "in a chapter that also affirms birth-status", so the selection is not one-sided. |
| 258 | adhikara ↔ jnana | Presented viśiṣṭādvaita as simply open to all. Rāmānuja's own Śrībhāṣya 1.3.38 (in the loci) upholds the exclusion of śūdras from Vedic meditation. | Fairness fix: the note now says Rāmānuja upholds the exclusion, while the Śrīvaiṣṇava prapatti teaching is open to all. |
| 282 | ahara-shuddhi → dhruva-smriti | Said Śaṅkara's Chāndogya-bhāṣya is "not in the library". It is there, in Sanskrit. | Corrected. Added Śaṅkara's gloss (intake is pure when free of attraction, aversion and delusion) and updated the source. |
| 307 | purushottama | Rāmānuja and Madhva were marked unverified. Madhva's commentary says the akṣara is *prakṛti*, not "Lakṣmī". | Both checked in the library's Sanskrit commentaries. Dvaita now reads: akṣara = prakṛti, which his school identifies with Lakṣmī (B.N.K. Sharma). |
| 308 | kshetra-kshetrajna | Viśiṣṭādvaita reading was marked unverified. | Verified against Rāmānuja on 13.2 (Sanskrit); marked as such. |
| 321 | neti-neti → jnana | Two problems: (a) The sūtra number was wrong. Śrībhāṣya 3.2.22 is Śaṅkara's numbering; Rāmānuja's is 3.2.21. (b) A `contested` claim was typed `means_to`, although the viśiṣṭādvaita view is not a means-to claim. | Edge changed to neti-neti disputed_between brahman. Source corrected to 3.2.21 (= Śaṅkara's 3.2.22) and locus added. |
| 340 | moksha ↔ jiva | The Nyāya claim "the self persists without cognition" was attributed to Sarvadarśanasaṅgraha ch. 11, which says only "absolute cessation of pain". | Split the claim: cessation of pain is cited to Sarvadarśanasaṅgraha ch. 11; the rest is given as classical Naiyāyika doctrine. |
| 348 | prapatti → shoka | "Do not grieve" (18.66) could be used against mourners. | Caution added. |
| 349 | prapatti ↔ dharma | Rāmānuja's two readings of 18.66 were marked unverified. | Verified in the library's Sanskrit: (1) relinquish agency and fruit while practising; (2) refuge in place of the expiations. Source updated. |
| 350 | markata-marjara | Cited Raman with no source. | Added Raman (2007) and Mumme (1988). |
| 380 | shraddha contrasts_with viveka | The relation type contradicted the note ("paired, not opposed"). | Changed to depends_on. Quotation of 18.63 aligned with Besant. |
| 396, 397 | titiksha | Endurance passages (2.14) had no caution. | Caution added: endurance of passing sensations, not of abuse, danger or untreated pain. |

## Notes

- `knowledge/phase2/CONCEPT_GRAPH.md` (not edited, per the brief) still says Rāmānuja's and Madhva's Gītā readings are "not verified in library". They are now verified against the Sanskrit commentaries. These are study-scope editions, which `check_locus.py` does not show.
- Spot-checks of traditional claims found no errors:
  - ariṣaḍvarga as a later popular list
  - Manu 1.85, 2.6, 2.12, 2.224, 3.70, 6.35 and 10.63; Yājñavalkya 1.122
  - Jābāla 4
  - Bhāgavata 7.5.23–24
  - Bhaktirasāmṛtasindhu 1.2 and 1.4
  - Sāṃkhyakārikā 2 and 67
- Long disputed-node notes (#257, #258, #285, #340, #343) run to about 100–130 words. They are under the length limit and were not trimmed.
