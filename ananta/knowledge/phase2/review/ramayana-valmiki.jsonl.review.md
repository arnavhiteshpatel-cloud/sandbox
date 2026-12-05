# Review: knowledge/loci/ramayana-valmiki.jsonl

Checker: check-rkvk. Each entry was re-read in full against the edition its `edition_hint` names: Griffith (`ramayana-valmiki.en.griffith`, Books I–VI, Griffith's canto numbers) for entries 1.2–6.117, and Dutt (`ramayana-valmiki.en.dutt`) for 7.55–7.58, 7.86–7.89 and 7.110. The non-SPEC field `edition_hint` is kept on every entry, because Griffith and Dutt refs collide. Related refs were opened and checked for content as well as existence. The Śrīvaiṣṇava reference to the critical edition 6.12.20 was confirmed in the DCS Sanskrit (`yu.12.20`, *sakṛd eva prapannāya …*). `check_locus.py --file` reports `missing: 0`.

## Summary

- Entries checked: 35. All are now `status: checked`, `checked_by: check-rkvk`.
- Corrected: 17. Six were factual or textual corrections; the others added cautions or fixed context or limits.
- Readings removed: 0. All `verified_in_library: true` readings are `text_says` and are supported by the cited cantos. The `false` readings (Richman, Kishwar, Lefeber, Goldman, Bhavabhūti, Ambedkar, Kuvempu, Vedānta Deśika, the Rāmcaritmānas) are standard scholarship.
- Rejected: 0.
- Length: all entries are at or under about 280 words. 6.117 was trimmed after a caution was added.

## Changes

### Text or accuracy errors

- **6.111 (Vibhīṣaṇa mourns Rāvaṇa).** The `plain` field said Vibhīṣaṇa "hesitates to honour such a wrongdoer". That is not in Griffith 6.111. There, Vibhīṣaṇa himself asks that the slain king receive the honours of the dead, and Rāma agrees. The hesitation is a vulgate detail not found in this edition. Rewrote `plain` to match Griffith.
- **5.21 (Sītā refuses Rāvaṇa).** The context said Rāvaṇa "has just set a deadline and threatened her (5.20, 5.22)". In 5.20 he only woos her with riches. The two-month deadline and the threat come after her refusal, in 5.22. Fixed the context, and changed `plain` from "offers and threats" to "offers".
- **7.110 (Sītā returns to the Earth).** "Rāma is left in grief" is not in Dutt 7.110, which ends with the assembly marvelling. Rāma's grief is in 7.111. Fixed.
- **2.63–64 (Daśaratha and the hermit's son).** "The father … foretold" softened the text. The hermit lays a curse ("My curse upon thy soul shall press"). Changed to "cursed him". The related ref 2.64 lay inside the entry's own range, so it was replaced with Milman's verse translation of the same episode (`yajnadatta`).
- **2.108–109 (Jābāli).** The context named only Vasiṣṭha's explanation (2.110). It left out that Jābāli himself recants in 2.109 ("The atheist's lore I use no more … assumed at time of need"). Fixed the context and adjusted the misreading. Added a caution on Rāma's anti-Buddhist closing verses, which Griffith's own note 388 calls spurious.
- **3.37–41 (Mārīca).** The limit said Mārīca "gives in out of fear". He says he does not fear Rāvaṇa's blow and would rather die by Rāma's hand (3.41). He goes "in dread" in 3.42. Reworded the limit.

### Cautions added for self-harm, death, obedience and punishment

- **2.18–19:** Rāma's vow to drink poison or enter fire at his father's word is rhetoric, never a model for self-harm or unconditional obedience.
- **2.27–30:** Sītā threatens three times to die by poison, fire or water if left behind. Added a safety caution.
- **3.45:** Sītā threatens to drown, hang or poison herself if widowed. Added a safety caution. The misreading now also covers Lakṣmaṇa's remark about "womankind".
- **3.75:** Śabarī "resigned her body to the flame". The `plain` field had softened this to "passes through fire", so `plain` now says she gives her body to the fire. Added a self-harm caution.
- **4.17–18:** Rāma invokes the death penalty for taking a brother's wife. Added a caution against using this to justify punishing or harming anyone.
- **6.17–18:** The dove that fed its own flesh to the fowler. Added a caution that self-sacrifice toward someone who harms you is not the lesson.
- **6.117–120:** Sītā asks for the pyre ("I will not live to bear this weight of shame"). Added a safety caution and trimmed the duplicate caution.
- **7.55–58:** Sītā considers drowning herself in the Ganges, and says a wife should serve her husband "even at the sacrifice of life". Added a caution.
- **7.86–89:** The text ties a child's death to another person's "sin". Added a caution against using it to explain any real death.

### Context

- **2.7–9:** The context said the exile began "not in Kaikeyī's character". Reworded it to stay within what the text shows.
- **2.105:** Removed the unsupported claim that this is "Rāma's first full teaching". Fixed the setting: Citrakūṭa, after the water rites of 2.103–104.

### Confirmed without change

1.2, 1.20–22, 1.48–49, 1.64–65, 2.11–12, 2.22–23, 2.24–25, 2.75, 2.97–98, 2.112, 3.9–10, 3.17–18, 3.65–66, 3.68–69, 4.7, 4.34–35, 4.66–67, 5.13.

The related refs were also checked for content: Guha at 2.84, Vasiṣṭha at 1.23, Rāma's reproach at 3.60, Tārā at 4.19, Vibhīṣaṇa's counsel at 6.9, Nandigrāma at 2.115, and the Kuṟaḷ couplets 113, 129, 141, 331, 611, 621 and 784.
