# Data Acquisition Team 4: Regional languages

Date: 2026-12-04.

Modules:
- `ananta/ingest/regional.py`: orchestrator, plus the Bengali findings.
- `regional_ta.py`: Project Madurai, Tamil and English.
- `regional_wiki.py`: Wikisource in mr, gu, te, hi, kn.
- `regional_common.py`: fetch helpers, script-health checks, spot checks and bookkeeping.

To run it again (idempotent, works from the `raw/` cache):

```
export ANANTA_HOME=/home/user/ananta-data
cd /home/user/sandbox/ananta && python -m ananta.ingest.regional
```

Optional switches:
- `REGIONAL_ONLY=ta,mr,…`: run only these languages.
- `REGIONAL_DRY=1`: parse and validate but write nothing.
- `REGIONAL_SHOW=<regex>`: print sample passages.
- `REGIONAL_REPORT=<file.json>`: write a list of what was ingested and skipped.

## Result

**60 editions, 59,736 passages; 42 of the editions are validated.** No Bengali text could be ingested.

| Language | Source | Editions | Passages | Validated |
|---|---|---|---|---|
| Tamil (`ta`) | Project Madurai | 35 | 32,094 | 26 |
| English translations of the Kural (`en`) | Project Madurai | 2 | 2,640 | 0 |
| Marathi (`mr`) | mr.wikisource | 5 | 10,367 | 3 |
| Gujarati (`gu`) | gu.wikisource | 12 | 593 | 12 |
| Telugu (`te`) | te.wikisource | 2 | 10,342 | 1 |
| Awadhi (`awa`, Rāmcaritmānas) | hi.wikisource | 1 | 443 | 0 |
| Kannada (`kn`) | kn.wikisource | 3 | 3,257 | 0 |
| Bengali (`bn`) | (bn.wikisource checked) | 0 | 0 | — |

`validated = true` requires all three of these:
1. The count check passes against the source's own table of contents, or against the standard numbering where there is one.
2. All 10 random spot checks are found verbatim in the cached source.
3. No passage is flagged as damaged.

Each edition's `validation_notes` gives the exact numbers. `completeness` is `complete` only when the whole work is present, with no gaps and no truncated verse.

## Method

**Access.**
- All downloads go through `ananta.ingest.fetch.get`. It checks robots.txt, keeps at least 1 s between requests to a host, caches into `raw/`, and sends a descriptive User-Agent.
- Wikimedia's robots.txt disallows `/w/`, so `api.php` and `index.php` are not used. Pages are read as `https://<xx>.wikisource.org/wiki/<Title>?action=raw` (wikitext) or `?action=render` (HTML, needed for transcluded proofread scans and `<pages>` tags). Titles are sent as raw Unicode.
- Two Kannada titles longer than 235 bytes are skipped. Their cache file names would exceed the 255-byte file-system limit, and they are counted as "missing" in the count notes together with red links.
- Project Madurai is read from `https://www.projectmadurai.org/pm_etexts/utf8/pmuni<NNNN>.html`.
- Nothing was behind a login. sanskritdocuments.org was not used, because it cannot be reached from here.

**Passages.**
- One passage per verse, pada, abhaṅga, ovī, vacana or kaḍavuṃ. A Rāmcaritmānas passage is one dohā group: the caupāīs together with the dohā or sorathā that closes them.
- Conventional numbering is used where it exists: Kural 1–1330, Nālāyira global pāsuram numbers 1–4000, Tēvāram tirumuṟai.patikam.verse, the Jñāneśvarī ovī, `తెభా-<skandha>-<n>`, and the dohā numbers. Otherwise refs are `sequential within source (no standard numbering)`.
- Text is stored exactly as in the source after NFC normalisation. Misprints, repetition marks and refrain marks are kept as printed.
- Misprinted verse numbers are corrected only from the surrounding sequence. The printed number is kept in `extra.source_number` or `extra.source_ref`.
- Headings, rāga or pan lines, metre names and topic lines go into `path` or `extra`.

**Garbled-text detection.** `regional_common.script_health` checks every passage, after NFC normalisation, for:
- U+FFFD replacement characters and mojibake (Latin-1 or cp1252 debris);
- unassigned code points;
- malformed sequences of combining vowel signs;
- Latin letters inside Indic words;
- the share of letters in the expected script.

