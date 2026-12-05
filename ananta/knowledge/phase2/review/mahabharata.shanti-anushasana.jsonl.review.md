# Review: knowledge/loci/mahabharata.shanti-anushasana.jsonl

Checker: check-mbh1. I re-read every cited Ganguli section in the library (mahabharata.en.ganguli), including paragraphs, footnotes and, where needed, the neighbouring sections the entries cite (12.105, 12.125, 12.127, 12.256, 12.111). I checked every `text_says` quotation against its cited paragraph. `check_locus.py --file` reports 0 missing. I also checked all `related` refs and all `source` refs, including the cross-parva refs (3.29, 3.131, 3.179, 3.207, 7.50, 7.53, 8.69), and all of them exist and are on topic. The file has no commentator readings. The non-library readings are `contested` or `tradition`; each was kept, re-referenced or removed as listed below.

## Summary

- Entries checked: 60
- Entries corrected: 40. Of these, 31 had substantive corrections. Another 9 had only an empty `limits` field filled in, or a caution added, or both.
- Readings removed: 4
  - 1 doubtful scholarly reading (12.1)
  - 3 "contested" readings whose only reference was this project's own method file. Their content became cautions (12.180, 12.131, 13.117).
- References corrected: 7 readings. I removed a self-referential source (INTERPRETATION_METHOD or concepts.jsonl) from 6. I removed one unverified chapter number (Harvey) from the seventh.
- Entries rejected: 0
- Length: the longest entry is about 278 words of prose. None needed trimming.
- All entries: `checked_by` = check-mbh1, `status` = checked

## Most serious errors fixed

The first four are the most serious.

1. **12.130.** The entry softened the āpad-dharma teaching. It used Bhīṣma's warning against filling the treasury by oppression as if it limited the teaching. The same section goes on to say that a king in distress "incurs no fault by oppressing his subjects", may seize wealth from everyone except ascetics and brāhmaṇas, and that those who obstruct the treasury "must have to be slain". I rewrote `plain` and the limit to state this accurately, and added a caution.
2. **12.146–149.** The entry said the fowler "later dies in a forest fire". In the text he is fasting and deliberately runs into the fire to cast off his body. I corrected `plain`. The self-harm cautions were already present.
3. **12.266.** The entry said Gautama "realises Indra, not Ahalyā, was at fault". In the text Gautama clears Ahalyā, himself and even Indra, and blames a lapse in his own yoga power. It is Cirakārin who blames Indra. I corrected `plain` and added a caution about Cirakārin's other arguments: women's "natural weakness" and doubts about who his father is.
4. **12.29.** A `text_says` reading claimed that Nārada "repeatedly asks" whether Sṛñjaya is listening. He asks once, at the end. I corrected it.

## Changes

