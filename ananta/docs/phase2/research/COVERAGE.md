# Scripture coverage matrix

*Phase II, wave 0. Measured on 2026-12-05 against `/home/user/ananta-data/library.db` (built 2026-12-04T03:44:37,
build id `2270f47c…`), the 397 `corpus/*.meta.json` files beside it, and `catalog/` as committed. Every number
below was produced by the queries in §6 and can be re-run. Nothing was modified.*

Companion: `ACQUISITION_PLAN.md` (what to fetch next, with licence reasoning).

## 1. Headline counts: reproduced

| Quantity | EXECUTIVE_SUMMARY.md | Measured today | Match |
|---|---|---|---|
| Works in the master catalog | 1,905 | 1,905 (75 exact-id merges, 62 `same_as` folds, 0 corpus-only) | yes |
| Works in the library | 314 | 314 | yes |
| … complete and validated | 138 | 138 | yes |
| … unvalidated | 146 | 146 | yes |
| … partial | 30 | 30 | yes |
| Catalogued, not acquired | (1,422 in CATALOG_REPORT) | 1,422 (+112 uncertain, 57 attested-unavailable) | yes |
| Editions | 397 | 397 (= 397 `.meta.json` files; no orphan either way) | yes |
| Passages | 663,049 | 663,049 (`count(*)` and `sum(n_passages)` agree) | yes |
| Bundled redistributable editions | 80 editions, 47 works, 82,634 passages | 80 / 47 / 82,634 | yes |
| Licence/source records | 58 | 58 entries in `catalog/sources.json` | yes |

**Discrepancies found**

1. `catalog/CATALOG_REPORT.md` line 3 says "The corpus has **400** editions". The corpus and `library.db` hold
   **397**. (The four files in `ananta-data/excluded-modern/` — Sivananda ×2, Purohit, chapter summaries — are
   not in the library; 400 is probably a pre-exclusion count.) `docs/AUDIT.md` also quotes "400 editions,
   654,637 passages" for an earlier build; that is historical and labelled as such.
2. **Commentary works are under-credited by the catalog.** The status rule (`ananta/catalog.py:Catalog.status`)
   looks only at a work's own *original/translation* editions. Commentary editions are stored under the root
   work's id (`work_id = bhagavad-gita`, `kind = commentary`), so the catalog's separate commentary entries stay
   `cataloged-not-acquired` although the text is in the library. At least **16** catalogued commentary works are
   held but counted as not acquired:
   * `brahma-sutra-shankara-bhashya` (Sanskrit complete via GRETIL; English 1.1–2.2 via Thibaut),
   * `shri-bhashya` (complete English, Thibaut SBE 48),
   * Śaṅkara on 8 Upaniṣads: `upanishad-bhashya-shankara-{isha,aitareya,chandogya,brihadaranyaka,prashna,taittiriya,mandukya}`, `kathopanishad-bhashya-shankara`,
   * Gītā: `gita-bhashya-shankara`, `gita-bhashya-ramanuja`, `gita-bhashya-madhva`, `gitarthasangraha-abhinavagupta`,
     `subodhini-shridhara`, `gudharthadipika` (Sanskrit, from the gita/gita dataset).

   The headline "314 in the library" is therefore an *under*-count of roughly 16 works by the catalog's own
   counting rules. This is a bookkeeping bug, not a data gap; fixing it needs a `commentary_on`/author mapping
   from commentary editions to commentary work ids (a crosswalk entry per edition), not new text.
3. **"In the library" overstates some works.** `devi-mahatmya` counts as acquired on 15 DCS verses (one chapter
   fragment); `skanda-purana` on 25 DCS chapters; `shiva-purana` on books 1 and 7 only; `ramcharitmanas` on
   Bālakāṇḍa + part of Ayodhyākāṇḍa (443 passages); `tukaram-gatha` on abhaṅgas 1–600 of ~4,600. The status
   rules call these "unvalidated" or "partial", which is correct but easy to misread as coverage.

## 2. What "usable in conversation" means here

`ananta/library.py:_retrieval_scope` decides which editions feed the guide. In the built database:

| retrieval | lang | editions | passages |
|---|---|---|---|
| conversation | en | 39 | 32,083 |
| conversation | sa | 172 (155 originals, 17 commentaries) | 397,310 |
| study | en | 6 (Griffith ṚV, Swarupananda, Mahadeva Sastri verses, Tawney, Arnold Hitopadeśa, Ryder) | 18,413 |
| study | all other languages (ta, gu, mr, kn, te, awa) | 58 | 57,146 |
| study | sa | 122 | 158,147 |

The 172 Sanskrit "conversation" editions carry an explicit `retrieval=conversation` note from their ingesters,
which overrides the language rule. In practice they do not reach the model through dense/BM25 chunk retrieval:
`chunks` holds **no Sanskrit rows** (chunk languages: en 29,781, ta 16,205, te 4,636, kn 3,237, mr 2,281,
gu 619, awa 452). So the effective conversational corpus is the **21 works / 39 English editions / ~5.07 M
words** in English chunks — and it is lopsided:

| Work | share of English conversation-chunk words |
|---|---|
| Mahābhārata (Ganguli, Milman) | 52.9 % |
| Rāmāyaṇa (Dutt, Griffith, Milman) | 19.6 % |
| Brahmasūtra (Thibaut: Śaṅkara 1.1–2.2, Rāmānuja complete) | 9.1 % |
| Harivaṃśa (Dutt) | 6.2 % |
| Bhagavad Gītā (Besant, Telang, Judge, Arnold, Śaṅkara/Mahadeva Sastri) | 3.4 % |
| Viṣṇu Purāṇa (Dutt) | 3.0 % |
| all 7 Upaniṣads + Aitareya Āraṇyaka together | 1.4 % |
| everything else (Sarvadarśana, Kural, Vivekananda, Yoga-sūtra, Yājñavalkya, Kabīr, Mārkaṇḍeya 7–8) | 4.4 % |

The 21 works: aitareya-aranyaka, aitareya-upanishad, bhagavad-gita, brahma-sutra, chandogya-upanishad,
harivamsha, isha-upanishad, katha-upanishad, kena-upanishad, mahabharata, markandeya-purana (Wortham, 9
passages), mundaka-upanishad, prashna-upanishad, ramayana-valmiki, sarvadarshana-sangraha, songs-of-kabir,
tirukkural, vishnu-purana, vivekananda-jnana-yoga-2, yajnavalkya-smriti, yoga-sutra.

**No English in conversation scope at all for:** the Bhāgavata Purāṇa, any Śākta text (Devī Māhātmya, Lalitā,
Devī Bhāgavata, Saundaryalaharī), Manusmṛti and the dharmasūtras, any Āgama/Tantra, any Nyāya/Vaiśeṣika/
Mīmāṃsā/Sāṃkhya text, the Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara and Māṇḍūkya Upaniṣads, any Dvaita,
Śuddhādvaita, Dvaitādvaita or Gauḍīya text, the Yoga Vāsiṣṭha, the Rāmcaritmānas, the Ālvārs, Nāyanmārs,
Vacanas, and the Marathi and Gujarati saints. Kabīr (Tagore) and the Kural are the only bhakti/regional English.

## 3. The matrix

Branches are assigned from catalog `category`, `tradition` and `upanishad_class` (rules in §6.3); each of the
1,905 catalog works is in exactly one row. "English works usable in conversation" = works with at least one
English edition whose `retrieval='conversation'` (number of such editions / their passages).