Thresholds:
- A passage that fails is flagged as damaged in `extra.quality`.
- An edition (or a page range) with more than 2% damaged passages is **refused**. The exception is the Mānas, at 6%: proofread OCR there still carries ॉ/ॅ-for-ँ slips.
- Isolated artefacts (a single malformed sign or a stray Latin letter) are kept as in the source and flagged in `extra.quality`, but not counted as damage.

**Spot checks.** Ten random passages per edition are re-found verbatim, modulo whitespace and punctuation, in the cleaned cached source page. **All 60 editions passed 10/10**, or n/n for editions with fewer than 10 passages.

## Licenses

**Project Madurai** (`source_id project-madurai`, `rights_class personal-use`):
- `license` quotes the e-text header: "You are welcome to freely distribute this file, provided this header page is kept intact."
- It also quotes the site terms: e-texts are "for personal use … free of charge", and "Distribution … by third parties is permitted, provided the header page … [is] kept intact. Please contact the Project Coordinators before online distribution."
- The underlying works are pre-modern and in the public domain. Because of the "contact before online distribution" clause, everything from PM is marked `personal-use`. This includes Pope's and Drew–Lazarus' Kural translations, from 1886, as keyed by PM.

**Wikisource** (`source_id wikisource-<lang>`, `rights_class redistributable`):
- `license` is "Text of a public-domain work; transcription from <xx>.wikisource.org under CC BY-SA 4.0".
- Attribution is "transcription by Wikisource contributors", with the page URLs in `source_url`.
- The Mānas `source_url` points to the scan index `अनुक्रमणिका:रामचरितमानस.pdf`.

**Archive.org**: not used (see below).

## Ingested editions

### Tamil: Project Madurai

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `tirukkural.ta.pm` | 1330 | complete | yes | 133 adhikārams. 4 misprinted numbers corrected. |
| `tevaram-sambandar.ta.pm` | 4403 | partial | no | 383 patikams / 4178 verses vs 376 patikams in the file's TOC. Some patikam verse counts differ from the TOC. 7 "lost verse" placeholders kept as `note`. Temple notes are `<t>.<p>.note`. |
| `tevaram-appar.ta.pm` | 3106 | partial | no | 303 of 310 TOC patikams / 2957 verses. Stray U+0BFF at line ends in Tirumuṟai 6 (see quality). |
| `tevaram-sundarar.ta.pm` | 1105 | partial | no | 100/100 patikams, 1024 verses. 4 patikams differ from the TOC. |
| `tiruvachakam.ta.pm` | 661 | complete | yes | 51 patikams, 1–661 consecutive. |
| `tirumantiram.ta.pm` | 2771 | partial | no | **1155–1418 absent in PM** (file 0009_02 ends at 1154). Smaller gaps are listed in the notes. 6 misprints corrected. |
| `divya-prabandham-<work>.ta.pm` (24 editions) | 3,944 in all | 22 complete | 22 yes | One edition per component work. Ref = global pāsuram number, plus a `taniyan` passage. |
| ↳ not complete | | | | `tirukkuruntandakam` (only 2032–2035; **2036–2051 missing in PM**) and `ramanuja-nurrandadi` (**3893–3912 missing**). |
| `tiruppugal.ta.pm` | 1326 | complete | yes | PM's four files cover 1–1326. Cantam in `extra.santam`; rāga/tāḷa in `extra.raga_tala`. |
| `abhirami-antati.ta.pm` | 100 | complete | yes | |
| `kandar-anubhuti.ta.pm` | 52 | partial | no | Kāppu + 51 verses. **Verse 22 is truncated in the source.** |
| `kamba-ramayanam.ta.pm` | 9023 | partial | no | Bāla–Yuddha (PM has no Uttara). 109 paṭalams vs 87 in the TOC. Overlapping files de-duplicated: 168 identical copies skipped; for 32 differing ones the first kept. 4 damaged verses flagged. |
| `periya-puranam.ta.pm` | 4273 | partial | no | PM has only kāṇṭam 1 and carukkam 6 of kāṇṭam 2 (78 sections). |

### English (Project Madurai etext 0153)

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `tirukkural.en.pope` | 1320 | partial | no | Pope's verse translation, `kind=translation`. **Kurals 671–680 missing in the source.** |
| `tirukkural.en.drew-lazarus` | 1320 | partial | no | The prose translation. Same gap. |

