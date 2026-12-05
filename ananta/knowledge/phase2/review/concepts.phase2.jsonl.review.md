# Review: knowledge/concepts.phase2.jsonl

Checker: check-cg. Each of the 21 entries was checked on four points:

- definitions and school views, against the cited Gītā, Yoga Sūtra, Upaniṣad and Sarvadarśanasaṅgraha passages in the library;
- Śaṅkara and Rāmānuja readings, against the library commentaries. These are Śaṅkara/Mahadeva Sastri and the Sanskrit Śaṅkara on 18.41, plus the Sanskrit Rāmānuja on 13.2, 14.26, 15.16 and 18.62.
- Madhva's reading, against the library's Sanskrit commentary on 15.16–17.
- every cited source, against the existing `concepts.jsonl` source strings or as a known real publication. New sources: Nakamura; Potter vol. 3; Kumārila's Ślokavārttika, Sambandhākṣepaparihāra; Clooney 1990; Davis 1991; Jaideva Singh's Pratyabhijñāhṛdaya 1963; Aurobindo; Malinar 2007; Carman 1974.

Gītā ch. 13 numbering is stated consistently in common numbering, with the library offset noted.

## Summary

- Entries checked: 21. All are now `status: checked`, `checked_by: check-cg`. Those two fields were added to each entry.
- Corrected: 3.
- Readings removed: 0.
- Rejected: 0.

## Changes

| Entry | Problem | Fix |
|---|---|---|
| sattva | The definition called the Chāndogya 7.26.2 sense of sattva as "mind" a "later usage", but the Chāndogya is older than the Gītā. | Reworded: "'Sattva' can also mean the mind itself". |
| purushottama | The Dvaita view said "imperishable = Lakṣmī". Madhva's commentary in the library says *prakṛti* (kūṭasthā prakṛtiḥ). The Lakṣmī identification comes from his school. The VA and Dvaita sources did not mention that the library holds the commentaries. | Dvaita view now reads: prakṛti, which his school identifies with Lakṣmī. Library Sanskrit commentaries added to the VA and Dvaita sources. Rāmānuja's reading (bound selves / released self / the Lord) verified. |
| svabhava | The Advaita view gave two of Śaṅkara's glosses. Mahadeva Sastri's English has only the first. | Checked against the Sanskrit bhāṣya, which gives three alternatives (prakṛti/māyā; guṇa-mixture per varṇa; tendencies from past lives). View updated to name all three and to say where they appear. |

No safety problems found. The entries already carry suitable cautions:

- tamas: do not label a depressed or tired person.
- duhkha: never deserved.
- svabhava: never assign a varṇa.
- anitya: impermanence is cold comfort if offered too soon in grief.
- pancakritya: use only within the user's own frame.

---

# Second batch: the 12 entries by `concepts-2`

Checker: check-concepts2. Entries: arthavada, dyuta, jyotisha, lokayata, samshaya, sanatana-dharma, shreyas-preyas, siddhi, vibhuti, vishvarupa, anekantavada, kshanikavada. The 21 entries above were not touched (verified byte-identical).

Each entry was checked on four points:

- every quoted or cited passage, re-read in the library: Gītā (Besant) and Śaṅkara/Mahadeva Sastri; Thibaut's Śaṅkara on BS 1.1.1, 1.3.33, 2.2.25 and 2.2.33; Kaṭha (Müller, Paramananda incl. commentary on 1.2.4); Muṇḍaka 1.1.4–5; Ganguli MBh 2.58, 2.62, 3.59–60, 3.295, 5.2–3, 5.130–131, 5.143, 12.39, 12.109, 13.6; Dutt Rāmāyaṇa 2.22–23, 2.100, 2.108–110; Yājñavalkya 1.7, 2.47, 2.199–203 (with the translator's note on Manu 9.220–228); Kuṟaḷ 619–620 and 931–940; Johnston's Yoga Sūtra 2.16, 3.37, 3.51, 4.1; Ṛgveda 10.34 (Griffith); Sarvadarśanasaṅgraha 1.p2–p6, p13–14, p29–30, 2.p12–13, 2.p112, 2.p133 n., 3.p74, 3.p115–119, 4.p1, 11.p5;
- the `related` concept ids, all of which exist;
- safety and fairness;
- length.

