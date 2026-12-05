# Acquisition plan: legally usable sources for the highest-value gaps

*Phase II, wave 0. Researched 2026-12-05. Companion to `COVERAGE.md`. Nothing was downloaded beyond a handful
of 1–6 KB byte-range samples of OCR text (to judge quality), Internet Archive metadata records, Project
Gutenberg's `GUTINDEX.ALL` (via the PGLAF mirror), GRETIL's public index page, a blobless listing of the SARIT
git repository, and 3 Wikisource page sources. No login, paywall, bot challenge or rate limit was worked around
(Wikimedia returned errors after three requests and was left alone).*

This is research, not legal advice. Status rules, as in `docs/research/SOURCES_AND_LICENSING.md` §6, updated
to today:

* **US:** works *published* in 1930 or earlier are public domain (1931 publications enter the PD on
  2027-01-01). Publication date is what counts, not the translator's death, so Indian imprints of ≤1930 are PD
  in the US too.
* **India:** life + 60 years counted from 1 January after death — translators who died in **1965 or earlier**
  are PD in India now.
* **UK/EU:** life + 70 — died in 1955 or earlier.
* An Internet Archive uploader's licence tag (often "CC0" or "Public Domain Mark" on scans of in-copyright
  books) is **not evidence**. Every candidate below is judged from the printed edition's date and the
  translator's death date. † = death date not verified in this research; check before relying on non-US status.
* Prefer the first edition: later "revised" editions can carry new copyright (the Hume trap below).

## 1. Checked against the library first

Every candidate was checked against `library.db` (`SELECT edition_id FROM editions WHERE work_id=…`) and
`catalog/`. None of the English editions below is in the library. Where the Sanskrit original is already held,
the column "Aligns with" names the edition the new English would align to by ref.

## 2. Top 15, ranked by value ÷ effort

Value = how much it improves *guidance* (conversation-scope English, classical commentary, school balance,
frequency of use in practice). Effort = person-days for an ingester at the standard the existing ingesters
keep (`docs/DATA_SPEC.md`: no silent repair; OCR damage recorded in `extra.quality`; refs validated against
canonical counts). OCR-based editions will start `validated: false`; whether they enter conversation scope is a
decision for the integrator (`library.py:STUDY_EDITIONS` precedent: uncorrected OCR is study-only unless clean).

