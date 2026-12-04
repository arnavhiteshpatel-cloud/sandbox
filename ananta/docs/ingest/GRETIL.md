# GRETIL ingester

Code: `ananta/ingest/gretil.py`, which holds the segmenter, validation and `run()`. It uses two helper modules:

* `ananta/ingest/gretil_tei.py` parses the TEI files.
* `ananta/ingest/gretil_texts.py` holds one `Text` config per edition family.

Source: GRETIL (Göttingen Register of Electronic Texts in Indian Languages, SUB Göttingen).

* TEI files come from `https://gretil.sub.uni-goettingen.de/gretil/corpustei/<file>.xml`.
* The independent plain-text transformations used for spot checks come from `.../corpustei/transformations/plaintext/<file>.txt`.

All downloads go through `ananta.ingest.fetch.get` (robots.txt, at least 1 s per host, `raw/` cache).

```
export ANANTA_HOME=/home/user/ananta-data
python3 -c "from ananta.ingest import gretil; print(len(gretil.run()))"         # all; rewrites logs/gretil_report.json
python3 -c "from ananta.ingest import gretil; gretil.run(only=['bhagavata-purana'])"   # by work id or GRETIL file key
```

The ingester is idempotent: it re-reads from the `raw/` cache, and the full run takes a few minutes once the cache is filled. The last full run produced 110 editions, all of them validated (93 original-text editions and 17 commentaries, 199,085 passages). The per-edition report is in `$ANANTA_HOME/logs/gretil_report.json`.

## robots.txt and terms

* `https://gretil.sub.uni-goettingen.de/robots.txt` returns 404 (no robots file), so all paths are allowed. `fetch.get` treats a 4xx robots.txt as "allow".
* The GRETIL index page (`gretil.html`, last updated 10.09.2020) has no separate terms-of-use page.
* Every TEI file carries the same statement in `<availability>`, verbatim:

  > "This e-text was provided to GRETIL in good faith that no copyright rights have been infringed. If anyone
  > wishes to assert copyright over this file, please contact the GRETIL management at
  > gretil(at)sub(dot)uni-goettingen(dot)de. The file will be immediately removed pending resolution of the claim."

  It is followed by `<licence target="https://creativecommons.org/licenses/by-nc-sa/4.0/">`:

  > "Distributed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License."

* The older HTML versions add: "THIS GRETIL TEXT FILE IS FOR REFERENCE PURPOSES ONLY! COPYRIGHT AND TERMS OF USAGE AS FOR SOURCE FILE."

Each edition's `license` field stores these sentences verbatim, as read from its own file. It also stores any contributor statement found in the legacy header:

* **Agni- and Śivapurāṇa:** "Input by Jun TAKASHIMA Database copyright (C) Jun TAKASHIMA 2001 % Read ``license.txt'' for terms of permission of use." The `license.txt` it refers to is not part of the GRETIL file.
* **Sāmaveda:** "Copyright (C) 1998 Anshuman Pandey This document may only be used for academic and scholarly purposes. No modification of this document is in any way authorized. Any publication or other use of this document requires written consent of the editor."

**rights_class decisions**

* **`personal-use` (109 editions).** The licence is NC-SA, and GRETIL explicitly disclaims having verified the rights in the underlying printed editions. Many of those printed editions are recent critical editions, for example Goodall's Kiraṇa (1998) and the Slaje / Krause-Stinner Mokṣopāya (Akademie der Wissenschaften, Mainz).
* **`restricted` (1 edition): `samaveda-kauthuma.sa.gretil`.** Pandey's terms require written consent for any use other than academic use and forbid modification. The edition is kept for private study only and must never be exported.

