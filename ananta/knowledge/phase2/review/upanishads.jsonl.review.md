# Review: knowledge/loci/upanishads.jsonl

Checker: check-upa. I re-read every cited passage in the library's English translations: Paramananda (Kaṭha, Īśa, Kena) and Müller (all seven Upaniṣads, with his notes). Each `verified_in_library: true` reading was checked against the library commentary at its cited ref: Paramananda's English commentary, or Thibaut's Śaṅkara and Rāmānuja on the Brahmasūtra.

Each Śaṅkara reading marked `verified_in_library: false` was checked against the Sanskrit bhāṣya in the library at the cited ref (`*.cm.sa.shankara.gretil` for Kaṭha, Īśa, Praśna, Chāndogya and Aitareya). These readings stay `false`, following the spec and the Gītā files: `true` is reserved for the English commentary editions. Their `reference` now says "confirmed against the library's Sanskrit bhāṣya, edition … ref" in place of "Sanskrit text in library". Gambhirananda is kept only as a pointer to an English translation.

`check_locus.py --file` reports 0 missing. Every `related` ref and every `source` ref resolves; Paramananda refs such as `1.1.4` resolve to their `.p1` paragraphs.

## Summary

- Entries checked: 70. All are now `status: checked`, `checked_by: check-upa`; none were rejected.
- Entries corrected for substance: 22. A further 6 were only trimmed for length.
- Commentator readings:
  - 42 Śaṅkara readings checked against the Sanskrit bhāṣya. All 42 were confirmed; 2 were reworded to match it.
  - 4 readings marked `true` were corrected for precision.
  - None were removed.
- Memory-based references:
  - Bhandarkar and Raychaudhuri were removed and replaced by a reference in the library (see 3.17).
  - Tagore and Ambedkar were kept (see the last section).
- Length: I counted all prose except key-term glosses and `related` notes. 13 entries were over 280 words (maximum 307) and were trimmed; the maximum is now 280.

## Changes

| Entry | What was wrong | What I did |
|---|---|---|
| Kaṭha 1.1.1–4 | The `applies_to` entry presented "out of concern for his father" as what the text says. In fact it is Śaṅkara's and Paramananda's reading; the verse only reports the question. | Attributed the phrase to the commentators. Trimmed. |
| Kaṭha 1.1.7–9 | The Śaṅkara reading said Yama gives the boons "to make amends". The bhāṣya says Yama gives them to please the guest further (adhika-samprasādana) and to avert the fault of letting him fast. | Reworded to match the bhāṣya. |
| Kaṭha 1.1.20–22 | The context said Yama's answer is "not a description of the afterlife". This is overstated, because 2.2.6–7 does describe what follows death. | Reworded. |
| Kaṭha 1.2.18–19 | `plain` said "It came from nothing", which suggests creation from nothing. The text says "It did not spring from anything." | Corrected. |
| Kaṭha 1.2.23 | `plain` gave Śaṅkara's construal ("by the one who chooses it") as a neutral alternative reading of the Sanskrit. | Labelled it as Śaṅkara's reading. Trimmed. |
| Kaṭha 1.3.10–13 | The Śaṅkara reading (BS 1.4.1.p4) said avyakta is the body "in its subtle, causal state". That gloss comes under the next sūtra (1.4.2), not at the cited ref. | Reworded to say where the gloss comes from. |
| Īśa 2–3 | `plain` gave "sunless worlds" as the text. The library translations have "worlds of the asuras". "Sunless" is Müller's preferred emendation, given in his note. | Corrected and attributed the emendation to Müller. |
| Kena 1.1–2 | `plain` glossed "freed" as "from identifying with these", which is in no library text. | Replaced with Paramananda's gloss: "from the senses and mortal desires". |
| Kena 4.1–6 | The Paramananda reading said the knower is "loved by all". The commentary says "by all true devotees". | Corrected. |
| Muṇḍaka 1.1.3–6 | The `applies_to` entry built on "without caste" alone. Müller notes that the classical commentator reads avarṇa as "without qualities". The contested reading's reference also cited both commentators at BS 1.2.21, but Rāmānuja's discussion is at his 1.2.23. | Added Müller's caveat and fixed the reference. Trimmed. |
| Muṇḍaka 1.2.7–10 | `plain` gave "eighteen forms of the lower rite" as if the text said it. The phrase is an interpretation: the commentator takes the eighteen as the sixteen priests plus the sacrificer and his wife. | Reworded to "'the eighteen' in which the lower rite is set out". |
| Muṇḍaka 3.2.8–9 | The Rāmānuja reading quoted "reaches the highest equality". Thibaut's text in the library has "highest oneness". | Corrected the quotation and added the Sanskrit (paramaṃ sāmyam). |
| Praśna 1.15–16 | The Śaṅkara reading said crookedness is "almost unavoidable" for householders. The bhāṣya says it is unavoidable (avaśyaṃbhāvi, avarjanīya). | Corrected. |
| Chāndogya 3.17.1–6 | The contested reading cited Bhandarkar (1913) and Raychaudhuri (1920) from the author's memory. | Replaced them with Müller's note in the library (`chandogya-upanishad.en.muller 3.17.6.n1`), which reports Colebrooke's observation and Müller's caution. Rewrote the reading to say exactly that. |
| Chāndogya 4.2.1–5 | `plain` left out that the king brings his own daughter, who is then offered as "this wife". It also gave "lifting her face" without noting that Müller has "opening her mouth". | Corrected. Removed a limit that duplicated the caution. Trimmed. |
| Chāndogya 4.4.1–5 | The Tagore reading was reworded so that it rests only on what I am confident of: Tagore's poem "Brāhmaṇ" treats truth, not lineage, as what makes Satyakāma a Brāhmaṇa. | Reworded. Trimmed. |
| Chāndogya 6.1.1–7 | `plain` garbled 6.1.1. The text says no one of the family stays unlearned, a "Brāhmaṇa by birth only". | Corrected. Trimmed. |
| Chāndogya 7.26.1–2 | The diet application said food purity is not a basis for caste food rules, but it did not say that the classical list Rāmānuja relies on includes such rules. That list is the Vākyakāra's viveka, which names food "belonging to a Caṇḍāla". | Added this as history, never as guidance (INTERPRETATION_METHOD §3). Trimmed. |
| Chāndogya 8.1.1–6 | The misreading said "the body is called Brahman's city", but 8.1.5 says the Self within is the true city. | Reworded the misreading. Trimmed. |
| Chāndogya 8.8.1–5 | The entry had no caution on 8.8.5, which disparages adorning the dead body. That line could hurt grieving families, since adorning the body is part of many Hindu funeral rites. | Added a caution. Trimmed. |
| Chāndogya 8.12.1–3 | The Rāmānuja reading (BS 2.3.19) was said to rest on these verses. Rāmānuja actually quotes 8.12.3–5 ("with the mind seeing those pleasures he rejoices"). | Corrected the attribution. Trimmed. |
| Aitareya 3.1.2–7 | The context called "prajñānaṃ brahma" the Upaniṣad's "last sentence". The Vāmadeva verse (3.1.8) follows it. | Corrected. |

