# Review: knowledge/situations.part1.jsonl

Checker: check-sit1. All cited passages were re-read in the library's English conversation editions (Ganguli MB, Griffith Rām., Besant/Telang Gītā, Pope and Drew-Lazarus Kural, Müller/Paramananda Upaniṣads, Johnston YS, Dutt VP, Tagore Kabir, Thibaut BS). `check_locus.py --file` reports 0 missing loci. All `related_situations` ids resolve within the file, and all concept ids are in `concepts.jsonl` or `concepts.phase2.jsonl`. These are situation entries, so they carry no commentator readings. The verification work went into each locus `why`/`caution` and into the counsel fields.

## Summary counts

- Entries checked: 30. Entries corrected: 29. Rejected: 0. Commentator readings removed: 0 (there are none).
- Locus `why` texts corrected for factual errors: 12. Cautions added or strengthened: about 40. Locus removed: 1. Locus `use` downgraded from primary to supporting: 2.
- Counsel text edits (practical_wisdom or safety): 7.
- Length: every practical_wisdom block is 130 to 190 words. No entry needed trimming.

## Most serious errors (factual)

1. **Pūjanī, MB 12.139.** Four entries (betrayal, infidelity, anger-at-someone, and a practical_wisdom line in betrayal) said that Pūjanī *forgives* the king and leaves, calling this "a third way between revenge and naïve reconciliation: forgive, and keep your distance". In the text she **blinds the prince in revenge** (p2). Only the king speaks of forgiveness (p11). She herself says that animosity "can never die" (p8, p10). All of these were rewritten to say what the text says: she declines to stay because assurances cannot restore trust after injury. A caution now says that her revenge and her "enmity never dies" claim are not models, and that the king argues the opposite.
2. **Kural 509–510** (infidelity). The `why` said "once trust is wrongly given, doubting a friend wounds". The couplet says that trusting the untried and doubting the proved *both* bring sorrow. Fixed.
3. **MB 12.139.p12** (karma). The `why` said kin "seek justice". The text says they "avenge" their slain, and Pūjanī is justifying her own revenge. Fixed, and a caution added.
4. **MB 12.139.p10** (property). The `why` said enmity is "hard to put out". The text claims it is never extinguished until one party is consumed. Fixed, and the claim is now framed as a fable speaker's view.
5. **Rām. 2.64.** The boy was named "Śravaṇa", a later popular name that Vālmīki does not use. Fixed in guilt-after-a-death and guilt-cannot-forgive-self.
6. **Rām. 3.67.p1** (parent grief). Its context was not given. Lakṣmaṇa is consoling Rāma over Sītā's abduction, not a death. Context and a caution added.
7. **MB 12.174.p4.** It did not say that Senajit is grieving his son. Added.
8. **Rām. 2.105** (parent grief). "Honour the father by how one lives" was replaced with what Rāma actually says: turn to virtue and carry out the father's word. A caution was added for his line that the wise "should never weep".
9. **MB 12.108 caution** (parents). It cited Prahlāda as evidence "in the epic". Prahlāda's dissent is in the Viṣṇu Purāṇa. Corrected.
10. **Gītā 6.40** (why-good-people-suffer). The `why` said "not of earthly fortune", but the verse says "neither in this world nor the next". Reworded to give the verse's context (the yogī who falls short) and its scope.
11. **Yakṣa cautions on MB 3.311** (7 entries). They claimed that all "final four questions" are in the critical edition's appendix. This was standardised to the claim supported by INTERPRETATION_METHOD: some famous answers, including the "greatest wonder", are in the appendix, so cite them as Ganguli.
12. Minor precision fixes:
    - Tirukkural 501–510 is about choosing a king's minister. Context added.
    - Gītā 5.18 (pet): "share the same indwelling reality" became "the sage's equal vision".
    - Tirukkural 72 and YS 1.33 extensions are now labelled as application.
    - YS 2.9: dropped "and loss".
    - Kaṭha 1.3.14: noted that Müller's rendering differs.
    - Tirukkural 655: both translations given.
    - Kaṭha preyas/śreyas (loss-of-purpose practical_wisdom): it had been glossed as "if no one were watching". Fixed.
    - Gītā 18.24 (motives practical_wisdom): signs not in the text are now marked as practical signs.

