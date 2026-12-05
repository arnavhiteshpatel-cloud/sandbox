# Review: knowledge/loci/mahabharata.other.jsonl

Checker: check-mbh2. Every entry's cited Ganguli/Milman passages were re-read with `check_locus.py`. Critical-edition (CE) numbers were checked against the DCS Sanskrit edition (`mahabharata.sa.dcs`, which follows Pune CE adhyāya/verse numbering). Every main locus and related ref was resolved (`check_locus.py --file` reports missing: 0).

## Summary counts

- Entries checked: 72
- Entries corrected (substantive change beyond trimming): 58
- Entries rejected: 0
- Readings removed as unsupported or false: 0
- Commentator readings re-sourced: 1 (5.42, Nīlakaṇṭha note n6 → n3)
- text_says readings relabelled as vulgate-only (not in CE): 2 (3.311.p2; one was later dropped for length)
- text_says readings dropped only to meet the length limit: 30. Nearly all repeated quotations already in `plain`; none was inaccurate.
- Entries over 280 words before: 28; after: 0. Measured on title, plain, context, key terms, readings, applies_to, misreadings, cautions and related 'why'.
- Empty `limits` fields filled: 27 (all)
- Entries with cautions added or strengthened (self-harm, karma, varṇa/gender, obedience): 16
- Related refs fixed: katha-upanishad 1.20 → 1.1.20 (did not exist); 3.131 → 3.196 for Śibi (3.207 entry); 3.196 added to 3.131
- All entries: `checked_by` = check-mbh2, `status` = checked

## Most serious errors

1. **3.311.p2 / 3.311 (Yakṣa).** Several answers were presented as plain text. These are absent from the CE constituted text (CE 3.297): anger as an invincible enemy, covetousness, forgiveness = enduring enmity, the true bath, brāhmaṇahood by behaviour, and all four final answers (happy / wonder / path / news). They are now labelled vulgate/Ganguli-only. The brāhmaṇa application now points to the CE-supported Nahuṣa dialogue (CE 3.177).

2. **3.131.** The king was misnamed Śibi. In this telling (Ganguli/CE 3.130–131) he is Uśīnara. Śibi's version is Mārkaṇḍeya's, at 3.196.

3. **15.31–33.** The safety omission was serious. The episode ends with the widows plunging into the Bhāgīrathī at Vyāsa's word to join their husbands (15.33.p1), and nothing flagged it.

4. **Other self-harm cautions that were missing or too weak** (5.133 and 5.72 had weak ones):
   - 3.295: Sāvitrī says she 'cannot make up my mind to live'; Satyavān says 'I will not live'.
   - 11.20: Uttarā says she 'still draw[s] breath' and will 'soon repair' to him.
   - 5.133–136: Vidulā says 'rather perish… than die miserable like a dog' and 'what for then dost thou live?'.
   - 5.72: 'some… choose death'.
   - 3.241: Duryodhana's fast to death.
   - 3.130: the frame praises coming to the tīrtha 'to die'.
   - 11.15: 'no longer any need for life'.

5. **5.42.** A Nīlakaṇṭha reading was attributed to note n6, which does not name him. It is re-sourced to n3.

6. **Factual errors and embellishments:**
   - 2.66: 'Only Vikarṇa urges them to answer'. In fact Bhīṣma says he cannot decide and Vidura appeals.
   - 11.12: grief-rage said to 'spend itself harmlessly'. In fact the king vomits blood.
   - 3.34: Yudhiṣṭhira 'accepts the criticism without defending himself'. In fact he blames Śakuni and fate.
   - 3.63: 'refusing to despair', 'unbroken'. In fact she wanders 'like a maniac'.
   - 3.78: the misreading contradicted Nala's own words.
   - 5.136: 'wins back his kingdom' overstated the text.

## Per-entry log