### Marathi: mr.wikisource

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `jnaneshvari.mr.wikisource` | 9463 | partial | no | 17 chapters. **Chapter 7's page reproduces chapter 6 and was not ingested.** A few ovīs are missing (e.g. 13.10–26). The interleaved Gītā ślokas are `<ch>.gita.<n>` with `lang sa`. The pages are marked "to be checked". |
| `tukaram-gatha.mr.wikisource` | 600 | partial | no | Only abhaṅgas 1–600. **601–4583 refused** (see below). |
| `manache-shlok.mr.wikisource` | 205 | complete | yes | |
| `changdev-pasashti.mr.wikisource` | 65 | complete | yes | |
| `karunashtake.mr.wikisource` | 34 | complete | yes | |

### Gujarati: gu.wikisource (proofread scan transclusions)

| Edition | Passages | Completeness | Validated |
|---|---|---|---|
| `narsinh-mehta-padas.gu.wikisource` | 121 | partial (selection) | yes |
| `dayaram-padas.gu.wikisource` | 26 | partial (selection) | yes |
| `rasikavallabh.gu.wikisource` (Dayārām) | 109 | complete | yes |
| `okhaharan.gu.wikisource` (Premānand) | 94 | complete | yes |
| `nalakhyan.gu.wikisource` (Premānand) | 64 | complete | yes |
| `mameru.gu.wikisource` (Premānand) | 16 | complete | yes |
| `sudama-charit.gu.wikisource` (Premānand) | 14 | complete | yes |
| `akhegita.gu.wikisource` (Akho, 40 kaḍavuṃ) | 40 | complete | yes |
| `anubhavbindu.gu.wikisource` (Akho, 40 stanzas + colophon) | 41 | complete | yes |
| `kaivalyagita.gu.wikisource` (Akho) | 24 | complete | yes |
| `brahmalila.gu.wikisource` (Akho, 8 ચોખરો × 5) | 41 | complete | yes |
| `akho-padas.gu.wikisource` | 3 | partial (selection) | yes |

Notes:
- The kaḍavuṃ ref comes from the sub-page title. The heading or rāga line is in `extra.heading`.
- The Okhāharaṇ recension carries the signature 'ત્રિપુરાદાસ' in kaḍavuṃ 1. Its attribution to Premānand is noted as uncertain.

### Telugu: te.wikisource

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `vemana-padyalu.te.wikisource` | 1362 | partial | yes | 34 letter pages; variant duplicates kept as on Wikisource. |
| `pothana-bhagavatamu.te.wikisource` | 8980 | partial | no | All 12 skandhas. Only the mūla padyas and vacanas: the టీక and భావము added by the telugubhagavatam.org project are excluded. Missing ids: 2-54, 8-141/335–340/411–412/552–562, 9-2/10, 10.2-733–742. |

### Awadhi: hi.wikisource

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `ramcharitmanas.awa.wikisource-belvedere` | 443 | partial | no | Belvedere Press edition with ṭīkā; mūla only. Taken only from scan pages at pagequality ≥ 3. Bāla has 276 of 361 dohā groups and Ayodhyā 135 of 326. 69 OCR-damaged dohā numbers corrected from the sequence. 22 groups flagged as damaged. 23 groups incomplete at unproofread page boundaries (`extra.incomplete`). |

### Kannada: kn.wikisource

| Edition | Passages | Completeness | Validated | Notes |
|---|---|---|---|---|
| `basavanna-vachanas.kn.wikisource` | 1240 | partial | no | 1234 of 1241 listed pages read. 17 passages without the aṅkita. 4 damaged, including a romanised vacana. |
| `akkamahadevi-vachanas.kn.wikisource` | 430 | partial | no | 426 of 431 pages read. |
| `allamaprabhu-vachanas.kn.wikisource` | 1587 | partial | no | 1583 of 1585 pages read. |

Vacanas have no standard numbering, so refs follow the author page's list.

## Found but not ingested

