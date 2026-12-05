# Review: knowledge/situations.part6.jsonl

Checker: check-sit6. Drafted by situations-6.

## Method

- All 62 distinct cited passages were re-read in full in the library's English conversation editions with `check_locus.py --full`: Ganguli (MB), Griffith and Dutt (Rām.), Dutt (VP), Besant and Śaṅkara/Mahadeva Sastri (Gītā), Müller and Paramananda (Īśā), Johnston (YS), Drew-Lazarus and Pope (Kural), Tagore (Kabir), Roer–Montriou (Yājñavalkya). For long Mahābhārata sections, each quoted phrase was found in the text and read in context. MB 8.70 and 13.168 were also read to check claims about what comes next.
- `check_locus.py --file` reports 0 missing loci, before and after the edits. All concept ids and `related_situations` ids resolve.
- The entries carry no `readings` blocks. Two Śaṅkara claims inside `why` lines were checked against his commentary: one was corrected (8.5) and one was confirmed (6.16, his Śatapatha quotation).
- Legal facts were checked: Common Cause v. Union of India (2018) and its 2023 modification on withdrawing life support and on living wills; and the Indian routes for negligence claims.
- Counsel prose (practical_wisdom, questions, pitfalls and safety) was cut from 411–615 words per entry to 305–352. Every medical, legal and crisis pointer was kept.

## Summary counts

- Situations checked: 7. Corrected: 7. Rejected: 0.
- Commentator readings removed: 0 (none present).
- Loci removed: 2 (MB 10.10 and MB 13.1).
- `why` rewritten: 27. Cautions added: 6. Cautions strengthened or revised: 10.
- All entries now have `checked_by: check-sit6` and `status: checked`.

## Changes by entry

### end-of-life-decisions-for-a-loved-one

- **MB 13.167.** "Blesses his family" was changed to "counsels and embraces his kin". A caution was added: in the same section Bhīṣma tells Dhṛtarāṣṭra "That which was pre-ordained has happened", and that line must not be used to tell a family the death was meant to be.
- **Gītā 8.5–8.7.** The draft said "Śaṅkara heads 8.5 'Constant meditation…'". That heading is the editor's (Mahadeva Sastri's), not Śaṅkara's. The line now uses Śaṅkara's actual gloss of 8.6, "dwelt upon = constantly meditated". The caution now also notes that Śaṅkara says the final thought shapes the next birth, so the verse must not be used to frighten anyone.
- **Īśā 17.** The quotation had silently dropped "Remember thy deeds!". The full line is restored. The note that it is a deathbed prayer is now attributed correctly: Müller says it is "supposed to be uttered" at death, and Paramananda says it is "often chanted". A caution was added: it is the dying person's own prayer, "remember thy deeds" is not a call to review their faults, and the verse should be offered, not imposed.
- **Gītā 18.14–15** (also in the relief and preventable-death entries). The drafts glossed daiva as "the unseen", stated as fact. In the library, Besant has "the presiding deities", and Śaṅkara reads these as the gods who empower the sense organs. The line now gives both of these, and also the common modern reading as providence or the unseen. The verse lists factors in *action*. The step from that to "the illness, not the signer, ends the life" is now labelled as application.
- **Kural 948–950.** The line now notes that Drew-Lazarus has "compounder" where Pope has "him who waits by patient's side". The point about shared decisions is labelled as application.
- **Sāvitrī (MB 3.295).** The caution was strengthened: do not quote her "Deprived of my husband, I am as one dead" to someone about to be bereaved.
- **Gītā 2.27.** The caution now says the verse is spoken to Arjuna on the battlefield.
- **Counsel.** "The death was 'meant to be'" was added to the pitfalls. The Varāha Purāṇa verse is still kept, flagged as not in this library.

### relief-and-guilt-when-a-long-illness-ends

- **MB 13.167.** The draft said Bhīṣma "wishes a long agony to end", but the text does not say that. The line now says only that the nights felt "as long as… a century" and that he asks for leave to go. The same caution about "pre-ordained" was added.
- **MB 12.52.** The line was reworded, and a caution was added: apply it only to the wish that suffering end, never to hastening death.
- **Gītā 6.5.** The caution was corrected. The "enemy" clause is in 6.5 itself, not only in 6.6.
- **Kural 655 and 950.** Translator differences are now noted. The point about self-punishment is labelled as application.
- **Pitfalls.** "The death was 'meant to be'" was added.