- **[0] 3.27**: CE label made precise (critical ed. approx. 3.28–37; Prahlāda CE 3.29, confirmed in DCS); trimmed.
- **[1] 3.29**: Added confirmed CE 3.30 (kṣamā dharmaḥ at CE 3.30.36); trimmed.
- **[2] 3.30**: CE number confirmed (CE 3.31) and 'approx.' removed; trimmed.
- **[3] 3.31**: Added confirmed CE 3.32 (dharma eva plavo at CE 3.32.22); trimmed.
- **[4] 3.32**: Added karma caution: the speech also says fortune comes from former-life acts (3.32.p1). Added confirmed CE 3.33; trimmed. Dropped the second text_says reading (tiller), duplicated in plain, for length.
- **[5] 3.33**: Added CE 3.34 (Ganguli 3.27–36 runs one ahead in the CE, confirmed in DCS).
- **[6] 3.34**: Embellishment removed: application said he 'accepts the criticism without defending himself'; in fact he also blames Śakuni's artifice and fate and asks why Bhīma did not speak earlier. Added CE 3.35.
- **[7] 3.52.p5**: 'dragged' -> 'brought' (Yudhiṣṭhira's words at 3.52.p5 do not say dragged); CE range confirmed (frame CE 3.49, tale CE 3.50–78).
- **[8] 3.57**: CE numbers confirmed in DCS (tale CE 3.50–78; svayaṃvara CE 3.54); 'approx.' removed.
- **[9] 3.59**: Misreading 'Nala later works to overcome it' rephrased to match the text (Damayantī says Nala is not to blame; Kali leaves after observances and austerities, 3.76); trimmed. Dropped first text_says reading (quote already in plain) for length.
- **[11] 3.63**: Embellishment removed: 'refusing to despair' and 'yet unbroken' replaced; the text has her wandering and wailing 'like a maniac' (3.63).
- **[12] 3.76**: Added CE 3.75 (confirmed); misreading tied to the text's own words.
- **[13] 3.78**: Misreading contradicted the text (it said Nala's release was 'not a judgement of innocence', but Nala says the defeat was 'not due to any act of thine'); rewritten.
- **[14] 3.292**: CE range confirmed (CE 3.277–283) and 'approx.' removed; trimmed. Dropped one reading for length.
- **[16] 3.295**: Added self-harm caution: Sāvitrī's 'without my husband, I cannot make up my mind to live' (p2) and Satyavān's oath 'I will not live' (p5) were unflagged. Trimmed to fit. Dropped one reading for length.
- **[17] 3.311.p2**: SERIOUS: answers on anger, covetousness, forgiveness = enduring enmity, true bath and brāhmaṇahood-by-behaviour are absent from the CE constituted text (checked DCS CE 3.297); entry presented them unqualified. Labelled vulgate-only in context and readings; brāhmaṇa application pointed to the CE-supported Nahuṣa dialogue. CE 3.297 confirmed.
- **[18] 3.311**: CE note extended: all four last answers (happy, wonder, path, news) are absent from the CE constituted text, not just 'kim āścaryam'.
- **[19] 3.312**: Added confirmed CE 3.297–298 (Mādrī verse at CE 3.297.74).
- **[20] 3.2.p6**: Misreading understated the text ('target is possessive clinging'); the passage says one should not place affections on friends or wealth. Rewritten to state this honestly with limits. Dropped one reading (renunciation quote) for length.
- **[21] 3.131**: SERIOUS: king misnamed. In this telling (Ganguli/CE 3.130–131) the king is Uśīnara, not Śibi; Śibi's version is Ganguli 3.196. Title, plain and reading fixed; related 3.196 added. Added caution on the frame's praise of dying at the tīrtha (3.130.p1).
- **[22] 3.179**: Filled empty limits; noted that the Yakṣa parallel (3.311.p2) is vulgate-only; CE 3.177–178 confirmed. Dropped duplicate 'character' reading (quoted in plain) for length.
- **[23] 3.205**: CE range confirmed (CE 3.196–206; crane at CE 3.197) and 'approx.' removed; filled empty limits.
- **[25] 3.207**: Related 3.131 'why' corrected (that telling's king is Uśīnara); trimmed. Related 3.131 replaced by 3.196: the fowler cites Śibi, whose flesh-gift is told at 3.196 (3.131 tells it of Uśīnara).
- **[26] 3.213**: Added varṇa/karma caution: Kauśika's remark that a śūdra can hardly know dharma and the fowler's śūdra birth explained by a curse for a former-life wrong (3.214.p2).
- **[27] 3.241**: Filled empty limits; added self-harm caution (Duryodhana's fast to death, 3.249); related 'Śibi' corrected.
- **[29] 2.66**: Factual error: plain said 'Only Vikarṇa urges them to answer'; Bhīṣma replies that he cannot decide (p14) and Vidura appeals to the assembly (p24–26). Fixed. CE 2.60.7–8 and the appendix status of the prayer confirmed (CE 2.61.40–41 has no invocation).
- **[30] 2.66.p25**: Filled empty limits; added confirmed CE 2.61.59–77.
- **[32] 2.70.p8**: Filled empty limits.
- **[33] 1.10**: Filled empty limits; added confirmed CE 1.11.12; related 3.29 quotation corrected to the text's wording.
- **[34] 1.74**: Caution inaccurate ('praise of sons over daughters'); text praises sons ('Put'), sky-voice says 'the mother is but the sheath', and Śakuntalā blames a past-life sin for her abandonment. Caution rewritten; empty limits filled; one reading dropped for length. Dropped a second duplicate reading and a key term for length.
- **[35] 1.85**: Added obedience caution ('he is no son who disobeyeth his father', 1.85.p3).
- **[37] 1.132**: Filled empty limits.
- **[38] 1.134**: CE 1.123 confirmed; trimmed.
- **[39] 1.163**: Filled empty limits.
- **[40] 5.33**: CE range confirmed (CE 5.33–40) and 'approx.' removed; one duplicate reading dropped and plain trimmed for length. Filled empty limits.
- **[42] 5.39**: Added confirmed CE 5.39 (anīśvaro… dārumayī at CE 5.39.1).
- **[43] 5.40**: Context inexact ('ends with the river image'): the speech goes on to varṇa duties (śūdra's heaven through serving the other orders) and the king's fatalist reply. Context corrected; varṇa and 'for the sake of life itself' caution added.
- **[44] 5.42**: SERIOUS (sourcing): Nīlakaṇṭha reading cited 5.42.n6 (pot-space analogy), but n6 does not name Nīlakaṇṭha. Re-sourced to n3, where Ganguli reports Nīlakaṇṭha's gloss parārtham = mokṣaprāpakatva; reading rewritten accordingly. Context 'cite Nīlakaṇṭha throughout' softened. Related ref katha-upanishad 1.20 did not exist; corrected to 1.1.20. Filled empty limits.
- **[46] 5.72.p4**: Caution strengthened: text says some poor 'choose death' and poverty is worse than death; added caution on 'fusion of castes leadeth to hell'. Dropped one reading for length.
- **[47] 5.82**: Misreading understated the text ('a claim that the wrong be acknowledged'); she demands war and Duḥśāsana's arm severed (5.82). Misreading and applies_to limits rewritten.
- **[48] 5.95**: Filled empty limits.
- **[49] 5.129.p4**: Filled empty limits.
- **[50] 5.133**: 'He rises and wins back his kingdom' overstated; text says he 'roused himself… and achieved all that his mother had pointed out' (5.136). Caution strengthened with the speech's urging of death over defeat ('rather perish', 'what for then dost thou live?', poverty as death). Filled empty limits; trimmed. Dropped one reading (test reveal, in plain) for length.
- **[53] 11.2**: Karma caution extended to 11.2.p2 ('one never… suffers weal or woe that is not the fruit of one's own acts'); context updated. Dropped one reading for length; trimmed.
- **[55] 11.12**: Error: application said the rage 'spend[s] itself harmlessly'; the king bruises his breast and vomits blood (11.12). Corrected.
- **[56] 11.14**: Filled empty limits; added caution on Yudhiṣṭhira's 'I have no longer any need for life' (11.15.p3).
- **[57] 11.20**: Added self-harm caution: Uttarā's wish to follow her husband soon and lament that she still draws breath (11.20.p1) were unflagged. Filled empty limits; trimmed.
- **[58] 11.25**: Added varṇa/gender caution on Kṛṣṇa's lines about why women of each class bear children (11.26.p1). Dropped one reading for length.
- **[59] 11.26.p8**: Filled empty limits.
- **[60] 11.27**: Filled empty limits.
- **[61] 14.16**: Accurate (Nīlakaṇṭha note at 14.16.n8 confirmed); trimmed, one duplicate reading dropped.
- **[62] 14.19**: Accurate (speaker of p3 is Vāsudeva, confirmed); trimmed, one duplicate reading dropped.
- **[63] 14.12**: Filled empty limits.
- **[64] 14.20**: Filled empty limits.
- **[65] 14.32**: Filled empty limits.
- **[66] 14.90**: Filled empty limits; related 3.131 'Śibi' corrected (that telling's king is Uśīnara); one reading dropped for length.
- **[67] 15.17**: Filled empty limits; added caution on 'by penances… to waste my body' (15.17.p1).
- **[68] 15.30**: Filled empty limits.
- **[69] 15.31**: SERIOUS (safety): entry omitted that 15.33.p1 ends with the widows plunging into the Bhāgīrathī at Vyāsa's word to join their husbands. Context and a strong self-harm caution added; filled empty limits.
- **[70] 17.3**: 'Compassion for all creatures' attributed to Dharma's praise (17.3.p10); filled empty limits.
- **[24] 3.206**: Accurate; trimmed (one reading folded into plain).

Also, the `Application:` prefix (SPEC) was kept on all rewritten `how` fields.


## Entries found accurate (no substantive change; at most trimmed)

[10] 3.62, [15] 3.294, [24] 3.206, [28] 2.62, [31] 2.68, [36] 1.100, [41] 5.33.p5, [45] 5.45, [51] 5.141, [52] 5.146, [54] 11.5, [61] 14.16, [62] 14.19, [71] 18.2.


## CE numbering notes

CE numbers given in context fields were verified in DCS as follows:
- Ganguli 3.27–36 = CE +1 (e.g. Prahlāda CE 3.29; kṣamā dharmaḥ CE 3.30.36; dārumayī CE 3.31.22; Bhīma CE 3.34; Yudhiṣṭhira CE 3.35). The overall forest-debate range stays 'approx.'.
- Nala: frame CE 3.49, tale CE 3.50–78, svayaṃvara CE 3.54, Ganguli 3.76 = CE 3.75.
- Sāvitrī: CE 3.277–283.
- Yakṣa: CE 3.297–298.
- Nahuṣa: CE 3.177–178.
- Dharmavyādha: CE 3.196–206.
- Uśīnara: CE 3.130–131.
- Dice hall: CE 2.60–61. The Kṛṣṇa invocation is not in the constituted text.
- Vidura-nīti: CE 5.33–40.
- Ekalavya: CE 1.123.
- ahiṃsā paramo dharmaḥ: CE 1.11.12.

No other CE numbers are asserted.