| Branch | Catalogued | In library (valid./unval./partial) | Not acq. | Uncertain / unavailable | Editions | Passages | Edition languages | English works usable in conversation (eds / passages) |
|---|---|---|---|---|---|---|---|---|
| Vedic Saṃhitās (+ padapāṭhas) | 32 | 9 (2/7/0) | 10 | 4 / 9 | 10 | 63,358 | sa 9, en 1 | 0 (0 / 0) |
| Brāhmaṇas | 47 | 10 (0/10/0) | 11 | 0 / 26 | 10 | 29,727 | sa 10 | 0 (0 / 0) |
| Āraṇyakas | 5 | 4 (0/3/1) | 0 | 1 / 0 | 5 | 4,506 | sa 4, en 1 | 1 (1 / 556) |
| Upaniṣads — principal | 13 | 12 (10/2/0) | 1 | 0 / 0 | 36 | 7,652 | sa 23, en 13 | 7 (13 / 1,762) |
| Upaniṣads — minor | 167 | 8 (3/5/0) | 159 | 0 / 0 | 8 | 800 | sa 8 | 0 (0 / 0) |
| Vedāṅgas, kalpa-sūtras, ancillary | 123 | 37 (0/37/0) | 82 | 2 / 2 | 37 | 43,048 | sa 37 | 0 (0 / 0) |
| Vedic bhāṣyas (Sāyaṇa etc.) | 34 | 2 (0/2/0) | 32 | 0 / 0 | 2 | 133 | sa 2 | 0 (0 / 0) |
| Itihāsa (MBh, Rām, Harivaṃśa, sections) | 46 | 3 (3/0/0) | 43 | 0 / 0 | 9 | 117,033 | en 6, sa 3 | 3 (6 / 18,538) |
| Gītās (Bhagavad Gītā and other Gītās) | 54 | 3 (2/1/0) | 51 | 0 / 0 | 23 | 13,725 | sa 16, en 7 | 1 (5 / 1,792) |
| Mahāpurāṇas | 66 | 15 (7/5/3) | 51 | 0 / 0 | 21 | 140,822 | sa 19, en 2 | 2 (2 / 980) |
| Upapurāṇas & māhātmyas | 80 | 5 (2/3/0) | 45 | 30 / 0 | 6 | 13,984 | sa 6 | 0 (0 / 0) |
| Dharmasūtras / Dharmaśāstra (+ Arthaśāstra) | 75 | 16 (1/14/1) | 39 | 17 / 3 | 17 | 19,329 | sa 16, en 1 | 1 (1 / 702) |
| Śaiva Āgama / Tantra | 88 | 17 (7/8/2) | 53 | 18 / 0 | 18 | 16,312 | sa 17, ta 1 | 0 (0 / 0) |
| Vaiṣṇava Āgama (Pāñcarātra, Vaikhānasa) | 75 | 7 (4/1/2) | 51 | 17 / 0 | 8 | 16,966 | sa 8 | 0 (0 / 0) |
| Śākta Tantra / Śrīvidyā | 77 | 4 (0/4/0) | 56 | 17 / 0 | 4 | 1,073 | sa 4 | 0 (0 / 0) |
| Yoga texts & Nātha/haṭha (incl. Mokṣopāya) | 34 | 6 (1/5/0) | 24 | 3 / 1 | 6 | 28,044 | sa 6 | 0 (0 / 0) |
| Darśana — Śaiva philosophy (Pratyabhijñā, Siddhānta) | 67 | 14 (8/6/0) | 45 | 2 / 6 | 17 | 4,078 | sa 17 | 0 (0 / 0) |
| Darśana — Sāṃkhya, Yoga, Nyāya, Vaiśeṣika, Mīmāṃsā | 97 | 16 (4/12/0) | 78 | 0 / 3 | 18 | 9,166 | sa 16, en 2 | 1 (2 / 525) |
| Vedānta (sūtra, bhāṣyas, prakaraṇas, doxography) | 205 | 19 (17/2/0) | 181 | 0 / 5 | 27 | 27,973 | sa 21, en 6 | 3 (6 / 4,488) |
| Stotra / sahasranāma / embedded hymns (incl. Devī Māhātmya) | 113 | 23 (19/4/0) | 89 | 0 / 1 | 25 | 1,458 | sa 25 | 0 (0 / 0) |
| Bhakti, sectarian & regional literature | 326 | 68 (44/5/19) | 257 | 1 / 0 | 71 | 66,622 | ta 34, gu 12, sa 11, mr 5, en 3, kn 3, te 2, awa 1 | 2 (3 / 2,740) |
| Kāvya, kathā, subhāṣita, drama, other | 81 | 16 (4/10/2) | 64 | 0 / 1 | 19 | 37,240 | sa 16, en 3 | 0 (0 / 0) |
| **Total** | **1,905** | **314** (138/146/30) | 1,422 | 112 / 57 | 397 | 663,049 | | 21 (39 / 32,083) |

