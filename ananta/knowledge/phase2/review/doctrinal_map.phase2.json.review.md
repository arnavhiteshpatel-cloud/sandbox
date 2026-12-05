# Review: knowledge/doctrinal_map.phase2.json

Checker: check-sit3. This file was checked together with situations.part3.jsonl. The method and full log are in situations.part3.jsonl.review.md. This file repeats the doctrinal-map part.

## Summary

- Questions checked: 14. Corrected: 11. Positions removed: 0. Rejected: 0.
- Key-text labels or refs fixed: 20. Positions reworded: 3. broad_agreement changed: 2.
- Schema matches doctrinal_map.json. The meta now has `status: checked`, `checked_by: check-sit3` and a `key_texts_note`.

## Doctrinal map changes

| Question / school | Problem | Fix |
|---|---|---|
| existence-of-god / nyaya, mimamsa | Udayana and Kumārila refs were marked only "approximate". The Mīmāṃsā position omitted later theistic Mīmāṃsā (fairness). | Labelled "not in the library; unverified". Ślokavārttika section named. Added "Later Mīmāṃsakas often accepted Īśvara." |
| purpose-of-creation / nyaya, pratyabhijna | Udayana unverified. Pratyabhijñāhṛdaya sūtras 1 and 10 are checkable. | Labelled unverified. Verified in the library Sanskrit (citiḥ svatantrā…; pañcakṛtyāni karoti) |
| theodicy / dvaita; broad_agreement | Madhva ref was vague. broad_agreement asserted that "all" schools treat relieving suffering as a duty, which invents consensus. | "on 2.1.34–36 … unverified". Softened to "widely enjoined (YS 1.33, Gītā 12.13)" |
| efficacy-of-prayer-and-ritual / mimamsa | "Mīmāṃsā Sūtra 2.1 (approximate)". | MS 2.1.5 (codanā punar ārambhaḥ) checked in the Sanskrit. Śabara's apūrva discussion is not in the library, and the label says so |
| worship-of-many-deities / vishishtadvaita, dvaita | The position put later Śrīvaiṣṇava devatāntara-avoidance into Rāmānuja's Gītā 9.22–23 commentary. His Sanskrit commentary on 9.23 says that worshippers of Indra and others worship him unknowingly, "avidhipūrvakam", for limited fruit. The Madhva ref was vague. | Position split between Rāmānuja and the later ācāryas. Madhva labelled unverified |
| moksha-vs-svarga / mimamsa, vishishtadvaita | "MS 6.1 (approximate)". Gītā 8.24 (the path of light) was a weak text for the supreme abode. | MS 4.3.15 *sa svargaḥ syāt* and 6.1.1–4 (adhikāra), both checked in the Sanskrit. Gītā 8.21 and 15.6 |
| sexuality-and-spirituality | Manu 3.45–50 marked approximate. The Tantrāloka ch. 29 reference is not in the library, which has chs 1–26 only. broad_agreement said "committed relationships", a modern framing. | Manu checked in the Sanskrit (3.45 ṛtukālābhigāmī … ratikāmyayā; 3.50). TĀ labelled unverified. "within marriage" |
| astrology-and-jyotisha | Manu 6.50 and 3.162 marked approximate. The Satyārth Prakāś chapter was unverified. | Both Manu verses checked in the Sanskrit (6.50 … nakṣatrāṅgavidyayā … bhikṣāṃ lipseta; 3.162 nakṣatrair yaś ca jīvati). Dayānanda labelled unverified |
| animal-souls / dharmashastra | Manu 12.52–69 marked approximate. | Checked in the Sanskrit (12.62 dhānyaṃ hṛtvā …; 12.69). Note added: the DCS verse divisions in 12.4x–12.6x differ slightly from the vulgate |
| conversion / gaudiya, dharmashastra | Caitanya-caritāmṛta and Kane are not checkable in the library. | Labelled "Antya-līlā 3 … unverified" (Haridāsa chapter, confident). Kane vol. 2 vrātyastoma labelled unverified |
| conscience-vs-scripture / modern-reform | The Gandhi position cited his writings only generally. | Labelled "(a modern interpreter)". Key text marked "general reference … no specific article verified" |

**Gandhi.** The other Gandhi positions stay under the modern-reform school id and are acceptable as modern-interpreter claims: Christian Missions (1941), a real compilation, and in the situations Mahābhārata-as-allegory and opposition to proselytisation.

**Verified in the library and left unchanged:**

- SDS chapter numbering and paragraphs: ch. 1 p2/p4, ch. 11 p17–22, ch. 14 p17–19.
- Rāmānuja BS 1.1.3 (rejects the world-maker inference). His 2.3.40–41 numbering.
- SK 57, 21 and 59 (library refs 1.57 etc.).
- MS 1.2.7 and 1.3.3.
- NS 1.1.22.
- Bhāg. 3.29.13.
- BAU 4.4.6.
- Manu 2.6 and 2.12.
- Śaṅkara Gītā 7.23.
- Kural 327.
- Kabir I, IX, LX, LXVII, LXIX and LXXXIV.

## Missing concept ids (to be added to concepts.phase2.jsonl; not edited here)

The following ids are used in situations.part3 and are defined in neither concepts.jsonl nor concepts.phase2.jsonl:

| Concept id | Used in |
|---|---|
| `jyotisha` | astrology-and-fate |
| `siddhi` | miracles-and-literalism-of-epics |
| `arthavada` | miracles-and-literalism-of-epics, science-and-religion |
| `lokayata` | does-god-exist |
| `sanatana-dharma` | is-hinduism-a-religion |

The school id `lokayata` in doctrinal_map.phase2.json is also new. It does not occur in doctrinal_map.json or among the school ids in concepts.jsonl. It needs adding wherever school ids are enumerated.
