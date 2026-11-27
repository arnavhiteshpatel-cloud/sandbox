# SonoGuide Competitive Landscape: AI Ultrasound Acquisition Guidance, Quality Assessment, and Simulation

*Prepared 2026-11-27 for SonoGuide, an experimental research and education platform for AI acquisition guidance and acquisition quality. This is not regulatory or legal advice.*

---

## Method and date of verification

- **Verification date:** 2026-11-27. Each claim below was checked against a web source or database on or shortly before this date.
- **Primary regulatory source:** the openFDA 510(k) API (`api.fda.gov/device/510k.json`), queried on 2026-11-27. The dataset's `last_updated` field read **2026-11-16**, so it holds decisions through about 2026-11-15. All K and DEN numbers, decision dates, and product codes come from this API. Where possible they were cross-checked against FDA 510(k) summary PDFs on `accessdata.fda.gov`, which were downloaded and text-extracted. Predicates and indications are quoted from those PDFs.
- **Federal Register:** the codified special controls for 21 CFR 892.2100 (FR Doc 2025-09837) and 21 CFR 868.1980 (FR Doc 2026-10907) were read in full text.
- **Other sources:** company press releases, investor and SEC filings, and peer-reviewed papers (PMC full text) were used for functionality, corporate events, and evidence.
- **Verification labels:**
  - **Verified:** confirmed in a primary source (FDA database or PDF, Federal Register, company or SEC release, peer-reviewed paper).
  - **Partial:** the core facts are primary-sourced, but some details come from trade press or marketing only.
  - **Unverified:** no primary source was found. Treat as a lead only.
- **Limits:**
  - The web-search budget for this session ran out before several minor items could be checked. Those items are marked *unverified*: ScanNav Audit, CAMUS and EchoNet datasets, Simulab, "Sonopractice", Ultromics and Echo IQ details beyond the FDA listings, QPath and Telexy credentialing tools, and Elevate/Vimedix current product pages.
  - FDA summaries for K260780 (HeartFocus 2026) and K251416 (UltraSight 2025) are mostly image-based PDFs. Only their indications text was readable.
  - CE-mark claims come from company statements unless noted. No EUDAMED lookups were done.
  - Prices are not reported anywhere in this document because no verifiable public list prices were found.

---

## 1. Regulatory map: FDA product codes relevant to AI acquisition guidance and quality

### 1.1 QJU: 21 CFR 892.2100, "Radiological acquisition and/or optimization guidance system" (Class II, special controls)

- **Origin:** created by the De Novo for **Caption Guidance (DEN190040)**. The request was received 2019-08-27 and granted 2020-02-07. FDA codified it in the Federal Register on 2025-06-02 [1].
- **Device definition:** a device that "interfaces with the acquisition system, analyzes its output, and provides guidance and/or feedback to the operator for improving image and/or signal quality" [1].
- **Special controls** relevant to SonoGuide [1]:
  - Clinical performance testing with a "quantitative evaluation of the diagnostic utility and quality of images/data acquired". This can come from clinical testing or "accepted virtual/physical systems designed to capture clinical variability".
  - Performance in a representative user population.
  - A human-factors analysis.
  - A **change protocol (PCCP-like)**.
  - A **documented training program with usability testing** showing its effect on users' acquisition of quality images.

**All QJU decisions in openFDA as of 2026-11-16** [2], with predicates confirmed in the 510(k) summaries:

| Number | Decision date | Device (applicant) | Target | Predicate (per summary) | Hardware named in summary |
|---|---|---|---|---|---|
| DEN190040 | 2020-02-07 | Caption Guidance (Caption Health; openFDA lists "Bay Labs, Inc.", the former name) | 2D TTE, 10 views | — (De Novo) | Terason uSmart 3200t (per later SE tables) |
| K200755 | 2020-04-16 | Caption Guidance (Caption Health) | 2D TTE | DEN190040 [3] | — |
| K201992 | 2020-09-18 | Caption Guidance (Caption Health) | 2D TTE | K200755 [4] | — |
| K243065 | 2025-01-15 | "Cardiac Guidance" (Caption Health, Inc., now GE HealthCare) | 2D TTE | Caption Guidance; updated PCCP expanding compatible systems [5] | "compatible general purpose" systems |
| K223347 | 2023-07-24 | UltraSight AI Guidance (UltraSight) | 2D TTE, 10 views; users "not including expert sonographers" | DEN190040 [6] | Philips Lumify S4-1 with Samsung Tab S6/S7 |
| K251416 | 2025-12-17 | UltraSight Guidance (UltraSight) | 2D TTE, 10 views | not machine-readable; PCCP language present [7] | expanded multi-system (company PR) [27] |
| K242807 | 2025-04-04 | HeartFocus v1.1.1 (DESKi) | 2D TTE, 10 views | DEN190040 [8] | Clarius PAHD3 |
| K260780 | 2026-06-03 | HeartFocus (DESKi) | 2D TTE (presumed) | summary is image-only; **content unverified** [9] | unverified |
| K260338 | 2026-07-15 | ThinkSono Guidance (ThinkSono GmbH) | **Lower-extremity compression ultrasound for DVT**, used by non-ultrasound-trained HCPs with remote clinician review | DEN190040 [10] | Clarius HD, HD3, PAL HD3 (K192107, K213436, K232704) |
| K261042 | 2026-10-02 | Lung Guidance (GE HealthCare) | **8-zone lung ultrasound**, B-line counting | DEN190040; reference device GE Venue (K170714) [11] | Vscan Air SL/CL (clinical study) |

**Takeaways**

- Every QJU 510(k) after 2020 cites the **Caption Guidance (DEN190040) lineage** as predicate.
- That lineage has spread from cardiac guidance into **vascular (DVT)** and **lung** guidance.
- A future SonoGuide clinical guidance product would follow this same 510(k) path. It would carry the full special-controls burden, including a clinical study, human factors, a training program, and a change protocol.
- openFDA lists **no QJU device for obstetrics, FAST/eFAST, abdominal/RUQ, renal, MSK, or pediatrics** as of 2026-11-16 [2].

### 1.2 Adjacent product codes