## Safety changes

- **Suicide-adjacent narratives.**
  - Hanumān, Rām. 5.13 (exams, business): he explicitly plans self-immolation and fasting to death. Moved from primary to supporting in exams, and the caution now says never to retell those details.
  - Vidulā, MB 5.133 (business): she taunts her son as a "eunuch" and prefers death to a dependent life. Moved to supporting, with a caution never to use her with anyone who may be suicidal.
  - Duryodhana's suicide threats, MB 2.46 (jealousy): caution added.
  - Gītā 3.35's "better death in one's own duty" (loss of purpose): caution added.
  - Yudhiṣṭhira's resolve to die, MB 12.28.p1 (suicide bereavement): caution added.
  - Kaṭha 1.2.18–19 and Gītā 2.20 (fear of death): caution added.
- **Removed Kabir 74 from loneliness.** It tells the reader "You are alone, you have no companion: you will suffer the consequences of your own deeds". That is too likely to be quoted at an isolated person, and it carries a karmic sting.
- **Endurance and obedience.**
  - MB 3.29 (betrayal, anger): Yudhiṣṭhira says "forgive under every injury". Caution added never to use this to counsel enduring abuse.
  - Kural 151–160 (in-laws): caution now excludes dowry harassment, violence and control.
  - Rām. 2.101.p3 (in-laws): Rāma's "sacred laws" line on wives and sons obeying. Caution added.
  - Prahlāda, VP 1.19.p2: his father tries to kill him. Safety-first caution added in both entries that cite it.
  - Cirakārin, MB 12.266: the command he weighs is matricide. Caution added in both entries.
  - The fowler, MB 3.213: he does what pleases his parents "even though not strictly justifiable". Caution added.
- **Karma-blame.**
  - MB 12.153: the vulture's previous-life talk. Caution added.
  - MB 13.6 (business, karma): Brahmā says "pain results from evil deeds". Caution added.
  - MB 12.32.p4: expiation is framed as living repair, not costly rites.
- **Caste and gender.**
  - Ganguli's footnote 451 at MB 12.153 retells the Śambūka episode. Do-not-cite caution added in the three entries that use 12.153.
  - MB 3.31: Yudhiṣṭhira's line likening doubters to Śūdras. Caution added in three entries.
  - Kural 793: "descent/birth" must not become a caste test.
  - Kural 614: demeaning simile.
  - Kabir 71: sectarian lines.
  - Kural 829–830: counsel to feign friendship.
  - Kural 166–168: threats against the envious.
  - Gītā 5.18 against caste objections is now labelled as an application.
- **guilt-after-a-death safety line.** It offered a Vyāsa quotation as "the tradition's own answer" to suicidal thinking. Rewritten so that the response asks directly, gives crisis resources and encourages contacting someone now, with scripture coming only after safety.

## Entry-by-entry notes

