# Guided study paths (study_paths.json)

`study_paths.json` holds guided reading paths through texts in the local library. Each path is a short sequence of
sittings. Each sitting points to passages that exist in the library, gives a brief neutral orientation, asks a few
open reflection questions, and notes where commentaries or schools read the passage differently.

- **Paths:** 8, with 92 steps and 134 readings in total.
- **Validation:** `tools/validate_study_paths.py` checks every reading against the library database. The current
  run reports 0 failures and 0 warnings (see [Validation](#validation)).
- **Quotations:** none in `orientation` text. The reader reads the passage itself.
- **Status:** committed; served by `GET /api/study-paths` and shown under Library › Study paths.

| path_id | Level | Steps | Main editions |
|---|---|---|---|
| `gita-twelve-sittings` | beginner | 12 | Besant's Gītā |
| `principal-upanishads` | intermediate | 12 | Müller and Paramananda in English; Sanskrit (GRETIL) for the Taittirīya, Māṇḍūkya and Bṛhadāraṇyaka |
| `mahabharata-dharma-dilemmas` | intermediate | 11 | Ganguli |
| `ramayana-duty-loyalty-exile` | beginner | 12 | Griffith; Dutt for the Uttara Kāṇḍa |
| `yoga-sutra-eight-limbs` | intermediate | 10 | Johnston's translation and commentary |
| `vedanta-schools-brahma-sutra-opening` | advanced | 12 | Thibaut's Śaṅkara and Rāmānuja |
| `bhakti-poetry-introduction` | beginner | 11 | Tagore's Kabīr, Drew and Lazarus and Pope's Tirukkural; Tamil and Marathi originals |
| `death-grief-self` | intermediate | 12 | Müller and Paramananda's Kaṭha, Besant's Gītā, Ganguli |

## Schema

```
{"version": 1,
 "paths": [
   {"path_id", "title", "summary", "level": "beginner|intermediate|advanced", "tradition_note",
    "steps": [
      {"step": 1, "title",
       "readings": [{"work_id", "ref_from", "ref_to", "edition_hint"}],
       "orientation", "reflection_questions": [...], "commentary_hint"}]}]}
```

- `work_id` is the work id used in the library's `passages` table. For the Rāmāyaṇa this is `ramayana-valmiki`;
  the catalog and `narratives.jsonl` use `valmiki-ramayana` for the same work.
- `ref_from` and `ref_to` are values of `passages.ref`. A range covers every passage between them, by `seq`, in
  the edition. `ref_from` equal to `ref_to` is a single passage.
- `edition_hint` is an edition in which the whole range has been verified. Other editions of the same work often
  share the ref format (for example the Gītā translations), but not always; see the table below.
- A step with several readings is meant to be read in that order. Where two translations of the same range are
  given (for example Müller and Paramananda), they are alternatives or companions, not extra material.
- `commentary_hint` names commentary editions in the library by edition id and, where relevant, cross-references
  episodes in `knowledge/narratives.jsonl` by `episode_id`.

### Ref formats used

| Edition | Ref format (as in `editions.ref_system`) | Example |
|---|---|---|
| `bhagavad-gita.en.besant` | chapter.verse, 701-verse numbering (chapter 13 runs to 13.35, one ahead of the 700-verse count) | `2.47` |
| `isha-upanishad.en.muller`, `.en.paramananda` | verse 1 to 18 (Paramananda also has `shanti`) | `9` |
| `kena-upanishad.en.*` | khaṇḍa.verse | `2.3` |
| `katha-upanishad.en.*` | adhyāya.vallī.verse (Müller ends at 2.3.19, Paramananda at 2.3.18) | `1.2.18` |
| `mundaka-upanishad.en.muller` | muṇḍaka.khaṇḍa.verse | `3.1.1` |
| `prashna-upanishad.en.muller` | praśna.verse; `1.p1` is the opening prose | `4.11` |
| `aitareya-upanishad.en.muller` | adhyāya.khaṇḍa.verse (= Aitareya Āraṇyaka II.4 to 6) | `3.1.3` |
| `chandogya-upanishad.en.muller` | prapāṭhaka.khaṇḍa.verse | `6.8.7` |
| `taittiriya-upanishad.sa.gretil` | vallī.anuvāka.section | `2.1.1` |
| `brihadaranyaka-upanishad.sa.gretil` | adhyāya.brāhmaṇa.kaṇḍikā (Kāṇva) | `2.4.5` |
| `mandukya-upanishad.sa.gretil` | mantra 1 to 12 | `7` |
| `mahabharata.en.ganguli` | parva.section.paragraph in Ganguli's (Calcutta vulgate) sectioning; `.nN` notes, `.cN` colophons | `2.66.p1` |
| `ramayana-valmiki.en.griffith` | book.canto.paragraph in Griffith's own canto numbering | `2.110.p1` |
| `ramayana-valmiki.en.dutt` | kāṇḍa.section.paragraph in Dutt's own section numbering | `7.53.p1` |
| `yoga-sutra.en.johnston` | pāda.sūtra (Johnston's numbering) | `2.29` |
| `yoga-sutra.cm.en.johnston` | pāda.sūtra.pN; `N.0.pN` is Johnston's introduction to a book | `2.28.p1` |
| `brahma-sutra.en.thibaut-*`, `brahma-sutra.sa.gretil` | adhyāya.pāda.sūtra | `1.1.4` |
| `brahma-sutra.cm.en.thibaut-*` | adhyāya.pāda.sūtra.pN; `1.1.0.pN` comes before the first sūtra | `1.1.1.p21` |
| `songs-of-kabir.en.tagore` | poem number 1 to 100 | `42` |
| `tirukkural.*` | kuṟaḷ number 1 to 1330 (chapter n = kuṟaḷs 10n-9 to 10n) | `71` |
| `divya-prabandham-*.ta.pm` | global Divya Prabandham pāsuram number | `474` |
| `tiruvachakam.ta.pm` | running verse number through the whole Tiruvācakam | `155` |
| `tevaram-appar.ta.pm` | tirumuṟai.patikam.verse | `4.1.1` |
| `tukaram-gatha.mr.wikisource` | abhaṅga number as on Wikisource | `2` |
| `jnaneshvari.mr.wikisource` | chapter.ovī as on Wikisource | `18.1794` |
| `manache-shlok.mr.wikisource` | śloka number | `3` |

Sūtra numbering is not uniform across Brahma Sūtra editions. In the first pāda, Rāmānuja's numbering runs one
ahead of Śaṅkara's from 1.1.9 onward, and the GRETIL sūtra-pāṭha uses a 545-sūtra division. The path stays within
1.1.1 to 1.1.4, where all three agree.

## Method

1. **Reading choice.** Each path follows the outline requested for it. Within that outline, readings were chosen as
   whole natural units: a Gītā chapter, an Upaniṣad section, one to a few Ganguli sections, a run of Griffith
   cantos, a block of sūtras, or a commentary on one sūtra. The aim was about 20 to 60 verses or one to three
   Ganguli sections per sitting. Where a unit is longer, the orientation names a natural break.
2. **Reference checks.** Every reading was checked against the SQLite library, opened read-only. The checks were
   that the work exists, that both refs exist, that they are in order by `seq`, and that the passage count and
   length are sensible. Ganguli ranges start at a section's first paragraph and end at its last prose paragraph
   (not a note or colophon). English editions were preferred, and every range in a work that has an English
   edition was confirmed in at least one English edition. Where the library has the work only in Sanskrit,
   Tamil or Marathi, the reading uses that edition and the tradition note says so.
3. **Fact checks.** The factual content of each orientation and hint (who speaks, what happens, where a section
   begins and ends) was checked against the passage text in the library. Examples: Vidura tells the Prahlāda
   story at Ganguli 2.66.p24; the Yakṣa episode begins within 3.309; Gītā chapters 1 to 18 are Ganguli 6.25 to
   6.42; the 13.3 Besant verse is the knower-of-the-field verse; Tukārām's first poems describe Viṭhobā's form
   and the later ones in this run speak in a woman's voice. Claims that could not be confirmed were dropped.
   For example, a cross-reference to a passage in Śaṅkara's comment on 1.1.11 was removed because the passage
   could not be found.
4. **Orientation.** Two to four sentences, descriptive and neutral. Each says who is speaking, what happens or is
   argued, and where the reading sits in the work. It makes no claim about what the passage means and does not
   quote scripture. The validator rejects quotation marks and any eight-word run shared with the passage text.
5. **Reflection questions.** Three per step. They are open and personal without asking for private disclosure,
   and none involves scores, streaks or other gamification.
6. **Commentary hints.** Where schools or commentators read a passage differently, the hint says so in neutral
   terms, names the schools, and points to commentary editions in the library (marking Sanskrit-only ones). For
   example: Śaṅkara and Rāmānuja on Gītā 2.12 and 13.3, on Chāndogya 6, and on Brahma Sūtra 1.1.1 to 1.1.4; Yoga
   and Vedānta on Īśvara and on the goal. Hints also cross-reference episodes in `narratives.jsonl`.
7. **Death and grief path.** The tradition note includes a short wellbeing note: go at your own pace, the texts
   are no substitute for people or professional support, and a pointer to crisis services. The questions there
   are deliberately gentle.

## Sources (editions used)

- Gītā: Annie Besant, 4th ed. 1922 (`bhagavad-gita.en.besant`). Commentaries are pointed to in hints:
  `bhagavad-gita.cm.en.shankara-mahadeva-sastri`, `bhagavad-gita.cm.en.sivananda`, and the Sanskrit
  `bhagavad-gita.cm.sa.ramanuja` and `bhagavad-gita.cm.sa.madhva`.
- Upaniṣads: F. Max Müller (SBE 1 and 15) and Swami Paramananda (1919). GRETIL Sanskrit is used for the
  Taittirīya, Māṇḍūkya and Bṛhadāraṇyaka. Śaṅkara's Sanskrit commentaries (`*.cm.sa.shankara.gretil`) and
  Paramananda's English commentaries are named in hints.
- Mahābhārata: K. M. Ganguli (`mahabharata.en.ganguli`), Calcutta vulgate sections.
- Rāmāyaṇa: R. T. H. Griffith's verse translation for Books II, IV and VI, and M. N. Dutt's prose for the Uttara
  Kāṇḍa, which Griffith does not cover.
- Yoga Sūtra: Charles Johnston (1912), translation and commentary. The Vyāsa-bhāṣya, Tattvavaiśāradī and
  Rājamārtaṇḍa (Sanskrit, DCS) are named in hints.
- Brahma Sūtra: G. Thibaut's translations of Śaṅkara (SBE 34) and Rāmānuja (SBE 48), with the GRETIL sūtra-pāṭha.
- Bhakti: Tagore's *Songs of Kabīr* (1915); the Tirukkural in Drew and Lazarus's prose, Pope's verse and the Tamil.
  Tamil originals of the Tiruppāvai, Tiruvāymoḻi, Tiruvācakam and Appar's Tēvāram are used, and Marathi originals
  of Tukārām's Gāthā, the Jñāneśvarī and the Manāce Ślok.

## Limits and what was left out

- **No English edition in the library** for the Taittirīya, Māṇḍūkya or Bṛhadāraṇyaka Upaniṣads. Those readings
  use GRETIL Sanskrit and say so; readers without Sanskrit will need an outside translation. For the same reason
  the Upaniṣad path gives the Bṛhadāraṇyaka only two short sections (Maitreyī 2.4, Gārgī 3.8).
- **No English translations of the Tamil and Marathi bhakti works.** The Tiruppāvai, Tiruvāymoḻi, Tiruvācakam,
  Tēvāram, Tukārām, Jñāneśvarī and Manāce Ślok steps point to originals only. The Tirukkural is the only Tamil
  work in the path with English. Kabīr is available only in Tagore's English: the library has no original of the
  songs and no other devotional verse by Tagore (such as Gitanjali).
- **Commentaries missing from the library:** Śaṅkara on the Kena and Muṇḍaka (in any language); Madhva's and other
  schools' Brahma Sūtra commentaries; any English Rāmānuja Gītā commentary (Sanskrit only); the traditional
  Śrīvaiṣṇava commentaries on the Tiruppāvai and Tiruvāymoḻi; Śaṅkara's commentary on the Sanatsujātīya. Hints say
  when a comparison cannot be followed in the library.
- **Śaṅkara's Brahma Sūtra commentary in English** covers only adhyāya 1 and 2.1 to 2.2 (it ends at 2.2.45). The
  Vedānta path stays within 1.1.1 to 1.1.4, so this does not affect it, but a later extension would.
- **Left out for length.** The Vedānta path skips the ānandamaya section (Śaṅkara 1.1.12 to 19, Rāmānuja 1.1.13 to
  20) and Rāmānuja 1.1.1.p55 to p141, p167 to p182 and p189 to p200, except where a hint points to a paragraph. Rāmānuja's
  comment on 1.1.1 alone runs to some 320,000 characters. The Upaniṣad path reads only Chāndogya 6 and 8.7 to 8.12
  and Bṛhadāraṇyaka 2.4 and 3.8. The Mahābhārata path omits the Śānti Parva's Mokṣadharma except in the death
  path.
- **Readings longer than the guideline.** Twelve Gītā sittings over 700 verses means several sittings exceed 60
  verses (chapters 5 and 6, 9 and 10, and chapter 18 at 76 to 78 verses). Some Upaniṣad steps run to 64 to 67
  verses (Muṇḍaka; Kaṭha 1.3 to 2.3; Chāndogya 6), and the Chāndogya step names a break at 6.8. A few prose
  readings run to 35,000 to 46,000 characters: Śaṅkara on 1.1.4 (break at p9), Rāmānuja's 1.1.1 parts, Ganguli
  3.309 to 3.312 and 5.140 to 5.146.
- **Narrative work ids.** Episodes cross-referenced from `narratives.jsonl` use the catalog's `valmiki-ramayana`;
  the passages use `ramayana-valmiki`.

## Data issues noticed in the library

These were noticed while building the paths. No library or other repository file was changed.

- `isha-upanishad.en.muller` verse 18 contains Müller's long appended essay (about 16,800 characters). The Īśā step
  pairs it with Paramananda's version.
- `bhagavad-gita.cm.en.shankara-mahadeva-sastri` is marked partial, and its OCR is badly garbled in places.
  Śaṅkara's comment proper begins at 2.10.
- Ganguli has no passages for sections 2.67, 3.314, 7.54, 7.55 and 7.189. The dice-hall reading 2.66.p1 to 2.68.p4
  spans the missing 2.67; no other reading depends on a missing section.
- `ramayana-valmiki.en.griffith` is marked partial, and Books V and VI are abridged in this edition.
- `jnaneshvari.mr.wikisource` lacks chapter 7, and `tukaram-gatha.mr.wikisource` holds only abhaṅgas 1 to 600.

## Validation

```
python3 tools/validate_study_paths.py --db /path/to/library.db           # full report
python3 tools/validate_study_paths.py --db /path/to/library.db --quiet   # problems and summary only
```

Without `--db`, the script uses `$ANANTA_HOME/library.db`, or the platform default from `ananta/paths.py`. It does
not create any directories. It opens the database read-only and writes nothing.

**Failures (exit status 1).** The script fails a reading if the work is unknown, if either ref is missing from
every edition of the work, if no edition holds both refs in order, or if `edition_hint` is not an edition of the
work or lacks the range. It also fails structural and editorial problems:

- schema keys and their order
- 8 to 10 paths, each with 6 to 12 steps, numbered in sequence
- `level` not one of the three allowed values
- an orientation that is not 2 to 4 sentences, contains quotation marks, or shares an eight-word run with the
  passage text (compared after removing diacritics)
- reflection questions that are not questions
- gamification wording
- narrative ids or edition ids in hints that do not exist

**Warnings and info.** It warns when a work has English editions but none contains the range. It prints an info
line when the work has no English edition at all.

Current result:

```
Summary: 8 paths, 92 steps, 134 readings; 0 failures, 0 warnings
```

There are 14 info lines, one for each reading in a work with no English edition: Māṇḍūkya, Taittirīya (3),
Bṛhadāraṇyaka (2), Tiruppāvai, Tiruvāymoḻi, Tiruvācakam (2), Tēvāram, Tukārām, Jñāneśvarī and Manāce Ślok.
