# Review: knowledge/loci/bhagavad-gita.ch04-06.jsonl

Checker: check-g1 (independent knowledge checker). Every entry was re-read against the library: Besant and Mahadeva Sastri verse translations, Śaṅkara's bhāṣya (bhagavad-gita.cm.en.shankara-mahadeva-sastri) at each cited ref, and the Sanskrit Rāmānuja and Madhva study editions wherever those commentators are cited. Locus and related refs were checked with `tools/knowledge/check_locus.py --file` (missing: 0) and against library.db (0 missing related refs).

## Summary

- Entries checked: 53 (all now `status: checked`, `checked_by: check-g1`)
- Entries corrected: 11
- Readings removed: 0. 0 whole readings removed. Parts of readings removed: 4.12–13 (Gandhi and Vivekananda wrongly placed in the 'aptitude not birth' camp), 4.4–6 ('aprākṛta' wording not in Rāmānuja's text).
- Entries rejected: 0

## Library notes for future checkers

- Śaṅkara has no commentary on 1.1–2.9. Library items under 'Śaṅkara' at those refs are Mahadeva Sastri's verse translations or editorial headings, not bhāṣya.
- OCR displacement is common: Śaṅkara's comment on a verse often stands under the previous ref (e.g. 4.11 under 4.10, 6.3 under 6.2, 6.37 under 6.36, 6.41 under 6.40), and footnotes can drift (the 2.52 note appears at 2.54). Rāmānuja sometimes comments on two verses under the first (6.13–14, 6.24–25).

## Changes (entry ref: what was wrong → what was done)

- **4.4–4.6**: Rāmānuja reading re-based on his comments at 4.5–6 (checked in Sanskrit): added his gloss of māyā as knowledge/resolve; removed "aprākṛta" wording not found there.
- **4.7–4.8**: added caution: Śaṅkara (verified) and Rāmānuja (Sanskrit 4.7) both gloss dharma as varṇa–āśrama order; not to be applied to users.
- **4.12–4.13**: contested reading wrongly listed Gandhi (who defended hereditary varṇa without hierarchy) and Vivekananda (mixed views) among those reading 4.13 as aptitude not birth — removed; kept Aurobindo and Radhakrishnan (reference added). Śaṅkara 4.12–13 and Rāmānuja 4.13 verified; trimmed.
- **4.36–4.37**: applies_to limits used Śaṅkara's prārabdha doctrine as if it were about social/legal consequences — corrected and separated.
- **5.14–5.15**: plain/applies_to presented prabhu simply as "the Lord" (God), but both Śaṅkara (verified: "the Self, the Lord of the body") and Rāmānuja (Sanskrit) read it as the self — ambiguity now stated; application's limits corrected.
- **6.5–6**: Rāmānuja's Viṣṇu Purāṇa citation is at 6.6 (reference made 6.5–6); Madhva reading completed from 6.6; added misreading against using Śaṅkara's 'enemy made by oneself' to blame victims; merged two applies_to items (trim from ~360 words).
- **6.32**: Rāmānuja's reason (asambandha-sāmya: selves equally unconnected with such events) was paraphrased as 'not related to another's body' — corrected.
- **6.41–45**: plain glossed śabda-brahman as 'Vedic ritual' (Śaṅkara's reading only); Rāmānuja (verified in Sanskrit, 6.44) takes it as prakṛti — plain made neutral, both readings in key_terms.
- **6.10–14**: minor: Rāmānuja reference corrected to 6.13–14 (his comment on 6.14 stands under 6.13).
- **6.24–26**: minor: Rāmānuja reference corrected to 6.24–25 (his two-kinds-of-desire comment stands under 6.24).
- **4.11**: trimmed Śaṅkara reading and context (was ~340 words).

All other entries were verified with no substantive change.