| Entry | Changes |
|---|---|
| betrayal-by-trusted-friend | 12.139 why and caution rewritten (Pūjanī's revenge). 3.29 abuse caution added. Kural 501–510 context added. Kural 821–830 caution extended. Pūjanī line in practical_wisdom fixed. |
| partner-infidelity | 12.139 why and caution rewritten. Kural 509–510 why corrected. |
| family-property-dispute | 12.139.p10 why corrected and caution added. Practical_wisdom on the epic war now says the epic counts it a catastrophe. |
| grief-loss-of-parent | 2.105 why and caution. 3.67.p1 context and caution. 11.2 caution. 12.174.p4 context. |
| grief-loss-of-child | 12.153 caution extended (vulture's karma talk, Śambūka footnote). |
| grief-loss-of-spouse | 3.311 why made precise (two Yakṣa answers, husband's frame). Kural 621 caution. |
| grief-loss-of-pet | Gītā 5.18 and Kural 72 why made precise or labelled as application. |
| grief-sudden-death | Yakṣa caution standardised. |
| bereavement-by-suicide | Īśa 3 caution strengthened. 12.28.p1 caution added. 12.153 labelled as application, with a caution added. |
| guilt-after-a-death | 2.64 naming fixed. Kural 655 why made precise. 12.32.p4 caution added. Safety line rewritten. |
| fear-of-losing-loved-one | YS 2.9 why trimmed to the text. 2.105 labelled as application. 3.294.p5 fast caution. |
| loss-of-purpose | Gītā 3.35 death-line caution. Kaṭha 1.3.14 translation note. Yakṣa caution. Practical_wisdom preyas/śreyas gloss fixed. |
| ambition-vs-contentment | Kural 614 caution. Yakṣa caution. |
| desire-for-success-doubting-motives | 3.31 Śūdra caution. Practical_wisdom 18.24 reworded. |
| failure-in-exams | Rām. 5.13 moved to supporting; why and caution rewritten. |
| failure-in-business-or-career | 5.133 moved to supporting; caution strengthened. 5.13 caution. 13.6 caution. |
| guilt-cannot-forgive-self | 2.64 naming fixed. 12.32.p4 caution. |
| anger-at-someone-who-wronged-me | 12.139 why ("forgive and keep distance") corrected; caution added. 3.29 abuse caution. Yakṣa caution. |
| anger-at-god | 3.31 Śūdra caution. |
| jealousy-and-comparison | 2.46 suicide-threat caution. Kural 166–168 caution. |
| loneliness | Kabir 71 caution. Kabir 74 removed (10 loci remain). Yakṣa caution. |
| parents-expectations-vs-own-path | 12.266 caution. 12.108 caution corrected (Prahlāda is Purāṇic). VP 1.19.p2 caution. Cirakārin practical_wisdom line reworded. |
| marriage-choice-against-family-wishes | Kural 793 caste caution. Gītā 5.18 caution. VP 1.19.p2 and 12.266 cautions. |
| caring-for-aged-parents | 3.213 caution. YS 1.33 labelled as application. |
| conflict-with-in-laws | Kural 151–160 caution strengthened. Rām. 2.101.p3 caution strengthened. |
| faith-and-doubt | Yakṣa caution standardised. |
| why-good-people-suffer | Gītā 6.40 why corrected. 3.31 Śūdra caution. |
| karma-and-undeserved-suffering | 12.139.p12 why corrected; caution added. 13.6 caution. |
| fear-of-death | Kaṭha 1.2.18 and Gītā 2.20 cautions. Yakṣa caution. |
| money-and-ethics-at-work | No changes needed. Tulādhāra's "scales even toward all", the fowler and Kural 656 were all verified. |

## Verified and left unchanged (selected)

- Prahlāda's forgiveness rules quoted by Draupadī (3.28.p3) and "each according to its time" (3.28.p4).
- Vidura: "forgiveness is a virtue of the weak, and an ornament of the strong" (5.33.p5) and "six are always miserable" (5.33.p5).
- Sāvitrī: "with a life short or long… Twice I shall not select", with Nārada's approval (3.292.p2), and "in seeming smiles although her heart was racked" (3.294.p5).
- Śiva "with eyes bathed in tears of compassion" (12.153.p12).
- Gautamī (13.1.p10, p30).
- Vyāsa: "he that is alive can perform them" (12.32.p4) and "forced by the faults of others… thou repentest" (12.33.p3).
- "Death snatches… while plucking flowers" (12.175.p7).
- Aśma: the logs on the ocean and "somebody without sinning suffers" (12.28.p4).
- Duryodhana: "although it behoveth me not to be jealous" (2.46.p3).
- Jājali (12.261.p4) and Vodhya's teachers (12.178).
- Brahmā's seed and field (13.6.p3).
- Brahma Sūtra 2.1.34 in Thibaut-Rāmānuja.
- Naciketas' first boon (Kaṭha 1.1.10).
- Kena 2.3 (Paramananda).
- All Gītā verse paraphrases, checked against Besant.