| Code / regulation | What it covers | Relevant examples (verified via openFDA [2]) |
|---|---|---|
| **QRG**, 21 CFR 868.1980, "real-time ultrasound anatomy visualization and labeling device" | Real-time anatomy highlighting before nerve blocks. Created by DEN220024 (Intelligent Ultrasound, ScanNav Anatomy PNB, granted 2022-10-18). Codified in Federal Register on 2026-06-01 [12]. | DEN220024; K232787 (ScanNav Anatomy PNB, 2023-10-06); **K250818 Nerveblox** (Smart Alfa Teknoloji, 2025-08-15). Nerveblox cites K232787 as predicate and reports an "Image Quality Score" compared against experts [13]. |
| **QIH**, 21 CFR 892.2050, automated radiological image processing | Measurement, view-classification, and **quality-score** software | DiA **LVivo IQS** K222970 (2023-02-01; "Quality Score feedback" for the apical 4-chamber view) [14]. Exo **AI Platform 2.0** K240953 (2024-08-05; "Quality Score feedback" for echo and lung while acquiring; predicate K222970) and AI Platform 2.2 K260217 (2026-02-24) [15]. **BrightHeart View Classifier** K243684/K251456 (fetal heart standard-view detection) [16]. Clarius AI apps. Us2.v1/v2. Caption Interpretation AutoEF K200621/K210747. |
| **QVD**, 21 CFR 892.2055, ML-based quantitative imaging software with PCCP | First used by Caption AutoEF De Novo **DEN220063** (2023-02-24). It uses an **Image Quality Score (IQS)** to select the best PLAX/AP4/AP2 clips and to flag studies with no adequate clips [17]. | DEN220063 |
| **IYN / IYO / ITX**, ultrasound systems and transducers | AI features often cleared inside a scanner 510(k) | Voluson Expert K242168 lists SonoLyst, **SonoLystLive** (traffic-light quality), SonoLyst IR (sorting), SonoLyst X (grading), and ScanNav AutoCapture [18]. Vscan Air K250087 added Caption AI compatibility [19]. **Sonio Detect** K230365/K240406/K252433 (view detection plus "verify quality criteria of the views") [20]. |
| **POK / QUO / SDJ** | AI interpretation (CADx, heart failure, amyloid) | Ultromics EchoGo, Echo IQ EchoSolv AS (K241245), AISAP Cardio (K234141), iCardio.ai CardioVision (K251293), BrightHeart Fetal EchoScan, Sonio Suspect, GE AutoAS (K254161). These are interpretation tools, not acquisition tools. |

**Implication.** "Quality score" functionality already has FDA precedent in at least five cleared products:

- LVivo IQS
- Exo AI Platform
- Caption AutoEF IQS
- Sonio Detect quality criteria
- Nerveblox Image Quality Score

SonoLyst grading also appears inside a Voluson 510(k). Quality scoring is not a novel regulatory category. It is a commoditizing feature that OEMs bundle into their systems.

---

## 2. Company profiles

### 2.1 Caption Health, now GE HealthCare (Caption Guidance / Caption AI)

- **AI functionality**
  - Real-time probe-manipulation prompts.
  - A quality meter.
  - AutoCapture and Save Best Clip.
  - AutoEF (Caption Interpretation, separately cleared as K200621/K210747 and De Novo DEN220063 [17]).
  - GE markets the combination on Vscan Air SL as **Caption AI** (announced 2024-04-03 at ACC; guidance + quality meter + AutoCapture/Save Best Clip + AutoEF) [21].
- **Target views:** 10 standard 2D TTE views for adults: PLAX, PSAX-AV/MV/PM, AP4/5/2/3, SubC4, SC-IVC [5].
- **Hardware:**
  - Originally Terason uSmart 3200t.
  - Vscan Air K250087 (2025-05-01) "added compatibility with Caption AI", which combines Caption Guidance K201992 and Caption Interpretation AutoEF K210747 [19].
  - K243065 (2025-01-15) is an updated PCCP that broadens the compatible systems [5].
- **Regulatory:**
  - FDA: DEN190040, K200755, K201992, K243065 (all QJU), plus the AutoEF clearances above.
  - CE: GE announced a CE mark for Vscan Air SL with Caption AI (trade-press reproduction of a GE release; *partial*).
- **Evidence:** Narang A, et al. *JAMA Cardiol.* 2021;6(6):624-632 [22].
  - 8 nurses with no prior echo experience each scanned 30 patients (240 total), with paired sonographer scans.
  - Diagnostic quality was reached for LV size, LV function, and pericardial effusion in 237/240 (98.8%) and for RV size in 222/240 (92.5%).
- **Corporate:**
  - GE HealthCare announced the acquisition on 2023-02-09 and closed it on 2023-02-17.
  - Terms: $127M upfront, a $10M holdback, and an earn-out valued at $13M (GE HealthCare 10-Q) [23].
  - GE has since built **Lung Guidance (K261042, 2026-10-02)** on the Caption predicate [11]. Its pivotal study had 63 patients and 14 users across 2 US sites. Five blinded readers rated 95.2% of studies acquired by non-expert trained HCPs as diagnostic quality, versus 96.8% for experts [11].
  - GE also cleared **AutoAS** (K254161, 2026-03-27, code POK) [2].
- **Business model:** bundled into GE's Vscan Air SL (Point of Care & Handheld segment). No public price was verified.
- **Limitations:**
  - Limited exam only, not a comprehensive echo.
  - Locked to GE hardware in its current commercial form.
  - The clinical evidence comes from academic centers.

### 2.2 GE HealthCare women's health: SonoLyst / Voluson (incorporating Intelligent Ultrasound ScanNav Assist)

- **AI functionality**, per the Voluson Expert 510(k) K242168 [18]:
  - **SonoLyst**: fetal standard-view recognition, automatic annotation, and measurement.
  - **SonoLystLive**: real-time "traffic light quality (green/amber/none)" checking that required views are captured.
  - **SonoLyst IR**: image sorting.
  - **SonoLyst X**: image grading.
  - **ScanNav AutoCapture** for the first and second trimester.
  - Separately, GE's 2025-01-28 release says SonoLystLive covers 11-14-week anatomy exams [24].
- **Hardware:** Voluson Expert 18/20/22, Voluson Signature 18/20, and Voluson SWIFT [24][25].
- **Regulatory:** cleared inside the Voluson system 510(k)s. Examples: K201828 (Voluson SWIFT, 2020-10-11), K242168 (2024-12-20), K252328 (2025-11-24), K261933 (2026-10-02) [2].
- **Corporate:** GE agreed on 2024-07-18 to buy Intelligent Ultrasound's clinical AI business for about $51M, including ScanNav Assist and the R&D team [25]. Trade press reports completion on 2024-10-01 at an EV of about $53M, excluding NeedleTrainer and the simulation business (*partial*) [26].
- **Limitations:** fetal AI is tied to premium Voluson consoles. There is no openly available benchmark of SonoLyst grading.

### 2.3 UltraSight

