# Review: knowledge/situations.part4.jsonl

Checker: check-sit4.

## Method

- **Passages read.** Every one of the 324 loci was re-read in the library's English conversation editions: Ganguli (MB), Griffith and Dutt (Rām.), Dutt (VP), Besant and Śaṅkara/Mahadeva Sastri (Gītā), Müller and Paramananda (Upaniṣads), Johnston (YS), Drew-Lazarus and Pope (Kural), Tagore (Kabir).
- **Checking `why` claims.** For long Mahābhārata sections, each quoted phrase was searched in the full section text and read in context.
- **Loci.** `check_locus.py --file` reports 0 missing, before and after the edits.
- **Related situations.** All `related_situations` ids resolve across parts 1–4.
- **Commentator readings.** The entries contain none, so none were removed.
- **Legal and helpline facts** were checked as real and current:
  - Dowry Prohibition Act 1961 (covers giving, taking and demanding).
  - PWDVA 2005 Protection Officers.
  - DLSA free legal aid.
  - Helplines: 181 women's helpline, 112 ERSS, Tele-MANAS 14416, Elderline 14567, Childline 1098, cyber-crime 1930 / cybercrime.gov.in.
  - Navtej Singh Johar (2018).
  - Legal recognition of transgender persons.
  - Professional rejection of conversion therapy.
- **No numbers invented.** No helpline numbers or dharmaśāstra verse numbers were added.

## Summary counts

- **Situations checked: 35.**
  - Corrected: 28.
  - Unchanged: 7. These are losing-a-close-friendship, exam-pressure, impatience-while-waiting, family-member-mental-illness, keeping-a-daily-practice, child-questioning-or-leaving-the-faith and social-media-comparison.
  - Rejected: 0.
  - Commentator readings removed: 0 (none present).
- **Locus edits.**
  - `why` rewritten: 46.
  - Cautions added: 23.
  - Cautions revised: 16.
- **Counsel edits.** practical_wisdom / pitfalls / safety / questions fields changed: 13.
- **Length.** Counsel prose (practical_wisdom, questions, pitfalls and safety) is now 159–281 words per entry. Dowry was trimmed from 319 words and sexuality from 284, without dropping any safety or legal pointer.
- **Status.** All entries are `checked_by: check-sit4, status: checked`.

## Most serious errors

1. **Missing suicide and self-harm cautions on stories that end in self-destruction.** These loci were cited to people in despair with no warning:
   - **Ambā (unrequited-love, MB 5.176).** She ends by entering a pyre (5.190). The practical_wisdom also wrongly offered her as an example of anger at "the one who won't love you"; her vow was against Bhīṣma.
   - **Yudhiṣṭhira's vow to starve to death (moral-injury, MB 12.27).**
   - **Kuṇi-Garga's daughter about to "cast off her body" (pressure-to-marry, MB 9.52).**
   - **Kuntī's wish "to waste my body" and the later forest fire (living-alone-in-old-age, MB 15.17).**
   - **Kāśyapa's "I shall cast off my life" (bullying, MB 12.180).** The caution now also covers the jackal's Brahmin-birth ranking.
   - **Kural 1155/1160, "separation is fatal" (breakup).**
   - **Kabīr 3's "City of Death" (terminal diagnosis).**
   - **Śibi (MB 3.131) and the mongoose's starving family (MB 14.90).** These are self-sacrifice stories, cited in the injustice and seva-burnout entries.
2. **Victim of fraud pointed to a fraud manual.** MB 12.104's `why` said "a path to rebuild follows in 12.105". In fact 12.105 is the sage's list of fraudulent and sabotage schemes, such as poisoning the enemy's elephants. The prince refuses them in 12.106 ("I do not desire ... to support life by deceit or fraud"). The `why` was rewritten and a caution added.
3. **Wrong speaker (exploitative guru, Praśna 6.1).** The `why` gave "I do not know ... I will not speak untruth" to Sukeśā's teacher. In the text it is Sukeśā reporting his own answer to a prince.
4. **Claims not in the text.**
   - **VP 6.5 (abuse entry).** The `why` called harm from others "not deserved". The text only classifies ādhibhautika pain.
   - **Gītā 18.48 (work burnout).** The locus was cited without its first half: "Congenital duty ... ought not to be abandoned". A svadharma caution was added so it is not used to keep someone in a harmful job.
   - **Holding-good-fortune practical_wisdom.** It said Kural 101–110 and Gītā 17.20 praise "unadvertised" giving. Kural 101–110 concerns gratitude for help received, and neither text says "unadvertised".
5. **Dowry (as the author note required).**
   - MB 13.44–45 were already flagged as bride-price, but Ganguli's English says "dowry". The cautions now state that Ganguli's "dowry" renders śulka, a payment *to* the bride's family.
   - The 13.44 `why` had an unattested paraphrase, "the good never give their daughters for payment". It was replaced by the text's words.
   - The 13.45 caution now names the "maiden belongs to the payer" lines and the women's-freedom lines.
   - The "tradition" pitfall now separates bride-price from strīdhana.
   - Safety now covers the full DPA scope, PWDVA Protection Officers and DLSA legal aid.