### 3.1 Notes per branch (what is held, how good, biggest gaps)

**Vedic Saṃhitās.** Held: Ṛgveda Śākala (DCS, complete, validated; Griffith English 10,532 verses but
*study* scope because unproofread), Ṛgveda Khilāni, Sāmaveda Kauthuma (GRETIL, complete; rights class
`restricted` because the 1998 contributor's notice forbids modification), Atharvaveda Śaunaka and Paippalāda,
Vājasaneyi Mādhyandina, Taittirīya, Maitrāyaṇī and Kāṭhaka Saṃhitās (all DCS, completeness unknown). Gaps:
Kāṇva Saṃhitā, Jaiminīya Sāmaveda, padapāṭhas; **no conversational English for any Veda** (Griffith ṚV is
study-only; Griffith AV/SV/YV, Whitney AV, Keith TS absent). Recitation/accent is not represented.

**Brāhmaṇas / Āraṇyakas.** Ten Brāhmaṇas and four Āraṇyakas in DCS Sanskrit (unvalidated). Only English:
Müller's Aitareya Āraṇyaka (partial). Gap: Eggeling's Śatapatha (SBE 12–44), Keith's Aitareya/Kauṣītaki
(HOS 25). 26 Brāhmaṇas are catalogued as lost/fragmentary.

**Principal Upaniṣads.** 12 of 13 held (Maitrāyaṇīya not held; Kena held only in English, no Sanskrit edition). English (Müller SBE 1/15 and
Paramananda 1919) for Īśā, Kena, Kaṭha, Praśna, Muṇḍaka, Chāndogya, Aitareya. **Missing English:
Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Māṇḍūkya (+Kārikā), Kauṣītaki, Maitrī.** Śaṅkara's Sanskrit
bhāṣyas held for 8 Upaniṣads (GRETIL; several marked "not proofread" by GRETIL); none in English except
Paramananda's own comments. No Madhva or Rāmānuja-school Upaniṣad commentary in any language.

**Minor Upaniṣads.** 8 of 167 (Kaivalya, Garbha, Amṛtabindu*, Amṛtanāda, Atharvaśiras, Nādabindu,
Śivasaṅkalpa, Śiva). *`amritabindu-upanishad.sa.dcs` actually contains the Amṛtanāda opening (catalog report).
The 108-Upaniṣad Muktikā canon is essentially absent; the main open sources (sanskritdocuments.org) are
`do-not-ingest`.

**Vedāṅgas / kalpa.** 37 DCS texts (14 śrauta-, 15 gṛhya-sūtras, Aṣṭādhyāyī, Kāśikā fragment, Nirukta,
Vedāṅga-jyotiṣa …), all Sanskrit, all study scope. Low guidance value; Oldenberg's SBE 29/30 English absent.

**Itihāsa.** Mahābhārata (DCS critical edition complete + Ganguli complete), Rāmāyaṇa (DCS CE + Dutt complete +
Griffith partial), Harivaṃśa (DCS + Dutt). This is the strongest branch. 43 "sections" catalogued separately
(e.g. Sanatsujātīya, Anugītā, Vidura-nīti, Viṣṇu-sahasranāma) are *physically present inside* the epics but
counted not-acquired because no section editions exist; the alignment between Ganguli's vulgate sections and
CE adhyāyas is not built, so a section cannot be cited in both.

**Gītās.** Bhagavad Gītā: Sanskrit + 13 Sanskrit commentaries (gita/gita, study scope, not validated) + 6
English translations (Besant complete/validated; Telang, Judge, Arnold, Mahadeva Sastri, Swarupananda partial or
OCR) + Śaṅkara's bhāṣya in English (Mahadeva Sastri 1901, uncorrected OCR). Devī Gītā (GRETIL) and Aṣṭāvakra
Gītā (DCS) Sanskrit only. 51 other Gītās (Uddhava, Anu, Avadhūta, Ribhu, Śiva, Gaṇeśa …) not held.

**Mahāpurāṇas.** 15 of 18 held in Sanskrit, with real gaps: Śiva (books 1, 7 only), Skanda (25 chapters),
Vāmana (partial), Mārkaṇḍeya (chs. 1–93), Varāha (39 passages), Liṅga (DCS only; GRETIL file not fetched).
Not held: Padma, Brahmavaivarta, Bhaviṣya, Vāyu and the Nepalese-recension Skandapurāṇa (as catalogued). **English: only Viṣṇu
(Dutt) and 9 passages of Mārkaṇḍeya (Wortham). No English Bhāgavata** — the most-quoted Purāṇa in living
practice.

**Upapurāṇas / māhātmyas.** Revākhaṇḍa, Saromāhātmya, Narasiṃha, Kālikā, Gokarṇa — Sanskrit only. Devī
Bhāgavata (Vijñānānanda English 1921–22 exists, PD) absent; 30 upapurāṇas are "uncertain".

**Dharma.** Manusmṛti (DCS, complete, validated) and 4 dharmasūtras, Yājñavalkya, Nārada, Parāśara, Viṣṇu,
Kātyāyana smṛtis (DCS, unvalidated) in Sanskrit. English: only Röer & Montriou's Yājñavalkya (Book II +
selections, 1859). **Bühler's Manu (SBE 25) and dharmasūtras (SBE 2, 14), Jolly's Viṣṇu/Nārada (SBE 7, 33)
absent.** Commentaries (Medhātithi, Kullūka, Mitākṣarā) absent except Parāśara-Mādhavīya (DCS).

