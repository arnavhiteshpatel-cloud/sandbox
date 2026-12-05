# Review: knowledge/loci/vishnu-purana.jsonl

Checker: check-rkvk. All 11 entries were re-read in full in Dutt's prose translation (`vishnu-purana.en.dutt`, Wilson's sectioning). `check_locus.py --file` reports `missing: 0`.

## Summary

- Entries checked: 11. All are now `status: checked`, `checked_by: check-rkvk`.
- Corrected: 5.
- Readings removed: 0. The Bhāgavata comparisons (4.8–9 on Dhruva's shame at asking for a station; 7.8 on Hiraṇyakaśipu killed at once, with no repentance) and Rāmānuja's reliance on the Viṣṇu Purāṇa are standard.
- Rejected: 0.

## Changes

- **4.2–4.3 (Saubhari).** The most serious error in this file. The entry said Saubhari took "his family" to the forest and that the text does not despise family life. The misreading even stated "'Family life is a trap' — he leaves with his family." In Dutt 4.2–4.3 he "renounced his children, his home, his splendour and wealth and repaired with his wives to the forest". He calls married life "a source of individual anxiety" and says "association with others is a source of many evils". He later becomes a mendicant. Rewrote `plain`, the `text_says` reading, the limit and the misreadings to match. The application to householders is now marked as Ananta's, against the ascetic's own conclusion.
- **1.17 (Prahlāda teaches).** The context said Hiraṇyakaśipu "has already tried to make him renounce Viṣṇu". In this same section he orders the boy killed by weapons, serpents, elephants and fire. Fixed the context. Added a caution that a child in real danger needs protection.
- **3.7 (Yama's instructions).** The `plain` field said "they keep their duties". The text says "never swerves from the duties assigned to his caste". Restored the caste wording, marked the passage as a Vaiṣṇava framing, and added a varṇa caution.
- **2.13 (Jaḍa Bharata).** Added a caution. The brāhmaṇa's teaching that bodily pleasure and pain arise from past virtue and vice must not be used to explain anyone's suffering.
- **6.2 (Excellent is the Kali age).** Added a caution that "obedience to husbands" is never a duty to endure mistreatment.

## Confirmed without change

1.11–12, 1.18, 1.20, 3.8, 4.24.p22–p24, 6.5.