## Summary

- Entries checked: 12. All are now `status: checked` and `checked_by: check-concepts2`. None was rejected.
- Corrected: 12.
  - Content corrections: 10 (arthavada, jyotisha, lokayata, samshaya, sanatana-dharma, shreyas-preyas, siddhi, vibhuti, vishvarupa, anekantavada).
  - Citation-level fixes only: 2 (dyuta, kshanikavada).
  - All 12 were also trimmed.
- Claims or sources removed:
  - the Gandhi view and its source;
  - "ch. 2" from the Dayānanda citation;
  - "(approximately)" and the uncheckable verse detail from the Bhāgavata source;
  - Bhaktisandarbha from the Gauḍīya source;
  - the Sarvadarśanasaṅgraha ch. 11 citation from the Udayana view, where it was not relevant;
  - the redundant scholarly-historical view in jyotisha (Pingree is kept in the sources);
  - the Mīmāṃsā view in samshaya, to save length (its source is kept for the definition).
- Rejected: 0.

## Changes

| Entry | Problem | Fix |
|---|---|---|
| vishvarupa | The definition and epic view said Arjuna asks for "the familiar/gentle form" at 11.45–46. Besant 11.46 has him ask for the **four-armed** form; the "gentle human form" comes at 11.50–51. "Be merely the instrument" is not the library wording, which is "be thou the outward cause". | Corrected: he asks for the four-armed form and is restored by the gentle human form. The wording now quotes "outward cause" in the view, misreading, caution and locus note. The Gauḍīya view (two-armed form original) is kept as standard school teaching. |
| jyotisha | Said "Bhīṣma's seed-and-field teaching". In Ganguli 13.6 Bhīṣma recounts **Brahmā's** answer to Vasiṣṭha. | Attributed to Brahmā as Bhīṣma recounts it, in the view and the locus note. Horoscopy's Hellenistic origin is now marked as the historians' view (e.g. Pingree), so it is not presented as settled fact against practitioners. Dayānanda citation reduced to the work: the chapter number could not be confirmed. |
| anekantavada | A Gandhi view paraphrased and quoted "doctrine of the manyness of reality" from *Young India* (1926), with no exact date. The exact wording and source cannot be confirmed. | **Removed the view and its source**, as the brief requires for unverifiable Gandhi quotations. The Jaina view's link to "non-violence in thought" is now marked as a modern Jaina emphasis. The definition says the "violates non-contradiction" charge is how Hindu doxographers present it, and that it is best learned from Jaina sources. |
| vibhuti | The Pāśupata ash rule was filed under school `shaiva-siddhanta`; Pāśupata is a different Śaiva tradition. | School changed to `shaiva` and the view reworded as general Śaiva practice, with the Pāśupata sūtras as early evidence. The Pāśupatasūtra 1.2–3 reference (bathing in ash) is kept: it matches the standard text, opening "bhasmanā triṣavaṇaṃ snāyīta". |
| siddhi | (a) "Ramakrishna is remembered for mocking a man…" overstated what is in fact a parable he told. (b) The Bhāgavata source said "11.15 (approximately)". (c) The BS 1.3.33 claim had no BS source in the view. (d) 18.45–46 ("own duty") is used without noting its varṇa context, although Śaṅkara glosses it "according to his caste". | (a) Reworded as a story he told. (b) Kept at chapter level. Bhāgavata 11.15 is the siddhi chapter, in which Kṛṣṇa calls the powers obstacles and a waste of time; that content is standard. (c) The BS translation was already in `sources`. (d) Added a caution: never assign a varṇa or limit work by birth. Verified: Śaṅkara on 18.46 (perfection = fitness for jñāna-niṣṭhā) and on BS 1.3.33 ("cannot be set aside by a mere arbitrary denial"). |
| arthavada | Gauḍīya source cited Haribhaktivilāsa and Bhaktisandarbha with mixed authorship. | Source reduced to the Padma Purāṇa list of ten nāmāparādhas as quoted in Gauḍīya works such as the Haribhaktivilāsa. That arthavāda about the Name is one of the ten offences is standard. All of Śaṅkara's points on BS 1.3.33 and Gītā 18.66 were verified (anuvāda / guṇavāda / fact; gods from itihāsa–purāṇa; "a hundred srutis"; the milk-and-hair analogy). |
| lokayata | The Arthaśāstra 1.2 claim had no Arthaśāstra source. The Mādhava material was labelled only "as reported". | Added Kangle's Arthaśāstra to the source. The Lokāyata view is now explicitly "as presented in Mādhava's Hindu doxography". "Elements" is now "four elements", per SDS 1.p4. The "lokāyatikas" gloss on Dutt 2.100 ("atheistical Brāhmaṇas") matches the vulgate Sanskrit. |
| samshaya | The Nyāya view presented Mādhava's threefold causes of doubt as the Nyāyasūtra's own; NS 1.1.23 lists more. The second misreading said Śaṅkara targets doubt "that blocks action". | The causes are now attributed to Mādhava's summary. The misreading now follows Śaṅkara on 4.42: doubt about the Self and about practice. |
| shreyas-preyas | The misreading "both 'bind', so this is not a condemnation of enjoyment" does not follow from the text. The Kaṭha is strongly renunciant. | Reworded: the Kaṭha is renunciant, and using the pair for everyday choices is an application, not a verdict that enjoyment is wrong. |
| sanatana-dharma | The Aurobindo line was close to verbatim but not quoted exactly. | Paraphrased ("identified the Sanatan Dharma with Indian nationalism"). The rest was verified: Gītā 1.40, 11.18, 14.27 (Śaṅkara: dharma of wisdom-devotion); Sāvitrī at Ganguli 3.295; Yājñavalkya 1.7; Ganguli 12.109 "upholds". |
| dyuta | (a) "Closes with the counsel…": the counsel is at Ṛgveda 10.34.13, not the closing verse. (b) Nala's compulsion is ascribed by the epic to possession by Kali. | (a) Now "near its close". (b) Kali noted. All Ganguli, Yājñavalkya and Kuṟaḷ claims were verified, including Damayantī sending the children away and the translator's note that Yājñavalkya supersedes Manu 9.220–228. |
| kshanikavada | The Nyāya source cited SDS ch. 11, which does not discuss momentariness. | Source reduced to Udayana's Ātmatattvaviveka. Śaṅkara's argument on BS 2.2.25 and the Cowell–Gough caution at 2.p133 n. were verified. The Buddhist view comes first, and the first misreading says the Hindu summaries are outsiders' accounts that do not settle the debate. |

