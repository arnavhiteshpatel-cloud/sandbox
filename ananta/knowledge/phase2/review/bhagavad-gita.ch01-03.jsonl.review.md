# Review: knowledge/loci/bhagavad-gita.ch01-03.jsonl

Checker: check-g1 (independent knowledge checker). Every entry was re-read against the library: Besant and Mahadeva Sastri verse translations, Śaṅkara's bhāṣya (bhagavad-gita.cm.en.shankara-mahadeva-sastri) at each cited ref, and the Sanskrit Rāmānuja and Madhva study editions wherever those commentators are cited. Locus and related refs were checked with `tools/knowledge/check_locus.py --file` (missing: 0) and against library.db (0 missing related refs).

## Summary

- Entries checked: 58 (all now `status: checked`, `checked_by: check-g1`)
- Entries corrected: 28
- Readings removed: 2. 2 whole readings removed (fake Śaṅkara readings at 1.26, in 1.20–27 and 1.28–31; each replaced by a verified-against-Sanskrit Rāmānuja reading marked false). Parts of readings removed: 1.40–44 (unverified Ambedkar specific), 2.12–13 (inferred Madhva clause), 2.58–61 ('sick man').
- Entries rejected: 0

## Library notes for future checkers

- Śaṅkara has no commentary on 1.1–2.9. Library items under 'Śaṅkara' at those refs are Mahadeva Sastri's verse translations or editorial headings, not bhāṣya.
- OCR displacement is common: Śaṅkara's comment on a verse often stands under the previous ref (e.g. 4.11 under 4.10, 6.3 under 6.2, 6.37 under 6.36, 6.41 under 6.40), and footnotes can drift (the 2.52 note appears at 2.54). Rāmānuja sometimes comments on two verses under the first (6.13–14, 6.24–25).

## Changes (entry ref: what was wrong → what was done)