**Āgamas/Tantras.** Śaiva: 17 works (Svacchanda, Mālinīvijayottara, Kubjikāmata, Vijñānabhairava,
Parātrīśikā, Kiraṇa (partial), Mṛgendra, Tantrāloka (DCS excerpt, 2,726 passages), Tantrasāra …), plus
Tirumantiram (Tamil, partial). Vaiṣṇava: Pauṣkara (partial), Jñānāmṛtasāra, Viṣvaksena, Prakāśa, Sātvata,
Brahma-saṃhitā (partial), Bhṛgu (Vaikhānasa). Śākta: Mātṛkābheda, Toḍala, Paraśurāma-kalpasūtra, Mahācīna —
all DCS, all study scope. **No English for any Āgama or Tantra.** Muktabodha (the main Śaiva/Śākta
e-text library) is manual-only by its terms.

**Darśanas.** Sūtras held in Sanskrit for all six (Sāṃkhya-kārikā and -sūtra, Yoga-sūtra, Nyāya-sūtra,
Vaiśeṣika-sūtra, Mīmāṃsā-sūtra, Brahma-sūtra), with Vyāsa, Vātsyāyana (86 passages only), Śabara (1,754),
Gauḍapāda, Tattvakaumudī (20), Vācaspati (17), Bhoja (75) as DCS excerpts. English only for Yoga-sūtra
(Johnston 1912, a theosophical rendering) and the Sarvadarśana-saṃgraha (Cowell & Gough). Gaps: Woods (HOS 17,
Yoga with Vyāsa and Vācaspati), Jha's Nyāya-sūtra with Vātsyāyana, Sinha's Vaiśeṣika, Colebrooke/Wilson
Sāṃkhya-kārikā — all PD.

**Vedānta by school** (overlay; counts by catalog `tradition`, then commentary editions added by hand because
of discrepancy 2):