## Length

The drafts had 306–479 words of prose (definition, views, misreadings, practical relevance, cautions). They now have 298–369. Most are about 315–340. sanatana-dharma, at 369, keeps four views because both the political and the critical senses are needed for fairness.

The guide's `concept_note` (ananta/guide/knowledge.py) shows only:

- the definition;
- the first four school views;
- the first two misreadings.

It does not show cautions. Each entry has therefore been ordered so that the fairness and safety points sit in those slots. The Jaina or Buddhist view comes first in anekantavada and kshanikavada.

Note: `Knowledge` in knowledge.py loads only `concepts.jsonl`, not `concepts.phase2.jsonl`. The phase2 concepts reach only kb.py, through validation and the concept graph.

## School ids

There is no canonical list of school ids. These are the places they appear:

- `INTERPRETATION_METHOD.md` says the ids are shared by concepts.jsonl and doctrinal_map.json.
- `doctrinal_map.json` `meta.school_ids_note` explains a few of them.
- `ananta/guide/kb.py` `SCHOOL_NAMES` is a display map only. Unknown ids fall back to a capitalised form, so nothing breaks.

These ids are new in this batch:

- `jaina`
- `buddhist`
- `lokayata`
- `shaiva` (introduced by this check)

No validator requires them to be registered. For correct display, suggested additions to `SCHOOL_NAMES` are:

- `lokayata` → "Lokāyata". Without this it shows as "Lokayata", without the macron.
- `shaiva` → "Śaiva".
- `jaina` → "Jaina".
- `buddhist` → "Buddhist".

A sentence in `meta.school_ids_note` would also help. It should say that jaina, buddhist and lokayata are traditions outside the Vedic fold, described for comparison and not as Hindu schools.
