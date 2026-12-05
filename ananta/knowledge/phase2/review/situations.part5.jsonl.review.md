# Review: knowledge/situations.part5.jsonl

Checker: check-sit5. Author: situations-5. Seven safety-critical situations.

## Method

- **Passages read.** All 76 loci were re-read in full in the library's English editions:
  - Ganguli (Mahābhārata), Griffith and Dutt (Rāmāyaṇa), Dutt (Viṣṇu Purāṇa);
  - Besant and Śaṅkara/Mahadeva Sastri (Gītā), Müller and Paramananda (Upaniṣads);
  - Johnston (Yoga Sūtra, with commentary), Drew-Lazarus and Pope (Kuṟaḷ), Tagore (Kabīr), Roer-Montriou (Yājñavalkya, with Mitākṣarā notes).
  - Every quoted phrase was checked against the edition text. Long Mahābhārata sections were searched in full.
- **Loci.** `check_locus.py --file` reports 0 missing, before and after the edits.
- **Ids.** All `related_situations` ids resolve across parts 1–6, and all concept ids exist.
- **Commentator readings.** The entries contain none.
- **Manusmṛti claims.** `manusmriti.en.buhler` is **not in library.db**: the only Manu edition there is `manusmriti.sa.dcs`. The claims were checked against Bühler's text in `/home/user/ananta-data/corpus/manusmriti.en.buhler.jsonl.gz`, read only. That file is the built corpus for the edition, not yet ingested. Verses read: 3.52, 3.55–58, 4.176, 5.147–148, 5.154–155, 8.416, 9.2–4, 9.88–92, 9.94, 9.194–195, 9.199–200.
- **Legal and helpline facts** were checked as real and current. No new verse numbers were invented.
  - Laws: PWDVA 2005 (protection, residence and monetary orders; economic abuse; strīdhana), the cruelty offence, Prohibition of Child Marriage Act 2006 (18/21; voidable; Child Marriage Prohibition Officer), Maintenance and Welfare of Parents and Senior Citizens Act 2007 (Tribunal; s.23 void transfer; abandonment offence), Hindu Succession Act 2005 amendment, DLSA legal aid.
  - Helplines: 112, Women Helpline 181, Childline 1098, Elderline 14567, Tele-MANAS 14416.

## Summary counts

- **Situations checked: 7.** Corrected: 7. Rejected: 0.
- **Loci.**
  - Removed: 3 (Kuṟaḷ 261, Yoga Sūtra 2.1, Rāmāyaṇa 1.34).
  - `why` rewritten: 17.
  - Cautions added or revised: 20.
- **Commentator readings removed:** 0 (none present).
- **Manusmṛti claims.**
  - Corrected: 3 (9.89–90 in forced marriage; 9.3 wording in scripture-misuse; the "Sanskrit only" claim in strīdhana).
  - Confirmed as accurate: 2 (3.52, 8.416).
- **Counsel fields rewritten:** 7 practical_wisdom blocks, 2 pitfall lists and 3 safety lists.
- **Status.** All entries are now `checked_by: check-sit5, status: checked`.

## Most serious errors

1. **Self-harm entry: two loci could feed self-punishment. Both were removed.**
   - **Kuṟaḷ 261.** The `why` said tapas is "to bear the pain that comes to one". Both library translations actually say the *penitential* pains the discipline brings on oneself (Pope: "To bear due penitential pains"; Drew-Lazarus: "the sufferings which it brings on himself"). For someone who self-harms, that reads as an endorsement. The practical_wisdom clause citing it was also removed. A pitfall now warns against the whole Kuṟaḷ chapter on penance (261–270, incl. 267).
   - **Yoga Sūtra 2.1.** Johnston glosses tapas as "the fire which purifies … the burning away of all known impurities". That is a dangerous image for a person who burns their skin or feels "dirty", and the sūtra also asks for "complete obedience to the Master".
