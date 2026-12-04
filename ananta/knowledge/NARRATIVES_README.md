# Narratives dataset (narratives.jsonl)

This file holds a curated set of morally complex episodes from Hindu scripture and hagiography. Each episode is grounded in a cited source and set out for ethical reflection. There is one JSON object per line in `narratives.jsonl`.

- **Episodes:** 167. Every line parses as JSON, every object has the 20 schema keys in schema order, and every `episode_id` is unique.
- **Sources:** 334 source references. 333 were machine-verified (99.7%).
- **Fully verified entries:** 166 of 167 have every source verified.
- **Quotations:** none. Every field is paraphrase. Quotations should be drawn from the corpus itself.
- **Status:** not committed to git.

## Schema notes

| Key | Content |
|---|---|
| episode_id | kebab-case id, unique |
| title | short descriptive title |
| work_id | an id from `catalog/works/*.jsonl` (e.g. `mahabharata`, `valmiki-ramayana`, `bhagavata-purana`, `moksopaya` for the Yoga Vasistha, `periya-puranam`) |
| location | the book/parvan/kanda/skandha and sub-section, in words |
| sources[] | `{edition, ref, url, verified}`; see Method |
| characters[] | `{name, role}` |
| circumstances, stated_motivations, ethical_conflict, choices_made, consequences | paraphrase of what the text says |
| competing_obligations | list of the obligations in tension |
| traditional_interpretations[] | `{view, source}`. `source` is one of the following labels: `stated in the text`, `common interpretation`, `devotional tradition`, `later tradition`, `modern commentary`, or a named later work |
| teachings | what the text or its speakers state, paraphrased; no added morals presented as the text's |
| themes | 3 to 7 per entry, drawn from a controlled vocabulary (see below) |
| modern_parallels | short real-life situations for discussion |
| analogy_limits | where the parallel breaks, and what the episode must not be used to justify |
| content_cautions | null, or a short list of sensitive content (105 entries have one) |
| confidence | `high` (148) or `medium` (19) |
| notes | textual status, CE-versus-vulgate differences, retelling contamination, and verification notes |

## Method

### Selection

Episodes were chosen because each one stages a real conflict of obligations, not just a miracle or a battle. The Mahabharata is weighted most heavily, as the richest source of dilemmas. Ramayana episodes cover Bala through Uttara Kanda. The Bhagavata and other Puranas add devotional and royal-ethics material. The Upanishads supply teacher-student and inquiry episodes, the Mokshopaya (Yoga Vasistha) three framing tales, and the Periya Puranam three saints' lives. Saints' lives were included only where a primary text could be checked.

### Separating text from retelling

Each narrative field follows the primary text as checked. Where a popular version (later poets, regional tellings, devotional films or TV) differs, the difference is stated in `notes` or as a `later tradition` interpretation. It is never written into `circumstances` or `choices_made`.

### Sources and how they were checked

