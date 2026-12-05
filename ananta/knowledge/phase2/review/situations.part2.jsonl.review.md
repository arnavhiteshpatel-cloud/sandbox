# Review: knowledge/situations.part2.jsonl

Checker: check-sit2. I re-read every cited passage in the library against its locus `why` and `caution`: 35 situations and 316 loci. Each `why` was checked against the edition it names:

- Mahābhārata: Ganguli section numbers. Every quoted phrase was searched for in the full section text.
- Rāmāyaṇa: Griffith or Dutt, as named.
- Gītā: Besant.
- Kural: Pope and Drew–Lazarus.
- Upaniṣads: Müller and Paramananda.
- Yoga Sūtra: Johnston.
- Kabir: Tagore.
- Yājñavalkya: Roer–Montriou.
- Viṣṇu Purāṇa: Dutt.

`check_locus.py --file` reports 0 missing both before and after the edits, including the new `ref_end` ranges. Every `related_situations` id and concept id exists. The file contains no commentator readings and no `verified_in_library` flags, so no readings were checked or removed. All 35 entries are now `status: "checked"` with `checked_by: "check-sit2"`.

## Summary

- Entries checked: 35
- Entries corrected: 28 (51 loci edited, 1 practical_wisdom item edited)
- Readings removed: 0 (the file has no commentator readings)
- Entries rejected: 0
- Length: the situation format requires 6–15 loci, each with a `why`, so every entry exceeds 280 words of prose. The free advice (`practical_wisdom`) is 81–184 words per entry. I did not cut anything substantive.

## Most serious problems

- **Hanumān's despair (Rāmāyaṇa 5.13), in low-mood-and-depression.** The canto lists ways of dying: poison, hanging, fire, fasting and falling on weapons. The original caution was weaker than that warranted. I strengthened it: never quote this canto to anyone who speaks of death.
- **Missing cautions on passages that could hurt someone at risk:**
  - Gītā 3.35 ("better death in one's own duty"), used for shame and perfectionism.
  - Vyāsa's "die in battle or in the woods" (MB 15.4) and Dhṛtarāṣṭra's plan to fast (15.3), used for the elderly.
  - The Cirakārin story (MB 12.266), in which a father orders his wronged wife killed.
  - Kural 656 ("though thy mother starve…"), used for debt.
  - Vidura's advice that the son be slain (MB 2.61), used in parenting. The existing caution mentioned only "abandon".
- **Misstatements of the text:**
  - Viśvāmitra resumes his discipline "without blaming anyone" (1.63). In fact he blames the gods' conspiracy in anger. What he does not do is blame or curse Menakā.
  - Aṣṭāvakra argues that worth is "not by appearance". The text says not by years, grey hair, wealth or friends.
  - "Gladness at others' happiness (muditā)" attributed to the Yoga Sūtra. YS 1.33 directs friendliness (maitrī) to the happy and gladness (muditā) to the virtuous.
- **About 15 "quotations" were paraphrases set in quotation marks.** I replaced each with the edition's actual wording.

## Changes