- **AI functionality:** a neural network estimates probe pose relative to the heart from the video stream. It gives "Navigate / Hold Position / No Heart" style guidance and assesses the quality of each view [6].
  - The first clearance lacked Caption's auto-capture and save-best-clip features [6].
- **Target views:** 10 standard 2D TTE views. Indicated users are medical professionals "not including expert sonographers" [6][7].
- **Hardware:**
  - K223347 covered Philips Lumify S4-1 with Samsung tablets [6].
  - On 2026-01-06 UltraSight announced clearance (K251416, 2025-12-17) extending its "Echo Stewardship Platform" to handheld, laptop, and cart-based systems that health systems already own [7][27].
- **Regulatory:**
  - FDA: QJU K223347 (2023-07-24) and K251416 (2025-12-17).
  - FDA: PVAD IQ software, QIH K252235 (2025-12-18), for patients with a percutaneous VAD [2].
  - CE mark August 2022 (trade press; *partial*).
- **Evidence:** Mor-Avi V, et al. *Circ Cardiovasc Imaging.* 2023;16(11):e015569 [28].
  - 9 novices (6 nurses, 3 residents) after about 8 hours of training scanned 240 patients at 3 centers.
  - Novice images had sufficient quality in 81-94% of views, versus 88-100% for sonographers.
  - Images were adequate for LV size/function, RV size, and effusion in about 93-100% of patients.
  - The study was industry-funded, and the device was used with Lumify only.
- **Business model:** an enterprise "Echo Stewardship" platform sold to health systems on top of existing scanners. Pricing was not disclosed.
- **Limitations:** cardiac only, and there is no unguided-novice control arm.

### 2.4 DESKi (HeartFocus)

- **AI functionality:** real-time guidance for 10 TTE views with auto-recording of clips. It is offered as an app or an SDK [8][29].
- **Hardware:** Clarius PAHD3 in K242807 [8]. Press materials say the US launch was initially on Butterfly devices (*partial*).
- **Regulatory:** QJU K242807 (2025-04-04, with PCCP) and K260780 (2026-06-03; details unverified) [2][8].
- **Evidence:** Trost B, et al. *JACC Adv.* 2025;4(8):102005 [30].
  - 8 nurses scanned 240 patients at Bordeaux and Lenox Hill.
  - 100% of novice exams were adequate for the four primary endpoints.
  - The IVC view was weakest (77.5% vs 98.3% for experts).
  - Auto-recorded clips were 99.7% diagnostic, versus 40.5% for manually recorded clips.
  - The study was company-funded and had no unguided control group.

### 2.5 ThinkSono (ThinkSono Guidance)

- **AI functionality:** a mobile app highlights vessels, gives real-time placement feedback, records compression cine loops, and flags clips for re-acquisition. A remote clinician reads the loops on a dashboard [10].
- **Regulatory:** QJU K260338 (2026-07-15) [10].
- **Evidence (510(k) summary):**
  - The US pivotal study enrolled 594 patients at 5 sites.
  - Across all studies: 1,691 patients at 24 sites, 157 DVTs.
  - Sensitivity 96% (70/73) and specificity 96% (74/77) in a reported analysis.
  - Median scan time 5:24 [10].
- **Relevance:** this is the first non-cardiac, non-GE QJU clearance. It shows that **acquisition guidance plus remote reading** is a viable model for under-served exams.

### 2.6 Butterfly Network