**Attribution** (each edition's `attribution` field) names:

* the e-text contributor, as given in the TEI `<respStmt>` or legacy header, or "n.n." where GRETIL names none;
* GRETIL / SUB Göttingen and the TEI converters;
* the printed edition, as stated in the file.

The full GRETIL header is in `notes`: TEI title and author, version date, printed-edition statement, encoding and GRETIL's own notes. `source_id` is `gretil`.

## Editions ingested

Edition ids follow `<work>.sa.gretil` and `<work>.cm.sa.<commentator>.gretil`. Work ids reuse the DCS/catalogue ids where the work exists, for example `bhagavata-purana`, `agni-purana`, `brahma-sutra`, `katha-upanishad`, `mimamsa-sutra`. The Brahmasūtra mūla appears twice, for two reasons:

* `brahma-sutra.sa.gretil` is the plain sūtrapāṭha.
* `brahma-sutra.sa.gretil-shankara` is the sūtra text as embedded in Śaṅkara's bhāṣya file. It aligns with `brahma-sutra.cm.sa.shankara.gretil`.

The Paramārthasāra of Abhinavagupta appears twice for the same reason:

* `paramarthasara-abhinavagupta.sa.gretil` is the plain text.
* `paramarthasara-abhinavagupta.sa.gretil-yogaraja` is the mūla from Yogarāja's commentary file. It aligns with `.cm.sa.yogaraja.gretil`.

"Numbered" counts passages with a numeric citation ref, which is what validation counts. The remaining passages are headings, colophons, introductions, attributions and loose prose.

| Edition id | GRETIL file | Passages | Numbered | Completeness | Rights |
|---|---|---:|---:|---|---|
| `isha-upanishad.sa.gretil` | `sa_IzopaniSad-or-IzAvAsyopaniSadkANva-recension-comm` | 18 | 18 | complete | personal-use |
| `isha-upanishad.cm.sa.shankara.gretil` | `sa_IzopaniSad-or-IzAvAsyopaniSadkANva-recension-comm` | 19 | 19 | complete | personal-use |
| `prashna-upanishad.sa.gretil` | `sa_praznopaniSad-comm` | 67 | 67 | complete | personal-use |
| `prashna-upanishad.cm.sa.shankara.gretil` | `sa_praznopaniSad-comm` | 68 | 68 | complete | personal-use |
| `mandukya-upanishad.sa.gretil` | `sa_mANDUkyopaniSad-comm` | 12 | 12 | complete | personal-use |
| `mandukya-upanishad.cm.sa.shankara.gretil` | `sa_mANDUkyopaniSad-comm` | 13 | 13 | complete | personal-use |
| `mandukya-karika.cm.sa.shankara.gretil` | `sa_mANDUkyopaniSad-comm` | 200 | 200 | complete | personal-use |
| `mandukya-karika.sa.gretil` | `sa_gauDapAda-AgamazAstra` | 222 | 211 | complete | personal-use |
| `kaivalya-upanishad.sa.gretil` | `sa_kaivalyopaniSad` | 32 | 26 | complete | personal-use |
| `shivasankalpa-upanishad.sa.gretil` | `sa_zivasaMkalpopaniSad` | 28 | 28 | complete | personal-use |
| `shiva-upanishad.sa.gretil` | `sa_zivopaniSad` | 633 | 625 | complete | personal-use |
| `aitareya-upanishad.sa.gretil` | `sa_aitareyopaniSad-comm` | 33 | 33 | complete | personal-use |
| `aitareya-upanishad.cm.sa.shankara.gretil` | `sa_aitareyopaniSad-comm` | 28 | 28 | complete | personal-use |
| `brihadaranyaka-upanishad.sa.gretil` | `sa_bRhadAraNyakopaniSadkANva-recension-comm` | 442 | 442 | complete | personal-use |
| `brihadaranyaka-upanishad.cm.sa.shankara.gretil` | `sa_bRhadAraNyakopaniSadkANva-recension-comm` | 388 | 388 | complete | personal-use |
| `chandogya-upanishad.sa.gretil` | `sa_chAndogyopaniSad-comm` | 623 | 623 | complete | personal-use |
| `chandogya-upanishad.cm.sa.shankara.gretil` | `sa_chAndogyopaniSad-comm` | 546 | 546 | complete | personal-use |
| `taittiriya-upanishad.sa.gretil` | `sa_taittirIyopaniSad-zaMkarabhASya` | 85 | 51 | complete | personal-use |
| `taittiriya-upanishad.cm.sa.shankara.gretil` | `sa_taittirIyopaniSad-zaMkarabhASya` | 43 | 43 | complete | personal-use |
| `katha-upanishad.cm.sa.shankara.gretil` | `sa_zaMkara-kaThopaniSadbhASya` | 121 | 121 | complete | personal-use |
| `brahma-sutra.sa.gretil` | `sa_bAdarAyaNa-brahmasUtra` | 545 | 545 | complete | personal-use |
| `brahma-sutra.sa.gretil-shankara` | `sa_bAdarAyaNa-brahmasUtra-comm` | 556 | 556 | complete | personal-use |
| `brahma-sutra.cm.sa.shankara.gretil` | `sa_bAdarAyaNa-brahmasUtra-comm` | 557 | 557 | complete | personal-use |
| `upadeshasahasri.sa.gretil` | `sa_zaMkara-upadezasAhasrI` | 811 | 787 | complete | personal-use |
| `vivekachudamani.sa.gretil` | `sa_zaMkara-vivekacuDAmaNi` | 585 | 578 | complete | personal-use |
| `paramarthasara-adishesha.sa.gretil` | `sa_AdizeSa-paramArthasAra` | 88 | 87 | complete | personal-use |
| `siddhantabindu.sa.gretil` | `sa_madhusUdanasarasvatI-siddhAntabindu` | 138 | 25 | complete | personal-use |
| `brahmasiddhi.sa.gretil` | `sa_mandanamizra-brahmasiddhi` | 624 | 193 | complete | personal-use |
| `bodhasara.sa.gretil` | `sa_narahari-bodhasAra` | 1,500 | 1,355 | complete | personal-use |
| `vedartha-sangraha.sa.gretil` | `sa_rAmAnuja-vedArthasaMgraha` | 145 | 144 | complete | personal-use |
| `gitartha-sangraha-yamuna.sa.gretil` | `sa_yAmuna-gItArthasaMgraha` | 32 | 32 | complete | personal-use |
| `ishvara-siddhi-yamuna.sa.gretil` | `sa_yAmuna-Izvarasiddhi` | 47 | 18 | complete | personal-use |
| `atma-siddhi-yamuna.sa.gretil` | `sa_yAmuna-Atmasiddhi` | 241 | 9 | complete | personal-use |
| `stotraratna.sa.gretil` | `sa_yAmuna-stotraratna` | 64 | 64 | complete | personal-use |
| `chatuhshloki-yamuna.sa.gretil` | `sa_yAmuna-catuHzlokI` | 4 | 4 | complete | personal-use |
| `anuvyakhyana.sa.gretil` | `sa_mAdhva-anuvyAkhyAna` | 1,824 | 1,806 | complete | personal-use |
| `mahabharata-tatparya-nirnaya.sa.gretil` | `sa_mAdhva-mahAbhAratatAtparyanirNaya` | 5,035 | 5,001 | complete | personal-use |
| `agni-purana.sa.gretil` | `sa_agnipurANa` | 12,842 | 11,372 | complete | personal-use |
| `shiva-purana.sa.gretil` | `sa_zivapurANabooks-1-and-7` | 5,905 | 5,667 | partial | personal-use |
| `bhagavata-purana.sa.gretil` | `sa_bhAgavatapurANa` | 14,102 | 14,095 | complete | personal-use |
| `garuda-purana.sa.gretil` | `sa_garuDapurANa` | 12,322 | 11,971 | complete | personal-use |
| `narasimha-purana.sa.gretil` | `sa_narasiMhapurANa` | 3,542 | 3,464 | complete | personal-use |
| `markandeya-purana.sa.gretil` | `sa_mArkaNDeyapurANa1-93` | 4,846 | 4,527 | partial | personal-use |
| `brahma-purana.sa.gretil` | `sa_brahmapurANa-1-246` | 13,921 | 13,917 | complete | personal-use |
| `brahmanda-purana.sa.gretil` | `sa_brahmANDapurANa` | 13,923 | 13,747 | complete | personal-use |
| `narada-purana.sa.gretil` | `sa_nAradapurANa` | 15,804 | 15,604 | complete | personal-use |
| `vamana-purana.sa.gretil` | `sa_vAmanapurANa1-69` | 4,610 | 4,515 | partial | personal-use |
| `vamana-purana-saromahatmya.sa.gretil` | `sa_vAmanapurANasaromAhAtmya` | 1,203 | 1,169 | complete | personal-use |
| `devi-gita.sa.gretil` | `sa_devIgItA` | 543 | 510 | complete | personal-use |
| `mokshopaya.sa.gretil` | `sa_mokSopAya` | 27,058 | 24,304 | complete | personal-use |
| `saundaryalahari.sa.gretil` | `sa_zaMkara-saundaryalaharI` | 103 | 103 | complete | personal-use |
| `shiva-mahimna-stotra.sa.gretil` | `sa_zivamahimnastava` | 46 | 46 | complete | personal-use |
| `shivastotravali.sa.gretil` | `sa_utpaladeva-zivastotrAvali` | 471 | 450 | complete | personal-use |
| `stavacintamani.sa.gretil` | `sa_bhaTTanArAyaNa-stavacintAmaNi` | 120 | 120 | complete | personal-use |
| `bhavopahara-stotra.sa.gretil` | `sa_cakrapANinAtha-bhAvopahArastotra` | 47 | 47 | complete | personal-use |
| `bhavopahara-stotra.cm.sa.ramyadeva.gretil` | `sa_cakrapANinAtha-bhAvopahArastotra` | 47 | 47 | complete | personal-use |
| `shivapujastava.sa.gretil` | `sa_jJAnazambhu-zivapUjAstava` | 47 | 47 | complete | personal-use |
| `ardhanarishvara-stotra-kalhana.sa.gretil` | `sa_kalhaNa-ardhanarIzvarastotra` | 18 | 18 | complete | personal-use |
| `shyamala-dandaka.sa.gretil` | `sa_kAlidAsa-zyAmalAdaNDaka` | 9 | 4 | complete | personal-use |
| `mahaganapati-stotra.sa.gretil` | `sa_rAghavacaitanya-mahAgaNapatistotra-comm` | 16 | 16 | complete | personal-use |
| `mahaganapati-stotra.cm.sa.tippani.gretil` | `sa_rAghavacaitanya-mahAgaNapatistotra-comm` | 17 | 17 | complete | personal-use |
| `shivastuti-lankeshvara.sa.gretil` | `sa_laGkezvara-zivastuti` | 11 | 10 | complete | personal-use |
| `bhagavadbhakti-stotra.sa.gretil` | `sa_avadhUtasiddha-bhagavadbhaktistotra` | 67 | 65 | complete | personal-use |
| `kramastotra-abhinavagupta.sa.gretil` | `sa_abhinavagupta-kramastotra` | 31 | 29 | complete | personal-use |
| `anuttarashtika.sa.gretil` | `sa_abhinavagupta-anuttarASTikA` | 9 | 8 | complete | personal-use |
| `bhairavanukarana-stotra.sa.gretil` | `sa_kSemarAja-bhairavAnukaraNastotra` | 50 | 48 | complete | personal-use |
| `vairagya-shataka-appayya.sa.gretil` | `sa_appayadIkSita-vairAgyazatakam` | 102 | 101 | complete | personal-use |
| `chaitanya-chandramrita.sa.gretil` | `sa_prabodhAnandasarasvatI-caitanyacandrAmRta` | 144 | 140 | complete | personal-use |
| `narayaniyam.sa.gretil` | `sa_nArAyaNabhaTTa-nArAyaNIya` | 1,032 | 1,032 | complete | personal-use |
| `ishvarapratyabhijna-karika.sa.gretil` | `sa_utpaladeva-IzvarapratyabhijJAkArikA-with-vRtti` | 190 | 190 | complete | personal-use |
| `ishvarapratyabhijna-karika.cm.sa.utpaladeva-vritti.gretil` | `sa_utpaladeva-IzvarapratyabhijJAkArikA-with-vRtti` | 181 | 181 | complete | personal-use |
| `pratyabhijnahridaya.sa.gretil` | `sa_kSemarAja-pratyabhijJAhRdaya` | 166 | 17 | complete | personal-use |
| `vijnanabhairava.sa.gretil` | `sa_vijJAnabhairava` | 167 | 162 | complete | personal-use |
| `paramarthasara-abhinavagupta.sa.gretil` | `sa_abhinavagupta-paramArthasAra` | 105 | 105 | complete | personal-use |
| `paramarthasara-abhinavagupta.sa.gretil-yogaraja` | `sa_abhinavagupta-paramArthasAra-comm` | 109 | 105 | complete | personal-use |
| `paramarthasara-abhinavagupta.cm.sa.yogaraja.gretil` | `sa_abhinavagupta-paramArthasAra-comm` | 90 | 90 | complete | personal-use |
| `bodhapanchadashika.sa.gretil` | `sa_abhinavagupta-bodhapaJcadazikA` | 16 | 15 | complete | personal-use |
| `paratrimshika.sa.gretil` | `sa_parAtriMzikA` | 37 | 36 | complete | personal-use |
| `svabodhasiddhi.sa.gretil` | `sa_bhUtirAja-svabodhasiddhi` | 33 | 33 | complete | personal-use |
| `bodhavilasa.sa.gretil` | `sa_kSemarAja-bodhavilAsa` | 44 | 42 | complete | personal-use |
| `svabodhodayamanjari.sa.gretil` | `sa_vAmanadatta-svabodhodayamaJjarI` | 45 | 45 | complete | personal-use |
| `paryantapanchashika.sa.gretil` | `sa_abhinavagupta-paryantapaJcAzikA` | 56 | 51 | complete | personal-use |
| `anuttaraprakasha-panchashika.sa.gretil` | `sa_AdyanAtha-anuttaraprakAzapaJcAzikA` | 53 | 50 | complete | personal-use |
| `ajadapramatrsiddhi.sa.gretil` | `sa_utpaladeva-ajaDapramAtRsiddhi` | 56 | 27 | complete | personal-use |
| `malinivijayottara-tantra.sa.gretil` | `sa_mAlinIvijayottaratantra` | 1,293 | 1,246 | complete | personal-use |
| `mimamsa-sutra.sa.gretil` | `sa_jaimini-mImAMsAsUtra` | 2,727 | 2,725 | complete | personal-use |
| `samkhya-sutra.sa.gretil` | `sa_kapila-sAMkhyasUtra` | 1,040 | 526 | complete | personal-use |
| `tattvasamasa.sa.gretil` | `sa_kapila-sAMkhyasUtra` | 30 | 27 | complete | personal-use |
| `svacchanda-tantra.sa.gretil` | `sa_svacchandatantra` | 3,705 | 3,679 | complete | personal-use |
| `kirana-tantra.sa.gretil` | `sa_kiraNatantra1-6` | 172 | 172 | partial | personal-use |
| `kirana-tantra.cm.sa.ramakantha.gretil` | `sa_kiraNatantra1-6` | 139 | 139 | partial | personal-use |
| `sardhatrishatikalottara.sa.gretil` | `sa_sArdhatrizatikAlottarAgama` | 332 | 309 | complete | personal-use |
| `kubjikamata-tantra.sa.gretil` | `sa_kubjikamatatantra` | 3,020 | 2,977 | complete | personal-use |
| `vinashikha-tantra.sa.gretil` | `sa_vINAzikhatantra` | 400 | 396 | complete | personal-use |
| `bhrigu-samhita-vaikhanasa.sa.gretil` | `sa_bhRgusaMhitA` | 5,720 | 5,632 | complete | personal-use |
| `paushkara-samhita.sa.gretil` | `sa_pauSkarasaMhitA-27-43` | 3,699 | 3,565 | partial | personal-use |
| `prakasha-samhita.sa.gretil` | `sa_prakAzasaMhitA` | 1,660 | 1,621 | complete | personal-use |
| `vishvaksena-samhita.sa.gretil` | `sa_viSvaksenasaMhitA` | 3,990 | 3,845 | complete | personal-use |
| `jnanamritasara-samhita.sa.gretil` | `sa_jJAnAmRtasArasaMhitA` | 1,064 | 1,001 | complete | personal-use |
| `bhakti-rasamrita-sindhu.sa.gretil` | `sa_rUpagosvAmin-haribhaktirasAmRtasindhu` | 2,287 | 2,138 | complete | personal-use |
| `laghu-bhagavatamrita.sa.gretil` | `sa_rUpagosvAmin-laghubhAgavatAmRta` | 1,066 | 822 | complete | personal-use |
| `brahma-samhita.sa.gretil` | `sa_brahmasaMhitA-5-comm` | 74 | 72 | partial | personal-use |
| `brahma-samhita.cm.sa.jiva.gretil` | `sa_brahmasaMhitA-5-comm` | 61 | 61 | partial | personal-use |
| `kramadipika.sa.gretil` | `sa_kezavakAzmIri-kramadIpikA` | 690 | 690 | complete | personal-use |
| `kramadipika.cm.sa.govinda.gretil` | `sa_kezavakAzmIri-kramadIpikA` | 592 | 592 | complete | personal-use |
| `padyavali.sa.gretil` | `sa_rUpagosvAmin-padyAvalI` | 896 | 385 | complete | personal-use |
| `radhakrishnarcana-dipika.sa.gretil` | `sa_jIvagosvAmin-rAdhAkRSNArcanadIpikA` | 254 | 78 | complete | personal-use |
| `shat-sandarbha.sa.gretil` | `sa_jiva-gosvami-satsamdarbha` | 9,847 | 2,284 | complete | personal-use |
| `raghuvamsha.sa.gretil` | `sa_kAlidAsa-raghuvaMza` | 1,626 | 1,567 | complete | personal-use |
| `samaveda-kauthuma.sa.gretil` | `sa_sAmavedasaMhitA` | 1,928 | 1,871 | complete | restricted |

Total: 110 editions, 199,085 passages.

**Partial editions**, which are all GRETIL has:

* Śivapurāṇa: books 1 and 7 only.
* Mārkaṇḍeya: adhyāyas 1-93.
* Vāmana: adhyāyas 1-69. The Saromāhātmya is a separate edition.
* Kiraṇa: paṭalas 1-6, with Rāmakaṇṭha's commentary.
* Pauṣkara: adhyāyas 27-43.
* Brahmasaṃhitā: adhyāya 5 only.

### Overlap with DCS, and why

DCS's own editions are untouched. GRETIL editions of works DCS already has were made only where GRETIL is clearly more complete, or where an aligned commentary needed its mūla in conventional numbering. Each such edition's `notes` gives the reason.

| Work | DCS | GRETIL | Reason |
|---|---|---|---|
| Agnipurāṇa | 610 passages, 25 chapters | 12,842 passages: adhyāyas 1-382, plus the inserted 221ā and 221B, the anukramaṇikā and the pariśiṣṭa | DCS is a small part of the text. |
| Bhāgavatapurāṇa | 5,014 passages; stops at 11.21 | 14,102 passages, all 12 skandhas | GRETIL is complete. |
| Garuḍapurāṇa | 5,089 passages; stops at 1.169 | 12,322 passages, all three khaṇḍas | GRETIL is complete. |
| Narasiṃhapurāṇa | 35 passages | 3,542 passages, 68 adhyāyas | DCS is a fragment. |
| Śivapurāṇa | 42 passages (Dharmasaṃhitā 4) | 5,905 passages (books 1 and 7) | Different books; far more text. |
| Aitareya, Bṛhadāraṇyaka, Chāndogya, Taittirīya Upaniṣads | Running sentence counters | Conventional adhyāya/khaṇḍa/mantra numbering, mūla checked against Limaye–Vadekar 1958 | The mūla is needed so that Śaṅkara's bhāṣya (new) aligns by ref. It is not "more complete". |
| Kaṭha Upaniṣad | Mūla | Only the commentary was ingested | It is aligned to DCS's `vallī.mantra` refs. |

The DCS `mimamsa-sutra-shabara-bhashya` stops at 1.3.35. GRETIL's `mimamsa-sutra.sa.gretil` is the complete sūtrapāṭha (2,727 passages), which is a different work id.

**Mahābhārata (not ingested).**

* GRETIL has the BORI CE e-text, "Electronic text (C) Bhandarkar Oriental Research Institute, Pune, India, 1999", as one HTML file per parvan (`mbh_NN_u.htm`).
* DCS `mahabharata.sa.dcs` has 1,977 adhyāyas, 72,961 verses.
* The CE has 1,995 adhyāyas. 18 of the difference are the Bhagavadgītā (6.23-40), which DCS keeps as a separate work.
* The only other gap is Droṇaparvan 7.173 (107 ślokas). DCS stops at 7.172; GRETIL `mbh_07_u.htm` has 7.173.1-107.
* A supplement edition for that single adhyāya was not built (see below).

**Rāmāyaṇa (not ingested).** DCS `ramayana-valmiki.sa.dcs` and GRETIL `sa_rAmAyaNa.xml` (Baroda CE) have identical structure:

| | Bāla | Ayodhyā | Araṇya | Kiṣkindhā | Sundara | Yuddha | Uttara | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sargas | 76 | 111 | 71 | 66 | 66 | 116 | 100 | 606 |

Both have 18,761 verses, so DCS is kept.

## Parsing approach by file family

All files are GRETIL TEI. `gretil_tei.py` walks `<body>` into blocks (`lg`, `l`, `p`, `head`, `trailer`, notes) and lines, and handles markup as follows:

* `<choice>`: the `<reg>` reading is taken, which is GRETIL's normalised IAST.
* Free-standing `<orig>`: skipped. These are non-normalised accent and punctuation variants that GRETIL's normalised text omits; the count is in the edition notes.
* `<note type="analysis">` (pada-split text): kept in `extra.notes`.
* `<ref>` inside `<cit>` (the encoder's source-of-quotation reference): goes to `extra.notes`.

Text is otherwise exact. Whitespace is tidied, line breaks are kept, and GRETIL's half-verse signs `&`, `$`, `%` and footnote numbers are kept as given. Each `Text` config selects a segmentation mode. Every mode gives verse-final citation tokens priority and never invents numbers.

| Mode | Files | How refs are found |
|---|---|---|
| `marked` | 57 (most purāṇas, tantras, saṃhitās, stotras, Vedānta verse works) | The inline token `// BhP_01.01.001 //`, `/AP_1.001ab/` or `ŚivP_1,20.3ab`, or the `lg/@xml:id`. The token prefix is per text, and its number is canonicalised (leading zeros, `,` becomes `.`). Half-verse tokens `ab`/`cd` are joined into one verse passage. Text between verses becomes `<lastref>.p<n>` prose or `.h<n>` heading passages. |
| `commented` | 14 (Upaniṣads + Śaṅkara, Brahmasūtrabhāṣya, Kiraṇa + Rāmakaṇṭha, Kramadīpikā, Brahmasaṃhitā + Jīva, Īśvarapratyabhijñā + vṛtti, Bhāvopahāra, Mahāgaṇapatistotra) | Two marker streams, mūla and commentary. Mūla verses go to `<work>.sa.gretil`. Commentary passage N is the commentary text following mūla N up to the next mūla, with `intro` before the first. Both share refs, so they align. |
| `teicomm` | Taittirīya | `<note type="commentary" target="#id">` attaches bhāṣya to its mantra. |
| `bare` | 13 (Vivekacūḍāmaṇi, MBTN, Trika short works, Padyāvalī, Caitanyacandrāmṛta) | A bare verse-final `|| 12 ||` or `// 3.14 //`. The number is used exactly as printed; dotted chapter.verse numbers are used directly. Options: `bare_require_bold` takes only bold `lg` lines as mūla, used where a commentary repeats "// n //" (Paramārthasāra + Yogarāja). Bracketed second numberings go to `alt_refs`, for example Caitanyacandrāmṛta's thematic order. A same-line attribution after the number becomes its own passage (Padyāvalī). |
| `linestart` | Mālinīvijayottara, Sāmaveda | Lines that begin with their own reference (`1.1ab:`, `1 2 2 0901`). For the Sāmaveda, a verse runs to the line that ends `.. n`. |
| `prose` | 7 (Brahmasiddhi, Siddhāntabindu, Ātmasiddhi, Pratyabhijñāhṛdaya, Śyāmalādaṇḍaka, Rādhākṛṣṇārcanadīpikā, Ṣaṭsaṃdarbha) | No reliable structure, so each block gets a `p<n>` ref in reading order. Inline number tokens and page tokens (`[KKS_12]`, MBs) go to `extra.anchor` / `extra.printed_pages`. Mixed-in verses keep their numbers in the text. |

Further handling in all modes:

* **Speaker lines** ("śrībhagavān uvāca", "X ūcuḥ") are joined to the following verse.
* **Colophons** ("iti ... adhyāyaḥ / sargaḥ / prakaraṇam / samāptam") are `colophon` passages, even when the e-text gives them a verse marker (Upadeśasāhasrī prakaraṇa ends). **Chapter titles** are `heading` passages.
* **Duplicate source refs** are stored as `ref~2` with `extra.duplicate_of_ref`, unless the duplicate is an obvious typo listed in a config `ref_fix`. Those are corrected only from the running sequence, the original marker is kept in `extra.source_ref`, and a note is added. The corrections are:
  * Upadeśasāhasrī: 2.
  * Paramārthasāra of Ādiśeṣa: 1.
  * Śivapurāṇa: `7.2.831` becomes `7.2.8.31`.
* **Contributor codes and apparatus** are handled per text:
  * Agnipurāṇa: code-only lines (`:n`, `:p 12`, `% chapter {n}`) are dropped, and leading codes `:e`/`:ś` are stripped, with counts in the notes. Printed-edition footnote paragraphs are moved into `extra.notes` of the verse they follow (Agni, MBTN). Contributor `[*NOTE ...]` paragraphs and `(end page n)` lines are handled the same way (Rādhākṛṣṇārcanadīpikā).
  * MBTN: known encoding damage is flagged in `extra.quality`, never repaired.

## Validation

`validated=True` requires all three checks below to pass. The details are in each edition's `validation_notes` and in `logs/gretil_report.json`.

1. **Count.** The numbered passages must fall within ±3% of an expected count. Where a config does not give a known count (Brahmasūtra 545 sūtras, Upadeśasāhasrī 787, MBTN 5,004, Kaivalya 26, Śiva Up. 625, …), the expected count comes from the file's own numbering:
   * Each chapter contributes the highest verse number of its running sequence.
   * A jump of more than 50 counts as a mistyped marker and is reported.
   * A starred ref (`37*`) counts only where no unstarred twin exists. In the Raghuvaṃśa, `n*` marks an additional verse.

   This catches lost or merged verses. It does not catch chapters missing from the file, which is why completeness is set per text.
2. **No boilerplate.** No passage may contain web, e-text or input boilerplate ("GRETIL", "input by", "copyright", URLs, …).
3. **Spot check.** 10 random passages per edition (seeded by edition id) must be found in GRETIL's independent plain-text transformation:
   * either verbatim, after case-folding and ignoring whitespace and punctuation;
   * or as a "near" match, where at least 90% of the passage's 40-character chunks are found.

   At most one miss is allowed. The near tier exists because the plaintext omits `<ref>`/`<orig>` content and a few sentences in the Taittirīya. In the final run, 1,091 passages were sampled (some editions have fewer than 10):
   * 1,089 verbatim hits;
   * 1 near hit (Taittirīya);
   * 1 miss: Mokṣopāya 6.239.2. The TEI has `bhūyaẖ` (U+1E96), which is kept as given, while the plaintext has `bhūyaḥ`.

## Problems and caveats

* **Source numbering repeats.** These are kept as `~2` and not corrected, because the right number is not certain:

  | Edition | Duplicate refs |
  |---|---:|
  | Brahmāṇḍa | 36 |
  | Bhāgavata (e.g. a second run of 3.32.22ff.) | 29 |
  | Nārada | 20 |
  | Agni | 16 |
  | Kubjikāmata | 15 |
  | Garuḍa | 12 |
  | Pauṣkara | 12 |
  | Sāmaveda | 9 |
  | Viṣvaksena | 5 |
  | Bhṛgu | 4 |
  | Others | 1-2 |
* **Agnipurāṇa chapter tokens.** In three places the e-text's chapter tokens lag one chapter behind the chapter cues (`% chapter {n}`). Ananta renumbered 121 tokens, but only where the token equals cue−1; every change is listed in the edition notes:
  * `AP_29.` → `AP_30.` (×70)
  * `AP_260.` → `AP_261.` (×49)
  * `AP_273.` → `AP_274.` (×2)
* **Agnipurāṇa variant tokens.** The e-text has inserted chapters `AP_221ā.*` and `AP_221B.*`, and parallel variant verses `AP_359.066āab` … `359.078Bcd`. These are kept as refs `221ā.n`, `221B.n`, `359.66ā` and `359.66B` (as given, never merged), and they are not counted in validation. One token is fused with the following text (`/AP_64.043ab/.vimāne`); the `.` is kept as given. The final count is 11,372 numbered passages against 11,373 expected.
* **Laghubhāgavatāmṛta: 98.3%** of the expected count. This is within tolerance; the gaps are in the e-text's own numbering (for example `Lbh_1,5.463` is followed by `1,5.474`).
* **Not proofread.** Some e-texts are explicitly not proofread, as the GRETIL notes say: the Vivekacūḍāmaṇi transliteration emulates Nāgarī, and several Śaṅkara commentaries say "The text of the commentary is not proofread!". These statements are in `notes`. MBTN has encoding damage, which is marked in `extra.quality`.
* **Vivekacūḍāmaṇi attribution.** `author` = "Śaṅkara (attributed; authorship disputed)", and the notes explain that most modern scholars (P. Hacker, S. Mayeda, V. Sundaresan) consider it a later Advaita work.
* **Missing files.** Several files linked from GRETIL's index return 404: `brahmasUtra1`, `zrIbhASya-1`, `liGgapurANa2`, `skandapurANa1-31`, `bhAgavatapurANa-10`.
* **Not found in GRETIL's TEI corpus listing.** Kena, Maitrāyaṇīya, Pañcadaśī, Vedāntasāra, Ātmabodha, Adhyātma Rāmāyaṇa and the full Devībhāgavata are not there as separate texts. Only the Devīgītā (Devībhāgavata 7.31-40) was ingested.

## High-value GRETIL texts not yet ingested

* **Mahābhārata 7.173** (107 ślokas, BORI ©1999). This is the only CE adhyāya missing from DCS. It needs a small supplement ingester (from `mbh_07_u.htm`) that writes `mahabharata.sa.gretil` with refs `7.173.n`.
* **Bhāmatī** (Vācaspati on Śaṅkara's Brahmasūtrabhāṣya). Long prose; it needs anchoring to sūtra refs.
* **Śrībhāṣya (Rāmānuja).** GRETIL's `zrIbhASya-1` returned 404 when fetched; retry later.
* **Nyāyakusumāñjali.** The kārikā and commentary are interleaved inside `lg`, so it needs a dedicated splitter.
* **Padārthadharmasaṃgraha (Praśastapāda).** It uses a dotted word-separator encoding and needs a tested converter.
* **Viṣṇudharma.** The whole text is one `<p>`, so it would only be usable as `p<n>` blocks.
* **Southern-recension Rāmāyaṇa.** A different recension from the CE; it needs its own `ref_system`.
* **Alternative files.** The Brahmasūtra and Māṇḍūkya alternates are duplicates of what is ingested; low value.
* **Works DCS already has, so skipped.** Revākhaṇḍa, Mukundamālā, Śvetāśvatara, Muṇḍaka, Viṣṇupurāṇa, Liṅga, Kūrma, Matsya, Harivaṃśa, Śivasūtra, Spandakārikā, Yogasūtra, Sāṃkhyakārikā, Nyāyasūtra, Vaiśeṣikasūtra. GRETIL files for these could be added as `.sa.gretil` if DCS is ever found incomplete.
* **Harināmacintāmaṇi.** The GRETIL file is in Bengali, not Sanskrit.
