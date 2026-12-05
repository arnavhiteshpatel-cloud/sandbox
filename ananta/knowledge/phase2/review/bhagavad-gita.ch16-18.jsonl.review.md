# Review: knowledge/loci/bhagavad-gita.ch16-18.jsonl

Checker: check-g3. Author of draft: gita-ch16-18.

## Summary counts
- Entries checked: 50
- Entries corrected: 27 (4 content or safety fixes, 16.6 also trimmed; 24 trimmed for length)
- Readings removed: 0 for inaccuracy. 4 readings were merged into another reading at the same locus to save length: 17.4 Rāmānuja (2nd), 18.18 Madhva (folded into the three-school reading), 18.54 Rāmānuja (2nd), 18.56 Rāmānuja (2nd). Readings went from 161 to 157.
- Entries rejected: 0

## Method
- Every locus was re-read in Besant (en). Every verified_in_library:true reading was checked against Śaṅkara at its cited ref.
- Rāmānuja and Madhva readings were checked against the Sanskrit commentaries using --all-langs. Ch. 16–18 numbering aligns across editions.
- The Brahmasūtra and Mahābhārata cross-references (Thibaut-Rāmānuja 2.3.41–42 and 2.3.45; Ganguli 3.179) were checked.
- The non-library references are standard and were kept: Ambedkar, Writings and Speeches vol. 3; Aurobindo; Radhakrishnan; Malinar 2007; Mumme 1988; Deśika, Rahasyatrayasāra; Mumukṣuppaḍi.
- `check_locus.py --file` reports missing: 0.

## Substantive changes
- **16.17–16.18, Madhva reading: meaning inverted (most serious).**
  - The draft said Madhva cites a text "rejecting the use of divine agency as an excuse".
  - The Sanskrit (citing a śruti: न कस्यचिद्विष्णुः कारयिता… अधो यास्यसि) actually condemns one who mockingly *denies* that Viṣṇu impels action. Madhva holds that the Lord impels all (cf. his 14.19, 15.8).
  - Rewritten: hating the Lord in bodies includes denying that Viṣṇu impels anyone's action; the cited text condemns the mocker who says "if the Lord makes everyone act, let him make me act now"; such a one "will always go down".
- **16.6–16.8: safety.** Added a caution not to use Rāmānuja's link between past karma and a divine or demonic birth to judge any person's nature (§5). Also condensed the readings and applies_to.
- **17.17–17.19: misreading was garbled.** The draft read "approval for any discomfort-free spirituality". Rewritten: the condemnation of self-torture does not mean all effortful discipline is wrong; steady discipline is still sāttvic tapas.
- **18.26–18.28: safety.** The limit for applies_to[1] now reads: "Not a reason to ignore real harm, past or ongoing, to forgo accountability, or to silence someone who names past abuse."
- **18.66: trimmed from about 545 to about 343 words.**
  - All six readings are kept in compressed form: Śaṅkara; Rāmānuja's two readings; the Śrīvaiṣṇava carama-śloka/prapatti reading; Vaḍakalai vs Teṅkalai; Madhva.
  - The two misreadings are merged into one. The cautions are unchanged.
  - It is left above 280 words because six distinct school positions are needed.
- **18.41 and 18.42 (varṇa):**
  - Condensed the context, readings and applies_to.
  - The classical, modern and Ambedkar positions are all kept.
  - The 18.41 cautions are merged into one: never assign a varṇa or birth-based duty, and never use the verses against anyone's dignity.
- **18.16:**
  - Shortened the plain text, readings, applies_to and misreading.
  - The "never a licence for violence" misreading and the safety caution are kept.
  - The moral-injury and professional-support limit is kept.
- **Length trims, substance unchanged:** 16.1, 16.13, 16.19, 16.21, 16.23, 17.1, 17.4, 17.20, 18.3, 18.7, 18.10, 18.13, 18.18, 18.54, 18.56, 18.61, 18.64, 18.67, 18.72. In all of these:
  - Śaṅkara readings stay split by their cited verse.
  - Every §5, §7 and §8 caution and limit is kept.
- **All entries:** set checked_by = check-g3 and status = checked.

## Verified without change (spot notes)
- All Śaṅkara verified readings match the Mahadeva Sastri edition.
- The Rāmānuja readings are confirmed in the Sanskrit:
  - aṃśa at 17.6
  - the two readings of 18.66
  - daiva = Paramātmā, with anumati (18.14)
- The Madhva readings are confirmed in the Sanskrit:
  - kṣamā (16.3)
  - agent = Viṣṇu, daiva = adṛṣṭa (18.14)
  - phala-tyāga (18.66)
  - the indirect third person (18.61)
- The Dvaita soul-class statement at 16.19 is standard scholarship and is labelled as that school's doctrine.