2. **Forced marriage: an obedience story cited as support. Removed.**
   - **Rāmāyaṇa 1.34 (Kuśanābha's daughters).** The daughters refuse the Wind-god *because* "our honoured sire our lord we deem … they to whom his high decree may give us shall our husbands be" and "No women uncontrolled and free … No self-dependent life we live".
   - Their father then praises their endurance: "Patience, when men their anger vent, is woman's praise and ornament".
   - The locus could not be made safe for a girl resisting a forced marriage.
3. **Violence in marriage: false blanket claim.** The practical_wisdom said "No text in this library obliges anyone to stay where they are being harmed". That is untrue: MB 13.46, cited in the same entry, says serving the husband is a woman's "only duty", and Manu 5.154 says a husband "destitute of virtue" must be "worshipped as a god". The line was rewritten to admit that such texts exist, and then to give the epic's own limits on forbearance (MB 3.28, 3.33).
4. **Manusmṛti claims corrected against Bühler.**
   - **9.89–90 (forced marriage).** The draft said 9.89–90 "assumes a girl is married near puberty".
     - Actually 9.89 says a daughter should rather stay in her father's house until death than be given to a man "destitute of good qualities". 9.90–91 let her choose a husband after waiting three years.
     - The early-marriage verses are 9.88 and 9.94 (a man of thirty with a girl of twelve). The text now cites 9.94 for early marriage, 9.89 and 9.90–91 for what they say, and MB 13.44's "thirty/ten".
   - **9.3.** "Not fit" was changed to Bühler's "never fit for independence". The counter-voice 3.56 was added.
   - **"Sanskrit only in this library"** was removed. Bühler's translation exists in the corpus, although it is not yet in library.db.
   - **Strīdhana.** Manu 9.194 (the "sixfold property of a woman") was added beside 3.52 and 8.416, both of which are accurate.
5. **Misquotation and wrong context.**
   - **Viṣṇu Purāṇa 6.5.** The caution quoted the embryo "bound … by its former works", which is not in Dutt's text. The quote was removed.
   - **VP 6.5 in the elder entry.** The draft said the text classes contempt toward the old as ādhibhautika and "not as a just reward". The text says neither; it was reworded.
   - **Chāndogya 3.14.1.** "So will he be" was cut before "when he has departed this life". The quotation now runs in full.
   - **MB 15.3.** The draft said the old king "hides it" and that Yudhiṣṭhira "is told". In the text Dhṛtarāṣṭra hides his *fasting*, the household "knew it not", and his answer is a fasting vow and retreat to the forest "on air alone". The `why` was rewritten. The caution now forbids presenting fasting or withdrawal as the response to mistreatment.
   - **MB 3.33.** The caution said Bhīma urges war "after the exile". He urges breaking the pledge and fighting now. Corrected.
   - **MB 3.292.** The father sends Sāvitrī out in 3.291. He accepts her choice on Nārada's advice.
6. **Missing cautions on double-edged passages.**
   - **MB 3.28** also says to forgive a benefactor's grave wrong and to forgive "from fear of the people". These lines could be turned on a victim whose abuser is the provider, or used to protect the family name.
   - **MB 12.109** also says deceitful men "should be slain".
   - **MB 4.16.** Yudhiṣṭhira's "wives of heroes bear affliction" must never be quoted as advice.
   - **MB 12.108** demands obedience to the preceptor as well as to parents.
   - **YS 2.33.** Johnston's "the great Law" teaches us through our losses must not be presented as a reason for childhood abuse.
   - **Gītā 6.5–6.** The self-protection reading is labelled as an application; Śaṅkara reads it as rising out of saṃsāra.
   - **Kuṟaḷ 57.** The caution now says never to use the couplet to question anyone's fidelity.
   - **Gītā 17.14–19.** Tapas is not to be offered as a way to manage self-harm urges. This is stated in the locus, the practical_wisdom and the pitfalls.
7. **Prāyaścitta.** The self-harm practical_wisdom called amends "the classical answer to wrongdoing … never to injure your own body". This is false of classical prāyaścitta, which includes fasts and harsh penances. The word "classical" was removed. A pitfall now names prāyaścitta penances, vrata, japa and tapas as never to be offered as a way to handle urges or to atone.

## Other changes, by entry

| Entry | Changes |
|---|---|
| violence-in-marriage | 4.16 `why` given the text's own words; cautions on 3.28, 3.33, 12.109, VP 6.5, Gītā 6.5, Kuṟaḷ 57; practical_wisdom rewritten (see 3); 181 added to safety; pitfalls tightened |
| growing-up-in-a-violent-or-troubled-home | YS 2.33 `why` and caution; ChU 3.14.1; Gītā 6.5 labelled as application; 12.108 caution; Childline 1098 added for children still in the home; "siblings" line dropped for length |
| elder-mistreated-by-own-children | MB 15.3 and VP 6.5 rewritten; Yājñ. 2.123 caution notes the Mitākṣarā's half-share rule; Elderline 14567 added; "as Dhṛtarāṣṭra did" corrected |
| self-harm-and-punishing-the-body | 2 loci removed; Gītā 17.5 adds "unenjoined by the Scriptures"; 17.14 now includes worship and quotes the speech definition; Kaṭha 1.3.3 marked as application; Kabīr 65 caution; urge-coping list reduced to non-injurious steps ("hold ice" and "tear paper" dropped); no method detail anywhere; crisis line Tele-MANAS 14416 and 112 retained |
| forced-or-early-marriage | Rām. 1.34 removed; 13.44 `why` adds "not unwilling" and the engagement context; 13.45 adds the condemnation of forcible union; Kuṟaḷ 391–400 caution (Pope 392 "all on earth that live"); Manu corrected; legal paragraph kept |
| a-womans-own-earnings-and-property | Draupadī 2.66.p5 `why` quotes her actual question; Īśā 1 caution; Yājñ. 2.143 adds supersession gifts; Manu corrected and 9.194 added; HSA scope limited to Hindus, Sikhs, Jains and Buddhists; practical_wisdom merged |
| scripture-used-to-control-or-misquoted | Manu 9.3 quotation corrected and Manu 3.56 counter-voice added; loci unchanged after checking (12.109, Kuṟaḷ 423, Gītā 18.63, 2.42–46, 16.23–24, 3.311.p2, Yājñ. 1.7, 2.66.p20–21, 12.321, 13.46, 4.34 all read and supported) |

## Length

- **Counsel prose** (practical_wisdom, questions, pitfalls and safety) went from 525–677 words per entry to 484–575. Practical_wisdom alone is now 272–370 words.
- **Why it is still above ~280.** These entries carry safety plans, legal remedies and helplines that a person in danger needs. The Manu corrections also needed more words, not fewer, to stay accurate. The remaining length is deliberate. Nothing substantive was cut beyond the items noted above.