| Entry | What was wrong | What I did |
|---|---|---|
| 12.1 | The quote dropped "O holy one" without marking the omission. A contested reading cited Shay's *Achilles in Vietnam* to say that "some read" Yudhiṣṭhira as a portrait of moral injury. Shay's book is about Homer, and I could not confirm this scholarship. | Restored the full quote and added what prompts it (Abhimanyu and Draupadī's sons). Deleted the reading. |
| 12.7 | `plain` left out his decision to renounce the kingdom for the forest, which the rest of the entry depends on. | Added it. |
| 12.29 | "Nārada repeatedly asks" was wrong: he asks once. `plain` also left out that Sṛñjaya himself asks for his son back. | Corrected both. |
| 12.32 | An application called "amends, service and changed conduct" the epic's expiation. In the text, expiation is ritual (12.34–35). | Reworded it as a modern analogue to that ritual. |
| 12.150–152 | The vow was "never again to injure". The text has "never again to injure the brāhmaṇas". | Corrected. |
| 12.153 | The entry said Śiva was "moved by Umā's tears". The text says Śiva was urged by Umā and that his own eyes were wet with compassion. The entry also left out Bhīṣma's closing praise of the kinsmen's hope. | Corrected `plain` and the limit. Added a caution about the jackal's citation of Rāma's killing of Śambūka. |
| 12.174.p7 | The "fallen woman" words were attributed to Bhīṣma. They are the brāhmaṇa's, in Bhīṣma's telling. | Corrected the attribution. |
| 12.175 | A limit claimed "the father keeps his household". The text does not say this. | Removed the claim. |
| 12.179 | The sage goes many days without food, and the entry had no fasting caution. | Added a health caution (§8). |
| 12.180 | A contested reading's only references were Olivelle on Manu and the project's method file. The entry also had no caution about the jackal calling Caṇḍālas "vilest" or about its fear-raising birth-star claim. | Removed the reading and wrote a fuller caution instead. |
| 12.227 | The entry said Indra "releases his anger". In the text Indra restrains his anger, feels compassion, and foretells that Bali's bonds will loosen with time. | Corrected. |
| 13.1 | The limit did not mention that Gautamī also blames her own past acts for her son's death. | Added it to the "do not repeat" limit. |
| 12.104 | `plain` left out the sage's actual counsel: to live simply in the forest. It also described 12.105 as "serve an honourable king" and left out the stratagems against enemies. | Corrected both. |
| 12.128 | The entry said Tanu "was slighted by that king". In 12.127 it is the boy who once contemptuously refused a sage. `plain` also left out that Tanu rebukes the king and reveals himself as Dharma. | Corrected. |
| 12.130 | See serious error 1. | Rewrote `plain` and the limit, and added a caution. |
| 12.131 | A contested reading about abandoning the household's women cited only the method file. The context left out p4, where in a different case Bhīṣma advises fighting on, even to death. | Converted the reading to a caution and added the p4 case to the context. |
| 12.139 | One application said "Brahmadatta learns…", which the text does not say. Its limit was empty. | Reworded it and added a limit about Pūjanī's blanket mistrust. |
| 12.141 | The contested reading cited the method file. | Re-referenced it to the dialogue itself. |
| 12.142 | One limit misdescribed the "non-negotiables". In the text, the inviolable rule is reverence for brāhmaṇas. Another limit was empty. | Corrected the first and filled the second. |
| 12.146–149 | See serious error 2. | Corrected `plain`. |
| 12.163 | A quotation was misquoted. Separately, the line saying that hate felt by the powerless "subsides through kindliness" could be turned against people being harmed. | Fixed the quote and added a caution. |
| 12.266 | See serious error 3. | Corrected `plain` and added a caution. |
| 12.124 | Paraphrases were set in quotation marks. One limit was empty. | Removed the quote marks and added a limit about seeking "praise in society". |
| 12.109 | The limit called the exceptions to truthfulness "narrow". The text also allows untruth at a marriage, to protect others' wealth, and for religious purposes. | Corrected the limit. |
| 12.259 | 'do not steal' was presented as a quotation, but the words are not in the text. One limit was empty. | Used the text's actual wording and filled the limit. |
| 12.108 | `plain` left out Bhīṣma's own view that the preceptor ranks above both parents. The contested reading cited the method file. The entry had no caution about gurus. | Added the preceptor point, removed the self-reference, and added a caution against unconditional obedience to a guru (§7). |
| 12.188 | The contested reading cited the method file. | Removed that reference. Ambedkar and Olivelle remain. |
| 13.13 | The Harvey reference gave a chapter number I could not verify. | Removed the chapter number. The claim about the tenfold list is standard. |
| 13.60 | 'grants life' was misquoted. The contested reading cited the method file. | Fixed the quote and removed the self-reference. |
| 13.105 | `plain` and the misreading left out that the text also tells younger brothers to obey the eldest after the father's death. One limit was empty. | Corrected both and filled the limit. |
| 13.113 | "Bṛhaspati appears at Bhīṣma's invitation" is not quite what happens: Bhīṣma sees him coming and tells Yudhiṣṭhira to ask him. One limit was empty. | Corrected the context and filled the limit. |
| 13.115–116 | The contested reading cited concepts.jsonl. One limit was empty. | Re-referenced it to the text and filled the limit. |
| 13.117 | A contested reading cited only the method file. One limit was empty. | Converted the reading to a caution and filled the limit. |
| 13.124 | "honoured above the unworthy yet slighted" inverts the text. The text has the speaker seeing the undeserving honoured above oneself. | Corrected. |
| 12.262–263, 12.321, 13.6 | Each had one empty `limits` field. | Filled each. |
| 12.227 (context) | The quotation had dropped "indeed". | Restored the exact wording. |

## Verified without change (notable)

- **Scholarly references.** Each was checked and kept as accurate:
  - Bowles 2007, on the Āpaddharmaparvan.
  - Fitzgerald 2002 (JIP 30), on Sulabhā.
  - Fitzgerald 2004, introduction.
  - The Commission of Sati (Prevention) Act, 1987.
  - Bhāgavata 11.7–9, on the avadhūta's gurus, including Piṅgalā, the osprey, the snake, the bee, the arrow-maker and the maiden.
- **Quotations from other paragraphs.** Several `text_says` quotations come from paragraphs next to the locus. All of these were confirmed in the library:
  - 12.174.p6, for Piṅgalā.
  - 12.125.p1, for Tanu.
  - 12.256.p1, for the origin of Death.
- **Karma cautions.** These are strong and present where needed: 12.153, 13.1, 12.257–258, 13.6, 13.163.
- **Suicide and self-harm cautions.** These are adequate: 12.27, 12.32, 12.180, 12.146–149.