6. **Misquotations fixed against the text.**
   - **12.174.p7 (breakup and unrequited-love).** "Freed from hope, she sleeps in peace" is 12.178's wording; p7 says "sleeps in felicity".
   - **MB 3.33, 3.52.p5, 13.115–116 and 6.99** were corrected to Ganguli's wording.
   - **Rām. 7.55–58** was labelled "Griffith" twice, but only Dutt has Book 7 in the library.
   - **Kural 655–660** was labelled "(651–660)" twice and was missing the note that the chapter is addressed to a king's minister.
7. **Abuse entry.**
   - The questions and pitfalls assumed a male abuser and a female victim ("Does he know where you are?", "what she did"). They are now gender-neutral, and a line notes that abuse affects every gender and every kind of relationship.
   - Cautions added:
     - Sītā's chastity framing (pativratā).
     - Bhīma's revenge killing (4.20 → 4.22).
     - Prahlāda's "punish" means legal process.
     - Kural 627–630, "regards pain as pleasure".
8. **Sexuality and gender.** "Major schools teach the Self is the same in every being" is Advaita's wording; Dvaita holds that selves are distinct. It now gives the shared claim that the ātman is not the body or its sex. The traditions' differences stay stated fairly, with no verse numbers.

## Changes by entry

| Entry | Problem | Fix |
|---|---|---|
| romantic-breakup | 12.174.p7 misquote and harmful lines. Kural 1151–60 is a husband's journey, not a breakup, and has "fatal" lines. Rām. 2.105 paraphrase. Nala's "Is death the better" line. | why fixed. Cautions added/revised. Griffith lines quoted. |
| unrequited-love | Ambā (see 1). Practical_wisdom misused Ambā. 12.174.p7 misquote. | Caution added. Practical_wisdom fixed. Kural 1196 translation note added. |
| estrangement-from-a-sibling | Gītā 16.1–3 "freedom from malice" not in Besant. | Besant wording used. |
| being-bullied-or-humiliated | 12.180 had no caste caution and no direct suicide quote. | why and caution rewritten. |
| desire-for-revenge | 11.14 omitted Vyāsa's role. | why precise. |
| making-amends | 11.14–15: Yudhiṣṭhira's "no longer any need for life". | Caution extended. |
| falsely-accused | Rām. 7.55 "Griffith". 1.107 curse needed a caste note. | Fixed. |
| facing-criticism-and-insults | Kural 151–160 (primary) had no abuse caution. | Added. |
| work-burnout | 3.33 misquote. Gītā 18.48 congenital-duty half. 3.30 wording. | Fixed, caution added. |
| public-shame | Rām. 7.55 "Griffith"; "what will people say" not in text. | Dutt wording used. |
| fear-before-a-big-event | Sāvitrī's three-night fast as a model. | Caution: no fasting before surgery or exams. |
| pressure-to-marry | 9.52 (see 1). 3.35 "death in own duty". | Cautions added. |
| dowry | See 5. | why ×2, cautions ×2, pitfall, safety. |
| sexuality-gender-identity | See 8. 6.99 quote. | Practical_wisdom fixed. Quote matched. |
| abusive-relationship | See 4 and 7. | 6 loci edited. Neutral pronouns. |
| exploitative-guru | Praśna 6.1 speaker. Gītā 17.18–19 range/content. YS 3.37 and Kaṭha wording. | Fixed. Counselling and self-harm lines added. |
| terminal-diagnosis | 13.167 "settles his affairs/blesses" overstated, and practical_wisdom said "will, passwords — as Bhīṣma did". Kabīr 3. 1.42 might read as "treatment is futile". | why to the text's actions. Cautions added. Safety: pain and depression are treatable. |
| death-of-a-friend | Kural 785 range label. 12.28 "Destiny under which he is born". 11.26 attribution. | Fixed. |
| living-alone-in-old-age | 15.17 (see 1). | Caution added. |
| anxiety-about-world-events | VP 6.2: Śūdras' and women's merit tied to service. Gītā 3.20 range label. | Caution added. why fixed. |
| anger-at-injustice | Śibi (see 1). 2.66.p25 attribution. Rām. 3.65–66. | Caution added. Griffith quoted. |
| seva-burnout | 14.90 mongoose (see 1). | Caution added. |
| holding-good-fortune | Practical_wisdom misattribution (see 4). | Reworded. |
| practice-conflicts-at-home | 13.115 quote not in text. 3.206 caste framing. | Fixed, caution added. |
| victim-of-crime-or-fraud | 12.104/12.105 (see 2). 3.59 Kali via ritual lapse (victim-blaming). 3.52.p5 and 3.32 wording. | Fixed. |
| legal-trouble | Kural 655 label. | Fixed. |
| feeling-stuck-in-a-small-town | Raikva's cart is in 4.1.8; "Śūdra" address and daughter offered. Dhruva. Gītā 3.35. 3.206. | Cautions added. |
| moral-injury | 12.27 (see 1). 2.66.p25 is Kaśyapa via Vidura. 12.32 quote. 18.3 hell scene. Kural 655 label. | Fixed, cautions added. |
