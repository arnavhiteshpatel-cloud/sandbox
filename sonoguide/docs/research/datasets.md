# SonoGuide: public ultrasound dataset survey

*Compiled 2026-11-27. Companion table: `data/tables/datasets.csv`.*

> **Disclaimer.** This is a research inventory, not legal advice. A dataset licence answers only part of the question "may we use this?". Patient-consent scope, the original ethics approval, institutional data-governance rules, export rules and any future regulatory submission can each restrict use further. Before training any model meant for use outside pure academic research, have your institution's tech-transfer or legal office confirm the terms. Every licence below was read on the date above and may have changed since. Re-check the primary page before you rely on it.

---

## 0. Verification method

- **Primary-source checks (machine-readable).** Each Zenodo record was read from the Zenodo REST API (`/api/records/<id>`), which gives the licence id, access right, file list and sizes, and description. CREATIS datasets were read from the Girder API at `humanheart-project.creatis.insa-lyon.fr/database/api/v1`: collection and folder listings, folder counts, and the actual `LICENSE_TERMS.md`, `MANDATORY_CITATION.md` and per-patient `Info_*.cfg` files (each a few hundred bytes). Mendeley Data records were read from the public API (`data_licence`). PhysioNet pages were parsed directly, including the licence text of MIMIC-IV-ECHO v1.0.1. DataCite metadata covered RESECT, ReMIND, Breast-Lesions-USG and Prostate-MRI-US-Biopsy, and the NIRD/Sigma2 landing page covered RESECT. GitHub README files came from `raw.githubusercontent.com`. Hugging Face catalogue metadata came from `huggingface.co/api/datasets`.
- **Web checks.** Dataset and challenge pages were read with a web fetcher: EchoNet pages, Stanford AIMI pages, CAMUS and CETUS pages, the TUS-REC policy and news pages, TMED, TUM CAMP (SegThy, Leg-3D-US), BITE (MNI), PMC full texts and Academic Torrents.
- **No large downloads.** Only metadata and small text files of 1 KB or less were fetched.
- **Status labels.** **Verified** means the licence or terms and the core counts were read on a primary source. **Partial** means the licence or terms were read but some counts or details come from the paper or a secondary source, or one element could not be confirmed. **Unverified** means the primary page could not be reached (403, 503, a CAPTCHA, or a JavaScript-only page such as Kaggle), so the entry rests on secondary information and needs a manual check.
- **Known gaps.** The web-search budget for this session ran out partway through. Coverage of bladder, aorta and FAST datasets, and of the Oxford/INTERGROWTH fetal brain atlas, relies on repository-catalogue searches (Zenodo, Hugging Face, PhysioNet) and is probably incomplete. Kaggle (JavaScript-only), hc18.grand-challenge.org (HTTP 403), the BUSI host (CAPTCHA), FALLMUD (HTTP 503) and the Harvard Dataverse BEDLUS record (no versions returned by the API) could not be read directly.
- **Mirrors are not sources.** Hugging Face and Kaggle re-uploads often carry a different licence tag from the original. For example, a Hugging Face mirror of the Kaggle nerve-segmentation data is tagged CC BY 4.0. Always take terms from the original publisher.

---

## 1. Cardiac (echocardiography)

### 1.1 EchoNet-Dynamic (Stanford)
- **Source:** https://echonet.github.io/dynamic/ ; AIMI: https://aimi.stanford.edu/datasets/echonet-dynamic-cardiac-ultrasound
- **DOI:** 10.71718/yqp5-y078 (dataset DOI given on the AIMI page)
- **License / terms:** Stanford University School of Medicine **Research Use Agreement**. Use is permitted for "personal, non-commercial research purposes only". No redistribution, republication or derivative works; no re-identification. "Any commercial use, sale, or other monetization is prohibited."
- **Access:** registration plus click-through agreement on the Stanford AIMI Shared Datasets portal.
- **Commercial use:** **No.**
- **Content:** 10,030 apical-4-chamber (A4C) echo videos from unique patients imaged at Stanford, 2016–2018. Videos are de-identified and downsampled to 112×112 AVI.
- **Annotations:** EF, ESV and EDV; expert LV endocardial tracings at end-systole and end-diastole.
- **Quality labels:** none. **Devices:** not stated on the page. **Pose:** no.
- **Size:** about 7 GB (*unverified*; not stated on the pages read).
- **Limitations:** a single view (A4C) from a single centre at low resolution; no view or quality labels; cannot be used commercially.
- **Status:** Verified (terms and counts).

### 1.2 EchoNet-Pediatric (Stanford)
- **Source:** https://echonet.github.io/pediatric ; https://aimi.stanford.edu/datasets/echonet-pediatric
- **DOI:** 10.71718/d05h-gy43
- **License / terms:** Stanford Research Use Agreement (non-commercial research only; no redistribution or derivative works; no re-identification; California law).
- **Access:** AIMI registration plus agreement. **Commercial use:** **No.**
- **Content:** 7,643 videos (3,176 A4C and 4,424 PSAX). Patients aged 0–18 years at Lucile Packard Children's Hospital, 2014–2021.
- **Annotations:** expert LV tracings at ES and ED; EF, ESV and EDV. **Quality labels:** none. **Devices:** not stated. **Pose:** no.
- **Limitations:** paediatric only; two views; single centre.
- **Status:** Verified.

### 1.3 EchoNet-LVH (Stanford)
- **Source:** https://echonet.github.io/lvh/ ; https://aimi.stanford.edu/datasets/echonet-lvh
- **DOI:** 10.71718/wtrx-wj56 (from the AIMI page via search snippet; the AIMI page itself was not opened)
- **License / terms:** Stanford Research Use Agreement (personal, non-commercial research only; no redistribution, sharing of download links, reverse engineering or re-identification; not for clinical use).
- **Access:** AIMI registration. **Commercial use:** **No.**
- **Content:** 12,000 parasternal long-axis (PLAX) videos, Stanford Medicine.
- **Annotations:** IVS, LVID and LVPW at systole and diastole, verified by a level-3 echocardiographer. **Pose:** no.
- **Status:** Partial (DOI taken from a search snippet).

### 1.4 CAMUS (CREATIS, Lyon)
- **Source:** https://www.creatis.insa-lyon.fr/Challenge/camus/ ; Girder collection **`CAMUS_public`** (id `6373703d73e9f0047faa1bc8`): https://humanheart-project.creatis.insa-lyon.fr/database/#collection/6373703d73e9f0047faa1bc8
- **DOI:** no dataset DOI. Mandatory citation: Leclerc et al., IEEE TMI 38(9):2198–2210, 2019, doi:10.1109/TMI.2019.2900516.
- **License (exact, from `LICENSE_TERMS.md` in `database_nifti/` and `database_split/`):**
  > "The CAMUS dataset is free of charge under CC BY-NC-SA 4.0 license (Attribution-NonCommercial-ShareAlike). Participants must agree to comply with the terms of CC BY-NC-SA 4.0, and also agree to the specific terms: 1) The CAMUS dataset is available as free to use strictly only non-commercial scientific research purposes 2) Participants must use the following citation when referencing the CAMUS dataset. [Leclerc et al. 2019]"

  The challenge web page itself states no licence, only "You must cite this paper for any use of the CAMUS database."
- **Access:** open. The Girder collection is public and needs no login. **Commercial use:** **No.**
- **Content:** 500 patients (`database_nifti` has 500 patient folders). Each patient has 2-chamber (2CH) and 4-chamber (4CH) apical views: ED and ES frames plus a "half_sequence" (ED to ES) as NIfTI, with ground-truth masks for ED, ES and the full half-sequence. The official train/val/test split is in `database_split/` (subgroup_training/validation/testing.txt). Collection size 3.83 GB.
- **Annotations:** segmentation of the LV endocardium, myocardium and left atrium.
- **Quality labels: yes.** Each patient's `Info_2CH.cfg` and `Info_4CH.cfg` hold `ImageQuality` (Good, Medium or Poor), together with ED/ES frame indices, NbFrame, Sex, Age, EF and FrameRate. Example from patient0001: `ImageQuality: Good, EF: 54, FrameRate: 48.4`. The challenge page reports that about 19% of images are poor quality, based on one expert's opinion.
- **Devices:** a single vendor. "The full dataset was acquired from GE Vivid E95 ultrasound scanners" with a GE M5S probe. **Pose:** no.
- **Limitations:** one vendor and one centre (Saint-Étienne); two views only; non-commercial with share-alike. Quality labels come from a single expert on a 3-level scale. Even so, this is the most useful open dataset for **per-view quality-label training**.
- **Status:** Verified.

### 1.5 TED (CREATIS)
- **Source:** Girder collection `TED` (id `62840fcd73e9f00479084885`).
- **License (exact, `LICENSE_TERMS.md`):** "The TED dataset is free of charge under CC BY-NC-SA 4.0 license (Attribution-NonCommercial-ShareAlike)… 1) …free to use strictly only non-commercial scientific research purposes 2) …citation: N. Painchaud et al., IEEE TMI 41(10):2867–2878, 2022, DOI 10.1109/TMI.2022.3173669."
- **Access:** open. **Commercial use:** **No.**
- **Content:** "98 clinical patients from the CAMUS dataset – 2D+t cardiac ultrasound sequences covering one full cardiac cycle (apical 4 chamber view…) + manual contouring on the full cardiac cycle (left ventricle and myocardium)". 98 patient folders; 5.68 GB.
- **Limitations:** a subset of CAMUS, so the same device and site. **Status:** Verified.