- **Hardware:** single-probe semiconductor ultrasound: iQ, iQ+, iQ3. The iQ3 was cleared under K232808 (2024-01-04) and launched in the US on 2024-02-13 [2][31].
- **AI tools:**
  - Auto Bladder Volume (K200980).
  - Auto B-line Counter (cleared 2023, per Butterfly's release).
  - NeedleViz.
  - **Butterfly Gestational Age Tool, K252148 (2026-03-27)** [2][32]: blind-sweep gestational age for singleton pregnancies at 16-37 weeks, on iQ+/iQ3. It was developed with UNC. The summary cites an MAE of 3.9 days for the model versus 4.7 days for biometry [32].
- **Guidance and education:**
  - **ScanLab** (iPad app) offers "written walkthroughs and reference imagery", "interactive labeling", and an "image quality indicator [that] provides real-time feedback". It is "for educational purposes only. Not for diagnostic use" [33].
  - Butterfly markets ScanLab, in-app training, and **Compass AI** enterprise software, which tracks per-trainee exam volume and quality for residencies (*partial*) [34].
  - Butterfly has **no FDA QJU guidance clearance** [2].
- **Third-party program:**
  - **Butterfly Garden**, an AI marketplace and SDK launched 2023-08 [35].
  - On 2026-01-06 Butterfly announced a 3D beam-steering API for Garden developers, expected in H1 2026. Its availability "depend[s] on ... regulatory considerations" [36].
  - A University of Rochester MSK training app is distributed free via Garden (*partial*).
- **Gates Foundation / LMIC:**
  - Gates grant INV-040773 (2022) for an AI obstetric ultrasound device for LMICs [37].
  - Butterfly launched its gestational age tool in Malawi and Uganda [38].
  - UNC published validation work [39].
- **Corporate and financials:**
  - FY2025 10-K filed 2026-02-27.
  - Q4 2025 revenue was $31.5M, with a Midjourney co-development deal contributing [40].
  - Q3 2026 revenue was reported at $32.6M in trade and earnings-transcript coverage (*partial*).
- **Implication for SonoGuide:** Butterfly owns an education funnel (ScanLab, Compass, university curricula) and an SDK. A hardware-agnostic educational quality tool would compete with ScanLab only inside Butterfly's ecosystem, but Butterfly's distribution into medical schools is strong.

### 2.7 EchoNous (Kosmos)

- **AI functionality:**
  - **Trio** (launched 2020): probe-position guidance, image-quality grading, and automatic cardiac anatomy labeling [41].
  - AI-assisted EF workflow, AI bladder volume, and Us2.ai software integration (partnership announced 2021-08) [42][43].
- **Regulatory:** Kosmos 510(k)s are K193518, K212100, K233826, and K242321 (product code IYN) [2].
  - K212100 states that the "AI-assisted EF Workflow and Trio tool are not yet cleared by the FDA". They were offered under the COVID-19 imaging enforcement policy [44].
  - Kosmos labeling states that **Trio "has not been cleared by the FDA"**. In the EU it is "approved for educational and training purposes only" (*partial*; product quick guide via trade search) [41].
  - No QJU clearance appears in openFDA [2].
- **Recent:** on 2026-02-17 EchoNous released iOS 5.0 with OB/GYN biometry and a vascular reporting package, targeting emergency medicine, L&D, and global health [45]. The homepage now promotes "Torso NXT" [46].
- **Limitations:** guidance is uncleared in the US and locked to Kosmos hardware.

### 2.8 Us2.ai (Eko.Ai Pte Ltd)

- **Functionality:** fully automated echo measurement and reporting (interpretation, not acquisition guidance).
- **Regulatory:** QIH K210791 Us2.v1 (2021-07-27), QIH K233676 Us2.v2 (2024-04-01), and SDJ K250151 Us2.ca (2025-06-20) [2].
- **Relevance:** downstream of acquisition. Embedded in Kosmos and other partners.

### 2.9 Philips (Lumify, DiA Imaging Analysis)

- **DiA:**
  - Philips agreed in 2023 to buy DiA Imaging Analysis for just under $100M (trade press) [47].
  - Philips pages describe DiA as "a Philips company" (*partial*).
  - DiA holds many LVivo QIH clearances, including **LVivo IQS (K222970)**, which gives a real-time apical-4-chamber Quality Score [14]. Its clinical study used 64 patients, with 75-81% agreement with sonographer quality tagging.
- **Lumify:** Philips markets AI Auto B-line Quantification and Auto EF on Lumify [48] (*partial*: marketing pages). Lumify is also the hardware in UltraSight's first clearance [6].

### 2.10 Samsung Medison (and Sonio)

- **On-console AI:** HeartAssist, BiometryAssist, ViewAssist (fetal view recognition and annotation), UterineAssist, and NerveTrack (real-time nerve detection) on HERA W9/W10 and V8 [49][50]. These are *partial*: Samsung newsroom only. Feature-level FDA status was not confirmed in the summary text.
- **Sonio:**
  - Samsung Medison bought Sonio (Paris) for about $92M. The deal was announced in May 2024 and completed on 2024-09-03 after French FDI approval [51].
  - Sonio stays independent and **vendor-agnostic**.
  - **Sonio Detect** (IYN; K230365 2023-07-25, K240406, K252433 2026-03-16) "automatically detect[s] views, detect[s] anatomical structures ... and verif[ies] quality criteria of the views", as a concurrent reading aid during acquisition [20]. Its validation used images from 7 sites in the US, France, and Germany, with view-detection sensitivity of about 0.90-0.96.
  - **Sonio Suspect** (POK) [2].
- **Implication:** vendor-neutral fetal quality and completeness checking is **already commercial and FDA-cleared**.

### 2.11 Exo (Exo Iris, Exo Works, AI Platform)

- **Hardware:** Exo Iris handheld (K211527, K222198) [2].
- **AI:** AI Platform 2.0 (K240953) gives LVEF, lung (A-lines/B-lines), bladder, IVC, and LV wall thickness, plus **"Quality Score feedback ... while acquiring"** for echo and lung. The predicate is LVivo IQS [15].
  - AI Platform 2.2 (K260217, 2026-02-24) followed under a PCCP [15].
  - Separate clearances: Strain AI (K242359) and Lung AI for pleural effusion and consolidation (K243239, MYN) [2].
- **Business:** device plus Exo Works workflow and credentialing software (*partial*: trade press).

### 2.12 Clarius

- **Hardware:** wireless handheld scanners.
- **AI:** Clarius AI (MSK calipers, K222406), Bladder AI (K232257), OB AI (K233955), Prostate AI (K243853), Median Nerve AI (K250226), and Ejection Fraction AI (K253593, 2026-03-02) [2].
- **App 13.1** (2026-10-28) bundles 30 AI models, including anatomy labeling and workflow tools such as preset selection and voice control (*partial*: trade press) [52].
- **Platform role:** Clarius is the hardware partner for HeartFocus (K242807) and ThinkSono (K260338) [8][10], and was the study probe in the Google/Northwestern blind-sweep study [53]. In practice it is the **de facto open platform for third-party guidance AI**.

### 2.13 BrightHeart

- **Products:** fetal heart AI with three clearances.
  - **B-Right Screen**: Fetal EchoScan, POK, K242342, 2024-11-14.
  - **Tablet support**: K251071.
  - **View Classifier**: QIH, K243684 / K251456, for standard-view detection "as an adjunct to the acquisition and interpretation" of second- and third-trimester fetal heart exams [16][2].
- **Evidence:** 579 exams for the view classifier. Mean sensitivity 0.939 and specificity 0.984 [16].
- **Funding:** €11M Series A, 2026-01-08 [54].

### 2.14 Other guidance-adjacent and interpretation companies (brief)

| Company | Verified facts | Relevance |
|---|---|---|
| **Intelligent Ultrasound ScanNav Anatomy PNB** (now with GE, per acquisition scope [26]) | De Novo DEN220024 (QRG), K232787 [2]. Created 21 CFR 868.1980 [12]. | Real-time anatomy highlighting for nerve blocks. Competitors: Nerveblox (K250818), Samsung NerveTrack, Mindray Smart Nerve. |
| **Rivanna (Accuro)** | Accuro 3S with SpineNav-AI, K243937 (2025-05-23). Accuro XV K254021 / K262093 (2026) [2][55]. | AI landmark detection for neuraxial anesthesia. Dedicated hardware. |
| **Fujifilm Sonosite** | PIV Assist AI (vein ID, catheter-to-vein ratio) launched 2025-11-19 on LX/PX/ST [56]. | Procedure guidance, not image-quality guidance. |
| **Mindray** | Smart Nerve ("educational tool" for nerve bundle identification), Auto EF Plus on TE X [57] (*partial*). | On-console features. |
| **AISAP** | AISAP Cardio K234141 (2024-08-01, POK) [2]. Cloud CADx for POCUS echo [58] (*partial*). | Interpretation. Company claims usability by less experienced users. |
| **iCardio.ai** | EchoMeasure K241430 (QIH, 2024-10-10). CardioVision K251293 (QUO, 2025-11-21) [2]. The EchoMeasure summary includes view classification and image-quality checks (trade summary; *partial*). | Interpretation and measurements. |
| **Ultromics** | EchoGo Core, Pro, Heart Failure, and Amyloidosis (K191171 … K240860) [2]. | Interpretation (HFpEF, amyloid). Not acquisition. |
| **Echo IQ** | EchoSolv AS K241245 (POK, 2024-10-04) [2]. | Interpretation from echo reports. |
| **Ligence** | Ligence Heart (QIH): K252105, K253535, K261733 (2025-2026) [2]. | Automated echo measurement. |
| **Vave Health** | Wireless probe K191541, K241051 [2]. No AI acquisition feature found. | Hardware only (*unverified* AI). |
| **Nanowear, Pie Medical, Ultivue** | Not investigated. They appear out of scope: Nanowear is wearables, Pie Medical is cardiac CT/MR/angio analysis, Ultivue is tissue imaging. | Skipped as irrelevant. |

---

## 3. Simulation and training companies

| Company / product | Verified facts | Automated acquisition scoring? |
|---|---|---|
| **Surgical Science** (Sweden): Simbionix **U/S Mentor**; Intelligent Ultrasound **ScanTrainer, HeartWorks, BodyWorks**; new **Aeris** | Bought Simbionix from 3D Systems for $305M (agreement 2021-07-28) [59]. Bought Intelligent Ultrasound Group plc via scheme of arrangement at £0.13/share (equity about £45.2M), completed 2025-02-18 [60][61]. Launched **Aeris** on 2026-08-26 ("transforming any body or surface into an interactive ultrasound simulator"), which won a CES 2027 Best of Innovation award on 2026-11-10 [62]. | Simulator metrics exist. Teslak et al. (*BMC Med Educ* 2024;24:15) found only **37 of 60** ScanTrainer automated metrics discriminated novices from experts (5 experts, 25 novices) [63]. Aeris scoring features are **unverified**. Current HeartWorks/BodyWorks branding after the acquisition is **unverified**. |
| **SonoSim** (SonoSimulator, LiveScan, Performance Tracker) | Real-patient case library on a sensor-tagged training probe. LiveScan turns "any manikin or live volunteer into a 'patient'" [64]. The 2025 sim-center brochure claims "Real-Time Performance Feedback Powered by AI", "Assess ultrasound image acquisition and interpretation with AI-driven analysis", "Virtual Tutor & On-Screen Probe Guidance", and "Built-in AI provides needle tip tracking feedback" [65]. | **Yes, claimed.** No independent validation found. The 2021 launch described AI first-pass review of saved images against "optimal" views, plus depth and gain (trade press; *partial*). |
| **Elevate Healthcare** (formerly CAE Healthcare): **Vimedix**, Blue Phantom | CAE sold CAE Healthcare to Madison Industries for C$311M EV (announced 2023-10-24, later closed). Rebranded Elevate Healthcare on 2024-05-15 [66]. | Vimedix records kinematic and probe-motion metrics (brochure). A McMaster thesis found only some metrics discriminated expertise and none correlated with the QUICk FAST rating [67] (*partial*). |
| **Kyoto Kagaku** | Broad physical phantom catalog (abdominal, FAST, neonatal, lung, QA) [68]. | No automated scoring. Phantoms are passive. |
| **Butterfly ScanLab** | See §2.6 [33]. | Real-time image-quality indicator, education-only labeling. Butterfly hardware only. |
| **EchoNous Trio** | See §2.7. EU educational/training-only labeling. | Quality grading on Kosmos only. |
| **Simulab, "Scanlab" (non-Butterfly), Sonopractice** | **Unverified.** No sources retrieved. | Unknown. |

---

## 4. Summary comparison table

Legend: G = real-time acquisition guidance; Q = quality scoring/feedback; V = view classification; I = interpretation/measurement; S = simulation.

| Company / product | Functions | Exams | Hardware dependence | FDA (verified) | Evidence strength | Verified |
|---|---|---|---|---|---|---|
| Caption / GE Caption AI | G, Q, I (EF) | Adult TTE (10 views) | GE Vscan Air SL (commercial); PCCP allows more | DEN190040, K200755, K201992, K243065 (QJU); DEN220063 (QVD) | Peer-reviewed multicenter (JAMA Cardiol 2021) | yes |
| GE Lung Guidance | G, Q, I (B-lines) | 8-zone lung | Vscan Air | K261042 (QJU) | 510(k) pivotal, 63 patients | yes |
| GE SonoLyst / ScanNav Assist | V, Q (traffic light), I | Fetal T1/T2 | Voluson consoles | Within Voluson 510(k)s (e.g., K242168) | 510(k) bench; no open benchmark | yes |
| UltraSight | G, Q | Adult TTE | Lumify → multi-system | K223347, K251416 (QJU) | Peer-reviewed (Circ CV Imaging 2023) | yes |
| DESKi HeartFocus | G, auto-record | Adult TTE | Clarius, others via SDK | K242807, K260780 (QJU) | Peer-reviewed (JACC Adv 2025) | partial |
| ThinkSono Guidance | G, Q, remote read | Lower-limb DVT | Clarius | K260338 (QJU) | 1,691 patients across studies (510(k) summary) | yes |
| Butterfly | I (GA, bladder, B-lines); Q (ScanLab, education) | Multi; OB blind sweep | Butterfly only | GA Tool K252148; iQ3 K232808 | UNC/JAMA studies for GA | partial |
| EchoNous Kosmos Trio | G, Q, labeling | Cardiac | Kosmos only | Trio **not cleared** | Limited | partial |
| Us2.ai | I | Echo | Vendor-neutral | K210791, K233676, K250151 | 510(k) | yes |
| Philips / DiA LVivo IQS | Q, I | Echo (A4C) | Philips + others | K222970 (QIH) | 510(k), 64 patients | yes |
| Exo AI Platform | Q, I | Echo, lung, bladder | Exo Iris | K240953, K260217 (QIH) | 510(k) | yes |
| Sonio Detect (Samsung) | V, Q (quality criteria) | Fetal T1-T3 | Vendor-agnostic | K230365, K240406, K252433 | 510(k), 7 sites | yes |
| Samsung Assist suite | V, I, nerve detection | Fetal, cardiac, nerve | Samsung consoles | Feature-level not confirmed | Vendor | partial |
| BrightHeart | V, I | Fetal heart | Vendor-neutral, tablet | K242342, K243684, K251456, K251071, K252294 | 510(k), 579 exams | yes |
| Clarius AI | I, labeling, workflow | Multi | Clarius only | 7 AI 510(k)s (2023-2026) | 510(k) | yes |
| Nerveblox / ScanNav Anatomy PNB | Anatomy highlighting, Q | Nerve blocks | Multi | K250818; DEN220024, K232787 (QRG) | 510(k) | yes |
| Rivanna Accuro | G (landmarks) | Neuraxial | Accuro device | K243937 etc. | Vendor | partial |
| SonoSim | S, Q (claimed AI) | Broad curriculum | SonoSim probe / LiveScan | Not a medical device | Vendor claims | partial |
| Surgical Science (U/S Mentor, ScanTrainer, HeartWorks, Aeris) | S, metrics | OB/GYN, echo/TEE, POCUS | Proprietary simulators | Not a medical device | ScanTrainer metric validity mixed [63] | partial |
| Elevate (Vimedix) | S, kinematic metrics | TTE/TEE/FAST | Manikin simulator | Not a medical device | Thesis-level | partial |

---

## 5. Implications for SonoGuide niche selection

### 5.1 Where *not* to compete

1. **Real-time adult cardiac acquisition guidance.** This space has three FDA-cleared products: Caption/GE, UltraSight, and HeartFocus. A fourth exists in EchoNous Trio (uncleared, Kosmos only). Each has a 240-patient multicenter study, PCCPs, and OEM or SDK distribution. An undergraduate team cannot differentiate here.
2. **Fetal standard-plane detection and quality checking.**
   - GE (SonoLyst/SonoLystLive, from the Intelligent Ultrasound acquisition), Samsung (ViewAssist plus Sonio Detect, which is vendor-agnostic and FDA-cleared with explicit "quality criteria" verification), and BrightHeart (fetal heart views) already cover this.
   - Public datasets such as FETAL_PLANES_DB (12,400+ images, 1,792 patients; Burgos-Artizzu et al., *Sci Rep* 2020;10:10200) [69] make this a well-trodden academic problem.
3. **LMIC gestational-age estimation from blind sweeps.**
   - The Butterfly GA tool is FDA-cleared (K252148) and deployed in Malawi and Uganda.
   - Google, Northwestern, and Jacaranda showed cross-hardware generalization (MAE 4.18 vs 4.48 days; Chicago and Nairobi; Clarius C3; JAMA Netw Open, 2026) [53].
   - UNC/FAMLI with Gates funding is active.
   - The core AI is solved and funded by much larger players.
4. **Generic "quality score" as a feature.** At least five FDA-cleared products already include it (§1.2). On its own it is not defensible.

### 5.2 Gaps that appear to remain (with caveats)

| Candidate niche | Why it may be open | Who partially occupies it | Risk |
|---|---|---|---|
| **A. Hardware-independent acquisition-quality assessment for education and simulation labs.** Score trainee clips captured on *real* scanners from any vendor against published rubrics, with explainable per-criterion feedback. | Simulator metrics are simulator-specific, and validity is mixed: 23 of 60 ScanTrainer metrics failed to discriminate [63]. Vendor quality indicators (ScanLab, Trio, LVivo IQS, Exo) are locked to one vendor's hardware. | SonoSim (claims AI acquisition assessment, own probe), Butterfly ScanLab and Compass AI (Butterfly only), Exo Works and other POCUS workflow tools (credentialing). QPath and Telexy were *not verified*. | SonoSim and Surgical Science (now consolidating U/S Mentor, ScanTrainer, and Aeris) could add this. Rubric ground truth needs expert raters. |
| **B. Research benchmarking toolkit for acquisition-quality and guidance models.** Standardized tasks, inter-rater agreement, calibration, and cross-device shift tests. | No cleared vendor publishes comparable benchmarks. Every cited pivotal study is single-device and industry-funded [22][28][30]. The 892.2100 special controls explicitly accept "accepted virtual/physical systems designed to capture clinical variability" and require generalizability discussion [1], so a credible evaluation harness has real value to researchers and possibly to sponsors. | Academic datasets (FETAL_PLANES_DB [69]; CAMUS and EchoNet-Dynamic are *unverified here*) cover classification, not acquisition quality per rubric. | Hard to monetize. Best treated as an academic or open-source credibility asset. |
| **C. Under-served exams without QJU guidance.** openFDA shows no QJU device for FAST/eFAST, RUQ/biliary, renal/hydronephrosis, pediatric, or MSK [2]. | ThinkSono (DVT) and GE (lung) show the Caption predicate extends beyond cardiac. | Kosmos "AI FAST" was described as uncleared (*partial*). Simulators already cover FAST *training*. | Clinical guidance needs a 510(k) with clinical study, human factors, training program, and PCCP. Start as education or research only. |
| **D. Blind-sweep / LMIC protocol-adherence training and QA.** Train and audit *how well* a community health worker performs a standardized sweep, rather than estimating GA. | GA estimation is crowded, but operator training and sweep-quality auditing across hardware appears less addressed. | Butterfly, UNC, and Google likely have internal sweep QC. Whether any is offered as a standalone product is *unverified*. | Partnerships with Gates/UNC/Jacaranda-type programs are needed. Data access is hard. |

### 5.3 Recommended positioning (skeptical)

- **Most defensible near-term wedge: A + B together.** Build a **vendor-neutral, offline, non-diagnostic acquisition-quality assessment and benchmarking tool for education and research**.
  - Score saved clips from any scanner or simulator against transparent, published criteria such as ACEP-style quality scales and ISUOG plane criteria.
  - Report rater agreement and calibration.
  - Start with **one exam where SonoGuide can obtain expert-labelled data** and where commercial tools are vendor-locked, for example a POCUS FAST/eFAST or RUQ curriculum used in sim labs.
- **Labeling must stay educational or research-only.** Butterfly ScanLab ("educational purposes only. Not for diagnostic use") [33] and Trio's EU educational labeling [41] show how incumbents handle this. Any real-time clinical guidance claim moves the product into 21 CFR 892.2100 (QJU) [1].
- **Do not claim** to outperform cleared cardiac or fetal products. There is no head-to-head evidence, and the incumbents hold multicenter data.
- **Validate the education claim before building more.**
  - Learning-transfer evidence is missing across the field. Mor-Avi 2023 explicitly did not test whether novices can later scan without AI [28]. Trost 2025 had no unguided control [30].
  - A small randomized education study (AI quality feedback vs. none, measuring later unaided performance) would be a genuine scientific contribution.
- **Watch these threats:**
  - Surgical Science's Aeris (2026), which could add scoring.
  - SonoSim's AI assessment claims.
  - The Butterfly Garden 3D API, which could let third parties ship guidance on Butterfly quickly.
  - Clarius's 30-model app and open partner model.

---

## 6. References

1. Federal Register Vol. 90 No. 104, 2025-06-02, FR Doc 2025-09837, "Medical Devices; Radiology Devices; Classification of the Radiological Acquisition and/or Optimization Guidance System" (21 CFR 892.2100). https://www.govinfo.gov/content/pkg/FR-2025-06-02/html/2025-09837.htm. See also the FDA De Novo decision summary DEN190040: https://www.accessdata.fda.gov/cdrh_docs/reviews/DEN190040.pdf
2. openFDA Device 510(k) API, queried 2026-11-27 (dataset last_updated 2026-11-16). https://api.fda.gov/device/510k.json (e.g., `?search=product_code:QJU`)
3. FDA 510(k) summary K200755 (Caption Guidance). https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200755.pdf
4. FDA 510(k) summary K201992 (Caption Guidance). https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201992.pdf
5. FDA 510(k) summary K243065 (Cardiac Guidance, Caption Health). https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243065.pdf
6. FDA 510(k) summary K223347 (UltraSight AI Guidance). https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223347.pdf
7. FDA 510(k) summary K251416 (UltraSight Guidance). https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251416.pdf
8. FDA 510(k) summary K242807 (HeartFocus v1.1.1). https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242807.pdf
9. FDA 510(k) letter/summary K260780 (HeartFocus). https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260780.pdf
10. FDA 510(k) summary K260338 (ThinkSono Guidance). https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260338.pdf
11. FDA 510(k) summary K261042 (Lung Guidance, GE HealthCare). https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261042.pdf
12. Federal Register FR Doc 2026-10907, "Classification of the Real-Time Ultrasound Anatomy Visualization..." (21 CFR 868.1980; DEN220024). https://public-inspection.federalregister.gov/2026-10907.pdf ; device record https://fda.innolitics.com/device/DEN220024
13. FDA 510(k) summary K250818 (Nerveblox). https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250818.pdf
14. FDA 510(k) summary K222970 (LVivo IQS). https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222970.pdf
15. FDA 510(k) summaries K240953 (Exo AI Platform 2.0) https://www.accessdata.fda.gov/cdrh_docs/pdf24/K240953.pdf and K260217 (AI Platform 2.2) https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260217.pdf
16. FDA 510(k) summary K243684 (BrightHeart View Classifier). https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243684.pdf
17. DEN220063 Caption Interpretation AutoEF (21 CFR 892.2055, QVD), decision record. https://fda.innolitics.com/device/DEN220063
18. FDA 510(k) summary K242168 (Voluson Expert 18/20/22; SonoLyst/SonoLystLive/ScanNav AutoCapture). https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242168.pdf
19. FDA 510(k) summary K250087 (Vscan Air; Caption AI compatibility). https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250087.pdf
20. FDA 510(k) summary K230365 (Sonio Detect). https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230365.pdf
21. GE HealthCare press release, 2024-04-03, "GE HealthCare introduces Caption AI on Vscan Air SL..." https://www.gehealthcare.com/en/about/newsroom/press-releases/ge-healthcare-introduces-caption-ai-on-vscan-air-sl-wireless-handheld-ultrasound-system-to-help-more-clinicians-capture-diagnostic-quality-cardiac-images
22. Narang A, et al. Utility of a Deep-Learning Algorithm to Guide Novices to Acquire Echocardiograms for Limited Diagnostic Use. JAMA Cardiol. 2021;6(6):624-632. https://pmc.ncbi.nlm.nih.gov/articles/PMC8204203
23. GE HealthCare, "GE HealthCare to Acquire Caption Health" (2023-02-09) https://www.gehealthcare.com/en/about/newsroom/press-releases/ge-healthcare-to-acquire-caption-health ; GE HealthCare Form 10-Q Q1 2023 https://www.sec.gov/Archives/edgar/data/1932393/000193239323000087/gehc-20230331.htm
24. GE HealthCare press release, 2025-01-28, enhanced Voluson Expert Series (510(k), SonoLystLive). https://www.gehealthcare.com/en/about/newsroom/press-releases/ge-healthcare-unveils-enhanced-voluson-expert-series-womens-health-ultrasound-systems-with-focus-on-early-detection-and-exam-efficiency
25. GE HealthCare press release, 2024-07-18, agreement to acquire Intelligent Ultrasound clinical AI business. https://www.gehealthcare.com/en/about/newsroom/press-releases/ge-healthcare-announces-agreement-to-acquire-clinical-artificial-intelligence-business-from-intelligent-ultrasound
26. Radiology Business, "GE HealthCare completes $53M acquisition of AI ultrasound business." https://radiologybusiness.com/topics/artificial-intelligence/ge-healthcare-completes-53m-acquisition-ai-ultrasound-business
27. ASE news / UltraSight release, 2026-01-06, "UltraSight Receives FDA Clearance to Expand Its AI-Guided Cardiac Echo Stewardship Platform." https://www.asecho.org/news/ultrasight-receives-fda-clearance-to-expand-its-ai-guided-cardiac-echo-stewardship-platform-across-ultrasound-systems/
28. Mor-Avi V, et al. Real-Time AI-Based Guidance of Echocardiographic Imaging by Novices. Circ Cardiovasc Imaging. 2023;16(11):e015569. doi:10.1161/CIRCIMAGING.123.015569. https://pmc.ncbi.nlm.nih.gov/articles/PMC10659245
29. DESKi / Business Wire, 2025-04-15, "FDA Grants Clearance for HeartFocus." https://www.businesswire.com/news/home/20250415792892/en
30. Trost B, et al. Artificial Intelligence Empowers Novice Users to Acquire Diagnostic-Quality Echocardiography. JACC Adv. 2025;4(8):102005. doi:10.1016/j.jacadv.2025.102005. https://pmc.ncbi.nlm.nih.gov/articles/PMC12308015/
31. Butterfly Network, 2024-02-13, "Butterfly Network Launches Next Generation Butterfly iQ3 in the United States." https://www.businesswire.com/news/home/20240213652085/en
32. FDA 510(k) summary K252148 (Butterfly Gestational Age Tool). https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252148.pdf
33. Apple App Store, "Butterfly ScanLab." https://apps.apple.com/us/app/-/id6467047819
34. Butterfly Education page. https://butterflynetwork.com/education
35. Butterfly Network, 2023-08-02, "Butterfly Network launches 'Butterfly Garden' AI Marketplace." https://www.businesswire.com/news/home/20230802800454/en
36. Butterfly Network, 2026-01-06, "Butterfly Network to Extend its Proprietary 3D Imaging Capabilities to Butterfly Garden Developers." https://www.businesswire.com/news/home/20260106655135/en/
37. Gates Foundation committed grant INV-040773 (2022). https://www.gatesfoundation.org/about/committed-grants/2022/04/inv040773
38. Butterfly Network, "launches first-to-market AI gestational age tool in sub-Saharan Africa." https://www.nasdaq.com/press-release/butterfly-network-launches-first-market-artificial-intelligence-gestational-age-tool
39. UNC Global Health, 2024-08, "AI-enabled ultrasound revolutionizes gestational age estimation in low-resource settings." https://globalhealth.unc.edu/2024/08/ai-enabled-ultrasound-revolutionizes-gestational-age-estimation-in-low-resource-settings/
40. Butterfly Network, 2026-02-26, "Butterfly Network Reports Fourth Quarter 2025 Financial Results." https://www.businesswire.com/news/home/20260226681361/en
41. EchoNous Trio launch release (2020). https://www.newswire.com/news/echonous-inc-seeks-to-redefine-bedside-care-with-the-launch-of-trio-an-21196740 ; Kosmos quick guide (regulatory footnotes) https://cdn.shopify.com/s/files/1/0586/8637/4003/files/quick_guide.pdf
42. EchoNous / Us2.ai partnership, 2021-08-05. https://www.businesswire.com/news/home/20210805005796/en
43. EchoNous homepage (Kosmos AI, Us2.ai, bladder). https://echonous.com/
44. FDA 510(k) summary K212100 (Kosmos; Trio/EF "not yet cleared"). https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212100.pdf
45. EchoNous / PR Newswire, 2026-02-17, Kosmos expansion (OB/GYN, vascular). https://prnewswire.com/news-releases/echonous-unveils-major-kosmos-expansion-bringing-robust-obgyn-and-vascular-tools-to-ai-enhanced-ultrasound-platform-302689083.html
46. EchoNous homepage (Torso NXT banner), accessed 2026-11-27. https://echonous.com/
47. Radiology Business, "Philips acquiring AI firm DiA Imaging Analysis for nearly $100M." https://radiologybusiness.com/topics/artificial-intelligence/philips-acquiring-ai-dia-imaging-analysis
48. Philips Lumify "What's new" (Auto B-line, Auto EF). https://acc.usa.philips.com/healthcare/sites/lumify-handheld-ultrasound/products/whats-new
49. Samsung Newsroom, ISUOG 2023 (BiometryAssist, ViewAssist). https://news.samsung.com/global/samsung-showcases-ai-based-automatic-measurement-and-diagnostic-solutions-at-isuog-world-congress-2023
50. Samsung Healthcare, RSNA 2021 (NerveTrack, HeartAssist). https://usa.samsunghealthcare.com/news-center/show/rsna-2021-push-to-leverage-ai
51. Samsung Healthcare, 2024-09-03, "Samsung concludes Sonio acquisition." https://usa.samsunghealthcare.com/news-center/samsung-concludes-sonio-acqusition ; announcement https://news.samsung.com/global/samsung-announces-acquisition-of-sonio-to-strengthen-its-leading-position-in-cutting-edge-medical-devices
52. AuntMinnie, "Clarius expands handheld ultrasound app to 30 AI models." https://www.auntminnie.com/clinical-news/ultrasound/news/16050255/clarius-mobile-health-clarius-expands-handheld-ultrasound-app-to-30-ai-models ; K253593 https://fda.innolitics.com/device/K253593
53. Google Research blog, 2026-10-21, "Empowering frontline maternal care with AI-assisted ultrasound" (links JAMA Netw Open paper, "Generalization of AI-Based Gestational Age Assessment Using Blind Sweep Ultrasonography"). https://research.google/blog/empowering-frontline-maternal-care-with-ai-assisted-ultrasound/
54. BrightHeart / Business Wire, 2026-01-08, €11M Series A. https://www.businesswire.com/news/home/20260108664483/en
55. FDA K243937 (Accuro 3S) https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243937.pdf ; Rivanna release https://www.biospace.com/press-releases/rivannas-next-generation-ultrasound-guidance-platform-and-ai-driven-imaging-software-receive-fda-510k-clearance
56. FUJIFILM Sonosite, 2025-11-19, "Introduces PIV Assist." https://www.fujifilm.com/us/en/news/fujifilm-sonosite-introduces-piv-assist
57. Mindray TE X product page (Smart Nerve, Auto EF Plus). https://www.mindray.com/na/products/ultrasound/point-of-care/te-series/te-x-portable-ultrasound-machine/
58. Cardiovascular Business, "FDA clears AI-powered POCUS platform for structural heart disease, heart failure" (AISAP). https://cardiovascularbusiness.com/topics/artificial-intelligence/fda-clears-ai-powered-pocus-platform-structural-heart-disease-heart-failure
59. 3D Systems Form 8-K Exhibit 99.1 (2021), sale of Simbionix to Surgical Science. https://www.sec.gov/Archives/edgar/data/910638/000117184321005318/exh_991.htm
60. Surgical Science, "Surgical Science Acquires Intelligent Ultrasound." https://surgicalscience.com/insights/news/surgical-science-acquires-intelligent-ultrasound/
61. Surgical Science press release 2024-12-19, recommended offer (MFN). https://storage.mfn.se/a27c8bb9-9d49-423f-bc6c-b089943d205b/241219-recommended-offer-to-acquire-intelligent-ultrasound-eng.pdf
62. Surgical Science news index (Aeris launch 2026-08-26; CES 2027 award 2026-11-10). https://surgicalscience.com/insights/news/
63. Teslak et al. Simulation-based assessment of upper abdominal ultrasound skills. BMC Med Educ. 2024;24:15. doi:10.1186/s12909-023-05018-1. https://link.springer.com/10.1186/s12909-023-05018-1
64. SonoSim LiveScan page. https://sonosim.com/livescan
65. SonoSim Sim Center Brochure 2025 (PDF). https://sonosim.com/hubfs/sim_center_brochure_2025.pdf
66. CAE press release, "CAE closes the sale of its Healthcare business to Madison Industries" https://www.theglobeandmail.com/investing/markets/stocks/CAE/pressreleases/24137358/cae-closes-the-sale-of-its-healthcare-business-to-madison-industries/ ; HealthySimulation (Elevate rebrand) https://www.healthysimulation.com/cae-healthcare-madison-industries/
67. Ward M. MSc thesis, McMaster University (2021), VIMEDIX-AR automated metrics for FAST. https://macsphere.mcmaster.ca/handle/11375/27287
68. Kyoto Kagaku Ultrasound Product Catalog 2025. https://kyotokagaku.com/downloads/UP-2%202025_Ultrasound_ProductCatalog_UP.pdf
69. Burgos-Artizzu XP, et al. Evaluation of deep convolutional neural networks for automatic classification of common maternal fetal ultrasound planes. Sci Rep. 2020;10:10200. doi:10.1038/s41598-020-67076-5. Dataset: https://zenodo.org/record/3904280