| Work | Where | Reason |
|---|---|---|
| Tukārām Gāthā 601–4583 | mr.wikisource | **Refused as garbled.** The pages come from a broken legacy-font conversion: misplaced i-mātrā ('पािळतां'), Latin letters inside words ('यYासििद्ध', 'मुH'), 'ऩ' for rafar. 99–135 of every 300 abhaṅgas are damaged. |
| Siriya Tirumaṭal (Divya Prabandham) | PM 0007 | **Refused as garbled.** Defective conversion from a romanisation ('உர-ண்கிலும்', 'போஇ'), numbered by kaṇṇi 1–76. |
| Rāmcaritmānas, Araṇya, Kiṣkindhā, Sundara, Laṅkā and Uttara kāṇḍas | hi.wikisource | Too few proofread pages, or dohā numbers too OCR-damaged for reliable refs: 6/46, 0/30, 79 groups (41 damaged)/60, 16/121, 62 (34 damaged)/130. |
| Kavitāvalī | hi.wikisource (`कवितावली.pdf`) | An edition with a Hindi ṭīkā. Many pages are only at pagequality 1, raw OCR with mūla and ṭīkā run together. It needs the Mānas page pipeline; not done in this pass. |
| Hanumān Cālīsā, Vinaya Patrikā | hi.wikisource | Not transcribed (no page). |
| Dāsbodh | mr.wikisource | The work page links only to non-existent chapter pages. |
| Amṛtānubhav, Eknāthī Bhāgavat, Haripāṭh | mr.wikisource | No transcription (red links or 404). |
| Jñāneśvarī chapter 7 | mr.wikisource | Its page duplicates chapter 6. |
| Akhānā Chappā | gu.wikisource | The page is only an introduction listing the 44 aṅgas. |
| Annamācārya saṅkīrtanas | te.wikisource | No collection found. |
| Purandara Dāsa kīrtanas | kn.wikisource | No transcribed collection found. |
| Kṛttivāsī Rāmāyaṇ, Caitanya Caritāmṛta, Rāmprasād padāvalī | bn.wikisource | Only untranscribed scan indexes (Progress = X). 'সরল কৃত্তিবাস' is a modern prose retelling at OCR stage. **No Bengali text ingested.** |
| Pope's English Tiruvācakam (1900) | PM 0094, 0222 | Interleaved with Pope's notes and numbered by his own stanza and line scheme, which does not map onto the Tamil verse numbers. Not parsed. |
| English translations on archive.org: Growse's *Rāmāyaṇa of Tulsī Dās*, Kingsbury & Phillips *Hymns of the Tamil Śaivite Saints*, Macnicol *Psalms of Marāṭhā Saints*, Fraser & Marathe *Poems of Tukārām*, Tagore *Songs of Kabīr* | archive.org | **Not attempted in this pass, for lack of time.** They are only OCR text and would need the same cleanup and refusal checks. |

## Quality problems to know about

**Project Madurai, general.**
- PM's own tables of contents disagree with the text in places. These cases are listed per edition and are why the Tēvāram and Kamba Rāmāyaṇam editions are not validated.
- Isolated encoding artefacts from PM's TSCII→Unicode conversion are kept and flagged in `extra.quality`:
  - malformed vowel-sign sequences, e.g. 'கேேளாட' (in 341 Kamba passages);
  - unassigned code points U+0BA1, U+0BA2 and U+0BA7 standing for vowel signs (in 143 Tiruppugaḻ passages and 31 Tirumantiram passages);
  - stray Latin letters, e.g. 'மங்கையார்வாள்ff' (in 47 Periya Tirumoḻi passages).

**Tēvāram, Appar.**
- 490 passages of Tirumuṟai 6 end their lines with the unassigned code point U+0BFF, as in the PM file. It is kept exactly as in the source.
- 25 "temple note" passages that were only U+0BFF were dropped.
- One line of conversion debris ('<ஸ஼ௗ நே௬ஸ…' before 5.3.1) was left out and recorded in `extra.excluded_source_lines`.

**Kamba Rāmāyaṇam.** PM gives the text split into words (patam pirittu), and it is stored that way. 4817 verse topic sub-headings are in `extra.topic`.

**Jñāneśvarī.** The Wikisource text is unchecked. Ovī numbering follows the page and can differ by one or two from printed editions; the standard counts are given in the notes.

**Rāmcaritmānas.**
- 366 of 1191 scan pages are not proofread. Their text mixes mūla and ṭīkā, so groups that cross them are cut and flagged.
- Proofread pages still contain OCR slips, e.g. ॉ/ॅ for ँ, and ा+े typed for ो (flagged as `visual_mark_seq`).
- Kāṇḍa boundaries come from the scan running heads.

**Kannada vacanas.**
- Transcriptions come from mixed sources: partly modernised spelling, some sung versions with repeat marks, and some pages with one word per line (kept as in the source).
- 113 pages hold several vacanas. These are split heuristically after aṅkita lines (ಕೂಡಲಸಂಗ…, …ಮಲ್ಲಿಕಾರ್ಜುನ, ಗುಹೇಶ…), but not after a line ending in ',' or ';'. Pieces under 80 characters are rejoined.
- So a few passages may still hold two vacanas, or half of one. `extra.page_title` names the source page.

**Gujarati and Telugu.** These were clean. Pōtana's gaps are gaps in the Wikisource numbering itself.