### 1.6 CETUS (3D echo, MICCAI 2014; CREATIS)
- **Source:** https://www.creatis.insa-lyon.fr/Challenge/CETUS/ ; Girder collection `CETUS` (id `62eb991b73e9f0048c3a6c45`).
- **DOI:** none for the data. Mandatory citation: Bernard et al., IEEE TMI 35(4):967–977, 2016, doi:10.1109/TMI.2015.2503890.
- **License (exact, `dataset/LICENSE_TERMS.md`):**
  > "The CETUS dataset is free of charge under CC BY-NC-SA 4.0 license (Attribution-NonCommercial-ShareAlike). Participants must agree to comply with the terms of CC BY-NC-SA 4.0, and also agree to the specific terms: 1) The CETUS dataset is available as free to use strictly only non-commercial scientific research purposes 2) Participants must use the following citation when referencing the CETUS dataset. O. Bernard, et al. … IEEE TMI, vol. 35, no. 4, pp. 967-977, April 2016"
- **Access:** open (public Girder). **Commercial use:** **No.**
- **Content:** 45 patients (`dataset/` has 45 patient folders). Each has 3D ED and ES volumes with `_gt` masks in NIfTI; for example, patient01_ED.nii.gz is about 12 MB. Collection 677 MB. The original challenge design had 15 healthy patients, 15 with prior myocardial infarction and 15 with dilated cardiomyopathy, from 3 hospitals (Rennes, KU Leuven, Erasmus MC).
- **Devices: 3 vendors** (GE Vivid E9 with 4V; Philips iE33 with X3-1/X5-1; Siemens SC2000 with 4Z1c), per the CETUS page and paper via search snippet.
- **Modality:** 3D TTE volumes at ED and ES only (not the full 4D sequence in the public Girder copy). **Pose:** no.
- **Use for SonoGuide:** small, but it is one of the few **open 3D echo volumes** that could be resliced to simulate apical planes. Non-commercial only.
- **Status:** Verified for licence and counts; device details are Partial (secondary).

### 1.7 Other CREATIS ultrasound collections
All are public Girder collections. The Girder API search found `LICENSE_TERMS.md` files only in CAMUS, CETUS and TED. **For the collections below, no licence file and no licence statement were found, so their terms are "not stated".** Ask CREATIS (Olivier Bernard) before any use beyond academic research.

| Collection | Girder id | What it is (verified from Girder or the project page) | Size | Terms |
|---|---|---|---|---|
| **syntheticCAMUS** | 61c250d873e9f0047c37d62f | "Simulated 2D apical four chamber view sequences along with the reference myocardial motion field for 100 virtual patients from the CAMUS dataset". 196 `.mat` files (each patient with and without artefacts); notebook `script_IEEE_TMI_Evain_2022.ipynb` (Evain et al., IEEE TMI 2022) | 11.7 GB | not stated |
| **Multimodality STRAUS** | 587de6f4e1af3f30a2980a58 | Simulated 3D US, cine-MR and tagged-MR sequences for 18 virtual patients (healthy, LBBB and ischaemic LAD/LCX/RCA), 90 sequences and 2,700 volumes, with reference meshes (raw/mhd and vtk). A joint project of Philips Research, CREATIS and INRIA. Project page: "This database is public, so no login is required." | 14.4 GB | not stated |
| **DUPLEX** | 6164190473e9f004c6c324d9 | "Simulated color Doppler images". 4 patient folders × 4 scenarios (`.mat`), plus MATLAB code | 583 MB | not stated |
| **REVOLUS** | 5e32faf773e9f003a14c5dae | "Simulation and in-vitro dataset of spinning disks with varying velocities in ultrasound imaging" (Doppler and velocity phantom), with and without anechoic cysts | 45.5 GB | not stated |
| **synTEE** | 667adc80ebc24f353e36ed9d | An empty collection: 0 bytes, no folders (created 2024-06-25) | 0 | n/a |

Not ultrasound: ACDC (MRI), MYOSAIQ (MRI; its terms restrict use to the MYOSAIQ challenge), and Multi-Centre cardiac DTI (MRI).

### 1.8 MIMIC-IV-ECHO (PhysioNet)
- **Source:** https://physionet.org/content/mimic-iv-echo/ (v1.0.1, published 25 Aug 2026; earlier versions 0.1 in 2023 and 1.0 in Mar 2026)
- **DOI:** 10.13026/307c-mr50 (v1.0.1); latest 10.13026/agyq-zp57
- **License:** **PhysioNet Credentialed Health Data License 1.5.0**, with the PhysioNet Credentialed Health Data Use Agreement 1.5.0. Key clause: "The LICENSEE will use the data for the sole purpose of lawful use in scientific research and no other." The licence also forbids sharing access or attempting re-identification, and requires contributing code from publications to an open repository.
- **Access:** **credentialed.** You need a PhysioNet credentialed account, CITI "Data or Specimens Only Research" training, and a signed DUA.
- **Commercial use:** **Unclear.** The licence does not literally say "non-commercial", but it limits use to "scientific research". Treat it as not usable for product training without legal review.
- **Content:** 524,137 DICOM files from 7,228 TTE studies of 4,572 patients at BIDMC. A further 358 studies from 232 patients are held back as a hidden test set. Structured measurements cover 206,488 studies (179,928 TTE, 16,389 stress, 10,171 TEE) from 91,372 patients, 2008–2022.
- **Annotations:** structured measurements, linked to DICOMs only by time (within 2 days). **No view labels** in the base release.
- **Derived credentialed datasets:**
  - **ECHOVIEW** v0.1 (DOI 10.13026/ywz0-5b62): ML-predicted classifications over 23 views for 29,196 echos (717 studies, 463 patients). A cardiologist and an intensivist checked only 50 of them.
  - **MIMIC-IV-ECHO-Ext-LVVOLUMES-A4C-ROI** v1.0.0 (DOI 10.13026/713s-z339): 1,064 A4C DICOM videos from 806 patients with ROI masks and LV volume and EF labels, positioned as a "PoCUS-style" OOD test set.
- **Devices:** a clinical echo lab; vendor mix not stated. **Pose:** no.
- **Size:** not stated on the page read (*unverified*; on the order of terabytes).
- **Limitations:** credentialed access; very large; no reliable view labels (ECHOVIEW labels are ML-generated); measurements are only loosely linked to clips.
- **Status:** Verified.

### 1.9 TMED-2 (Tufts Medical Echocardiogram Dataset)
- **Source:** https://tmed.cs.tufts.edu/tmed_v2.html ; licence: https://tmed.cs.tufts.edu/data_license.html
- **DOI:** none found.
- **License:** "The TMED Health Data License". It grants use "for personal, non-commercial research purposes only"; "Any commercial use, sale, or other monetization is prohibited"; the download link may not be shared; and the data are for Research Use Only. (Read via search snippet; the access page now says only "please reach out to Mike Hughes" and "TMED remains under active development".)
- **Access:** apply for access, sign the DUA, then receive a box.com link. **Commercial use:** **No.**
- **Content:** a fully labelled set of 599 studies from 577 patients (17,270 labelled images), a view-only labelled set of 705 studies from 703 patients (7,694 labelled images), and an unlabelled set of 5,486 studies from 5,287 patients (353,500 images). PNG at 112×112; 2D TTE only (Doppler, M-mode and colour images removed).
- **Annotations:** **view labels** (PLAX, PSAX, A2C, A4C, other) and aortic-stenosis severity (none, early, significant).
- **Quality labels:** none. **Pose:** no.
- **Limitations:** very low resolution; still images, not clips; single centre.
- **Status:** Partial (licence text from a search snippet of the licence page).

### 1.10 Unity Imaging Collaborative echo dataset (UK)
- **Source:** https://data.unityimaging.net/ ; mirror: Academic Torrents "ImperialAIEchocardiographyDataset_2020-12-05".
- **License:** the Academic Torrents record lists **CC BY-NC-ND 4.0**. The paper (Howard et al., Circ Cardiovasc Imaging 2021, PMC8136463) says only that the data are "freely available". The licence on data.unityimaging.net itself was **not verified**.
- **Access:** open download (labels 6.29 MB, PNG cache 1.27 GB). **Commercial use:** **No** (if CC BY-NC-ND applies).
- **Content:** PLAX frames with 4 LV-dimension keypoints (training: 2,056 frames from 1,265 PLAX loops); a validation set of 200 frames from 100 echos, each labelled by 13 experts twice. Labels are typed point, curve, off or blurred. 17 hospitals; images from 7 echo labs.
- **Pose:** no. **Status:** Partial.

---

## 2. Lung ultrasound

