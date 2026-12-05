# Review: knowledge/loci/bhagavad-gita.ch13-15.jsonl

Checker: check-g3. Author of draft: gita-ch13-15.

## Summary counts
- Entries checked: 38
- Entries corrected: 17 (1 factual correction; 16 trimmed for length, some with small rewording)
- Readings removed: 0 for inaccuracy. In 15.16 two Śaṅkara readings were re-split by source verse, so the total count stays the same (125).
- Entries rejected: 0

## Method
- Every locus was re-read in Besant (en). Every verified_in_library:true reading was checked against Śaṅkara (shankara-mahadeva-sastri) at its cited ref.
- Rāmānuja and Madhva readings were checked against the Sanskrit commentaries in the library, using --all-langs.
- Note on numbering: Rāmānuja's ch. 13 runs one verse behind the library's Besant numbering. Madhva does not comment on 13.1 or 15.7.
- All non-library references (Sharma, Aurobindo, Radhakrishnan, Malinar, etc.) are standard scholarship and were kept.
- `check_locus.py --file` reports missing: 0.

## Substantive changes
- **13.14–13.16 (context): citation error.** The draft said Śaṅkara quotes Śvetāśvatara 3.16–19; he quotes only 3.19. Changed to "close to Īśa 5 and Śvetāśvatara 3.16–19 (Śaṅkara quotes Śvet. 3.19)".
- **13.1:**
  - Condensed the numbering note and kept the warning about the 34- vs 35-verse count.
  - Tightened the Śaṅkara and Rāmānuja readings and the applies_to entries.
  - Added "not a reason to neglect medical care".
- **13.3:** Condensed the context and the readings, and tightened the misreading. The guru-as-God warning is kept.
- **13.9:**
  - Condensed the readings.
  - applies_to limits now state plainly that the verse is no permission to neglect dependants, and that it should not be pressed on the grieving or depressed.
  - The 'son, wife' misreading is reworded.
- **13.20:**
  - Condensed the Śaṅkara reading.
  - The applies_to entry keeps an explicit §5 statement: no reading of a particular person's circumstances as earned.
- **13.23, 13.25, 13.27:** Condensed the readings and applies_to; merged the misreadings in 13.25. Substance is kept.
- **13.32:**
  - Shortened the plain text, the readings and the applies_to entries.
  - The safety limit is kept: use only alongside safety, practical help and professional care, and never to minimise harm.
- **15.1, 15.7, 15.15:**
  - Condensed the readings; the 15.7 Śrībhāṣya cross-reference is kept.
  - The 15.15 limit is kept: never explain memory loss by sin.
- **15.16:** Shortened the plain text, the context, the readings (Śaṅkara 15.16 and 15.17 kept separate) and the applies_to entries, which still present Śaṅkara's non-theistic reading.
- **All entries:** set checked_by = check-g3 and status = checked.

## Verified without change (spot notes)
- The Śaṅkara readings at 13.2–13.34, 14.x and 15.x match the edition.
- The Rāmānuja glosses are confirmed in the Sanskrit:
  - mad-ātmaka at 13.3
  - body as the self's field, "from sole to crown" (13.32)
  - akṣara = released selves (15.16)
- The Madhva glosses are confirmed in the Sanskrit:
  - reflection/servant at 13.23
  - akṣara = prakṛti/Śrī (15.16)
  - aśvattha etymology (15.1)
- 13.25, 13.27, 14.14, 14.21 and 14.26 are still slightly over 280 words (≤292), which was judged acceptable without losing substance.
