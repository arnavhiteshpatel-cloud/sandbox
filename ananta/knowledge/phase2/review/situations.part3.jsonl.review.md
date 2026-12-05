# Review: knowledge/situations.part3.jsonl and knowledge/doctrinal_map.phase2.json

Checker: check-sit3.

## Method

**Situations.** I re-read every locus in the library's English conversation editions: Ganguli and Dutt (MB, VP), Griffith and Dutt (Rām.), Besant (Gītā), Müller (Upaniṣads), Johnston (YS), Thibaut Śaṅkara and Rāmānuja (BS), Cowell–Gough (SDS), Pope (Kural), Tagore (Kabir), Roer–Montriou (Yājñ.) and Vivekananda.

- Commentary claims made inside a `why` were checked against the library commentaries: Śaṅkara on BS 1.3.33, 1.3.38, 2.1.33 and 2.1.34; Rāmānuja on BS 1.1.3, 2.1.33 and 3.2.37; Śaṅkara/Mahadeva Sastri on Gītā 18.66.
- `check_locus.py --file` reports 0 missing loci, before and after the edits.
- All `related_situations` ids resolve across parts 1–3.
- Every "(doctrinal_map: …)" id resolves in doctrinal_map.json or doctrinal_map.phase2.json.
- Situation entries carry no commentator readings.

**Doctrinal map (phase 2).**

- **Schema.** Identical to doctrinal_map.json: `question_id`, `question`, `positions[{school, position, key_texts, practical_consequence, sources}]`, `broad_agreement`, `notes` and `triggers`.
- **Library checks.** Each position was checked against the library where possible:
  - English texts: SDS, BS commentaries, Gītā/Śaṅkara, Upaniṣads, YS, Kural and Kabir.
  - Sanskrit texts: Manusmṛti (DCS), Mīmāṃsā Sūtra, Nyāya Sūtra, Sāṃkhyakārikā, Bhāgavata, Bṛhadāraṇyaka, Pratyabhijñāhṛdaya and Rāmānuja's Gītā commentary.
- **Scholarly sources.** Checked as real publications.

## Summary counts

- **Situations checked: 30.** Corrected: 14. Rejected: 0. Commentator readings removed: 0 (none present).
  - Locus `why` corrections: 10.
  - Locus refs changed: 2 (both Śabarī).
  - `ref_end` added: 3.
  - Cautions added: 5.
  - Counsel edits: 4.
- **Doctrinal questions checked: 14.** Corrected: 11. Positions removed: 0. Rejected: 0.
  - Key-text labels or refs fixed: 20.
  - Positions reworded: 3.
  - broad_agreement changed: 2.
- **Length.** practical_wisdom blocks run 130–189 words, the same range as part 1. No entry was trimmed.
- **Status.** All entries are `checked_by: check-sit3, status: checked`. The map's meta now has `status: checked` and `checked_by`.

## Most serious errors

1. **Śabarī cited at the wrong canto** (women-in-scripture, conversion-question). Rām. 3.74 (Griffith) is Kabandha's directions to Śabarī. The meeting and her ascent are in 3.75. Fixed. "By her own merit" became the text's "by depth of contemplation gained".
2. **MB 13.6 seed-and-field image misdescribed** (free-will, astrology). The `why` said "exertion is the cultivator". In the text Brahmā says one's own acts are the soil and destiny is the seed: "without individual Exertion, Destiny is of no avail". Rewritten in both entries.
3. **BS 2.1.14 numbering** (is-the-world-an-illusion). The `why` attributed Rāmānuja's real-modification argument to 2.1.14. In Thibaut's Rāmānuja, 2.1.14 is a different sūtra (bhoktrāpatteḥ). His *tadananyatvam* is 2.1.15. Added ref_end and a numbering note.
4. **MB 3.179 (Nahuṣa)** (caste). The `why` said "not a śūdra by birth". Ganguli says "by birth alone". Corrected, because the qualifier matters on caste.
5. **Māṇḍūkya "not in the library"** (meaning-of-om). The library has the Māṇḍūkya Upaniṣad and Kārikā in Sanskrit, with Śaṅkara's commentary. Practical_wisdom and the pitfall were corrected.
6. **Safety cautions added:**
   - Kabir 24 uses satī imagery (sex-and-spirituality).
   - Gītā 3.35, "better death in one's own duty", in a duty-conflict entry.
   - Dharmavyādha ascribes his trade to past-life sin (caste).
   - Sāvitrī's fast and vow (women).