### 2.1 Born et al. POCUS / COVID-19 LUS dataset
- **Source:** https://github.com/jannisborn/covid19_ultrasound (README and data/README.md, `data/dataset_metadata.csv`)
- **DOI:** none for the data (papers: Born et al., Applied Sciences 2021, among others).
- **License:** **per-video, mixed.** The `License` column of `dataset_metadata.csv` (374 rows) reads: None/blank 176; CC BY-NC 4.0 95; CC BY 4.0 62; CC BY-NC-SA 4.0 20; "COVID-19 emergency license" 9; CC BY 2.0 6; CC BY-NC-ND 4.0 3 (plus 1 "CC-BY-NC-ND"); CC BY-NC-SA 3.0 2. Neuruppin hospital data are CC BY 4.0 and Northumbria data are CC BY-NC 4.0. Lung-severity labels are CC BY-NC 4.0. Some sources (e.g., Butterfly) cannot be redistributed and must be fetched by script. README: "For every source of this dataset, individual licenses apply. Users have the responsibility to verify…"
- **Access:** open (GitHub). **Commercial use:** **Only for the CC BY rows**, after a per-file audit. Overall: unclear.
- **Content:** >200 videos. Convex: 162 videos, 20 Butterfly videos and 53 images. Linear: 20 videos, 6 images and 45 "possible COVID" videos. Classes are COVID-19, bacterial pneumonia, viral pneumonia and healthy.
- **Annotations:** diagnosis; 4-level severity scores for 136 videos (Gare et al. 2022); partial findings (B-lines, consolidations, etc.).
- **Devices:** many (scraped from the web plus several hospitals). **Pose:** no.
- **Limitations:** the README itself recommends using COVID-BLUES instead ("much higher quality"). Web-scraped clips are heterogeneous, frames are highly correlated, and the splits must be made at video or patient level.
- **Status:** Verified.

### 2.2 COVID-BLUES
- **Source:** https://github.com/NinaWie/COVID-BLUES ; paper: Wiedemann et al., IEEE JBHI 2025, doi:10.1109/JBHI.2025.3543686
- **License:** **CC BY-NC-ND 4.0.** **Access:** open. **Commercial use:** **No.**
- **Content:** 63 patients (33 COVID+, 30 COVID−); 362 videos (31,746 frames) following the BLUE protocol, 6 points per patient (L1–L3, R1–R3). Device: Philips Lumify, convex probe (one device).
- **Annotations:** BLUE-point position (a **view/zone label**); severity score 0–3 from 2 experts. **Pose:** no (zone label only).
- **Status:** Verified.

### 2.3 BEDLUS (Boston Emergency Department Lung UltraSound)
- **Source:** https://github.com/rtlucassen/b-line_detection ; data: Harvard Dataverse https://doi.org/10.7910/DVN/GLCZRB
- **DOI:** 10.7910/DVN/GLCZRB (Dataverse dataset id 6554569, publicationDate 2022-10-26)
- **License / terms:** **unverified.** The README says "After requesting access, download…". The Dataverse API returned the dataset shell but no version metadata, and the web page returned empty.
- **Access:** request (guestbook or approval). **Commercial use:** unclear.
- **Content (from the paper, arXiv 2302.07844):** 1,419 videos from 113 patients at Brigham and Women's, with 15,755 expert-annotated B-lines.
- **Annotations:** **B-line point locations** per frame, plus clip-, frame- and pixel-level labels. **Pose:** no.
- **Status:** Unverified (terms).

### 2.4 Lung Ultrasound Imaging Dataset for Detection and Localization of LUS Vertical Artifacts (Makerere, Uganda)
- **Source:** https://data.mendeley.com/datasets/h923m366sf (v2, 2025-09-25)
- **DOI:** 10.17632/h923m366sf.2
- **License:** **CC BY 4.0** (from the Mendeley API). **Access:** open. **Commercial use:** **Yes** (subject to consent and ethics caveats).
- **Content:** 401 high-resolution LUS images from 255 patients (Mulago and Kiruddu hospitals) with **polygon B-line (vertical artefact) annotations**. 63.7 MB.
- **Limitations:** still images; small; one region; device not stated in the API description.
- **Status:** Verified.

### 2.5 LungUS-AB (A-line and B-line classification)
- **Source:** Zenodo 15582542 (GitHub release `cit-research/Lung-Ultrasound-A-B-lines-classification` v1.0.0); paper: PeerJ CS 12:e3436 (2026).
- **License:** **MIT** (on the software release, a 1.16 GB zip). Whether the images inside are covered by MIT, and under what consent, was **not verified**. **Commercial use:** unclear.
- **Annotations:** frame-level A-line and B-line labels. **Status:** Partial.

---

## 3. Procedural / nerve

### 3.1 Kaggle Ultrasound Nerve Segmentation (2016, brachial plexus)
- **Source:** https://www.kaggle.com/c/ultrasound-nerve-segmentation
- **License / terms:** **unverified.** The Kaggle rules page renders only with JavaScript and could not be read. Kaggle competition data are governed by each competition's rules, and the terms must be read in a logged-in browser. A Hugging Face mirror (`theshoaibme/panorgan-ultrasound-nerve-segmentation`) is tagged CC BY 4.0. **Do not rely on that tag.**
- **Access:** Kaggle account plus acceptance of the competition rules. **Commercial use:** unclear.
- **Content (secondary sources):** about 11,143 images at 580×420 (5,635 training images with masks, 5,508 test), plus manual brachial-plexus masks. Many training images lack a nerve, and known label inconsistencies exist.
- **Status:** Unverified.

### 3.2 Supraclavicular brachial plexus videos (Regional-US)
- **Source:** https://github.com/Regional-US/brachial_plexus
- **License / terms:** "These deidentified videos are shared with a **non-commercial data use agreement**." No formal licence file was checked.
- **Content:** 163 ultrasound videos of the supraclavicular brachial plexus, with frame-wise bounding-box annotations by expert anaesthetists at three gain settings.
- **Commercial use:** **No.** **Pose:** no. **Status:** Partial.

---

## 4. Obstetric and fetal

### 4.1 FETAL_PLANES_DB (BCNatal, Barcelona)
- **Source:** https://zenodo.org/records/3904280 — **DOI 10.5281/zenodo.3904280**
- **License (Zenodo API):** **CC BY 4.0** (`cc-by-4.0`), open access.
- **Commercial use:** **Yes**, under CC BY 4.0, with attribution (subject to consent and ethics caveats).
- **Content:** a single file of 2.09 GB (`FETAL_PLANES_ZENODO.zip`). Over 12,400 images from 1,792 patients (Burgos-Artizzu et al., Sci Rep 2020, doi:10.1038/s41598-020-67076-5) at two hospitals, with several operators and machines.
- **Annotations:** 6 classes (abdomen, brain, femur, thorax, maternal cervix, other). Brain images are subdivided into trans-thalamic, trans-cerebellum and trans-ventricular planes. Metadata give patient, US machine, operator and train/test split.
- **Devices:** several (Voluson E6, S8, S10 and Aloka per a secondary survey; not confirmed in the paper). **Quality labels:** no. **Pose:** no.
- **Status:** Verified.

### 4.2 HC18 (fetal head circumference; Radboud UMC)
- **Source:** https://zenodo.org/records/1327317 (v2) — **DOI 10.5281/zenodo.1327317** (concept DOI 10.5281/zenodo.1322001); challenge site https://hc18.grand-challenge.org/ (returned HTTP 403 to the fetcher).
- **License (Zenodo API):** **CC BY 4.0**, open access.
- **Commercial use:** **Yes** (CC BY 4.0).
- **Content:** 1,334 2D images from 551 pregnant women (999 train with HC values, 335 test). Images are 800×540 px with pixel size 0.052–0.326 mm, and a pixel-size CSV is included. Devices: GE **Voluson E8** or **Voluson 730** (van den Heuvel et al., PLoS ONE 2018).
- **Annotations:** HC ellipse drawn by sonographers. Test annotations were not released openly.
- **Size:** 133 MB train and 43.5 MB test. **Pose:** no. **Status:** Verified.