| School | Catalogued | In library (catalog) | Also held as commentary editions under root works | English usable in conversation |
|---|---|---|---|---|
| Advaita | 73 | 10 (Māṇḍūkya-kārikā, Upadeśasāhasrī, Vivekacūḍāmaṇi, Brahmasiddhi, Siddhāntabindu, Bodhasāra, Paramārthasāra (Ādiśeṣa), Aṣṭāvakra Gītā, Sarvadarśana, Vivekananda) | Śaṅkara BSBh (sa complete; en 1.1–2.2), Śaṅkara on 8 Upaniṣads (sa), on the Gītā (sa; en Mahadeva Sastri OCR), Ānandagiri, Madhusūdana, Śrīdhara, Nīlakaṇṭha, Dhanapati on the Gītā (sa) | Thibaut/Śaṅkara BS 1.1–2.2; Mahadeva Sastri Gītā-bhāṣya; Sarvadarśana; Vivekananda |
| Viśiṣṭādvaita / Śrīvaiṣṇava | 59 | 8 (Yāmuna's Ātmasiddhi, Īśvarasiddhi, Saṃvitsiddhi, Gītārthasaṃgraha, Stotraratna, Catuḥślokī; Vedārthasaṃgraha; Haṃsasandeśa) + 24 Divya Prabandham works (Tamil, study) | Rāmānuja's Śrībhāṣya (en, Thibaut, complete), Rāmānuja and Vedānta Deśika on the Gītā (sa) | Śrībhāṣya (Thibaut) only |
| Dvaita (Mādhva) | 55 | 3 (Anuvyākhyāna, MBh-tātparya-nirṇaya, Kṛṣṇāmṛta-mahārṇava) | Madhva and Jayatīrtha on the Gītā (sa) | **none** |
| Śuddhādvaita (Puṣṭimārga) | 24 | 0 | "Vallabha" and Puruṣottama's Amṛtataraṅgiṇī on the Gītā (sa) | **none** |
| Dvaitādvaita (Nimbārka) | 14 | 1 (Kramadīpikā) | — | **none** |
| Acintya-bhedābheda (Gauḍīya) | 41 | 5 (Ṣaṭ-sandarbha, Bhakti-rasāmṛta-sindhu, Laghu-bhāgavatāmṛta, Rādhākṛṣṇārcana-dīpikā, Caitanya-candrāmṛta) | Jīva on the Brahma-saṃhitā (sa) | **none** |
| Bhedābheda (Bhāskara) / Śivādvaita / Vīraśaiva | 4 / 8 | 0 / 0 | — | none |

Biggest Vedānta gaps: Śaṅkara BSBh 2.3–4.4 in English (Thibaut SBE 38); Śaṅkara's Upaniṣad bhāṣyas in English;
Rāmānuja's Gītā-bhāṣya in English; anything Mādhva, Vallabha, Nimbārka or Gauḍīya in English; Sanskrit
Śrībhāṣya (GRETIL file 404), Madhva's BS-bhāṣya, Vallabha's Aṇubhāṣya, Nimbārka's Vedānta-pārijāta-saurabha,
Baladeva's Govinda-bhāṣya, Śrīkaṇṭha's bhāṣya.

**Bhakti and regional** (overlay by original language; works / in library (val./unval./partial) / passages /
English works in conversation):

| Language | Catalogued | In library | Passages | English in conversation |
|---|---|---|---|---|
| Tamil | 122 | 35 (26/0/9) | 34,734 | 1 (Kural, Pope + Drew–Lazarus, 2,640 passages; both partial) |
| Marathi | 24 | 5 (3/0/2) | 10,367 | 0 |
| Kannada | 20 | 3 (0/0/3) | 3,257 | 0 |
| Telugu | 20 | 2 (0/0/2) | 10,342 | 0 |
| Gujarati | 19 | 12 (9/0/3) | 593 | 0 |
| Awadhi | 9 | 1 (0/0/1) | 443 | 0 |
| Hindi (Kabīr, via Tagore's English) | 7 | 1 | 100 | 1 |
| Braj, Bengali, Maṇipravāḷam, Malayalam, Oriya, Assamese, others | 75 | 0 | 0 | 0 |

Held: 24 Divya Prabandham compositions incl. Tiruvāymoḻi (complete, validated), Tēvāram (3 saints, partial),
Tiruvācakam, Tiruppukaḻ, Periya Purāṇam (partial), Kamba Rāmāyaṇam (partial), Tirumantiram (partial),
Tirukkuṟaḷ; Jñāneśvarī (unchecked), Tukārām 1–600, Manāce Ślok, Karuṇāṣṭake, Cāṅgdev Pāsaṣṭī; Basavaṇṇa,
Akka Mahādevī, Allama vacanas (partial); Pōtana Bhāgavatamu (partial), Vēmana; Narsinh Mehtā, Premānand,
Akho, Dayārām (small); Rāmcaritmānas (first 1½ kāṇḍas). **All regional originals are study scope (no English),**
so the guide cannot cite the Ālvārs, Nāyanmārs, Vacanakāras, Jñāneśvar, Tukārām, Tulsīdās, Narsinh Mehtā or
Mīrābāī (Mīrā: nothing held at all) in conversation. Braj (Sūrdās), Bengali (Caitanya-caritāmṛta,
Rāmprasād), Assamese (Śaṅkaradeva) are entirely absent.

**Śākta** (overlay: tradition contains `shakta`/`sri-vidya`, or category `tantra-shakta`/`sri-vidya`):
137 catalogued, 10 in library (Devī Gītā, Devī Māhātmya [15-verse fragment], Kālikā Purāṇa, Saundaryalaharī,
Śyāmalā-daṇḍaka, Abhirāmi Antāti [Tamil], Mātṛkābheda, Toḍala, Paraśurāma-kalpasūtra, Mahācīna), 2,131
passages, **0 English**. The Sanskrit Devī Māhātmya is in fact present inside `markandeya-purana.sa.gretil`
(chs. 1–93) but not carved out as the `devi-mahatmya` work. Not held: Lalitā Sahasranāma (+Bhāskararāya),
Lalitopākhyāna, Devī Bhāgavata, Tripurā-rahasya, Kulārṇava, Mahānirvāṇa, Śākta Upaniṣads.

## 4. The five biggest gaps (for guidance)

1. **English for the core Vedānta commentaries.** Only Thibaut's two Brahmasūtra volumes (Śaṅkara half-done)
   and a garbled OCR of Śaṅkara's Gītā-bhāṣya. Nothing in English from Mādhva, Vallabha, Nimbārka or Gauḍīya
   schools, and nothing of Śaṅkara on the Upaniṣads — yet the guide's stated aim is to show schools side by
   side.
2. **The Bhāgavata Purāṇa (and Purāṇas generally) in English.** 0 English passages for the Bhāgavata; Purāṇic
   English is Dutt's Viṣṇu Purāṇa and 9 passages of Mārkaṇḍeya.
3. **Upaniṣads in English beyond Müller's seven.** Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara, Māṇḍūkya, Kauṣītaki,
   Maitrī have no English; the Upaniṣads are 1.4 % of conversational words.
4. **Śākta and devotional/regional literature in English.** Devī Māhātmya, Lalitā, Rāmcaritmānas, Ālvārs,
   Nāyanmārs, Marathi/Gujarati/Hindi saints: none usable in conversation.
5. **Dharma and darśana in English with classical commentary.** No Manu (Bühler), no dharmasūtras, no Woods
   Yoga-bhāṣya, no Nyāya/Vaiśeṣika/Mīmāṃsā — and most Sanskrit darśana commentaries are short DCS excerpts.

## 5. Quality caveats on what is held

* 164 editions have `completeness = unknown` and `validated = 0` — almost all DCS. DCS files are lemmatised
  excerpts chosen for the treebank; "unknown" frequently means "a few chapters".
* Sanskrit commentaries from gita/gita (13) are study scope and unvalidated; several GRETIL Śaṅkara
  commentaries carry GRETIL's own "not proofread" warning.
* Known e-text defects: Ganguli (4 missing headings, Ādi 175–177 scrambled), Mahadeva Sastri OCR, Griffith ṚV
  (1,023 hymn pages are an older plain e-text without notes; I.179 absent), Tirukkuṟaḷ Pope (671–680 missing),
  Tukārām 601+ refused as garbled.

## 6. Queries and method

### 6.1 Headline counts

```sql
-- library.db, opened read-only
SELECT count(*) FROM editions;                                   -- 397
SELECT count(*) FROM passages;                                   -- 663049
SELECT sum(n_passages) FROM editions;                            -- 663049
SELECT count(DISTINCT work_id) FROM editions;                    -- 314
SELECT count(*), count(DISTINCT work_id), sum(n_passages)
  FROM editions WHERE rights_class='redistributable';            -- 80 | 47 | 82634
SELECT completeness, validated, count(*) FROM editions GROUP BY 1,2;
  -- complete/1 172, complete/0 14, partial/1 27, partial/0 20, unknown/0 164
SELECT retrieval, lang, count(*), sum(n_passages) FROM editions GROUP BY 1,2;   -- §2 table
SELECT lang, count(*) FROM chunks GROUP BY 1;                    -- no 'sa' rows
SELECT * FROM meta;                                              -- built_at 2026-12-04T03:44:37
```

```python
# work-level statuses: the catalog's own code, pointed at the data directory
# ANANTA_HOME=/home/user/ananta-data python3 -c "from ananta.catalog import Catalog; print(Catalog().summary())"
# -> works 1905, by_status {acquired-validated 138, acquired-unvalidated 146, partial 30,
#    cataloged-not-acquired 1422, uncertain 112, attested-unavailable 57}, duplicate_ids_merged 75, duplicates_folded 62
```

Meta files: `glob('/home/user/ananta-data/corpus/*.meta.json')` = 397, set-equal to `editions.edition_id`.

### 6.2 English conversation share

```sql
SELECT e.work_id, sum(c.words) FROM chunks c JOIN editions e USING(edition_id)
 WHERE e.lang='en' AND e.retrieval='conversation' GROUP BY 1 ORDER BY 2 DESC;   -- total 5,065,131 words
```

### 6.3 Branch assignment (exclusive, applied in this order)

Script used: a 120-line Python file run with `ANANTA_HOME=/home/user/ananta-data` from the repo root
(kept outside the repository). It loads `ananta.catalog.Catalog`, resolves every edition's `work_id`
with `Catalog.resolve`, and assigns each catalog work by `category` (then `tradition`):

| Row | Rule |
|---|---|
| Saṃhitās | `veda-samhita`, `padapatha` |
| Brāhmaṇas / Āraṇyakas | `brahmana` / `aranyaka` |
| Upaniṣads | `upanishad`; principal iff `upanishad_class == 'principal'` |
| Vedāṅgas | `vedanga`, `shrauta-sutra`, `grihya-sutra`, `shulba-sutra`, `pratishakhya`, `anukramani`, or `other` with tradition `vedic` |
| Vedic bhāṣyas | `vedic-commentary` with tradition `vedic` |
| Itihāsa | `itihasa`, `itihasa-section`, `embedded-dialogue`, `other`+`itihasa` |
| Gītās | `gita` |
| Mahāpurāṇas / Upapurāṇas | `purana-maha`, `purana-maha-section` / `purana-upa`, `mahatmya`, `purana-sthala` |
| Dharma | `dharmasutra`, `dharma-sutra`, `smriti`, `dharma-commentary`, `dharma-digest`, `arthashastra` |
| Āgama/Tantra | Śaiva `agama-shaiva`, `tantra-shaiva`, `agama-shaiva-tamil-shastra`; Vaiṣṇava `pancharatra-samhita`, `vaikhanasa`; Śākta `tantra-shakta`, `sri-vidya`; Yoga/Nātha `nath`, `yoga-text` |
| Darśana | `darshana-*`, `vedanta-*`, or `other`/`vedic-commentary` with a Vedānta tradition; split into Śaiva (tradition kashmir/krama/shaiva/pashupata/virashaiva), Vedānta (vedanta/dvaita/madhva/vaishnava/gaudiya/pushti/nimbarka/bhedabheda/shakta or category `vedanta-*`), else the other darśanas |
| Stotra | `stotra`, `ashtakam`, `sahasranama`, `embedded-text` |
| Bhakti & regional | devotional/kirtana/abhang/vachana/akhyana/philosophical-poem/hagiography/ramayana-retelling/regional-epic/regional-purana/bhakti-sutra/niti, and remaining `other` |
| Kāvya etc. | everything else (`kavya`, `drama`, `katha`, `subhashita`, `adjacent-literature`) |

Overlays (§3.1) are not exclusive: Vedānta schools by `tradition` substring, Śākta by `tradition`/category,
regional by `original_language`. Category labels are inherited from the catalog with its known
inconsistencies (CATALOG_REPORT "Labels are inconsistent"), so row boundaries are approximate by a few works;
totals are exact.
