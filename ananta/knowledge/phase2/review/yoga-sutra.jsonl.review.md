# Review: knowledge/loci/yoga-sutra.jsonl

Checker: check-ysbs. Every entry was re-read against Johnston's sūtra translation and commentary (`yoga-sutra.en.johnston`, `yoga-sutra.cm.en.johnston`), the DCS Sanskrit sūtras and Vyāsa's Yogabhāṣya (`yoga-sutra-vyasa-bhashya.sa.dcs`, read in full for each cited sūtra, not only the cited segment). All loci and related refs resolve (`check_locus.py --file`: missing 0).

## Summary

| | count |
|---|---|
| Entries checked | 38 |
| Entries corrected (content) | 12 |
| Entries with only concept-id fixes | 5 |
| Commentator readings removed | 0 |
| Entries rejected | 0 |

All 38 are now `status: checked`, `checked_by: check-ysbs`. Every reading marked `verified_in_library: true` is supported by the library text at the cited ref; all Johnston readings carry `school: "theosophical"`.

Library notes confirmed: the library's Vyāsa covers only 1.1–1.40, Book II, 3.1, 3.35–3.49, 4.1–4.19 and "4.30". The DCS Sanskrit sūtra text omits *na caikacittatantraṃ…* (Johnston 4.16), so DCS Book IV numbering runs one behind Johnston/standard numbering from 4.16 on. The library's Vyāsa "4.30" is his comment on sūtra 4.31 (standard).

## Changes

- **1.1–1.4**: `plain` skipped 1.1, so it now mentions it. Context shortened to keep the entry within length.
- **1.12–1.14, R0 (Vyāsa 1.12)**: **Error.** The reading said "the rest of his comment is not in the library excerpt", but the whole comment is at 1.12-1.1. The reading now gives it in full: the mind flows toward good (discernment) and toward evil (saṃsāra); dispassion dams one stream and practice opens the other. The application no longer stretches Vyāsa's river image.
- **1.15–1.16, R0**: Vyāsa's "heard-of" objects are heaven, *videha* and *prakṛtilaya*. The draft's "subtle states" was too vague. "Empty of grasping and rejecting" is now rendered "with nothing to take up or reject" (*heyopādeyaśūnyā*). The note on Vyāsa's "women" example was not really a misreading, so it moved to `cautions` and was reworded.
- **1.23–1.29**: The context called theism here "brief and optional". Devotion to Īśvara also appears in 2.1, 2.32 and 2.45, so the context and the application now say so. Trimmed for length (from 257 words).
- **2.1–2.2, caution**: "condemned by Vyāsa's own limit" overstated what Vyāsa says. He says tapas should not disturb the mind's clarity, and the caution now says that.
- **2.3–2.5, R1**: **Conflation.** The reading put "burnt seeds no longer sprout" under thinning. In Vyāsa 2.4 the burnt-seed state is separate, belonging to one with discriminative knowledge (2.4-1.5). Corrected.
- **2.6–2.8, misreading**: Reworded as an actual misreading ("all aversion is an affliction").
- **2.29–2.31**: In Vyāsa, *jāti* here means the kind of being (the fisherman's "fish only"), so `plain` no longer says "class". Vyāsa says the great vow allows no exception, not even the warrior's. The misreading on self-protection is therefore reframed so that it no longer claims Vyāsa permits self-defence. The brahmacarya misreading now gives Vyāsa's definition (restraint of the sexual organ) and is not framed as Vyāsa endorsing married sexuality. Trimmed.
- **2.32**: `plain` quotes Johnston's "perfect obedience to the Master" but the entry had no caution about it. Added a §7 caution against surrender to a human teacher.
- **2.40–2.45**: `plain` softened *svāṅga-jugupsā* to "distance". It now says "disgust (jugupsā)", which the existing caution already addresses. The contentment limit now names abuse.
- **3.9–3.12**: The application ("someone shaken by sudden bad news") rested on Johnston's aside that the spirit "perceives the lesson of the event". That is risky with the bereaved and is not what the sūtras are about. It is replaced with an application about calm built through accumulated practice, with a medical/psychological limit. The caution now names Johnston's "lesson" language explicitly.
- **4.29–4.34**: R0 now states that the library ref 4.30 is Vyāsa on sūtra 4.31. R1 (Johnston's "no discrepancy" between Yoga and Vedānta) is labelled as Johnston's own harmonising view, to fit the entry's dualism misreading. R2 said "the remedy is humility"; Johnston names self-sacrifice, obedience (to God's will) and humility, and the reading now does too.
- **Concept ids**: `siddhi` (2.35, 3.37, 3.50, 4.1) and `pratipaksha-bhavana` (2.33) are not in `knowledge/concepts.jsonl` and were removed. If wanted, the author should add them to concepts.jsonl and restore them.

Entries checked with no substantive change: 1.5, 1.20, 1.30, 1.33, 1.34, 1.47, 2.9, 2.10, 2.12, 2.15, 2.16, 2.18, 2.26, 2.46, 2.49, 2.54, 3.1, 4.7, 4.10, 4.15, 4.27. Some of these had minor rewording only.

Length: entries are now at most 250 words across all fields. Previously the maximum was 257.