### joy-and-grief-together

- **MB 10.10 removed.** "Misery looks like prosperity" is Yudhiṣṭhira's despair after the night massacre: a victory turned into defeat, not joy and grief held together. It is a weak fit and a harmful setting for a wedding.
- **Rām. 2.105.** The caution was strengthened. Rāma tells Bharata several times not to mourn, so the passage must never be used to shame grief.
- **MB 13.91.** A caution was added. The same section lists people to exclude from a śrāddha (Cāṇḍālas, the sick) and has a rule against food on which tears have fallen. Neither is to be applied to anyone today.
- **Gītā 2.14.** A caution was added: "endure them" is not a demand to hide grief.
- **Rām. 6.121.** Small wording fixes.

### ancestral-rites-and-the-dead

- **MB 5.40.** The quotation "followed only by his own acts" was not in the text. It was replaced with Ganguli's actual words: "two only … his merits and his sins". A caution was added: do not quote Vidura's image of a dead son's body thrown on the pyre "as if it were a piece of wood" to the bereaved.
- **MB 13.91.** The same caution about the exclusion lists was added.
- **Gītā 17.11.** The quotation now matches Besant.
- **Rām. 6.121.** The quotation is now attributed to Dutt.
- **Counsel.** Duplicate pitfalls about pitṛ-doṣa were merged.

### preventable-death-and-accountability

- **MB 13.1 (Gautamī) removed.** In this story Gautamī says the boy's death "was predestined", and the section concludes that the child "was killed as a result of its own Karma". That is the exact message the entry warns against, so the risk outweighed its use even as a contrast.
- **Yājñavalkya 2.242.** The verse concerns one who *falsely* claims to be a physician, not a qualified doctor's malpractice. The line and caution were corrected.
- **MB 3.28.** The draft said a plea is "pardoned only after" inquiry; "only" was dropped. The line now notes that Draupadī is quoting Prahlāda.
- **Rām. 2.64.** The line now adds that Daśaratha mistook the boy for an elephant and asked the parents' pardon. The caution was strengthened: the parents enter the pyre, and that part must never be retold to anyone in despair.
- **Gītā-sār claim.** "Five factors in any outcome" was corrected to "in any action".

### unfair-treatment-and-envy-at-work

- **Kural 519.** "Or overlooking" was removed because the text does not say it.
- **MB 1.138.** A caution was added: Kṛpa's lineage test reflects the epic's birth hierarchy and must never be used to assign anyone a caste or rank.
- **Kural 169.** The translator is now named.
- **Counsel.** Merged and trimmed.

### vows-fasting-and-health

- **MB 12.221.** The line now adds Bhīṣma's point that fasting even hinders self-knowledge. "Fasts of days" is included, as the text has it.
- **Gītā 17.5–6.** Śaṅkara's gloss "causing pain to himself and to other living beings" was added. It was verified.
- **Kural 261.** A caution was added: its praise of bearing hardship must not justify pushing through dangerous symptoms.
- **Gītā 6.40.** The context is now given: the verse is about the yogī who falls short. Its use for a broken vow is labelled as application.
- **MB 3.294 (Sāvitrī's fast).** The draft caution said the family "urged her to eat". That is only half the story: the father-in-law also refuses to ask her to break the vow, and the text praises her resolve. The caution was rewritten and now also covers anyone pressed to fast.
- **Safety.** The fasting warning signs, the alcohol-withdrawal emergency, and the "fast until death" or eating-disorder pointers are all kept.

## Most serious errors found

1. **Gautamī story (MB 13.1).** It was cited in a negligence-death entry, but its conclusion is that the child died of its own karma and was predestined. The locus was removed.
2. **Daiva in Gītā 18.14.** It was presented as "the unseen", with a causal conclusion about deaths. The library's translations say "presiding deities". The line was corrected and the conclusion labelled as application.
3. **Misquotations and omissions.** The quotation attributed to MB 5.40 does not appear in the text. Īśā 17 had dropped "Remember thy deeds". A Gītā 8.5 heading was attributed to Śaṅkara when it is the editor's. All three were fixed.
4. **Missing cautions on death-adjacent material.** These covered Bhīṣma's "pre-ordained" line, Sāvitrī's "as one dead", the self-immolation of the ascetic's parents, and Rāma's "do not mourn". All were added.