### 4.3 African fetal planes (five low-resource countries)
- **Source:** https://zenodo.org/records/7540448 — **DOI 10.5281/zenodo.7540448**
- **License (Zenodo API):** **CC BY 4.0**, open access. **Commercial use:** **Yes.**
- **Content:** 450 images from 125 patients (25 per country; the paper's introduction says 120). Malawi: 100 images, Mindray DC-N2. Egypt: 100, GE Voluson P8. Uganda: 75, Siemens ACUSON X600. Ghana: 75, EDAN DUS 60. Algeria: 100, GE Voluson S8. 42.8 MB.
- **Annotations:** 4 planes (abdomen, brain, femur, thorax), plus a CSV with patient IDs and train/test splits.
- **Value:** **high device diversity** for a small set; good for external validation. **Pose:** no. **Status:** Verified.

### 4.4 PSFHS (pubic symphysis and fetal head segmentation; intrapartum transperineal)
- **Source:** https://zenodo.org/records/10969427 — **DOI 10.5281/zenodo.10969427**; paper: Chen et al., Sci Data 2024 (PMC11066050)
- **License:** **CC BY 4.0**, open access. **Commercial use:** **Yes.**
- **Content:** 1,358 images from 1,124 women at 2 hospitals, with pixel-level masks of the pubic symphysis and fetal head. 132 MB.
- **Devices:** a portable machine with a 3.5 MHz probe (secondary). **Pose:** no. **Status:** Verified (licence and count).

### 4.5 FPUS23 (fetus phantom)
- **Source:** https://github.com/bharathprabakaran/FPUS23 (data on Google Drive); paper: IEEE Access 2023, doi:10.1109/ACCESS.2023.3284315
- **License:** **not stated.** The README names no licence and `LICENSE` returns 404. Treat as all rights reserved; **commercial use: unclear (assume no).**
- **Content:** 15,728 images of a 23-week fetus **phantom**, labelled with diagnostic planes, **fetus orientation**, anatomical features and bounding boxes.
- **Pose:** the labels are orientation categories, not tracked 6-DoF probe pose. **Status:** Partial.

### 4.6 ACOUSLIC-AI (blind-sweep abdominal circumference; MICCAI 2024)
- **Source:** https://zenodo.org/records/12697994 — **DOI 10.5281/zenodo.12697994**
- **License:** **CC BY-NC-SA 4.0**, open. **Commercial use:** **No.**
- **Content:** prenatal frames from **novice operators following a pre-specified blind-sweep protocol**, with AC masks in measurable frames and a reference AC (mm) per sweep. 38.0 GB training zip. Version 1.1 corrected a factor-2 error in AC values.
- **Relevance:** the closest open analogue to protocol-driven, guided-acquisition data in obstetrics. **Pose:** no (sweep protocol only). **Status:** Verified (licence).

### 4.7 FASS (Fetal Abdominal Structures Segmentation)
- **Source:** https://data.mendeley.com/datasets/4gcpm9dsc3 — DOI 10.17632/4gcpm9dsc3.1
- **License:** **CC BY 4.0.** **Commercial use:** **Yes.**
- **Content:** about 1,500 AC-plane images from 169 term pregnancies (Florianópolis, Brazil), with segmentation of abdominal structures. 1.14 GB. **Status:** Verified (licence and description).

### 4.8 Fetal brain 3D ultrasound atlases
- **4D Human Embryonic Brain Atlas** (Rotterdam): https://zenodo.org/records/10549081, DOI 10.5281/zenodo.10549081, **CC BY-NC 4.0**. A spatiotemporal atlas from 831 3D US volumes of 402 subjects at 8–12 weeks GA. NIfTI files of about 9.5 MB each are directly downloadable. Commercial use: **no**. Verified.
- **Oxford / INTERGROWTH-21st fetal brain ultrasound atlas** (Namburete et al., *Nature* 2023): **unverified.** No downloadable record was found on Zenodo, and the web-search budget ran out before the project page could be checked. Do not assume it is downloadable.
- The Zenodo "spatio-temporal atlas of the developing fetal brain with spina bifida aperta" (10.12688/openreseurope.13914) is **MRI**, not US.

---

## 5. Musculoskeletal

| Dataset | Source / DOI | Licence | Content | Pose? | Status |
|---|---|---|---|---|---|
| **Shoulder 3D Ultrasound Mosaicking Dataset** | Zenodo 20283247, DOI 10.5281/zenodo.20283247 (2026-05-19) | **CC BY 4.0** | 5 healthy volunteers, 7 trials, **321 MHD US volumes**, 62 humerus label maps, and MRI bone STLs (humerus, scapula, clavicle). "Pose-estimation workspaces using **calibrated robot poses**" and hybrid-refined registrations. 8.5 GB | **Yes (robot poses)** | Verified |
| **Leg-3D-US** (TUM CAMP) | https://www.cs.cit.tum.de/camp/publications/leg-3d-us-dataset/ | **GNU GPL** (as stated on the page; derivatives must be released under the same terms) | 44 healthy volunteers; lower-leg muscles (soleus, gastrocnemius medialis and lateralis); parallel sweeps from knee to ankle **tracked by a 6-camera OptiTrack**, compounded to 3D (about 0.277 mm voxels); Aixplorer with a VERMON linear probe | Yes (optical; compounded volumes) | Verified (page) |
| **STMUS_NDA** (transverse MSK, neuromuscular disease) | Mendeley 3jykz7wz8d, DOI 10.17632/3jykz7wz8d.1 | **CC BY 4.0** | Transverse muscle images with cross-sectional-area masks (Marzola et al., Comput Biol Med 2021). 3.35 GB | No | Verified (licence) |
| **Distal biceps brachii myotendinous-junction videos** | Zenodo 7081639, DOI 10.5281/zenodo.7081639 | **CC BY 4.0** | 2D videos over a range of elbow angles and tendon loads. 27.3 GB | No | Verified (licence) |
| **Soleus fascicle-length dynamic US** | Dryad, DOI 10.5061/dryad.vq83bk3rp | **CC0** | 6 participants, 5 ankle-motion tasks; MATLAB files. 8.8 GB | No | Verified (licence) |
| **FALLMUD** (CEA) | https://kalisteo.cea.fr/index.php/fallmud/ | **unverified** (HTTP 503) | Listed in US-43d as a muscle segmentation dataset | ? | Unverified |

No open **knee-cartilage** or **Achilles** imaging dataset with a verifiable licence was found within the search budget. The Zenodo knee-OA record 12087088 is metadata-only, with 0 MB of files.

---

## 6. Vascular

### 6.1 Common Carotid Artery Ultrasound Images (Mendeley)
- **Source:** https://data.mendeley.com/datasets/d4xt63mgjm — **DOI 10.17632/d4xt63mgjm.1** (2022-11-14)
- **License:** **CC BY 4.0.** **Access:** open. **Commercial use:** **Yes.**
- **Content:** 11 subjects, left and right sides, 100 frames each: 1,100 images plus 1,100 expert masks (2,200 PNG files, 709×749). Mindray UMT-500Plus with an L13-3s linear probe (**one device**). 298 MB.
- **Annotations:** CCA lumen segmentation (made by a technician and verified by an expert). **Pose:** no.
- **Limitations:** very small; frames come from cine loops, so they are highly correlated. **Status:** Verified.

The UTokyo "artery-ultrasound-siit" and DVT DICOM sets on Hugging Face were seen in the catalogue but not verified at a primary source.

---

## 7. Thyroid, breast, kidney, liver, gastric

| Dataset | Source / DOI | Licence / terms | Access | Commercial | Content | Status |
|---|---|---|---|---|---|---|
| **SegThy** (TUM) | https://www.cs.cit.tum.de/camp/publications/segthy-dataset/ | **CC BY**. "The license permits commercial use as long as the authors are cited." | Open zip | **Yes** | Sub-dataset 1: 28 volunteers, each with 1 MRI and 9 two-sided **3D US** scans; sub-dataset 2: 186 patients × 6 scans. **EM-tracked (PIUR tUS)**, Siemens Acuson NX-3 with VF12-4. Thyroid labels on all sub-dataset-1 MR and US | Verified |
| **TN3K** | https://github.com/haifangong/TRFE-Net-for-thyroid-nodule-segmentation | Code is MIT; **no data licence stated** | Baidu or Google Drive | Unclear | 3,493 thyroid-nodule images with masks "from various devices and views" | Partial |
| **DDTI** (Univ. Nacional de Colombia) | original host not reached | **unverified** | ? | Unclear | About 99 cases and 134 images (secondary) | Unverified |
| **Stanford Thyroid US Cine-clip** | https://aimi.stanford.edu/datasets/thyroid-ultrasound-cine-clip, DOI 10.71718/7m5n-rh16 | Stanford AIMI agreement (licence text not rendered on the page) | AIMI registration | **No** (AIMI datasets are non-commercial) | 167 patients, 192 biopsy-proven nodules, cine clips with radiologist segmentations | Partial |
| **BUSI** (Cairo) | https://scholar.cu.edu.eg/?q=afahmy/pages/dataset ; Data in Brief 2020, doi:10.1016/j.dib.2019.104863 | **Not stated.** The article is CC BY but no data licence was found; the host showed a CAPTCHA | Open | Unclear | 780 images (benign, malignant, normal), 600 women, LOGIQ E9 and E9 Agile, masks | Partial |
| **Breast-Lesions-USG (BrEaST)** | TCIA, DOI 10.7937/9WKK-Q141 | **CC BY 4.0** | Open | **Yes** | 256 scans from 256 patients, 266 segmented lesions, BI-RADS features, pathology | Verified |
| **Open Kidney Ultrasound** | https://github.com/rsingla92/kidneyUS | **CC BY-NC-SA**. "Data may not be used for commercial purposes"; registration is manually reviewed to exclude commercial users | Registration | **No** | More than 500 B-mode kidney images (1 per patient); 2 sonographers' polygon annotations (4 classes); **per-image quality and view attributes**; **multi-vendor** (Philips, GE, Acuson, Siemens, Toshiba, SonoSite) with a make/model CSV | Verified |
| **Annotated Ultrasound Liver images (AUL)** | Zenodo 7272660 | **CC BY 4.0** (Zenodo field). The description adds "subject to copyright… you should contact the author… cite" | Open | Yes per licence; contact the authors | Benign, malignant and normal liver images with liver and mass outlines. 70 MB | Partial |
| **B-mode fatty liver** (Byra) | Zenodo 1009146 | **CC BY 4.0** | Open | Yes | Steatosis dataset, IJCARS 2018. 52 MB `.mat` | Verified |
| **Point-of-Care Gastric Ultrasound in Healthy Volunteers** | PhysioNet, DOI 10.13026/xpj0-mv11 (v1.0.0, 2026-11-17) | **CC BY 4.0** | Open | **Yes** | 30 volunteers × 4 gastric states × 2 positions: 240 stills and 480 five-second cine loops. **One operator, one curvilinear system**; protocol-derived state labels; machine-settings table. 1.2 GB | Verified |

---

## 8. Tracked, pose and volumetric datasets

### 8.1 TUS-REC2024 (Trackerless 3D Freehand US Reconstruction, MICCAI 2024; UCL)
- **Sources:** challenge site https://github-pages.ucl.ac.uk/tus-rec-challenge/TUS-REC2024 ; data records:
  - Train Part 1: Zenodo 11178509, DOI 10.5281/zenodo.11178509 (43.4 GB plus `calib_matrix.csv`)
  - Train Part 2: Zenodo 11180795, DOI 10.5281/zenodo.11180795 (40.4 GB)
  - Train Part 3: Zenodo 11355500, DOI 10.5281/zenodo.11355500 (landmarks, 185 KB)
  - Validation: Zenodo 12979481, DOI 10.5281/zenodo.12979481 (v2.0.0, 4.84 GB)
  - The challenge-design document is Zenodo 10991501 (CC BY 4.0). **That licence covers the PDF only, not the data.**
- **License (data records):** **CC BY-NC-SA 4.0** (`cc-by-nc-sa-4.0`). Policy page (https://github-pages.ucl.ac.uk/tus-rec-challenge/policies.html): "The data is provided under CC BY NC SA license", "exclusively intended for research purposes… in compliance with the restrictions imposed by the original ethics approval and patient consent", and "commercial use of the training and validation data is prohibited." News of 30/06/2025: TUS-REC2024 data "are publicly available for research purpose as long as the challenge paper is properly cited."
- **Access:** open download from Zenodo (team registration is needed only to submit). **Commercial use:** **No.**
- **Content:** forearms of volunteers (left and right). Train: 50 subjects × 24 scans = 1,200 scans; validation: 3 subjects × 24 = 72 scans. Trajectories are straight-line, C-shape and S-shape, distal-to-proximal and back, with the probe perpendicular or parallel. Each scan is an `.h5` file with `frames` [N,H,W] and `tforms` [N,4,4] (tracker tool to camera).
- **Device:** a single device. Ultrasonix (BK) with a 4DC7-3/40 curvilinear probe at 6 MHz, 9 cm depth, 480×640, 20 fps, no speckle reduction. **Optical tracking with NDI Polaris Vicra.** A pinhead-based calibration matrix (pixel to mm, image to tool) is provided, along with landmarks.
- **Pose:** **yes. Per-frame 6-DoF optical tracking with calibration.** This is the best open source of tracked freehand pose for navigation research.
- **Limitations:** forearm only; healthy volunteers; one scanner and probe; non-commercial.
- **Status:** Verified.

### 8.2 TUS-REC2025 (MICCAI 2025)
- **Sources:** https://github-pages.ucl.ac.uk/tus-rec-challenge/ ; Train: Zenodo 15224704, DOI 10.5281/zenodo.15224704 (**restricted**, with user access requests disabled on Zenodo; links are sent after challenge registration); Validation: Zenodo 15699959, DOI 10.5281/zenodo.15699959 (open, 1.23 GB). The design document Zenodo 15119085 is CC BY 4.0 (PDF only).
- **License:** **CC BY-NC-SA 4.0** on both data records; the same policy page applies (research only, no commercial use). **Important:** the 30/06/2025 news item states "the TUS-REC2025 Challenge datasets are not permitted for public use yet. They are intended solely for use within the scope of the TUS-REC2025 Challenge." No later item lifting this was found (latest news 14/11/2025).
- **Access:** challenge registration (training data). **Commercial use:** **No.** Use outside the challenge is **currently not permitted**.
- **Content:** a new **rotational** protocol. The probe is placed near the elbow and fanned and rocked about a fixed contact point, then rotated about 90° and repeated. Train: 50 subjects × 2 scans = 100 scans (about 1,600 frames each); validation: 3 subjects × 2 = 6 scans. Landmarks: 100 per scan. Same Ultrasonix and NDI Polaris Vicra setup.
- **Pose:** **yes** (optical, per frame). **Status:** Verified.

### 8.3 "Freehand ultrasound without external trackers" (UCL, precursor to TUS-REC)
- **Source:** https://zenodo.org/records/7740734 — **DOI 10.5281/zenodo.7740734** (v2)
- **License:** **CC BY 4.0** (Zenodo API). **Commercial use:** **Yes** (per licence; check the consent scope with UCL).
- **Content:** 19 volunteers, both forearms, 12 scans each (L, C and S trajectories × parallel and perpendicular); 36–430 frames per scan at 480×640 and about 20 fps; `.mha` with tracking; NDI Polaris Vicra; Ultrasonix 4DC7-3/40; calibration matrix. 8.5 GB.
- **Pose:** **yes.** This is notable as the **only tracked-freehand human dataset found with a licence that permits commercial use**. **Status:** Verified.

### 8.4 Freehand 3D US probe tracking: raw sensor recordings (Technion, Solav Lab)
- **Source:** https://zenodo.org/records/22690904 — DOI 10.5281/zenodo.22690904 (2026-09-15); code: github.com/SolavLab/freehand-us-tracking-eval (archived as 10.5281/zenodo.23213919)
- **License:** **CC BY 4.0.** **Commercial use:** **Yes.**
- **Content:** 4 recordings (pivot, mixed, freehand and pivot-repeat). Each has a ZED X Mini stereo+IMU capture (.svo2), a RealSense D455 IR stereo+IMU capture (.bag) and a **Vicon marker-cluster ground truth at 240 Hz**. About 18 GB.
- **Pose:** **yes. Probe pose only, with no ultrasound images described.** Useful for benchmarking **inside-out visual-inertial probe tracking**, a cheap tracking option for SonoGuide. **Status:** Verified.

### 8.5 RESECT (NTNU / SINTEF; brain, intra-operative)
- **Source:** NIRD/Sigma2 archive https://archive.sigma2.no//dataset/5D6BFC33-F58D-4F56-88E8-C40AF269D6F2 — **DOI 10.11582/2017.00004**
- **License:** **CC BY 4.0** ("License: Creative Commons Attribution 4.0"; Constraints: CC-BY-4.0; Access Rights: public). **Commercial use:** **Yes.**
- **Content:** 23 patients with low-grade glioma. Pre-operative MRI (T1 and FLAIR) and **intra-operative 3D US volumes** from tracked 2D sweeps (before, during and after resection), with homologous landmarks in MINC `.tag` files. NIfTI and MINC formats. 3.3 GB.
- **Pose:** volumes are reconstructed in navigation (world) coordinates; **raw per-frame tracking is not provided** (the US is released as volumes). **Status:** Verified.

### 8.6 CuRIOUS (2018, 2019, 2022 challenges)
- CuRIOUS 2018 and 2019 (MICCAI) were MRI–iUS and iUS–iUS **registration** challenges built on RESECT, plus a hidden test set. CuRIOUS 2022 was a **segmentation** challenge; its design document is Zenodo 6361859 (CC BY-ND 4.0, **document only**).
- Data terms: use RESECT's CC BY 4.0 for the RESECT part. Terms for the additional test data (e.g., "EASY-RESECT") were **not verified**. **Status:** Partial.

### 8.7 BITE (Brain Images of Tumors for Evaluation; MNI Montreal)
- **Source:** http://nist.mni.mcgill.ca/?page_id=672 (the BIC page is marked outdated)
- **License:** **no licence stated.** Patients consented to "the distribution of their anonymized images online"; users must cite Mercier et al. 2012 (and Rivaz et al. 2015 for group 4). The old BIC page carries "All rights reserved" in its footer. **Commercial use:** unclear (assume no).
- **Content:** 14 brain-tumour patients (2010; IBIS NeuroNav). Group 1: pre/post-resection 2D and 3D US sweeps (4.6 GB). Group 2: pre-op MRI with pre-resection US (2.1 GB). Group 3: pre/post MR (565 MB). Group 4: pre-op MR with post-resection US (591 MB). Landmark `.tag` files.
- **Pose:** acquired with neuronavigation tracking, but the page does not describe released tracking streams. **Status:** Partial.

### 8.8 ReMIND (Brain Resection Multimodal Imaging Database; BWH)
- **Source:** https://www.cancerimagingarchive.net/collection/remind/ — **DOI 10.7937/3RAG-D070**
- **License:** **CC BY 4.0** (DataCite). **Access:** open (TCIA). **Commercial use:** **Yes.**
- **Content:** 114 patients (2018–2022): 369 pre-op MRI series, **320 3D intra-operative US series**, 300 intra-op MRI series and 356 segmentations. DICOM and NRRD.
- **Pose:** 3D US in navigation space (navigated acquisition); raw tracking not described. **Status:** Verified (DataCite).

### 8.9 Prostate-MRI-US-Biopsy (TCIA)
- **Source:** https://www.cancerimagingarchive.net/collection/prostate-mri-us-biopsy/ — **DOI 10.7937/TCIA.2020.A61IOC1A**
- **License:** **CC BY 4.0.** **Commercial use:** **Yes.**
- **Content:** 3D TRUS from the Artemis system (mechanical-arm **encoder-tracked**) with MRI, targets and **tracked biopsy-core coordinates**.
- **Pose:** **yes** (biopsy-core coordinates from arm kinematics, relative to the US volume). **Status:** Verified (DataCite).

### 8.10 μ-RegPro (MR to TRUS registration for prostate, MICCAI 2023)
- **Source:** https://muregpro.github.io/data.html ; design document Zenodo 7861715 (CC BY-NC-ND 4.0, document).
- **Content:** 108 transverse MR–TRUS pairs from the SmartTarget trial (65 train, 8 val, 35 test). TRUS is reconstructed from 57–112 frames acquired with a **digital stepper recording relative angles**. Volumes resampled to 0.8 mm isotropic, with gland segmentations and landmarks.
- **License (data):** **not verified** (the data-page text read did not include it). **Status:** Partial.

### 8.11 PLUS toolkit sample data
- **Source:** https://github.com/PlusToolkit/PlusLibData
- **License:** **BSD 3-Clause** (LICENSE file read). **Commercial use:** **Yes.**
- **Content:** test and sample data for the PLUS library, including tracked US sequence files (`.mha` / `.igs.mha` with per-frame transforms) used for calibration and reconstruction tests. The repository tree could not be listed (GitHub API not enabled for this session), so **specific files were not enumerated**. Mostly phantom and bench data. **Status:** Partial.

### 8.12 Other volumetric data usable for reslicing simulators
- **CETUS** (3D TTE ED/ES; non-commercial), **SegThy** (EM-tracked 3D thyroid; CC BY, commercial use OK), **Leg-3D-US** (optically tracked compounded lower-leg volumes; GPL), the **Shoulder 3D mosaicking** volumes (robot poses; CC BY 4.0), **RESECT**, **ReMIND** and **BITE** (brain iUS), **Prostate-MRI-US-Biopsy** and **μ-RegPro** (3D TRUS), the **4D Human Embryonic Brain Atlas** (CC BY-NC 4.0), and the **Multimodality STRAUS** simulated 3D echo (terms not stated).
- **Neonatal 3D transfontanellar US** (Zenodo 19593033, CC BY 4.0, 41 MB): a few NRRD neonatal brain volumes plus a MATLAB volume slicer. Tiny, but directly usable as a reslicing demo.

---

## 9. Foundation-model pretraining corpora

- **US-43d** (UltraSam; Meyer et al., CAMMA Strasbourg): https://github.com/CAMMA-public/UltraSam. The README describes "a collection of 43 datasets covering 20 different clinical applications, containing over 280,000 annotated segmentation masks from both 2D and 3D scans". **It is not redistributed as a single corpus.** The README lists the source links (CAMUS, EchoNet-Dynamic and -Pediatric, BUSI, HC18, kidneyUS, TN3K, DDTI, Kaggle nerve, ACOUSLIC, CCAUI, FH-PS-AOP, SegThy, μ-RegPro, MMOTU, BUS-BRA, BrEaST, etc.) together with conversion scripts. **The licence of US-43d is therefore the union of the source licences**, and many are non-commercial. Verified (README).
- **USFM** (universal ultrasound foundation model, Jiao et al.): the GitHub README at `openmedlab/USFM` was not found (404). No public release of its pretraining corpus was confirmed. **Unverified; assume it is not public.**
- **Hugging Face:** the catalogue (searched 2026-11-27) holds many re-uploads (BUSI, the nerve set, fetal planes, etc.) with licence tags that often differ from the originals. No large, properly licensed, multi-anatomy pretraining corpus was found there.

---

## 10. Summary table

| Dataset | Exam | Licence | Access | Commercial | Subjects | Acquisitions | Modality | Quality labels | Pose | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| EchoNet-Dynamic | Cardiac A4C | Stanford RUA | Registration + DUA | No | ~10,030 | 10,030 videos | 2D video | No | No | Verified |
| EchoNet-Pediatric | Cardiac A4C/PSAX | Stanford RUA | Registration + DUA | No | n/s | 7,643 videos | 2D video | No | No | Verified |
| EchoNet-LVH | Cardiac PLAX | Stanford RUA | Registration + DUA | No | n/s | 12,000 videos | 2D video | No | No | Partial |
| CAMUS | Cardiac A2C/A4C | CC BY-NC-SA 4.0 + terms | Open | No | 500 | 1,000 sequences | 2D video (half-cycle) | **Yes (Good/Medium/Poor)** | No | Verified |
| TED | Cardiac A4C | CC BY-NC-SA 4.0 + terms | Open | No | 98 | 98 full cycles | 2D video | Inherited (CAMUS) | No | Verified |
| CETUS | Cardiac 3D | CC BY-NC-SA 4.0 + terms | Open | No | 45 | 90 volumes (ED/ES) | 3D | No | No | Verified |
| syntheticCAMUS / STRAUS / DUPLEX / REVOLUS | Cardiac (simulated) | Not stated | Open | Unclear | 100 / 18 virtual / 4 / phantom | see §1.7 | 2D / 3D sim / Doppler | No | No | Verified (content) |
| MIMIC-IV-ECHO | Cardiac TTE | PhysioNet Credentialed 1.5.0 | Credentialed + DUA | Unclear | 4,572 | 524,137 DICOMs / 7,228 studies | 2D video DICOM | No | No | Verified |
| ECHOVIEW | Cardiac (views) | PhysioNet Credentialed 1.5.0 | Credentialed | Unclear | 463 | 29,196 echos | Labels | No | No | Verified |
| TMED-2 | Cardiac (AS) | TMED Health Data License (non-commercial) | Application + DUA | No | ~6,567 | ~6,790 studies | 2D images 112×112 | No | No | Partial |
| Unity Imaging | Cardiac PLAX | CC BY-NC-ND 4.0 (mirror) | Open | No | n/s | ~2,256 labelled frames | 2D images | Partial ("blurred") | No | Partial |
| Born POCUS | Lung | Per-video (mixed) | Open | Per file | n/s | >200 videos | 2D video | No | No | Verified |
| COVID-BLUES | Lung | CC BY-NC-ND 4.0 | Open | No | 63 | 362 videos | 2D video | No | Zone label | Verified |
| BEDLUS | Lung (B-lines) | Unverified | Request | Unclear | 113 | 1,419 videos | 2D video | No | No | Unverified |
| Uganda LUS vertical artefacts | Lung (B-lines) | CC BY 4.0 | Open | Yes | 255 | 401 images | 2D image | No | No | Verified |
| Kaggle nerve seg. | Nerve (BP) | Competition rules (unverified) | Kaggle account | Unclear | n/s | ~11,143 images | 2D image | No | No | Unverified |
| Regional-US brachial plexus | Nerve (BP) | Non-commercial DUA | Open (GitHub) | No | n/s | 163 videos | 2D video | No | No | Partial |
| FETAL_PLANES_DB | Obstetric | CC BY 4.0 | Open | Yes | 1,792 | >12,400 images | 2D image | No | No | Verified |
| HC18 | Obstetric | CC BY 4.0 | Open | Yes | 551 | 1,334 images | 2D image | No | No | Verified |
| African fetal planes | Obstetric | CC BY 4.0 | Open | Yes | 125 | 450 images | 2D image | No | No | Verified |
| PSFHS | Intrapartum | CC BY 4.0 | Open | Yes | 1,124 | 1,358 images | 2D image | No | No | Verified |
| ACOUSLIC-AI | Obstetric sweeps | CC BY-NC-SA 4.0 | Open | No | n/s | sweeps (38 GB) | 2D sweeps | No | Protocol only | Verified |
| FPUS23 | Obstetric phantom | Not stated | Open (Drive) | Unclear | phantom | 15,728 images | 2D image | No | Orientation class | Partial |
| Shoulder 3D mosaicking | MSK shoulder | CC BY 4.0 | Open | Yes | 5 | 321 volumes | 3D (robot-tracked) | No | **Yes** | Verified |
| Leg-3D-US | MSK leg | GPL | Open | Yes (copyleft) | 44 | volumes | 3D (optically tracked) | No | **Yes** | Verified |
| CCA (Mendeley) | Vascular | CC BY 4.0 | Open | Yes | 11 | 1,100 images | 2D image | No | No | Verified |
| SegThy | Thyroid | CC BY (commercial OK) | Open | Yes | 28 + 186 | 3D scans | 3D (EM-tracked) | No | **Yes** | Verified |
| Open Kidney | Kidney | CC BY-NC-SA | Registration | No | >500 | >500 images | 2D image | **Yes (attributes)** | No | Verified |
| BrEaST | Breast | CC BY 4.0 | Open | Yes | 256 | 256 scans | 2D image | No | No | Verified |
| BUSI | Breast | Not stated | Open | Unclear | 600 | 780 images | 2D image | No | No | Partial |
| Gastric POCUS | Gastric | CC BY 4.0 | Open | Yes | 30 | 720 acquisitions | 2D image + video | No | No | Verified |
| TUS-REC2024 | Forearm (tracked) | CC BY-NC-SA 4.0 | Open | No | 53 | 1,272 scans | 2D + optical pose | No | **Yes** | Verified |
| TUS-REC2025 | Forearm (tracked) | CC BY-NC-SA 4.0; challenge-only | Registration | No | 53 | 106 scans | 2D + optical pose | No | **Yes** | Verified |
| Freehand US w/o trackers | Forearm (tracked) | CC BY 4.0 | Open | Yes | 19 | 228 scans | 2D + optical pose | No | **Yes** | Verified |
| Probe-tracking raw sensors | Probe tracking | CC BY 4.0 | Open | Yes | n/a | 4 recordings | Stereo/IMU + Vicon | No | **Yes** | Verified |
| RESECT | Brain iUS | CC BY 4.0 | Open | Yes | 23 | 3D US volumes + MRI | 3D (navigated) | No | World-registered | Verified |
| ReMIND | Brain iUS | CC BY 4.0 | Open | Yes | 114 | 320 3D US series | 3D (navigated) | No | World-registered | Verified |
| BITE | Brain iUS | Not stated | Open | Unclear | 14 | 2D/3D sweeps | 2D + 3D | No | Not released | Partial |
| Prostate-MRI-US-Biopsy | Prostate TRUS | CC BY 4.0 | Open | Yes | n/s | 3D TRUS + cores | 3D (arm-tracked) | No | **Yes (cores)** | Verified |
| PLUS sample data | Phantom (tracked) | BSD-3-Clause | Open | Yes | n/a | sample sequences | 2D + pose | No | **Yes** | Partial |

*n/s = not stated on the sources read.*

---

## 11. Datasets ranked for each candidate exam

Ranking criteria, in order: (a) direct fit to an acquisition-guidance task (views, zones, quality, pose); (b) a licence usable by a research platform, giving a bonus if commercial use is allowed; (c) device and site diversity; (d) size.

**Cardiac**
1. **CAMUS.** The only open echo set with **per-view image-quality labels** (Good, Medium, Poor) together with segmentations. The best seed for quality-feedback models. Non-commercial.
2. **EchoNet-Dynamic, -Pediatric and -LVH.** Large and video-based, covering A4C, PSAX and PLAX. Useful for view-specific recognition and for testing whether a view is "good enough to measure". Non-commercial; registration required.
3. **TMED-2.** The only open set here with **multi-view labels** (PLAX, PSAX, A2C, A4C, other), which suits view classification. Low resolution; DUA.
4. **MIMIC-IV-ECHO (+ ECHOVIEW).** The largest multi-view clinical corpus, good for self-supervised pretraining. Credentialed; no ground-truth view labels.
5. **CETUS and STRAUS.** 3D volumes for **reslicing simulators**, so a guidance policy can be trained on synthetic probe motion. Small; non-commercial or terms not stated.
6. **Unity Imaging and TED.** Specialised keypoints and temporal segmentation.

**Lung**
1. **COVID-BLUES.** Standardised BLUE-protocol **zone labels**, the closest match to zone-by-zone guidance. One device; non-commercial.
2. **BEDLUS.** The largest B-line localisation set (if access is granted).
3. **Uganda LUS vertical-artefact set.** CC BY 4.0, polygon B-lines, African cohort.
4. **Born POCUS.** Heterogeneous; use only the CC BY subset, after an audit.
5. **LungUS-AB.** A-line and B-line labels; data terms need checking.

**Bladder:** **no open bladder-volume dataset was found** within the search budget. The fallback is simulation: CT/MR-derived phantoms, or the Kidney, Gastric and PLUS datasets for abdominal B-mode texture. *This is a gap; a dedicated search is needed.*

**Aorta (AAA screening):** **no open human abdominal-aorta B-mode dataset was found.** Zenodo 2650884 is a mouse Vevo 2100 dataset and is not transferable. The carotid set (CCA) is the closest vessel-segmentation proxy. *This is a gap.*

**FAST (trauma):** **no open FAST dataset with view or free-fluid labels was found.** Partial proxies: Open Kidney (the RUQ/LUQ kidney views include view and quality attributes, non-commercial) and liver datasets (RUQ texture). *This is a gap, and a key collection target for SonoGuide.*

**MSK**
1. **Shoulder 3D mosaicking** (CC BY 4.0, robot poses, MRI bone models). Directly useful for pose-conditioned guidance.
2. **Leg-3D-US** (optically tracked compounded volumes; the GPL is unusual for data, so get a licence review).
3. **STMUS_NDA, the biceps tendon videos and the soleus fascicle set** (2D; CC BY or CC0).

**Vascular**
1. **SegThy** (EM-tracked 3D neck US; the carotids and jugulars are being added as labels; CC BY with commercial use allowed). This doubles as a vascular and neck dataset.
2. **Mendeley CCA** (CC BY 4.0; small, single device).
3. **TUS-REC forearm scans** (forearm vessels are visible but not labelled).

**Procedural / nerve**
1. **Regional-US brachial plexus videos** (video; non-commercial DUA).
2. **Kaggle nerve segmentation** (large, but the terms are unverified and the labels are noisy).
3. **Prostate-MRI-US-Biopsy and μ-RegPro** (tracked interventional TRUS; CC BY 4.0 for TCIA).
4. **RESECT, ReMIND and BITE** (navigated intra-operative US).

**Obstetric**
1. **FETAL_PLANES_DB** (standard-plane labels, several machines, CC BY 4.0). The best plane-recognition seed.
2. **African fetal planes** (5 devices and 5 countries; CC BY 4.0). Use for external validation.
3. **ACOUSLIC-AI** (novice **blind-sweep protocol** sweeps; non-commercial). The most guidance-relevant obstetric dataset.
4. **HC18, PSFHS and FASS** (biometry segmentation; CC BY 4.0).
5. **FPUS23** (phantom orientation labels; licence unclear) and the **4D Embryonic Brain Atlas** (3D; CC BY-NC 4.0).

---

## 12. Pose and tracking data availability for navigation research

**Bottom line:** open ultrasound with **synchronised per-frame 6-DoF probe pose** is rare, and almost all of it shows healthy forearms, phantoms or intra-operative settings. None of it covers the exams SonoGuide targets (cardiac, lung, abdomen).

| Tier | Datasets | Pose type | Licence |
|---|---|---|---|
| **A. Per-frame tracked freehand 2D (raw)** | TUS-REC2024 (1,272 scans), TUS-REC2025 (106 scans), UCL "Freehand US w/o external trackers" (228 scans) | Optical (NDI Polaris Vicra), with calibration matrix | NC-SA (TUS-REC); **CC BY 4.0 (precursor)** |
| **B. Tracked or robotic 3D compounding** | Shoulder 3D mosaicking (robot), Leg-3D-US (OptiTrack), SegThy (EM, PIUR tUS) | Robot kinematics, optical or EM; released as volumes or workspaces | CC BY 4.0 / GPL / CC BY |
| **C. Navigated intra-operative volumes** | RESECT, ReMIND, BITE | Volumes in navigation or world coordinates; raw tracking not released | CC BY 4.0 / CC BY 4.0 / not stated |
| **D. Mechanically tracked TRUS** | Prostate-MRI-US-Biopsy (Artemis arm), μ-RegPro (stepper angles) | Encoder kinematics | CC BY 4.0 / unverified |
| **E. Probe-tracking ground truth without US** | Technion raw sensors (ZED, RealSense and Vicon) | Visual-inertial vs. motion capture | CC BY 4.0 |
| **F. Toolkit samples** | PLUS sample data | Tracked sequence `.mha` | BSD-3 |
| **G. Pose proxies (labels, not tracking)** | COVID-BLUES (BLUE zones), FPUS23 (fetus orientation), ACOUSLIC (sweep protocol), CAMUS and TMED (view labels) | Categorical | various |

**Implications for SonoGuide**
1. To learn **probe-motion policies** ("move toward the A4C view"), no open clinical tracked dataset exists. The practical route is to **simulate from volumes** (Tier B and C volumes, CETUS and STRAUS for cardiac, CT-derived phantoms), train in simulation, and validate on Tier A for the motion-estimation components.
2. Tier A gives the most transferable **frame-to-frame motion and trackerless pose** supervision, with one scanner and probe and the forearm only. The CC BY 4.0 precursor (Zenodo 7740734) is the one tracked set whose licence allows commercial use. Confirm the consent scope with UCL before any product use.
3. **TUS-REC2025 data must not be used outside the challenge** until the organisers lift the 30/06/2025 restriction.
4. Tier E (Technion) is useful for choosing a **low-cost tracking modality** (camera plus IMU on the probe) before a SonoGuide in-house collection.
5. The highest-value gap to fill with in-house IRB-approved collection is **tracked cardiac, lung and FAST sweeps with view and quality labels**.

---

## 13. References

1. EchoNet-Dynamic. https://echonet.github.io/dynamic/ ; https://aimi.stanford.edu/datasets/echonet-dynamic-cardiac-ultrasound (DOI 10.71718/yqp5-y078)
2. EchoNet-Pediatric. https://echonet.github.io/pediatric ; https://aimi.stanford.edu/datasets/echonet-pediatric (DOI 10.71718/d05h-gy43)
3. EchoNet-LVH. https://echonet.github.io/lvh/ ; https://aimi.stanford.edu/datasets/echonet-lvh (DOI 10.71718/wtrx-wj56)
4. CAMUS challenge page. https://www.creatis.insa-lyon.fr/Challenge/camus/ ; databases page https://www.creatis.insa-lyon.fr/Challenge/camus/databases.html
5. CREATIS Girder API (CAMUS_public, CETUS, TED, syntheticCAMUS, DUPLEX, REVOLUS, Multimodality STRAUS, synTEE). https://humanheart-project.creatis.insa-lyon.fr/database/api/v1/collection
6. Leclerc S. et al. Deep Learning for Segmentation using an Open Large-Scale Dataset in 2D Echocardiography. IEEE TMI 38(9):2198–2210, 2019. doi:10.1109/TMI.2019.2900516
7. Bernard O. et al. Standardized Evaluation System for LV Segmentation Algorithms in 3D Echocardiography. IEEE TMI 35(4):967–977, 2016. doi:10.1109/TMI.2015.2503890 ; https://www.creatis.insa-lyon.fr/Challenge/CETUS/databases.html
8. Painchaud N. et al. Echocardiography segmentation with enforced temporal consistency. IEEE TMI 41(10):2867–2878, 2022. doi:10.1109/TMI.2022.3173669
9. Multimodality STRAUS project page. https://humanheart-project.creatis.insa-lyon.fr/multimodalityStraus.html
10. MIMIC-IV-Echo v1.0.1. https://physionet.org/content/mimic-iv-echo/ (DOI 10.13026/307c-mr50); licence https://physionet.org/content/mimic-iv-echo/view-license/1.0.1/
11. ECHOVIEW v0.1. https://physionet.org/content/echoview/0.1/ (DOI 10.13026/ywz0-5b62)
12. MIMIC-IV-ECHO-Ext-LVVOLUMES-A4C-ROI. https://physionet.org/content/mimic-iv-echo-ext-lvvol-a4c/1.0.0/ (DOI 10.13026/713s-z339)
13. TMED-2. https://tmed.cs.tufts.edu/tmed_v2.html ; https://tmed.cs.tufts.edu/data_license.html ; https://tmed.cs.tufts.edu/data_access.html
14. Unity Imaging. https://data.unityimaging.net/ ; https://academictorrents.com/details/eeb1fb0e2e0e7bb8c6873f3357e45b545cba9fac ; Howard J.P. et al., Circ Cardiovasc Imaging 2021 (PMC8136463)
15. Born J. et al. COVID-19 LUS dataset. https://github.com/jannisborn/covid19_ultrasound (README, data/README.md, data/dataset_metadata.csv)
16. COVID-BLUES. https://github.com/NinaWie/COVID-BLUES ; Wiedemann N. et al., IEEE JBHI 2025, doi:10.1109/JBHI.2025.3543686
17. BEDLUS. https://github.com/rtlucassen/b-line_detection ; https://doi.org/10.7910/DVN/GLCZRB ; Lucassen R.T. et al., arXiv:2302.07844
18. Lung Ultrasound Imaging Dataset for LUS Vertical Artifacts. https://data.mendeley.com/datasets/h923m366sf (DOI 10.17632/h923m366sf.2)
19. LungUS-AB. https://zenodo.org/records/15582542 ; PeerJ CS 12:e3436 (2026)
20. Kaggle Ultrasound Nerve Segmentation. https://www.kaggle.com/c/ultrasound-nerve-segmentation (rules not readable; unverified)
21. Regional-US brachial plexus. https://github.com/Regional-US/brachial_plexus
22. FETAL_PLANES_DB. https://zenodo.org/records/3904280 (DOI 10.5281/zenodo.3904280); Burgos-Artizzu X.P. et al., Sci Rep 10:10200, 2020, doi:10.1038/s41598-020-67076-5
23. HC18. https://zenodo.org/records/1327317 (DOI 10.5281/zenodo.1327317); van den Heuvel T.L.A. et al., PLoS ONE 13(8):e0200412, 2018 (PMC6107118)
24. African fetal planes. https://zenodo.org/records/7540448 (DOI 10.5281/zenodo.7540448); Sendra-Balcells C. et al., Sci Rep 13:2728, 2023 (PMC9932015)
25. PSFHS. https://zenodo.org/records/10969427 (DOI 10.5281/zenodo.10969427); Chen G. et al., Sci Data 2024 (PMC11066050)
26. FPUS23. https://github.com/bharathprabakaran/FPUS23 ; Prabakaran B.S. et al., IEEE Access 2023, doi:10.1109/ACCESS.2023.3284315
27. ACOUSLIC-AI. https://zenodo.org/records/12697994 (DOI 10.5281/zenodo.12697994)
28. FASS. https://data.mendeley.com/datasets/4gcpm9dsc3 (DOI 10.17632/4gcpm9dsc3.1)
29. 4D Human Embryonic Brain Atlas. https://zenodo.org/records/10549081 (DOI 10.5281/zenodo.10549081)
30. Shoulder 3D Ultrasound Mosaicking Dataset. https://zenodo.org/records/20283247 (DOI 10.5281/zenodo.20283247)
31. Leg-3D-US. https://www.cs.cit.tum.de/camp/publications/leg-3d-us-dataset/
32. STMUS_NDA. https://data.mendeley.com/datasets/3jykz7wz8d (DOI 10.17632/3jykz7wz8d.1)
33. Distal biceps brachii MTJ videos. https://zenodo.org/records/7081639 (DOI 10.5281/zenodo.7081639)
34. Soleus fascicle dynamic US. https://doi.org/10.5061/dryad.vq83bk3rp
35. Common Carotid Artery Ultrasound Images. https://data.mendeley.com/datasets/d4xt63mgjm (DOI 10.17632/d4xt63mgjm.1)
36. SegThy. https://www.cs.cit.tum.de/camp/publications/segthy-dataset/
37. TN3K / TRFE-Net. https://github.com/haifangong/TRFE-Net-for-thyroid-nodule-segmentation
38. Stanford Thyroid Ultrasound Cine-clip. https://aimi.stanford.edu/datasets/thyroid-ultrasound-cine-clip (DOI 10.71718/7m5n-rh16)
39. BUSI. Al-Dhabyani W. et al., Data in Brief 28:104863, 2020 (PMC6906728); https://scholar.cu.edu.eg/?q=afahmy/pages/dataset
40. Breast-Lesions-USG. https://www.cancerimagingarchive.net/collection/breast-lesions-usg/ (DOI 10.7937/9WKK-Q141)
41. Open Kidney Dataset. https://github.com/rsingla92/kidneyUS
42. Annotated Ultrasound Liver images. https://zenodo.org/records/7272660 (DOI 10.5281/zenodo.7272660)
43. Byra M. et al. Fatty liver B-mode dataset. https://zenodo.org/records/1009146 (DOI 10.5281/zenodo.1009146)
44. Point-of-Care Gastric Ultrasound in Healthy Volunteers. https://physionet.org/content/gastric-ultrasound/1.0.0/ (DOI 10.13026/xpj0-mv11)
45. TUS-REC challenge site, policies and news. https://github-pages.ucl.ac.uk/tus-rec-challenge/ ; https://github-pages.ucl.ac.uk/tus-rec-challenge/policies.html ; https://github-pages.ucl.ac.uk/tus-rec-challenge/latest_news.html
46. TUS-REC2024 data. Zenodo 11178509, 11180795, 11355500, 12979481 (DOIs 10.5281/zenodo.11178509, .11180795, .11355500, .12979481); design document 10.5281/zenodo.10991501
47. TUS-REC2025 data. Zenodo 15224704 (train, restricted), 15699959 (validation); design document 10.5281/zenodo.15119085
48. Freehand ultrasound without external trackers. https://zenodo.org/records/7740734 (DOI 10.5281/zenodo.7740734)
49. Freehand 3D US probe tracking, raw sensor recordings. https://zenodo.org/records/22690904 (DOI 10.5281/zenodo.22690904)
50. RESECT. https://doi.org/10.11582/2017.00004 ; https://archive.sigma2.no//dataset/5D6BFC33-F58D-4F56-88E8-C40AF269D6F2
51. CuRIOUS 2022 design document. https://zenodo.org/records/6361859
52. BITE. http://nist.mni.mcgill.ca/?page_id=672 ; Mercier L. et al., Med Phys 2012
53. ReMIND. https://www.cancerimagingarchive.net/collection/remind/ (DOI 10.7937/3RAG-D070)
54. Prostate-MRI-US-Biopsy. https://www.cancerimagingarchive.net/collection/prostate-mri-us-biopsy/ (DOI 10.7937/TCIA.2020.A61IOC1A)
55. μ-RegPro. https://muregpro.github.io/data.html ; design document https://zenodo.org/records/7861715
56. PLUS sample data. https://github.com/PlusToolkit/PlusLibData
57. Neonatal 3D transfontanellar US. https://zenodo.org/records/19593033 (DOI 10.5281/zenodo.19593033)
58. UltraSam / US-43d. https://github.com/CAMMA-public/UltraSam
59. Hugging Face dataset catalogue API. https://huggingface.co/api/datasets?search=ultrasound