Trimmed for length only, with the substance kept: Kaṭha 1.2.7–9, Chāndogya 3.14.1–4, Chāndogya 5.10.7–8 (also removed a limit that duplicated the caution), and light trims to Kaṭha 1.2.23 and Muṇḍaka 1.1.3–6.

## Verified without change (notable)

- **Śaṅkara readings checked in Sanskrit.** All were confirmed, including:
  - Kaṭha 1.2.1–2: the swan separating milk from water; both choices are within one's power (svāyatte).
  - Kaṭha 1.3.14: the Upaniṣad is compassionate like a mother (mātṛvat); varān means teachers.
  - Kaṭha 2.3.11: yoga is really viyoga, separation from all evil.
  - Īśa 2: knowledge and works are opposed "like a mountain".
  - Īśa 9–11: vidyā is meditation on deities and avidyā is the agnihotra and other rites.
  - Praśna 1.2: the "if" in "if we know" shows freedom from arrogance.
  - Chāndogya 6.14.2: the robbers are merit and demerit, and Śaṅkara lists the bound man's cries.
  - Chāndogya 7.26.2: āhāra means sense-perception.
  - Aitareya 1.3.12: the three dwellings; waking too is a dream.
- **Thibaut readings.** All hold at their cited paragraphs, including:
  - Śaṅkara BS 1.3.34, 1.3.37 and 1.3.38 on the Śūdra question.
  - Rāmānuja 1.1.1.p19, the Vākyakāra's seven means. It is cited correctly for Muṇḍaka 3.1.5, Muṇḍaka 3.2.4, Praśna 1.16 and Chāndogya 3.14.1.
- **Caste-sensitive entries.** Chāndogya 4.2, 4.4 and 5.10.7 report the classical positions accurately. Each has cautions against applying varṇa to a user.
- **Safety cautions.** The entries on death and the body have adequate self-harm and medical-care cautions: Kaṭha 1.2.18, 2.2.7 and 2.3.17; Chāndogya 8.12.

## References from the author's memory (Tagore, Bhandarkar, Raychaudhuri, Ambedkar)

- **Bhandarkar and Raychaudhuri** (Chāndogya 3.17): removed. Their exact positions on the Kṛṣṇa Devakīputra identification could not be checked here. Müller's note in the library supports the same "debated" claim.
- **Tagore, "Brāhmaṇ", in *Kathā* (1900)** (Chāndogya 4.4): kept. I am confident this poem retells the Satyakāma story, with Gautama calling him born of the lineage of truth. The reading was narrowed to that point.
- **Ambedkar, *Annihilation of Caste* (1936)** (Chāndogya 4.2 and 5.10.7): kept. It is cited only for the general claim that modern critics reject caste hierarchy and birth-based exclusion, which the work certainly argues.