## Situation changes

| Entry | Problem | Fix |
|---|---|---|
| does-god-exist | SDS 1.p2 `why` claimed "only perception is valid", but 1.p2 is only the verse. | ref_end 1.p4 (where the perception claim is), `why` reworded |
| free-will-vs-destiny | MB 13.6 image reversed (see above). Practical_wisdom called the Yoga-vāsiṣṭha "the strongest classical voice". | `why` rewritten. "a classic voice" (no ranking) |
| what-happens-after-death | Chānd. 5.10.7 was called "the Upaniṣadic origin" of karma–rebirth (overstated). | "an early Upaniṣadic statement" |
| is-the-world-an-illusion | BS 2.1.14 numbering (see above). SDS 5.p1 `why` said Madhva "rejects rival systems"; the text sets his system apart from Rāmānuja's, and difference is argued at 5.p5. | ref_end 2.1.15 plus note. ref_end 5.p5, `why` reworded |
| murti-worship-question | Vīraśaivas were said to reject image worship outright. | Qualified: they rejected temple images but kept the personal iṣṭaliṅga |
| caste-in-scripture | MB 3.179 "by birth alone" (see above). MB 3.207: the fowler's past-life explanation of his trade had no caution. | `why` fixed. Caution added |
| women-in-scripture | Śabarī ref (see above). Sāvitrī 3.294 had no caution. | ref 3.75. Caution added (not a template for self-sacrifice) |
| meat-eating-and-ahimsa | "vegetarian Gujarati and Tamil communities" overgeneralised. | Qualified (largely vegetarian communities in Gujarat, Tamil Brahmins) |
| is-wealth-spiritual | Gītā 9.22: the gloss "gaining what is lacking, keeping what is had" was presented as the verse. | Labelled as the commentators' gloss; Besant's "full security" given |
| sex-and-spirituality | Kabir 24 has a wife-entering-fire (satī) image. | Caution added |
| astrology-and-fate | MB 13.6 image (see above). | `why` rewritten |
| conversion-question | Śabarī ref (see above). | ref 3.75 |
| meaning-of-om | Māṇḍūkya library status (see above). | Practical_wisdom and pitfall corrected |
| dharma-when-duties-conflict | Gītā 3.35 had no caution. | Caution added (battlefield context; never a reason to stay in harm or to prefer death) |

## What was verified and left unchanged

- Rāmānuja's rejection of inference at BS 1.1.3.
- Śaṅkara's "fire is cold" at Gītā 18.66.
- Śaṅkara on BS 1.3.33: the gods' personality, and Vyāsa conversing with them.
- Śaṅkara on BS 1.3.38: the molten-lead smṛti, Vidura and the "religious hunter", and itihāsa open to all four varṇas.
- The Parjanya (rain) analogy at 2.1.34. Rāmānuja at 3.2.37: the Lord, pleased by sacrifices, gifts and meditation.
- Griffith's note 388 calling the closing lines of 2.109 "manifestly spurious".
- Rāma's refuge vow, "were he Rávaṇ's self" (Griffith 6.18.p4).
- Draupadī's "child with his toy" (MB 3.30).
- Draupadī's "union of many circumstances" (3.32).
- Yakṣa "greatest wonder" and "path of the great" (3.311.p2, vulgate).
- Tulādhāra on cruelty to draught animals (12.262).
- Ch. Up. 8.15.1 "except at the tīrthas".
- Rāma's hunting in Dutt 2.52.p2.
- Bhīṣma's two halves at MB 13.46.
- Sulabhā silencing Janaka (12.321.p6).
- The Mudgala, Kauśika, Viśvāmitra–Caṇḍāla and trivarga (12.167) speakers.
- The Kural 380/619/620/760 and YS 2.38 renderings.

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