- **1.28–1.47**: trimmed from ~410 words (readings, applies_to, dropped 2nd misreading); limits: "war already judged just" softened to "the epic frames as righteous"; Rāmānuja ref to 2.9–10 corrected (Sanskrit gloss at 2.9–10). Readings confirmed vs Śaṅkara 2.10 and Rāmānuja Sa 1.28.
- **1.1–1.11**: verified Telang/Besant/MS renderings of 1.10 and Rāmānuja Sa 1.1; plain/context trimmed (removed "divine sight" detail not in these verses); added Mahadeva Sastri to the "inadequate" side.
- **1.20–1.27**: REMOVED Śaṅkara reading marked verified at 1.26: that library item is Mahadeva Sastri's verse translation of 1.27–28 plus an editorial heading, not Śaṅkara's bhāṣya (Śaṅkara does not comment on 1.1–2.9). Replaced with a Rāmānuja reading (verified_in_library false) checked against the Sanskrit bhāṣya.
- **1.28–1.31**: REMOVED Śaṅkara reading marked verified at 1.26 (library item is the translator's verse rendering/heading, not bhāṣya; Śaṅkara has no commentary on ch. 1). Replaced with Rāmānuja reading (false) checked against the Sanskrit.
- **1.32–1.39**: plain: "if those … lie dead" corrected — they stand ready to fight/die (1.33); context: Kṛṣṇa does not straightforwardly praise the speech as wisdom — rephrased to the 2.11 contrast as Śaṅkara reads it.
- **1.40–1.44**: Ambedkar reading: removed unverified specific claim that he "cited its anxiety about varṇa-mixing"; kept the well-attested general position; noted 3.24 counterpoint. Rāmānuja reading checked against Sanskrit 2.11 (cites Gītā 1.41 in his numbering).
- **1.45–1.47**: context/related: 2.1 is Sañjaya's narration, not "Kṛṣṇa seeing him" — corrected with Besant wording.
- **2.1–2.3**: plain said Kṛṣṇa "speaks for the first time" — false (he speaks at 1.25); corrected. Rāmānuja gloss checked vs Sanskrit.
- **2.10–2.11**: misreading claimed the smile "is usually read as gentle assurance" (unsupported; Rāmānuja glosses it "as if speaking in jest") — replaced with a text-only statement. Readings checked vs Śaṅkara 2.11 and Rāmānuja Sa 2.11.
- **2.12–2.13**: Madhva reading trimmed to what his bhāṣya says (removed inferred "distinct from the Lord" clause); "shared by all classical schools" narrowed to classical Vedānta schools; trimmed ~366→~300 words. Śaṅkara/Rāmānuja checked.
- **2.16–2.18**: contested reading: Rāmānuja's sat/asat restated per Sanskrit 2.16 (perishable vs imperishable nature); Śaṅkara 2.16 reading tightened (mirage image belongs to 2.18).
- **2.19–2.21**: context: Kaṭha reference "2.18–19" aligned to library numbering 1.2.18–19 (verified parallel); light trim. Śaṅkara 2.21 reading (works for the unenlightened; knower renounces) verified.
- **2.22**: caution extended: Rāmānuja's "joy rather than grief" gloss (verified vs Sanskrit) must not be presented as welcoming death.
- **2.23–2.25**: Śaṅkara reading at 2.24 attributed the "no parts" argument there; it is at 2.25 — moved and restated per text.
- **2.26–2.28**: related MBh 11.2 verified (Ganguli 11.2.p2 contains the quoted line); added warning that the same speech ends with karma-blaming lines.
- **2.29–2.30**: minor precision fix to Śaṅkara 2.29 alternative reading.
- **2.31–2.33**: trimmed ~385→~300 words; readings verified (Śaṅkara 2.31, 2.38; Rāmānuja Sa 2.31 nyāyataḥ, cites 18.43).
- **2.34–2.37**: applies_to called the honour argument Kṛṣṇa's "first, lower appeal" — it follows the metaphysical argument; rephrased as secondary per Śaṅkara 2.38.
- **2.38**: misreading attributed to Śaṅkara a limitation he does not state; reworded as a contextual point.
- **2.39–2.40**: Śaṅkara 2.39 reading: restored "samādhi or" (Yoga = samādhi or unattached works) omitted in draft.
- **2.42–2.46**: light trim; Rāmānuja reading made more precise per Sanskrit 2.44–46.
- **2.47**: Rāmānuja reading said "not the sole cause"; his text says reflect on one's non-agency (akartṛtva) — corrected; trimmed ~390→~310 words (dropped misreading duplicated by a caution).
- **2.52–2.53**: REMOVED unverifiable claim attributed to a "sub-commentator" (note not present in the library text) from the Śaṅkara 2.52 reading and from applies_to limits; plain wording cleaned.
- **2.52–2.53**: (revision) the "sub-commentator" note was found as an OCR-displaced footnote in the library text at 2.54 — restored, now attributed precisely to the (A) gloss in Mahadeva Sastri's edition.
- **2.54–2.55**: context: vague recitation claim made specific (Gandhi's ashram prayers, well attested).
- **2.58–2.61**: Śaṅkara 2.59 reading added a "sick man" not in the library text — removed; 2.61 reading completed with Śaṅkara's Advaita gloss of "intent on Me".
- **3.27–3.29**: Madhva reading made precise against the Sanskrit (gloss of guṇas as organs; "na hi pratibimbasya kriyā").
- **3.35**: contested reading: Aurobindo reference corrected to the Second Series chapter "Swabhava and Swadharma" (draft cited First Series); Ambedkar claim generalised (removed specific "hereditary occupations" wording). Rāmānuja checked vs Sanskrit.
- **3.40–3.43**: Rāmānuja reading missed his key divergence: at 3.42 he takes "what is beyond the intellect" to be desire (kāma), not the Self — rewritten from the Sanskrit; plain/context now flag the two readings.

All other entries were verified with no substantive change.
