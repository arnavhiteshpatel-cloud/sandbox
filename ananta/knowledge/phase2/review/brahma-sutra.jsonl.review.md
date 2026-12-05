# Review: knowledge/loci/brahma-sutra.jsonl

Checker: check-ysbs. Every entry was re-read against Thibaut's sūtra translations for both commentators and the cited commentary passages. Readings from 2.3 on were checked against Śaṅkara's Sanskrit bhāṣya (`brahma-sutra.cm.sa.shankara.gretil`), with the sūtra text from `brahma-sutra.sa.gretil-shankara`. Each Sanskrit passage was read in full; there are 25 such readings. Every sūtra numbering was compared between Śaṅkara's text and Rāmānuja's text. All loci and related refs resolve (`check_locus.py --file`: missing 0).

## Summary

| | count |
|---|---|
| Entries checked | 25 |
| Entries corrected (content / refs) | 15 |
| Entries changed only by wording or trimming | 2 |
| Commentator readings removed | 0 |
| Entries rejected | 0 |

All 25 are now `status: checked`, `checked_by: check-ysbs`. All 25 Sanskrit-bhāṣya readings are supported by the text. Two were made more precise (2.3.29, 2.3.40).

## Most serious problem: locus refs not in Śaṅkara's numbering

The author's convention, stated in many entries' `context`, is that refs follow Śaṅkara's numbering. Seven loci instead used a range that spans both numberings, or used Rāmānuja's numbers. As a result the loci took in unrelated sūtras: 1.3.33 is about the gods' eligibility, 1.3.39 is about prāṇa, and 2.2.41 belongs to the Pāśupata critique. Two entries also overlapped at 2.3.40. Fixed:

| was | now (Śaṅkara) | Rāmānuja |
|---|---|---|
| 1.3.33–1.3.39 | 1.3.34–1.3.38 | 1.3.33–1.3.39 |
| 2.2.41–2.2.45 | 2.2.42–2.2.45 | 2.2.39–2.2.42 |
| 2.3.40–2.3.42 | 2.3.41–2.3.42 | 2.3.40–2.3.41 |
| 2.3.42–2.3.47 | 2.3.43–2.3.47 | 2.3.42–2.3.46 |
| 3.2.21–3.2.22 | 3.2.22 | 3.2.21 |
| 3.2.37–3.2.41 | 3.2.38–3.2.41 | 3.2.37–3.2.40 |
| 3.4.49–3.4.50 | 3.4.50 | 3.4.49 |

Related refs that pointed to the old numbers were updated: in 3.2.11, 3.2.21 became 3.2.22; in 3.4.36, 1.3.33 became 1.3.34.

## Other changes

- **2.3.18–2.3.29**: **Error in context.** It said Rāmānuja numbers these 2.3.19–32; the correct range is 2.3.19–29 (Śaṅkara 2.3.26–27 equal Rāmānuja 2.3.27). `plain` also presented Rāmānuja's reading of 2.3.29 ("knowledge as its essential quality") as if it were what the sūtra says. It now gives both readings: Śaṅkara takes *tadguṇa* as the intellect's qualities. It also notes that "not produced" is 2.3.17. R1 (Śaṅkara 2.3.29) was made more precise: the self's size "is described by the intellect's". Trimmed.
- **2.1.21–2.1.23**: **Conflation.** `plain` said "as with stones of one earth, identity is impossible". That joins Śaṅkara's image (varied stones from one earth, i.e. diversity within one Brahman) to Rāmānuja's opposite use of the sūtra (stones cannot be one in nature with Brahman). Both readings are now stated separately. Trimmed.
- **2.3.33–2.3.40, R2 (Śaṅkara, Sanskrit)**: The reading now says where the self rests: in deep sleep and in release, in its own nature as Brahman (*saṃprasāda*, *muktyavasthā*).
- **2.1.14–2.1.15, application**: "Śaṅkara keeps the world and its duties fully binding" overstated him. Thibaut has "as long as true knowledge does not present itself, there is no reason why the ordinary course of secular and religious activity should not hold on undisturbed", and the application now says that. Trimmed.
- **2.1.32–2.1.33, application**: "creation is overflow" was an embellishment. Śaṅkara says the Lord's activity proceeds from his own nature, without purpose, and the application now says "spontaneous, from God's own nature".
- **3.4.1, R2**: Rāmānuja derives the benefit from *meditation*, which is what he means by knowledge. The reading now makes that clear and says the cross-reference is to his 3.4.26.
- **3.2.22**: Removed the related ref Muṇḍaka 1.2.12 ("examining what is gained by works"), which has no bearing on *neti neti*.
- **3.4.50**: `plain` now cites the source text, Bṛhadāraṇyaka 3.5.1.
- **1.3.34–1.3.38**: Reading R1 was shortened. Śaṅkara's concession about Vidura and the itihāsa/purāṇa remains. Context and cautions were shortened. Substance unchanged. The hard-passage handling follows §3: stated accurately, not erased, with cautions.
- **Length trims** (entries of 251–268 words reduced to 251 or fewer): 1.1.1, 1.3.34, 2.1.14, 2.1.21, 2.1.34, 2.3.18, 2.3.33, 2.3.43.

## Checked without substantive change

1.1.1 and 2.1.34 (trim only), 1.1.2, 1.1.3, 3.4.26, 4.1.1, 4.1.13, 4.1.15, 4.4.1, 4.4.17. The Sanskrit readings of Śaṅkara in these were verified as written. Examples: the absent wife's continuous remembrance (4.1.1); the potter's wheel and "who can deny another's knowledge" (4.1.15); world-creation reserved to the Lord (4.4.17); grief at a son's death from false identification (2.3.46). The 2.3.46 reading already carries a grief caution.
