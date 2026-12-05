# Review: knowledge/loci/bhagavad-gita.ch10-12.jsonl

Checker: check-g2. Every entry was compared with the library's verse texts: Besant and Mahadeva Sastri in English, plus the Sanskrit verse. Each `verified_in_library: true` Śaṅkara reading was compared with the English Śaṅkara commentary at its cited ref. Some readings are filed under a neighbouring ref because the OCR'd edition merges glosses. For example, the 10.39 gloss is stored at 10.37 and the 10.42 gloss at 10.40. Each such reading was confirmed in the stored text. Each `verified_in_library: false` reading was compared with the Sanskrit commentary of Rāmānuja or Madhva in the study editions. `check_locus.py --file` reports 0 missing. All `related` and `source` refs exist.

## Summary

- Entries checked: 40
- Entries corrected: 5
- Commentator readings corrected: 3 (Madhva on 12.12; Rāmānuja and Madhva on 12.20)
- Readings removed: 0
- Entries rejected: 0
- Length: none of the entries has more than about 265 words of prose, so none was trimmed.

## Changes

| Entry | What was wrong | What I did |
|---|---|---|
| 11.26–31 | No caution, although the passage shows people rushing into a fire to perish. | Added a caution: do not apply the image to anyone who speaks of wanting to die; prioritise safety and crisis support. |
| 11.32 | `plain` compared translators in a way that could mislead. The library's "besant" rendering, "thou shalt alone survive", inverts the Sanskrit *ṛte 'pi tvām* ("even without you"). | Removed the comparison, kept the faithful rendering, and added a one-line note that kāla is sometimes translated "death". |
| 12.12 | The Madhva reading said "peace does not follow mere relinquishment". Madhva actually says that liberation (*mukti*) does not follow immediately on relinquishment alone. | Corrected the reading. |
| 12.18–19 | No caution, although the passage praises being "the same in honour and dishonour" and being "homeless", which are endurance and renunciation ideals. | Added a caution against using it to counsel enduring mistreatment or abandoning family responsibilities. |
| 12.20 | The Rāmānuja reading called the 12.13–19 practitioner "self-focused", which reads as "selfish". It also cited only 12.20, though the comparison is made at the end of the 12.19 comment. Separately, the Madhva reading said "Dharma here means Viṣṇu", when Madhva glosses *dharmya* as "concerning Viṣṇu, who is Dharma". | Reworded Rāmānuja's practitioner as "devoted to knowledge of the self (ātma-niṣṭha)" and changed the reference to 12.19–12.20. Corrected the Madhva gloss. |

## Verified without change (notable)

- Rāmānuja's glosses on 11.55 and 12.13 explain non-enmity by saying others harm one "in accordance with one's own offences". The draft omitted this, correctly, so no karma-blame appears.
- Rāmānuja's reading of akṣara as the individual self (12.1, 12.3) and the Śaṅkara/Rāmānuja/Madhva contested readings on 12.1–2 and 12.13 are accurate.
- The Madhva readings on 10.4, 10.41, 11.32, 12.1, 12.5, 12.6–7 and 12.16 are accurate to the Sanskrit.
- The safety cautions present are adequate:
  - 10.4–5: no karma-blame;
  - 10.10–11: mental illness is not "ignorance";
  - 11.33–34: a divine command to harm is a safety matter;
  - 11.41–44: no pressure to forgive an abuser;
  - 11.55: non-enmity does not mean not reporting abuse;
  - 12.13–14: forbearance does not mean enduring abuse;
  - 12.17: no shaming of grief.

## Note (not edited: outside this file)

The concept ids `vibhuti` and `vishvarupa`, used in several entries, are not in `knowledge/concepts.jsonl`. Someone should add them there or map them to existing ids.