| # | Work → gap filled | Edition (translator, year) | Source URL (verified) | US | India | Format / OCR quality | Size | Aligns with | Effort |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Śaṅkara's Brahmasūtra-bhāṣya **2.3–4.4** in English (completes `brahma-sutra.*.thibaut-shankara`, now 1.1–2.2) | G. Thibaut, *Vedānta-sūtras* Part II, SBE 38, Oxford 1896 | https://archive.org/details/mlbd.sacredbooksofeas0038unse (Tesseract 5, sample clean, running heads interleaved); alt. https://archive.org/details/india.history.resource.90247 | PD (1896) | PD (Thibaut d. 1914) | IA djvu.txt; good OCR; SBE italic transliteration partly mangled | 1.17 MB text, ~530 pp. | `brahma-sutra.sa.gretil-shankara`, existing `<sūtra>.p<n>` refs | 2 d (reuse Thibaut SBE 34 parser logic; OCR cleanup) |
| 2 | English for **Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Māṇḍūkya, Kauṣītaki, Maitrī** + a 2nd translation of 7 others | R. E. Hume, *The Thirteen Principal Upanishads*, **1st ed.**, OUP 1921 | https://archive.org/details/thirteenprincip00humegoog (title page read: "OXFORD UNIVERSITY PRESS … 1921"; UC copy, NOT_IN_COPYRIGHT) | PD (1921) | PD (Hume d. 1948) | Google/ABBYY OCR, readable, some noise | 1.29 MB | all 13 `*-upanishad.sa.*` (Hume's numbering is standard) | 2–3 d |
| 3 | Rāmānuja's **Gītā-bhāṣya** in English (Viśiṣṭādvaita Gītā in conversation; today only Śaṅkara's) | A. Govindacharya, *Sri Bhagavad-Gita with Sri Ramanuja's Visishtadvaita Commentary*, Madras 1898 | https://archive.org/details/india.history.resource.74429 | PD (1898) | likely PD † | Tesseract, clean in sample; verse refs printed "(xi-53)" | 0.95 MB | `bhagavad-gita.sa.supersite` 701-verse refs | 2 d (reuse `gita_pd_english` alignment) |
| 4 | **Manusmṛti** in English, with Bühler's commentary extracts | G. Bühler, *The Laws of Manu*, SBE 25, Oxford 1886 | https://archive.org/details/lawsofmanu00bh (Princeton; NOT_IN_COPYRIGHT); alt. https://archive.org/details/lawsofmanu00manuuoft | PD | PD (d. 1898) | good OCR; numbered ślokas; notes at page foot | 1.83 MB | `manusmriti.sa.dcs` (validated, adhyāya.śloka) | 2 d |
| 5 | **Bhāgavata Purāṇa** in English (0 English today) | S. Subba Rau, *Srimad Bhagavatam … embodying the interpretations of the three leading schools*, 2 vols, Tirupati 1928 | Vol I https://archive.org/details/in.ernet.dli.2015.272624 ; Vol II https://archive.org/details/in.ernet.dli.2015.273815 | PD (published 1928) | likely PD † (Subba Rau's death date not found; printed "All Rights Reserved" lapses at life+60) | DLI scans; OCR fair (sample: "Bi*ahma", "Pushau"); verse-numbered | 4.6 MB | `bhagavata-purana.sa.gretil` (skandha.adhyāya.śloka) | 5–6 d |
| 6 | **Devī Māhātmya** + the rest of the Mārkaṇḍeya in English (Śākta English = 0) | F. E. Pargiter, *The Mārkaṇḍeya Purāṇa*, Bibliotheca Indica, Calcutta 1888–1904 | https://archive.org/details/dli.bengal.10689.924 (ABBYY, noisy: "jmee", "liinin-maya"); partial cleaner copy https://archive.org/details/india.history.resource.117478 (Tesseract, 0.32 MB) | PD | PD (Pargiter d. 1927) | canto-numbered; Pargiter's cantos differ from GRETIL chapters by a fixed offset in places — needs a concordance | 1.7 MB | `markandeya-purana.sa.gretil` (chs 1–93) | 3–4 d |
| 7 | **Yoga-sūtra with Vyāsa's bhāṣya and Vācaspati's Tattvavaiśāradī** in English (classical commentary; today only Johnston 1912) | J. H. Woods, *The Yoga-System of Patañjali*, HOS 17, Harvard 1914 | https://archive.org/details/yogasystemofpata00wooduoft (Toronto; NOT_IN_COPYRIGHT) | PD | PD (d. 1935) | clean OCR (sample); sūtra-numbered; three layers distinguished typographically | 1.34 MB | `yoga-sutra.sa.dcs`, `yoga-sutra-vyasa-bhashya.sa.dcs` | 3 d (split sūtra / bhāṣya / ṭīkā) |
| 8 | **Yoga Vāsiṣṭha** in English (much-quoted Advaita text; Sanskrit Mokṣopāya held, 27,058 verses) | Vihari-Lala Mitra, *The Yoga-Vasishtha Mahāramāyaṇa*, Calcutta 1891–99 | Project Gutenberg #71326, 71063, 71064, 71095, 46531, 71248, 71249 (all present in `GUTINDEX.ALL`, Nov 2026) | PD | likely PD † | proofread PG text; irregular roman chapter numerals, numbering restart in Book VI (`docs/ingest/SACRED_VEDIC.md`) | 6.5 MB | none (vulgate ≠ Mokṣopāya numbering; `ref_system` must differ) | 3–4 d |
| 9 | Śaṅkara's **Upaniṣad-bhāṣyas** in English (Īśā, Kena, Muṇḍaka, Kaṭha, Praśna, Chāndogya, Aitareya, Taittirīya) | S. Sitarama Sastri & Ganganatha Jha, *The Upanishads and Sri Sankara's Commentary*, 5 vols, Madras (Natesan/Seshacharri) 1898–1901 | Vol 1 https://archive.org/details/upanishadsandsr00agoog (Harvard; NOT_IN_COPYRIGHT) or https://archive.org/details/in.ernet.dli.2015.57558 ; Vol 2 https://archive.org/details/UpanishadsAndSriSankarasCommentaryVol.2 ; Chāndogya (Jha) https://archive.org/details/in.ernet.dli.2015.204945 (1899) ; Vol 5 Aitareya & Taittirīya https://archive.org/details/in.ernet.dli.2015.47354 (1901) | PD | Jha d. 1941: PD; Sitarama Sastri † | English OCR fair; **interleaved Devanagari OCR is garbage** ("^^ ^FFWRft^") and must be dropped/flagged | ~0.25 MB per vol (vol 1) | `*-upanishad.cm.sa.shankara.gretil` refs | 6–8 d (5 vols, mixed script) |
| 10 | **Mādhva** Upaniṣad commentaries in English (Dvaita English = 0) | Srisa Chandra Vasu, *The Upanishads with the commentary of Śrī Madhvāchārya*, SBH 1 (Īśā, Kena, Kaṭha, Praśna, Muṇḍaka, Māṇḍūkya), Allahabad 1909–11 (1924 printing); Chāndogya SBH 3 1909–10; Bṛhadāraṇyaka SBH 14 1916 | SBH 1 (clean English OCR) https://archive.org/details/isakenakathapras0000upan ; Chāndogya https://archive.org/details/in.ernet.dli.2015.30793 ; BĀU https://archive.org/details/in.ernet.dli.2015.284174 . Avoid `isakenakathapran00basu` (Devanagari-model OCR, unusable) | PD | PD (Vasu d. 1918) | word-by-word gloss + commentary; mantra-numbered | 0.94 MB (SBH 1) | Upaniṣad Sanskrit editions | 4–5 d |
| 11 | **Nārada and Śāṇḍilya Bhakti-sūtras** (bhakti theory; catalogued, not held in any language) | (a) E. T. Sturdy, *Nārada Sūtra: An Inquiry into Love*, London 1896; (b) Nandalal Sinha, *The Bhakti Sūtras of Nārada*, SBH 7, 1911 (1917 printing); (c) E. B. Cowell, *Aphorisms of Śāṇḍilya with Svapneśvara*, Calcutta 1878 | (a) https://archive.org/details/nradastraaninqu00sturgoog ; (b) https://archive.org/details/in.ernet.dli.2015.62454 ; (c) https://archive.org/details/aphorismsilyawi00svapgoog | PD (all ≤1917) | (a) PD (Sturdy d. 1957); (b) †; (c) PD (Cowell d. 1903) | short; sūtra-numbered | 78 KB / 0.8 MB / ~0.3 MB | none yet (Sanskrit from the same books, flagged OCR) | 1–2 d total |
| 12 | **Aṣṭāvakra Gītā** in English (+ a redistributable Sanskrit witness) | John Richards, 2nd ed. 1996, "presented to the public domain"; Sanskrit: SARIT `astavakragita.xml` (CC BY-SA 3.0) | https://archive.org/details/AshtavakraGita_201904 (PDF + text); dedication verified on https://realization.org/p/ashtavakra-gita/richards.ashtavakra-gita/richards.ashtavakra-gita.html ("Text copyright 1994 and 1997 John Henry Richards; donated by him to the public domain"); https://github.com/wujastyk/SARIT-corpus | PD by dedication (not by age) | same | born-digital text; chapter.verse | 50 KB | `ashtavakra-gita.sa.dcs` (20 chapters) | 0.5 d |
| 13 | **Rāmcaritmānas** in English (Hindi bhakti in conversation = 0; Avadhi original 1½ kāṇḍas) | F. S. Growse, *The Rāmāyaṇa of Tulsī Dās*, 1876–83 (6th ed. 1914 reprints Growse's text) | https://archive.org/details/rmyanaoftuls00tulauoft (Toronto; NOT_IN_COPYRIGHT); 1880–81 Google scans `rmyanatulsids05growgoog`, `rmyanatulsids02growgoog` | PD | PD (d. 1893) | good OCR; labelled "Dohā 20 / Chaupāi" blocks | 1.66 MB | `ramcharitmanas.awa.wikisource-belvedere` (kāṇḍa.dohā groups) for Bāla/Ayodhyā; rest stands alone | 3 d |
| 14 | **Vivekacūḍāmaṇi** in English (Advaita prakaraṇa held in Sanskrit, validated) | Swami Madhavananda, Advaita Ashrama, Mayavati **1921** | https://archive.org/details/vivekachudamanio00sankrich (UC; NOT_IN_COPYRIGHT) | PD (1921) | PD since 2026-01-01 (d. 1965) | numbered verses + notes | ~0.6 MB | `vivekachudamani.sa.gretil` | 1 d |
| 15 | **Dharmasūtras** in English (Āpastamba, Gautama, Vasiṣṭha, Baudhāyana) | G. Bühler, *Sacred Laws of the Āryas*, SBE 2 (1879) and SBE 14 (1882) | SBE 2: https://archive.org/details/sacredlawsofry01oxfo (Princeton; NOT_IN_COPYRIGHT); both parts (1898 US reprint): https://archive.org/details/sacredlawsofarya00buhliala | PD | PD | good OCR; praśna.paṭala.khaṇḍa.sūtra numbering | 0.84 + 1.59 MB | the 4 `*-dharmasutra.sa.dcs` editions | 3 d |

### Also high value, slightly lower rank

| Work → gap | Edition | URL | US / India | Notes | Effort |
|---|---|---|---|---|---|
| Müller SBE 15 remainder (BĀU, Taittirīya, Śvetāśvatara, Maitrāyaṇa) | Müller 1884 | https://archive.org/details/mlbd.upanishadssacred0000vol-15.unse_x5j4 | PD / PD | Wikisource Page: namespace for these pages is level 0 (no text) — checked `Page:…Volume_15.djvu/130`, `/290`; so IA OCR is the only route. Hume (#2) covers the same texts; do this second for consistency with the 7 Müller editions already held. | 2 d |
| Viśiṣṭādvaita/Dvaita/Gauḍīya Brahmasūtra in English | Subba Rau, *Vedānta-sūtras with Madhva's commentary*, Madras 1904; S. C. Vasu, *Vedānta-sūtras with Baladeva's Govinda-bhāṣya*, SBH 5, 1912 | https://archive.org/details/vedantasutrasmadhwacharyassubbarau1904ocr ; https://archive.org/details/dli.csl.7709 | PD / † (Subba Rau), PD (Vasu) | the only PD English for Madhva's and the Gauḍīya BS-bhāṣyas | 3 d each |
| Madhva on the Gītā | Subba Rau, *The Bhagavad-Gītā … according to Sri Madhwacharya's Bhashyas*, Madras 1906 | not located on IA in this pass (bibliographic record: relbib.de/Record/1087428564) | PD / † | find a scan first | — |
| Telang SBE 8 complete (Gītā verses, **Sanatsujātīya, Anugītā**) | Telang 1882 | https://archive.org/details/bhagavadgtwi00tela (Princeton) | PD / PD | library holds 74 Telang paragraphs; Wikisource's transcription is marked incomplete (checked). Adds two catalogued, not-held Mahābhārata sections. | 2 d |
| Śaṅkara on the Taittirīya with Sureśvara's Vārttika and Sāyaṇa | A. Mahadeva Sastri, Mysore 1903 | https://archive.org/details/taittiriyaupanis00sankiala | PD / PD (d. 1926) | three classical commentaries in one English book | 2 d |
| Śaṅkara on the Bṛhadāraṇyaka | E. Röer, Bibliotheca Indica 1856 | https://archive.org/details/brihadrayakaupa00unkngoog | PD / PD | Madhavananda's 1934 BĀU is PD in India only (URAA-restored in US until 2030) — skip it | 3 d |
| Devī Bhāgavata | Swami Vijñānānanda, SBH 26, 1921–23 | https://archive.org/details/srimaddevibhagav26vijnuoft (+ other fascicles, e.g. `f1srimaddevibhag02vijnuoft`) | PD / PD (d. 1938) | multi-fascicle; locate all parts | 6+ d |
| Lalitā Sahasranāma with Bhāskararāya | R. Ananthakrishna Sastry, 1899 (2nd ed. 1925) | https://archive.org/details/pli.kerala.rare.25882 | PD / † | key Śākta text; the 1925 printing is the scan found | 2 d |
| Viṣṇu Sahasranāma with Śaṅkara's bhāṣya | R. Ananthakrishna Sastry, 1901 (1927 printing) | https://archive.org/details/in.ernet.dli.2015.1291 | PD / † | adds a catalogued embedded-dialogue + Śaṅkara commentary work | 1–2 d |
| Tiruvācakam in English | G. U. Pope, Oxford 1900 | https://archive.org/details/tiruvacagamorsac00maniuoft (Toronto); also Project Madurai PM 0094/0222 | PD / PD (d. 1908) | Pope's own stanza numbering ≠ Tamil verse numbers (`docs/ingest/REGIONAL.md`) — needs a hand concordance | 3 d |
| Marathi saints in English | N. Macnicol, *Psalms of Marāṭhā Saints*, 1919; J. N. Fraser & K. B. Marathe, *Poems of Tukārāma*, 1909–15 | https://archive.org/details/psalmsofmarathas00macnuoft ; https://archive.org/details/poemstukrma00maragoog , https://archive.org/details/india.history.resource.88944 | PD / PD (Macnicol d. 1952); Fraser/Marathe † | selections; Fraser's numbering follows the Indu-prakāś Gāthā, mappable to `tukaram-gatha.mr` 1–600 | 1 d / 3 d |
| Tamil Śaiva saints in English | F. Kingsbury & G. E. Phillips, *Hymns of the Tamil Śaivite Saints*, 1921 | https://archive.org/details/hymnsoftamilsaiv00kinguoft | PD / PD (Phillips d. 1961); Kingsbury † | selections from Tēvāram/Tiruvācakam | 1 d |
| Caitanya-caritāmṛta (Madhya-līlā, partial) | Jadunath Sarkar, *Chaitanya's Life and Teachings*, 1913 | Project Gutenberg #38016 | PD / PD (d. 1958) | proofread PG; only Gauḍīya English option found | 1 d |
| Haṭha-yoga | Pancham Sinh, *Haṭha Yoga Pradīpikā*, SBH 15, 1914/15 | https://archive.org/details/dli.csl.7087 (use this, **not** `hathayogapradipi0000panc`, a 1997 Munshiram reprint) | PD / † | aligns with `hatha-yoga-pradipika.sa.dcs` | 1 d |
| Vaiśeṣika with Śaṅkara Miśra; Nyāya with Vātsyāyana | N. Sinha, SBH 6, 1911 (1923 printing); G. Jha, *Nyāya-sūtras of Gautama* (Indian Thought 1912–19) | https://archive.org/details/thevaiasesikasut00kanauoft ; https://archive.org/details/in.ernet.dli.2015.461557 | PD / Sinha †, Jha PD | completes darśana English | 3 d each |
| Pañcadaśī | Nandalal Dhole, *A Hand-book of Hindu Pantheism*, 1886/1899 | https://archive.org/details/handbookofhindup00madh | PD / PD (d. 1887?) | Advaita prakaraṇa not held in any language | 2 d |
| Purāṇas (Dutt series) | M. N. Dutt, *Garuḍa Purāṇa*, 1908 | https://archive.org/details/in.ernet.dli.2015.33648 (+ .33649, .33651) | PD / PD (d. 1912) | Sanskrit Garuḍa held (validated) | 3 d |
| Matsya Purāṇa | "A Taluqdar of Oudh", SBH 17, 1916–17 | https://archive.org/details/india.history.resource.118363 (Part II) ; https://archive.org/details/in.ernet.dli.2015.274264 (Part I) | PD / † (anonymous) | Sanskrit Matsya held (DCS) | 3 d |

## 3. Sanskrit originals (machine-readable, no OCR)

| Source | What it adds | Licence / rights class | Route | Effort |
|---|---|---|---|---|
| **GRETIL TEI** (existing ingester `gretil_tei.py`) | Not yet ingested though listed: `sa_rAmAnuja-bhagavadgItAbhASya` (Rāmānuja's Gītā-bhāṣya, a better witness than gita/gita), `sa_bhAskara-bhagavadAzayAnusaraNabhAsya` (Bhāskara's Bhedābheda Gītā commentary — the school has nothing held), `sa_abhinavagupta-tantrAloka` (complete; DCS holds an excerpt), `sa_abhinavagupta-IzvarapratyabhijJAvimarzinI`, `sa_pataJjali-yogasUtra-with-bhASya`, `sa_vijJAnezvara-mitAkSarA`, `sa_rUpagosvAmin-ujjvalanIlamaNi`, `sa_aSTAvakragItA`, `sa_svAtmArAma-haThayogapradIpikA`, `sa_kumArila-tantravArttika-2`, `sa_liGgapurANa2` | CC BY-NC-SA 4.0 → personal-use | `https://gretil.sub.uni-goettingen.de/gretil/corpustei/<file>` (HTTP 206 checked today for the first three). **`sa_rAmAnuja-zrIbhASya-1.xml` still returns 404** (checked 2026-12-05) | 0.5 d per file with the existing ingester |
| **SARIT** (`github.com/wujastyk/SARIT-corpus`, file list read today) | `patanjalayogasastra.xml` (Maas' edition of YS + bhāṣya), `vacaspati-tattvavaisaradi.xml`, `vatsyayana-nyayabhasya.xml`, `nyayamanjari.xml`, `prasastapada-padarthadharmasangraha.xml`, `kumarila-tantravarttika.xml`, `manusmrti.xml`, `naradasmrti.xml`, `vijnanesvara-mitaksara.xml`, `astavakragita.xml`, `madhusudanasarasvati-atmabodhaprakarana.xml`, `tulasidasa-ramayanasatika.xml` (251 KB; check extent), `skandapurana.xml`, `brahmapurana.xml` | **CC BY-SA 3.0/4.0 per file** (headers read for 4 files) → **redistributable** (share-alike) | anonymous shallow clone | new ingester ~2 d (TEI close to GRETIL's), then 0.5 d per file |
| **DCS** (`OliverHellwig/sanskrit`, already ingested) | nothing new needed; but DCS "unknown" editions are often excerpts — prefer GRETIL/SARIT full texts where both exist | CC BY 4.0 | — | — |
| **Muktabodha** | Śaiva/Śākta Āgamas and Tantras (the biggest Sanskrit Āgama gap) | e-texts CC BY-NC 4.0 (AI use NC); site terms forbid automated extraction; library behind a Turnstile check | **manual, item by item**, or written request to info@muktabodha.org for a data export | per item |
| Gaps with **no open machine-readable source found**: Śrībhāṣya (GRETIL 404), Madhva's BS-bhāṣya and Upaniṣad bhāṣyas, Vallabha's Aṇubhāṣya, Nimbārka's Vedānta-pārijāta-saurabha, Śrīkaṇṭha's bhāṣya, Govinda-bhāṣya, Lalitā Sahasranāma + Saubhāgya-bhāskara, most minor Upaniṣads | — | sanskritdocuments.org has many of these but is **do-not-ingest** (homepage: "Automated scraping, bulk downloading, database extraction, or ingestion … for … AI models is strictly prohibited without prior written permission"; robots `ai-train=no`) | ask sanskritdocuments for written permission for a private, local, non-training index; or OCR PD Devanagari prints (e.g. Vani Vilas *Works of Sri Sankaracharya*, 1910, IA `wg1063`–`wg1073`) — Devanagari OCR quality on IA is poor | — |

## 4. Gaps with no legally usable English found

* **Vallabha** (Aṇubhāṣya, Subodhinī), **Nimbārka** (Vedānta-pārijāta-saurabha) and **Śrīkaṇṭha**: the English
  translations known (e.g. Roma Bose's Nimbārka, 1940–43) are post-1930 and not PD in the US; no ≤1930 English
  located on IA or PG.
* **Tirumantiram, Jñāneśvarī, Tiruvāymoḻi** (complete): modern English translations only (in copyright).
* **Śiva-sūtra / Spanda** in English: none ≤1930 located in this pass (IA search for "vimarśinī" returned only
  Sanskrit KSTS volumes).
* **Upadeśasāhasrī**: Jagadananda's 1941 translation is not PD in the US.
* Swami Madhavananda's **Bṛhadāraṇyaka with Śaṅkara (1934)** and Purohit/Sivananda Gītās: PD in India only;
  keep in the `excluded-modern` personal bucket if the user, under Indian law, opts in.

## 5. Sources: terms and robots, as checked

| Source | Status today | What to do |
|---|---|---|
| **Internet Archive** | metadata and `/download/<id>/<id>_djvu.txt` answer anonymously; robots.txt disallows only `/control/`, `/report/` (per the Phase I study). Help page: use is "at their own risk". DLI items carry **no rights field**. Some items are in the lending library (`internetarchivebooks`) — use only freely downloadable scans, and only PD editions. | per-item PD reasoning as above; never take modern reprints (e.g. `hathayogapradipi0000panc`, the Hume 2nd ed. `nlsiu.294.59218.hum.6912`, which reads "Second edition, revised 1931 … Reprinted in India 1949") |
| **Project Gutenberg** | `gutenberg.pglaf.org/GUTINDEX.ALL` (9.5 MB, Nov 2026) readable. Relevant ebooks present: Yoga-Vāsiṣṭha (7 vols), Caitanya (#38016), Vidyāpati (#38174). **Not on PG:** SBE 2/14/15/25/38, Hume, any Bhāgavata, Manu, Tulsīdās. | use the PGLAF mirror as the existing ingesters do |
| **Wikisource (en)** | SBE vols 2, 12, 14, 25, 29, 30, 34, 38, 42, 46, 48 are "Index only" (scans, no main-namespace text); SBE 15's BĀU pages are quality 0; SBE 8 Gītā page is marked incomplete. Wikimedia returned errors after 3 anonymous requests. | do not crawl; use dumps if needed; IA OCR is the practical route |
| **sacred-texts.com** | Phase I: every content page behind a Cloudflare challenge; current ToS §4 forbids scraping; site rebuilt by a new owner (URLs now `/book/<slug>/…`). Hare's ISTA notice (non-commercial, notice intact) applied to the old site. | **do not use**; the same PD translations are available from IA/PG |
| **sanskritdocuments.org** | explicit prohibition of scraping/bulk/AI ingestion; `ai-train=no` | do-not-ingest; ask for permission if wanted |
| **Vedic Heritage Portal (IGNCA)** | "can not be reproduced partially or fully, without written permission" | permission request only (recitation audio is unique) |
| **GRETIL** | TEI corpus CC BY-NC-SA; index page readable; directory listing 403 (use the index) | personal-use; existing ingester |
| **SARIT** | git repo public; per-file CC BY-SA | redistributable; new ingester |
| **DCS** | CC BY 4.0 | already ingested |
| **Muktabodha** | CC BY-NC e-texts; no automated extraction; Turnstile | manual or by written permission |
| **IGNCA / university collections** | IGNCA scans appear on IA (`in.gov.ignca.*`) with no rights field; Kerala State Library (`pli.kerala.rare.*`), NLSIU, Toronto/Princeton/UC/Harvard scans also on IA | judge each by edition date, as above |

## 6. Suggested order of work

1. **Week 1 (fast, high value):** #1 Thibaut SBE 38, #2 Hume 1921, #12 Aṣṭāvakra (Richards), #14 Madhavananda,
   #11 Bhakti-sūtras, Jadunath Sarkar; GRETIL additions (Rāmānuja and Bhāskara Gītā-bhāṣyas, Tantrāloka) with the
   existing ingester.
2. **Weeks 2–3 (one generic "IA SBE/OCR" ingester, then volumes):** #4 Manu, #15 dharmasūtras, #7 Woods, #3
   Govindacharya, Telang SBE 8, Müller SBE 15 remainder. Build the OCR cleaner once: running heads, page
   numbers, foot-notes to `extra.footnotes`, SBE transliteration artefacts (`Brahma;za`, `/K/`) recorded, not
   repaired.
3. **Weeks 3–5 (long and multi-volume):** #5 Subba Rau Bhāgavata, #6 Pargiter (with Devī Māhātmya carved out
   as its own edition), #9 Sitarama Sastri/Jha, #10 Vasu-Madhva, #8 Yoga Vāsiṣṭha, #13 Growse; then SARIT.
4. **In parallel, bookkeeping (no new text):** map commentary editions to their catalog commentary works
   (COVERAGE §1, discrepancy 2) so the catalog stops reporting ~16 held commentaries as missing; fix
   CATALOG_REPORT's "400 editions".
5. **Before any of it:** verify the † death dates (Subba Rau, Sitarama Sastri, Govindacharya, V. L. Mitra,
   N. Sinha, Ananthakrishna Sastry) if the user's jurisdiction is India or the EU; all ranked items are PD in
   the US by publication date.