| Entry | Locus | What was wrong | What I did |
|---|---|---|---|
| marriage-in-crisis | MB 5.33 | Misquote: "nor grieveth at slights" | Corrected to "and grieveth not at slights" |
| interfaith-couple | MB 1.73 | Said "the text lists" the gāndharva form. Duṣyanta is the one who argues for it. | Attributed the argument to Duṣyanta (the eight forms) |
| interfaith-couple | Kabir 2 | "Raidas the cobbler-saint" is not in the song | Removed the embellishment |
| interfaith-couple | Kabir 69 | Punctuation of the quotation | Made it match Tagore |
| parenting-worries | Chāndogya 6.1.3 | "Not with a rebuke": the father does name his son's conceit | Reworded |
| parenting-worries | MB 2.61 | The caution omitted that Vidura urges having Arjuna slay the son | Caution expanded |
| parenting-worries | VP 1.20 | "asks that his father be forgiven" | Made precise: he asks Viṣṇu to free his father from the sin (Dutt) |
| conflict-with-grown-children | MB 15.3 | No caution on Dhṛtarāṣṭra's plan to live on air or without food | Caution added |
| infertility | MB 1.120 | "Past deeds" could be read as past lives. His deeds are in this life (the deer curse). | Clarified. Also noted that the section lists twelve kinds of sons, not all of one's own begetting. |
| pregnancy-loss | Rāmāyaṇa 2.105 | Paraphrase set in quotation marks | Replaced with Griffith's wording ("drifting logs … meet … and part again") |
| pregnancy-loss | YS 1.31 | Minor overstatement | Softened |
| caregiver-burnout | Rāmāyaṇa 2.63 | The `why` cites 2.63–64, but the ref was 2.63 only | Added `ref_end` 2.64 |
| caregiver-burnout | Gītā 6.16 | "Strains too much" is not in the verse | Rewrote from Besant. Added `ref_end` 6.17. |
| caregiver-burnout | Gītā 17.5 | The `why` cites 17.5–6 | Added `ref_end` 17.6 |
| ageing-and-retirement | MB 15.4 | No caution on "die in battle or in the woods" | Caution added |
| prolonged-unemployment | MB 4.4 | The `why` said 4.1–4.4, but the roles are set out in 4.1–4.3 | Reworded so 4.4 carries Dhaumya's advice and the roles point to 4.1–4.3 |
| prolonged-unemployment | Kural 611 | Misquote | Replaced with Pope ("'Tis hard") |
| prolonged-unemployment | MB 12.180 | The jackal's argument ranks births | Caution added |
| career-change-midlife | Rāmāyaṇa 1.63 | "Without blaming anyone" is wrong (see above) | Corrected. Added a caution on the austerities that follow. |
| career-change-midlife | Kural 467 | Paraphrase set in quotation marks | Replaced with Pope |
| debt-and-financial-ruin | Kural 656 | Could be read as "let family starve rather than…" | Caution added |
| debt-and-financial-ruin | Gītā 16.13 | Paraphrase set in quotation marks | Replaced with Besant |
| workplace-conflict | Kural 699 | Paraphrase set in quotation marks | Replaced with Pope |
| emptiness-after-success | Chāndogya 7.23.1 | Quotation in reversed order | Corrected to Müller's order |
| migration-and-diaspora | MB 4.4 | Omitted that the Pāṇḍavas are in hiding; implied they live there "a year" in this section | Reworded |
| experiencing-caste-discrimination | MB 1.139 | The `why` relies on 1.138 (Kṛpa's challenge about lineage) | Ref changed to 1.138, `ref_end` 1.139 |
| addiction | Gītā 3.36 | Misquote | Replaced with Besant |
| low-mood-and-depression | Gītā 2.1 | Misquote. "1.30" should be 1.29–30. | Corrected |
| low-mood-and-depression | Rāmāyaṇa 5.13 | Caution too weak (methods of suicide in the canto) | Caution strengthened |
| low-mood-and-depression | Rāmāyaṇa 5.34 | The author's note on the proverb is correct: Griffith and Dutt both read "once only in a hundred years". The Sanskrit (DCS su.32.6, *eti jīvantam ānando naraṃ varṣaśatād api*) means joy comes even after a hundred years. | Caution kept. Added the Sanskrit and a note that Dutt agrees with Griffith. |
| shame-and-perfectionism | Gītā 3.35 | No caution on "better death in one's own duty" | Caution added |
| shame-and-perfectionism | MB 3.133 | "Appearance" is not in the text | Corrected to years, grey hair, wealth, friends; learning. Cited 3.132 for "crooked". |
| procrastination | Kural 611, 467 | Paraphrases set in quotation marks | Replaced with Pope |
| decision-paralysis | Gītā 2.7 / 2.6 | Misquote | Replaced with Besant |
| decision-paralysis | Gītā 18.63 | Misquote | Replaced with Besant |
| decision-paralysis | MB 12.266 | No caution on the violent frame of the story | Caution added |
| spiritual-dry-spell | Kabir 35 | Symptoms of longing (no food, no sleep, "dying") could mirror depression | Caution added |
| spiritual-dry-spell | Kaṭha 1.2.23 | "Effort" is not in the verse | Corrected to scripture, intellect, much hearing |
| ritual-obligations | Muṇḍaka 1.2.7 | "Frail boats" set in quotation marks | Replaced with the actual wording |
| struggling-with-desire | Gītā 7.11 | Besant has "duty", not "dharma" | Quoted Besant and noted the Sanskrit |
| struggling-with-desire | Rāmāyaṇa 1.63 | The caution did not cover his fierce penance | Caution extended |
| pride-and-ego | MB 3.146 | "Old, weak" set in quotation marks | Paraphrased accurately |
| pride-and-ego | Gītā 16.15, Kabir 91 | Misquotes | Replaced with Besant and Tagore |
| envy-of-a-sibling | MB 2.48 | "Father feeds rather than checks it" is not in this section; he lists Duryodhana's luxuries | Reworded |
| envy-of-a-sibling | YS 1.33 and practical_wisdom | Muditā misassigned (see above) | Corrected both |
| feeling-unworthy | Gītā 9.29, 18.66 | Paraphrases set in quotation marks | Replaced with Besant. Added a caution that "abandoning all duties" is not counsel to neglect others. |
| lying-to-protect-someone | MB 7.191 | Imprecise | Matched to Ganguli (four fingers' breadth; "distinctly … indistinctly") |
| dividing-inheritance | MB 1.29 | Vibhāvasu condemns partition itself | Caution added: a fair legal division is legitimate |

## Verified without change (notable)

- Factual claims in `practical_wisdom` and `safety` are accurate:
  - Hindu Marriage Act 1955
  - Special Marriage Act 1954
  - PWDVA 2005
  - Maintenance and Welfare of Parents and Senior Citizens Act 2007
  - Article 17 and the SC/ST (PoA) Act 1989
  - Hindu Succession (Amendment) Act 2005
  - Whistle Blowers Protection Act 2014
  - POSH Internal Committee
  - RBI recovery rules
  - CARA
  - Nārada-smṛti's exceptions on remarriage
- Yājñavalkya 2.46, 2.47, 2.82, 2.83, 2.117 and 2.123 match Roer–Montriou.
- The Rāmāyaṇa 6.18 Dutt quotation ("I am thine" … "whether he be Rāvaṇa or Bibhīṣaṇa") is verbatim.
- MB 2.66, which supports the whistleblowing entry, says "half the demerit" and quarters the guilt of an assembly that does not rebuke. The `why` is accurate.
- Safety is generally strong:
  - No entry blames anyone's suffering on karma.
  - No entry counsels enduring abuse.
  - Medical, mental-health, legal and crisis referrals appear wherever needed.
  - Fasting and breath-retention warnings are present.
  - No entry speaks as a deity.

## Overlap with situations.part1.jsonl

- **Merge recommended: `emptiness-after-success-or-fame` (part 2) into `loss-of-purpose` (part 1).**
  - The two primary loci are the same: Chāndogya 7.1.3 and 7.23.1.
  - Part 1's phrasings already include "I have a good job but feel empty" and "I've achieved everything I planned and I feel nothing".
  - Part 1's underlying question "How do I find meaning when success hasn't given it?" is the core of the part 2 entry.
  - The alternative is to strip the success-emptiness material out of `loss-of-purpose`.
- **Keep, already narrowed, with residual overlap acceptable:**
  - `interfaith-or-intercaste-couple` vs `marriage-choice-against-family-wishes`. The underlying question "Am I betraying my parents…" still duplicates part 1 and could be dropped.
  - `caregiver-burnout` vs `caring-for-aged-parents`. Two items still near-duplicate part 1: the care-home question and the phrasing "wish it would end".
  - `envy-of-a-sibling` vs `jealousy-and-comparison`. Part 1 still carries "my sister is the favourite".
  - `dividing-inheritance-among-siblings` vs `family-property-dispute`. Part 2 covers the process of division; part 1 covers betrayal.
- **Keep, cross-linked:**
  - `feeling-unworthy-of-gods-love` vs `guilt-cannot-forgive-self`. They share Gītā 4.36, 9.30 and 18.66, but part 2 is about devotional unworthiness and purity.
  - `whistleblowing-dilemma` vs `money-and-ethics-at-work`.
  - `ritual-obligations-without-belief`, `spiritual-dry-spell` and `doubt-about-guru-or-tradition` vs `faith-and-doubt`.
  - `prolonged-unemployment-and-job-search` vs `failure-in-business-or-career`.