The `verified=true` flag means the claimed reference was confirmed by machine: every keyword pattern for the episode (names and key terms, in the source's own spelling) was found inside the cited chapters or sections of that edition. It does **not** mean that every sentence of the paraphrase was checked word by word.

| edition (as in `sources[].edition`) | Sources | What it is | How checked |
|---|---:|---|---|
| critical-edition | 140 | Mahabharata (BORI CE numbering) and Valmiki Ramayana (Baroda CE numbering) from the local DCS files, Harivamsha (CE), plus GRETIL CE files for apparatus checks | Keyword regexes within the cited `parvan.adhyaya` (or `kanda.sarga`) keys of `/home/user/ananta-data/corpus/*.sa.dcs.jsonl.gz`. Star passages (`NNNN*`) and appendix passages (`@NNN`) were checked in the GRETIL CE files for Adi, Sabha, Aranyaka and Drona. URL `local-corpus:<edition_id>:<ref>` |
| ganguli-mbh | 98 | K. M. Ganguli's English Mahabharata (vulgate text), Project Gutenberg e-texts #15474-15477, local copy | Located first with the archive.org scans, then confirmed by keyword in the local Gutenberg text by book.section. URL `local-corpus:mahabharata.en.ganguli:<book>.<section>` |
| griffith-ramayana | 34 | R. T. H. Griffith's verse translation, Books I-VI (archive.org text) | Canto index, built from Griffith's canto titles, plus keyword search inside the cited cantos (refs give Griffith's own canto numbers and titles) |
| gretil-sanskrit | 27 | GRETIL plaintexts of the Bhagavata, Vishnu, Markandeya and Harivamsha, and the Mokshopaya | Keyword regexes within the cited chapters |
| dcs-sanskrit | 15 | Local DCS files of the Upanishads, partial Bhagavata, and Devi Mahatmya | As for critical-edition |
| max-muller-sbe1 / max-muller-sbe15 | 6 / 3 | Max Müller, *Sacred Books of the East* 1 and 15 (Wikisource pages; archive.org text for vol. 15) | Keyword search in the cited khanda or valli |
| wilson-vishnu-purana | 5 | H. H. Wilson's Vishnu Purana (archive.org) | Chapter index plus keywords |
| pargiter-markandeya | 3 | F. E. Pargiter's Markandeya Purana (archive.org OCR) | Canto index plus keywords |
| periya-puranam-tamil | 3 | Sekkizhar's Periya Puranam, Tamil text (archive.org scan, OCR) | Tamil keyword window only (see Weaker verifications) |

Each CE reference was recorded as `parvan.adhyaya` (Ramayana: `kanda.sarga`, with Sanskrit kanda names in the ref) and only when it was confirmed in the DCS file. Verse numbers appear only where the verse itself was checked (for example 1.122.29-30, 2.61.40-41, 5.47.71, 7.156.17-19). In the DCS Mahabharata file the Bhagavad Gita is keyed `6.bhagi-1..18`. The key sequence runs 6.22, then the Gita, then 6.41, which confirms Gita = CE 6.23-40; that is how it is cited.

### Server etiquette

- sacred-texts.com was **not** used: it now serves a bot challenge and its terms forbid scraping. No URL in the dataset points to it.
- All remote fetches (GRETIL, archive.org, Wikisource) were made once and cached, at least 1.3 s apart, with a generic client identity and no personal information.

## Counts

### By work

| work_id | Episodes | Of which medium confidence |
|---|---:|---:|
| mahabharata | 94 | 6 |
| valmiki-ramayana | 34 | 6 |
| bhagavata-purana | 15 | 0 |
| chandogya-upanishad | 5 | 0 |
| harivamsha | 3 | 0 |
| moksopaya (Yoga Vasistha) | 3 | 3 |
| periya-puranam | 3 | 3 |
| vishnu-purana | 2 | 0 |
| markandeya-purana | 2 | 1 |
| brihadaranyaka-upanishad | 2 | 0 |
| devi-mahatmya | 1 | 0 |
| katha-upanishad | 1 | 0 |
| kena-upanishad | 1 | 0 |
| taittiriya-upanishad | 1 | 0 |
| **Total** | **167** | **19** |

Sources per entry: 1 (17 entries), 2 (138), 3 (8), 4 (3), 5 (1). Most Mahabharata entries pair a Ganguli section range with a CE adhyaya range. Most Ramayana entries pair Griffith cantos with a CE sarga range.

### Confidence

- **high (148):** the episode was confirmed in the cited chapters of at least one primary-language or standard-translation source, and the account follows that text.
- **medium (19):** for one of these reasons:
  - the episode's textual status is contested: apparatus-only in the CE, or in the Uttara Kanda (arjuna-and-urvashi, sita-banished, shambuka, sita-returns-to-the-earth, lakshmana-and-the-door);
  - the entry records a textual silence (lakshmana-and-urmila);
  - verification was only an OCR keyword window (kannappa, nandanar, karaikkal-ammaiyar);
  - numbering differs between editions or chapter ranges are approximate (yayati-falls-from-heaven, khandava-forest-and-the-sharngaka-birds, madalasa-and-her-sons, chudala-and-shikhidhvaja, gadhi-and-the-illusion, rama-despondency-yoga-vasistha);
  - the episode is a visionary or mythic set piece whose moral framing rests more on interpretation (yavakrita-and-paravasu, markandeya-vision-of-the-child-on-the-banyan, krishna-breaks-his-vow-against-bhishma, rama-threatens-the-ocean).

## Theme coverage

All 36 requested themes are used. The 31 extension themes cover recurring concerns that the requested list did not name; the gender, caste and violence themes matter most for safe retrieval. There are 828 theme tags in total: 556 from the requested vocabulary and 272 from the extensions.

Free-form labels used during drafting were mapped onto this vocabulary by a fixed synonym table in the build script, and the build fails on any unmapped label. Examples of the mapping:

- consent → gender
- karma → consequences
- mercy → forgiveness
- rivalry → envy
- shame → humiliation
- secrets → deception
- diplomacy → peace-making

The least-covered requested themes are non-violence (3), self-protection (5) and self-doubt (6). They can be extended in a later pass if needed.

| Theme | Vocabulary | Episodes | Examples |
|---|---|---:|---|
| betrayal | requested | 13 | shakuntala-and-dushyanta, drona-and-drupada-broken-friendship, house-of-lac |
| loyalty | requested | 20 | karna-at-the-tournament, shalya-bound-by-hospitality, krishna-tells-karna-his-birth |
| grief | requested | 20 | ruru-pramadvara-and-the-dundubha, ganga-and-shantanu, pandu-kindama-curse-and-madri |
| duty-conflict | requested | 20 | devavrata-bhishma-vow, draupadi-five-husbands-debate, arjuna-breaks-the-rule |
| truthfulness | requested | 13 | shakuntala-and-dushyanta, yudhishthira-dice-game, draupadi-questions-the-assembly |
| forgiveness | requested | 17 | shishupala-hundred-offences, draupadi-and-yudhishthira-anger-or-forgiveness, nala-and-damayanti |
| anger | requested | 23 | uttanka-earrings-and-the-snake-sacrifice, ruru-pramadvara-and-the-dundubha, kacha-and-devayani |
| revenge | requested | 14 | uttanka-earrings-and-the-snake-sacrifice, ruru-pramadvara-and-the-dundubha, devayani-and-sharmishtha |
| justice | requested | 25 | uttanka-earrings-and-the-snake-sacrifice, animandavya-and-the-justice-of-dharma, arjuna-breaks-the-rule |
| family | requested | 38 | garuda-frees-his-mother-vinata, devayani-and-sharmishtha, yayati-falls-from-heaven |
| friendship | requested | 7 | drona-and-drupada-broken-friendship, karna-at-the-tournament, krishna-or-his-army |
| ambition | requested | 5 | yayati-and-puru, ekalavya, duryodhana-envy-at-the-palace |
| envy | requested | 12 | devayani-and-sharmishtha, ekalavya, house-of-lac |
| pride | requested | 31 | devayani-and-sharmishtha, yayati-falls-from-heaven, drona-and-drupada-broken-friendship |
| humility | requested | 19 | yayati-falls-from-heaven, arjuna-and-the-kirata, ashtavakra |
| renunciation | requested | 11 | devavrata-bhishma-vow, mudgala-refuses-heaven, yudhishthira-wants-to-renounce |
| devotion | requested | 20 | ruru-pramadvara-and-the-dundubha, kacha-and-devayani, ekalavya |
| surrender | requested | 6 | markandeya-vision-of-the-child-on-the-banyan, srinjaya-and-the-sixteen-kings, dasharatha-boons-and-rama-exile |
| self-doubt | requested | 6 | arjuna-and-the-kirata, uttara-boasts-and-brihannala, arjuna-despair-and-the-gita |
| courage | requested | 25 | garuda-frees-his-mother-vinata, shakuntala-and-dushyanta, baka-and-the-brahmin-family |
| injustice | requested | 24 | garuda-frees-his-mother-vinata, shakuntala-and-dushyanta, animandavya-and-the-justice-of-dharma |
| promise-keeping | requested | 22 | garuda-frees-his-mother-vinata, ganga-and-shantanu, devavrata-bhishma-vow |
| parent-child | requested | 35 | garuda-frees-his-mother-vinata, yayati-and-puru, shakuntala-and-dushyanta |
| marriage | requested | 17 | shakuntala-and-dushyanta, ganga-and-shantanu, draupadi-five-husbands-debate |
| leadership | requested | 18 | yayati-and-puru, devavrata-bhishma-vow, arjuna-breaks-the-rule |
| wealth | requested | 7 | drona-and-drupada-broken-friendship, mudgala-refuses-heaven, krishna-or-his-army |
| death | requested | 13 | pandu-kindama-curse-and-madri, savitri-and-satyavan, yaksha-prashna |
| purpose | requested | 9 | kaushika-and-the-dharmavyadha, mudgala-refuses-heaven, markandeya-vision-of-the-child-on-the-banyan |
| compassion | requested | 17 | ruru-pramadvara-and-the-dundubha, baka-and-the-brahmin-family, khandava-forest-and-the-sharngaka-birds |
| non-violence | requested | 3 | ruru-pramadvara-and-the-dundubha, tuladhara-and-jajali, sita-on-non-violence |
| self-protection | requested | 5 | house-of-lac, arjuna-and-urvashi, karna-gives-away-his-armour |
| boundaries | requested | 7 | uttanka-earrings-and-the-snake-sacrifice, kacha-and-devayani, yayati-falls-from-heaven |
| gratitude | requested | 9 | kacha-and-devayani, yayati-falls-from-heaven, karna-at-the-tournament |
| guilt | requested | 7 | animandavya-and-the-justice-of-dharma, pandu-kindama-curse-and-madri, yavakrita-and-paravasu |
| repentance | requested | 7 | pandu-kindama-curse-and-madri, the-pigeon-and-the-fowler, ahalya |
| fate-vs-effort | requested | 11 | yayati-and-puru, dhritarashtra-vidura-and-the-dice, second-dice-game-and-exile |
| gender | extension | 21 | draupadi-five-husbands-debate, galava-and-madhavi, amba-and-bhishma |
| caste | extension | 13 | ekalavya, karna-at-the-tournament, nahusha-the-python-and-yudhishthira |
| violence | extension | 15 | khandava-forest-and-the-sharngaka-birds, parashurama-and-renuka, arjuna-despair-and-the-gita |
| sexual-violence | extension | 5 | draupadi-questions-the-assembly, jayadratha-abducts-draupadi, kichaka-harasses-draupadi |
| identity | extension | 13 | karna-at-the-tournament, karna-gives-away-his-armour, uttara-boasts-and-brihannala |
| wisdom | extension | 20 | yaksha-prashna, vidura-counsels-a-sleepless-king, arjuna-draws-sword-on-yudhishthira |
| integrity | extension | 14 | uttanka-earrings-and-the-snake-sacrifice, arjuna-breaks-the-rule, chirakarin-the-slow-son |
| humiliation | extension | 10 | devayani-and-sharmishtha, drona-and-drupada-broken-friendship, karna-at-the-tournament |
| consequences | extension | 15 | pandu-kindama-curse-and-madri, arjuna-and-urvashi, nahusha-rise-and-fall |
| self-sacrifice | extension | 15 | devayani-and-sharmishtha, yayati-and-puru, devavrata-bhishma-vow |
| attachment | extension | 10 | dhritarashtra-vidura-and-the-dice, vidura-counsels-a-sleepless-king, arjuna-despair-and-the-gita |
| desire | extension | 6 | yayati-and-puru, pandu-kindama-curse-and-madri, sunda-upasunda-and-the-pandava-rule |
| generosity | extension | 6 | mudgala-refuses-heaven, karna-gives-away-his-armour, the-mongoose-and-the-gleaners-gift |
| hospitality | extension | 6 | baka-and-the-brahmin-family, the-pigeon-and-the-fowler, the-mongoose-and-the-gleaners-gift |
| rules-of-war | extension | 5 | satyaki-kills-bhurishravas, karna-chariot-wheel, bhima-duryodhana-mace-duel |
| teacher-student | extension | 14 | uttanka-earrings-and-the-snake-sacrifice, kacha-and-devayani, ekalavya |
| despair | extension | 4 | vidula-rouses-her-son, hanuman-despair-in-lanka, gajendra-moksha |
| resilience | extension | 15 | nala-and-damayanti, vidula-rouses-her-son, the-parrot-and-the-dying-tree |
| power | extension | 7 | arjuna-and-urvashi, nahusha-rise-and-fall, kamsa-and-devakis-children |
| agency | extension | 8 | draupadi-questions-the-assembly, galava-and-madhavi, amba-and-bhishma |
| abandonment | extension | 6 | kacha-and-devayani, khandava-forest-and-the-sharngaka-birds, nala-and-damayanti |
| emergency-ethics | extension | 2 | vishvamitra-and-the-dogs-haunch, ushasti-in-famine |
| deception | extension | 6 | garuda-frees-his-mother-vinata, shalya-bound-by-hospitality, yudhishthira-half-truth-and-drona |
| aging | extension | 2 | elders-die-in-forest-fire, jatayu-fights-ravana |
| reputation | extension | 7 | shakuntala-and-dushyanta, karna-gives-away-his-armour, bhishma-reveals-his-weakness |
| self-deception | extension | 5 | dhritarashtra-vidura-and-the-dice, vidura-counsels-a-sleepless-king, dhritarashtra-crushes-iron-bhima |
| faith | extension | 4 | markandeya-vision-of-the-child-on-the-banyan, kunti-asks-for-adversity, prahlada-and-hiranyakashipu |
| poverty | extension | 5 | vishvamitra-and-the-dogs-haunch, the-mongoose-and-the-gleaners-gift, sudama-visits-krishna |
| fear | extension | 5 | uttara-boasts-and-brihannala, kamsa-and-devakis-children, dasharatha-sends-rama-with-vishvamitra |
| addiction | extension | 3 | yudhishthira-dice-game, nala-and-damayanti, yadava-self-destruction |
| peace-making | extension | 5 | yudhishthira-asks-for-five-villages, krishna-embassy-and-duryodhana-refusal, yudhishthira-seeks-blessings-from-elders |


## Unverified items

### Unverified source (`verified=false`)

There is one: **shambuka**, `griffith-ramayana`. Griffith did not translate Book VII, and his appendix summary of the Uttarakanda omits the Shambuka episode, so there is no Griffith reference. The entry is a placeholder, with ref text explaining this and `url: null`. The episode's CE source (7.64-67) is verified.

### Weaker verifications (`verified=true`, but read with care)

- **Periya Puranam (kannappa, nandanar, karaikkal-ammaiyar):** confirmed only by Tamil keyword co-occurrence within a window of the OCR'd archive.org scan. OCR quality is mixed and no verse numbers are given. Confidence is medium.
- **Mokshopaya / Yoga Vasistha (3 entries):** refs use the GRETIL Mokshopaya numbering, which differs from printed Yoga Vasistha editions (e.g. the Nirnaya Sagar vulgate). Map the numbers before citing a printed edition.
- **Madalasa:** Pargiter's cantos (22-26) and the GRETIL Markandeya chapters (25-26) differ. The canto boundaries of the lullaby itself were not separately checked.
- **Devi Mahatmya (suratha-and-samadhi):** the local DCS file has only the opening verses of chapter 1. The fuller check rests on Pargiter canto 81 and GRETIL Markandeya 81.
- **DCS Mahabharata inline star passages:** the local DCS file sometimes runs star passages into its verse text (e.g. at 1.178.17). A DCS hit alone is therefore not proof that a detail is in the constituted text. Every presence or absence claim about the constituted text that matters to an entry (listed below) was checked against the GRETIL CE apparatus markers.
- **Ganguli missing headings:** in the Gutenberg e-text the headings for sections 2.67, 7.54 and 7.55 are missing, and their text runs on under the preceding section. Entries that rely on these sections say so in `notes`.
- **Approximate ranges:** some Ganguli and CE ranges for long sub-parvas (e.g. Khandava, Yayati) are approximate at the edges; the core chapters were checked.

### Not covered

- Shiva, Padma and Skanda Purana episodes (e.g. Gunanidhi) were not included because the local texts are partial and no checkable source was available.
- Most saints' lives outside the Periya Puranam were left out for the same reason.

## Known interpretive and textual controversies

### Critical edition versus the vulgate (Ganguli)

The vulgate Mahabharata that Ganguli translated contains passages that the BORI critical edition relegates to its apparatus. Where it matters, the entry says which is which:

- **Draupadi's disrobing (draupadi-questions-the-assembly):**
  - The constituted text keeps the miracle of the endlessly replaced garment (CE 2.61.40-41).
  - Her prayer to Krishna (Govinda), which makes him the rescuer, is only in star passages 542*-544*. Ganguli has it, in section 67.
- **Arjuna and Urvashi:** the curse episode is in Ganguli 3.45-46, but in the CE it appears only as Appendix I passage 6, after 3.45.8.
- **Karna at Draupadi's svayamvara:**
  - Draupadi's refusal of Karna as a suta's son (Ganguli 1.189) is only in CE star passage 1827*.
  - An alternative star passage has Karna miss stringing the bow by a hair.
  - The constituted text has no Karna attempt at all.
- **Jayadratha and the hidden sun:** Krishna darkening the sun (Ganguli 7.146) is in CE star and appendix passages only (1009*, 1010*, 1025*, @016).
- **The sixteen kings (Shodasharajika):** in the vulgate the story is told in both the Drona Parva and the Shanti Parva. In the CE it appears only in the Shanti Parva (12.29-31).
- **Krishna breaking his vow against Bhishma:** the CE keeps the discus charge (6.55) and a second charge, whip in hand (6.102). The idea that Bhishma had vowed to make Krishna take up arms is popular tradition and was not checked.

### Ramayana: the Uttara Kanda

The Uttara Kanda (Book 7) is part of the Baroda critical edition, but many scholars regard it, with the Bala Kanda frame, as a later layer of Valmiki's poem. Four entries depend on it:

- sita-banished (the abandonment of the pregnant Sita because of public gossip)
- shambuka (Rama kills a shudra ascetic)
- sita-returns-to-the-earth
- lakshmana-and-the-door

All four are marked medium and carry a standard note. Griffith did not translate Book VII; his appendix gives only a summary, after Gorresio and Muir, which omits Shambuka. Users should keep in view that:

- many traditions and modern readers reject these episodes or treat them as tragedy, and some performance traditions end the story at the coronation;
- Shambuka must be presented critically and never as a justification of caste hierarchy.

### Sita

- **The fire ordeal (Yuddha Kanda, CE 6.103-106):** this is in the constituted text. Sita's own reply, which defends her integrity and rebukes Rama's suspicion, is given full weight in the entry.
- **The shadow-Sita:** the doctrine that a shadow-Sita (Maya Sita) was abducted while the real Sita stayed hidden in fire comes from later works such as the Adhyatma Ramayana. It is recorded as later tradition, not as Valmiki.
- **Sita's two trials:** the second trial and Sita's return to the earth belong to the Uttara Kanda (see above).

### Other contested readings

- **Vali's killing (rama-kills-vali):** Vali's objections to being shot from hiding are given full voice in the text. Commentators offer several defences, and many readers find them insufficient. The entry does not adjudicate.
- **Ekalavya:**
  - At the scene the text praises Ekalavya's truthfulness and passes no judgment on Drona.
  - Later, Krishna tells Arjuna that the thumb was taken by guile for Arjuna's sake (CE 7.156; Ganguli 7.180-181).
  - The Udyoga Parva says Krishna killed Ekalavya (CE 5.47.71), but the epic does not narrate the fight.
  - The traditional reading (exemplary devotion) and the modern one (caste exclusion) are both recorded.
- **Yudhishthira's half-truth:** the text marks its cost in two places: his chariot sinks to the earth, and later he has a vision of hell. The entry presents Krishna's argument from consequences against Arjuna's rebuke.
- **Ahalya:**
  - In Valmiki's Bala Kanda, Ahalya recognizes Indra and consents, and she is cursed to live unseen, not turned to stone.
  - The stone and the innocent victim come from later versions (Adhyatma Ramayana, Tulsidas). The two are kept distinct.
- **Duryodhana at the palace of illusions:**
  - In the CE Bhima, Arjuna and the twins laugh at him (2.43.7).
  - Duryodhana later reports that Draupadi and her women laughed too (2.46.30; Ganguli 2.49).
  - The insult about a blind man's son that popular versions put in Draupadi's mouth is not in either text.
- **Nandanar:** Sekkizhar's Periya Puranam account differs from Gopalakrishna Bharati's nineteenth-century Nandanar Charitram, which adds, among other things, the brahmin landlord who withholds permission. Only Sekkizhar is used. The fire ordeal at Chidambaram must be presented with a clear critique of caste purity.
- **Urmila:** Valmiki names her only at the marriage. Her farewell, her grief and the fourteen-year sleep come from later regional tradition and modern literature. The entry records a silence and attributes nothing to Valmiki.
- **Other retelling details flagged in notes:**
  - Kalidasa's ring and Durvasa's curse (the epic Dushyanta denies Shakuntala deliberately)
  - the Lakshmana rekha (not in Valmiki)
  - Shabari tasting the berries (not in Valmiki)
  - the name Shravana Kumara (the youth is unnamed in Valmiki)
  - the name Sudama (unnamed in the Bhagavata, 10.80-81)
  - Abhimanyu learning the formation in the womb
  - Markandeya clinging to the linga (a different, Shaiva tradition)

## Usage caveats

- **Narratives, not commands.** The episodes describe what characters did and what the text or its speakers say. They are not prescriptions. `teachings` lists only what the text or its speakers state. Where the dataset endorses nothing (e.g. shambuka), it says so.
- **Analogy limits.** Every entry has an `analogy_limits` field. Use it whenever a modern parallel is offered, especially for violence, vows, self-sacrifice and obedience.
- **Caste and gender.** Many episodes encode caste hierarchy or the control of women's bodies, for example:
  - Ekalavya, Shambuka, Nandanar, Karna;
  - Draupadi, Amba, Sita, Ahalya, Madhavi, Renuka.

  These carry `content_cautions` and must be presented critically, never as norms.
- **Mythic events.** Curses, boons and resurrections are narrative devices. They are not claims to be applied literally (for instance, about illness, death or self-harm).
- **Quote from the corpus.** No quotations are included. When an application needs the words of the text, quote them from the corpus at the cited reference.
