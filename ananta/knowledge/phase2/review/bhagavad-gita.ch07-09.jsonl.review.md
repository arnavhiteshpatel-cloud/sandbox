# Review: knowledge/loci/bhagavad-gita.ch07-09.jsonl

Checker: check-g2. Every entry was compared with the library's verse texts: Besant and Mahadeva Sastri in English, plus the Sanskrit verse. Each `verified_in_library: true` Śaṅkara reading was compared with the English Śaṅkara commentary (Mahadeva Sastri) at its cited ref. Each `verified_in_library: false` reading was compared with the Sanskrit commentary in the library's study editions: Rāmānuja, Madhva, Śaṅkara, Śrīdhara, Madhusūdana and Abhinavagupta. `check_locus.py --file` reports 0 missing. All `related` and `source` refs exist.

## Summary

- Entries checked: 43
- Entries corrected: 6
- Commentator readings corrected: 1 by content, 2 by reference
- Readings removed: 0
- Entries rejected: 0
- Length: none of the entries has more than about 265 words of prose, so none was trimmed.

## Changes

| Entry | What was wrong | What I did |
|---|---|---|
| 7.4–6 | The Rāmānuja reading said both natures "belong to the Lord as his body". His commentary on 7.5–6 does not say this. It calls both natures the Lord's own ("madīya") and calls him their origin, dissolution and owner (śeṣī). The body doctrine comes only at 7.7. | Rewrote the reading to match 7.5–6 and changed the reference to 7.5–7.6. |
| 8.5–6 | The Rāmānuja reading says the last thought arises only from what was practised before. That point is in his comment on 8.6, not 8.5. | Changed the reference to 8.5–8.6. |
| 9.1–3 | The applies_to entry said the "royal secret" marks "not secrecy". This overstated the case: *guhyatamam* does mean "most secret", and 18.67 restricts who may hear it. | Reworded it: the word marks how precious and intimate the teaching is. Added a limit noting 18.67, and kept the point that nothing here supports a teacher who demands secrecy, money or isolation. |
| 9.22 | The applies_to entry presented Śaṅkara as endorsing practical self-help. In fact he is contrasting ordinary devotees, who still work for gain and safety, with the renunciant. | Reworded it to state accurately what Śaṅkara says. |
| 9.30–31 | The Rāmānuja reading says "devotion quickly uproots whatever opposes it". That is from his comment on 9.31, not 9.30. | Changed the reference to 9.30–9.31. |
| 9.32–33 | The `plain` summary took one side of a contested parse: it presented *pāpa-yonayaḥ* as describing women, vaiśyas and śūdras. The entry's own contested reading shows that Śrīdhara, Madhusūdana and Abhinavagupta read it as a separate group. | Made `plain` neutral and added a parenthetical saying commentators differ. |

## Verified without change (notable)

- The contested reading on 9.32 is accurate for every commentator it names, checked in Sanskrit. Śaṅkara and Rāmānuja take the phrase as appositive. Śrīdhara reads antyajas and others. Madhusūdana reads antyajas or animals. Abhinavagupta reads animals and rebukes readers who take the verse as mere praise of brāhmaṇas and kings.
- 9.26: the Śaṅkara gloss is marked false but is accurate. It was checked against the Sanskrit study edition: *aśnāmi = gṛhṇāmi*, *prayatātmanaḥ = śuddhabuddheḥ*. The English Śaṅkara edition has no 9.26 gloss, so the reading stays `verified_in_library: false`.
- The Madhva readings on 9.11 and 9.30–31 are accurate to the Sanskrit. On 9.11 he says the body only appears human to the deluded. On 9.30–31 he says such a case is rare and anyone else claiming it should be inferred to be a hypocrite (dāmbhika).
- The safety cautions present are adequate:
  - 7.15: no "demonic" labels for people;
  - 8.5–6: no fear about a sedated or sudden death;
  - 8.7: "fight" is not a call to violence;
  - 8.15–16: a suicide-safety note;
  - 8.23–26: no astrology of death;
  - 9.26: no pressure to donate;
  - 9.30–31: no excusing abusers;
  - 9.32: no assigning of varṇa or gender limits;
  - 9.34: no surrender to a person.
