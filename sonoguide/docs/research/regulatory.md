# SonoGuide: regulatory landscape (US FDA, standards, EU)

*Compiled 2026-11-27.*

> **Disclaimer.** This is a research summary, not legal or regulatory advice. SonoGuide is an experimental research platform. **It is not FDA-cleared, approved or authorised, it is not CE-marked, and it must not be used for clinical decisions or on patients outside an IRB-approved research protocol.** Device classification depends on intended use and labelling claims, and only FDA (or an EU notified body or competent authority) can make that determination. Consult qualified regulatory counsel and your institution's IRB and technology-transfer office before any human-subject use, data collection or commercialisation. Guidance status changes often; re-verify every item below against fda.gov before relying on it.

---

## 1. Where SonoGuide's functions would likely fall (if it were a device)

| SonoGuide function | Closest FDA precedent | Regulation / product code | Class / pathway |
|---|---|---|---|
| (1) Acquisition guidance (probe-movement prompts) | Caption Guidance, DEN190040 | 21 CFR 892.2100 / **QJU** | II, De Novo then 510(k) |
| (2) Anatomical recognition and labelling on live US | ScanNav Anatomy Peripheral Nerve Block, DEN220024 | 21 CFR 868.1980 / **QRG** | II, De Novo then 510(k) |
| (3) Image-quality assessment and feedback during acquisition | Bundled inside QJU devices (e.g. UltraSight "Quality Bar", K223347) | 892.2100 / QJU | II |
| (3b) Quality-based view or clip selection feeding quantification | Caption Interpretation Auto EF, DEN220063 (includes an Image Quality Score) | 21 CFR 892.2055 | II, De Novo |
| (4) Diagnostic interpretation (CADe/CADx, measurements) | Various | 892.2050 (e.g. QIH), 892.2060, 892.2070 (MYN), 892.2080 (QAS), 892.2090 (e.g. QDQ, QBS) | Mostly II, 510(k) or De Novo |
| (5) Clinical decision support | CDS guidance (Jan 2026) | FD&C Act §520(o)(1)(E) | **Image-analysing software does not qualify as non-device CDS** (criterion 1) |
| (6) Education or training only (simulator, phantom or recorded data) | FDA "examples of software functions that are not medical devices" | N/A | Potentially not a device if claims are purely educational |

---

## 2. Acquisition guidance (QJU, 21 CFR 892.2100)

- **DEN190040, Caption Guidance.** Requester listed as Caption Health, Inc. (Bay Labs, Inc. in some databases). Received 27 Aug 2019; granted **7 Feb 2020**; Class II (special controls). Breakthrough Device designation. Intended to help medical professionals acquire cardiac ultrasound images, as an accessory to compatible general-purpose ultrasound systems. Sources: https://fda.innolitics.com/device/DEN190040 ; https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpcd/classification.cfm?ID=QJU
- **Codified classification.** FDA published the final order in the Federal Register on **2 June 2025** (docket FDA-2025-N-1182), adding 21 CFR 892.2100, "Radiological acquisition and/or optimization guidance system." The order took effect 2 June 2025, and the classification applies from 7 Feb 2020. https://www.govinfo.gov/content/pkg/FR-2025-06-02/html/2025-09837.htm
  - *Identification:* a device "intended to aid in the acquisition and/or optimization of images and/or diagnostic signals" that analyses the acquisition system's output and gives the operator guidance or feedback.
  - *Special controls (summary):*
    1. Technical description.
    2. Non-clinical performance testing.
    3. Clinical performance testing, covering diagnostic utility and image quality across representative users and patients, generalisability, and use-related risk and human factors.
    4. **A protocol defining which future changes could significantly affect safety or effectiveness, with metrics and acceptance criteria.**
    5. A training programme with a usability report.
    6. Labelling covering intended users, training, and a warning that only qualified professionals interpret images.
- **QJU 510(k)s found** (via the Innolitics index of FDA data; K261042 confirmed on the FDA database):

| Number | Device | Applicant | Decision |
|---|---|---|---|
| K200755 | Caption Guidance | Caption Health | 16 Apr 2020 |
| K201992 | Caption Guidance | Caption Health | 18 Sep 2020 |
| K223347 | UltraSight AI Guidance | UltraSight | 24 Jul 2023 |
| K243065 | Cardiac Guidance | Caption Health | 15 Jan 2025 |
| K242807 | HeartFocus v1.1.1 | Deski | 4 Apr 2025 |
| K251416 | UltraSight Guidance | Ultrasight Ltd | 17 Dec 2025 |
| K260780 | HeartFocus | Deski | 3 Jun 2026 |
| K260338 | ThinkSono Guidance (DVT) | ThinkSono GmbH | 15 Jul 2026 |
| K261042 | Lung Guidance | GE Medical Systems Ultrasound & Primary Care Diagnostics | 2 Oct 2026, SESE |

  Index: https://fda.innolitics.com/productcode/QJU ; FDA: https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfPMN/pmn.cfm?ID=K261042

  *Note:* QJU has expanded beyond cardiac (DVT, lung). A future SonoGuide-like device would likely be a 510(k) against a QJU predicate, but only if its intended use and technology match.

## 3. Anatomical recognition

- **DEN220024, ScanNav Anatomy Peripheral Nerve Block** (Intelligent Ultrasound Ltd). Granted 18 Oct 2022. Created **21 CFR 868.1980** (Anesthesiology), product code **QRG**: real-time ultrasound anatomy visualisation and labelling for ultrasound-guided regional anaesthesia. The follow-on 510(k) K232787 was cleared 6 Oct 2023. A Federal Register classification notice was published 1 Jun 2026. Sources disagree on the request receipt date (8 vs 25 Apr 2022). https://fda.innolitics.com/device/DEN220024 ; https://www.federalregister.gov/documents/2026/06/01/2026-10907/medical-devices-anesthesiology-devices-classification-of-the-real-time-ultrasound-anatomy
- **View classification (example):** BrightHeart View Classifier (fetal heart), K243684, product code QIH, cleared March 2025 per the Innolitics index. https://510k.innolitics.com/device/K243684

## 4. Image-quality assessment

- There is no stand-alone "quality score" product code. In-scan quality feedback has been authorised as part of QJU guidance devices; the special controls explicitly mention "image or data quality."
- Quality-based clip selection feeding automated measurement appears in **DEN220063** (Caption Interpretation Auto EF, Image Quality Score for PLAX, A4C and A2C). This De Novo created **21 CFR 892.2055**, "Radiological machine learning-based quantitative imaging software with predetermined change control plan." https://www.accessdata.fda.gov/cdrh_docs/reviews/DEN220063.pdf ; regulation list: https://www.law.cornell.edu/cfr/text/21/part-892/subpart-B

## 5. Diagnostic interpretation (CADe/CADx and related)

21 CFR 892 Subpart B sections (per Cornell LII):
- 892.2050 Medical image management and processing system. Product code **QIH** is automated radiological image processing software (Class II); the FDA page notes adaptive AI is outside its scope.
- 892.2060 Radiological computer-assisted diagnostic software for lesions suspicious of cancer (e.g. POK).
- 892.2070 Medical image analyzer (e.g. **MYN**).
- 892.2080 Radiological computer-aided triage and notification software (**QAS**).
- 892.2090 Radiological computer-assisted detection and diagnosis software (e.g. **QDQ** lesions suspicious for cancer, **QBS** fracture).

Product-code to regulation mappings come from FDA classification pages and a third-party mirror. Verify the exact code for any specific claim at https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpcd/classification.cfm

Relevant guidances (final, September 2022): *Computer-Assisted Detection Devices Applied to Radiology Images and Radiology Device Data, Premarket Notification [510(k)] Submissions*, and *Clinical Performance Assessment: Considerations for Computer-Assisted Detection Devices Applied to Radiology Images…* https://www.fda.gov/regulatory-information/search-fda-guidance-documents/computer-assisted-detection-devices-applied-radiology-images-and-radiology-device-data-premarket

## 6. Clinical decision support (CDS)

- **Status:** FDA issued a revised **final** CDS guidance on 6 Jan 2026 and re-issued it on **29 Jan 2026**, superseding the 6 Jan version (per the FDA PDF). It replaces the 28 Sep 2022 final guidance. Docket FDA-2017-D-6569. It was issued without a prior comment period. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software
- **The four statutory non-device CDS criteria** (FD&C Act §520(o)(1)(E)): the software must be
  1. **not** intended to acquire, process or analyse a medical image, a signal from an IVD, or a pattern or signal from a signal acquisition system;
  2. intended to display, analyse or print medical information;
  3. intended to support or provide recommendations to a health-care professional; and
  4. intended to let the HCP independently review the basis for the recommendations.
- **Implication for SonoGuide:** any function that analyses ultrasound images or signals fails criterion 1, so it **cannot** be non-device CDS, however the output is phrased. The 2026 revision softened FDA's position on "singular recommendations" (criterion 3) but did not change criterion 1. Commentary: https://www.cov.com/en/news-and-insights/insights/2026/01/5-key-takeaways-from-fdas-revised-clinical-decision-support-cds-software-guidance

## 7. Software for education or training: when is it not a device?

- FDA lists, as examples of software functions that are **not** devices, tools that HCPs use for **medical training or education**, such as interactive anatomy diagrams or videos, medical flash cards with images, quizzes and surgical training videos. They are not intended for diagnosis, cure, mitigation, treatment or prevention of disease. https://www.fda.gov/medical-devices/device-software-functions-including-mobile-medical-applications/examples-mobile-apps-are-not-medical-devices (policy guidance: *Policy for Device Software Functions and Mobile Medical Applications*, last revised 2022 per FDA; exact revision date [unverified]).
- **Practical boundaries for a training-only SonoGuide** (interpretation, not FDA text):
  - Training on **simulators, phantoms and recorded or de-identified data**, with claims limited to skill acquisition, is the strongest fit for "not a device."
  - Guidance delivered **live on real patients** to obtain images used for care looks functionally like QJU devices, whatever the "training" label. Intended use is judged by labelling, advertising and circumstances of distribution (21 CFR 801.4).
  - Avoid claims such as "diagnostic quality," "acquire diagnostic images," or any disease detection.
  - Research use on human subjects still needs IRB review. Whether an IDE is needed (significant vs non-significant risk) is an IRB/FDA question; non-significant-risk studies follow abbreviated requirements under 21 CFR 812.
- **General Wellness** guidance was also revised as final on 6 Jan 2026. It is unlikely to apply, since ultrasound image acquisition is not a wellness function. https://fda.gov/regulatory-information/search-fda-guidance-documents/general-wellness-policy-low-risk-devices

## 8. AI-specific FDA guidance: status as of Nov 2026

| Document | Status | Evidence |
|---|---|---|
| *Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations* | **Draft** (issued January 2025). Not finalised as of Oct 2026; CDRH lists finalising it as an A-list priority for FY2027 | RAPS, 2 Oct 2026: https://www.raps.org/resource/fda-s-device-center-releases-guidance-agenda-for-fy-2027.html ; CRS IF13245 (June 2026): https://www.everycrsreport.com/reports/IF13245.html |
| *Marketing Submission Recommendations for a Predetermined Change Control Plan for AI-Enabled Device Software Functions* | **Final**, 4 Dec 2024. Covers all AI-enabled device software functions (the 2023 draft covered ML only) | https://www.govinfo.gov/content/pkg/FR-2024-12-04/html/2024-28361.htm |
| PCCP guidance for devices generally (non-AI) | Draft issued Aug 2024; one source mentions an Aug 2025 final. **Status [unverified]** | https://www.dataprivacyandsecurityinsider.com/2025/08/fda-final-guidance-on-pccp-streamlining-fda-approval-for-ai-enabled-medical-devices/ |
| *Content of Premarket Submissions for Device Software Functions* | **Final**, June 2023. Replaces the 2005 "level of concern" scheme with Basic and Enhanced documentation levels | https://www.fda.gov/regulatory-information/search-fda-guidance-documents/content-premarket-submissions-device-software-functions |
| CDS Software | **Final** (revised Jan 2026) | See §6 |
| General Wellness | **Final** (revised 6 Jan 2026) | See §7 |

*Relevance:* special control 4 of 892.2100 (a change protocol) and the PCCP guidance mean any learning-based guidance system is expected to pre-specify how models will be retrained and validated.

## 9. Quality system and standards

| Item | Status / notes |
|---|---|
| **FDA QMSR** (21 CFR 820 amended) | **Effective 2 Feb 2026.** Incorporates **ISO 13485:2016** by reference, with FDA-specific additions. FDA now inspects under CP 7382.850 (QSIT retired). An ISO 13485 certificate does not exempt a site from FDA inspection. https://www.fda.gov/quality-systems-regulation |
| **ISO 13485:2016** | QMS for medical devices; now the core of the QMSR |
| **IEC 62304** (software life cycle) | Edition 1 (2006) + Amd 1 (2015) is in force. **Edition 2 is in development.** Sources conflict on its 2026 stage (second committee draft vs FDIS), with publication most likely in 2027 [unverified]. Edition 2 reportedly replaces safety classes A/B/C with two process-rigour levels and widens scope to health software. https://blog.johner-institute.com/iec-62304-medical-software/iec-62304-2nd-edition-all-areas-of-application-and-changes/ |
| **ISO 14971:2019** | Risk management, with ISO/TR 24971 as the guidance companion. Edition from general knowledge; confirm on iso.org |
| **IEC 62366-1:2015 (+A1:2020)** | Usability engineering, directly relevant: 892.2100 special controls require human-factors data and a training-effect usability report. Edition from general knowledge; confirm on iec.ch |
| FDA cybersecurity premarket guidance | Applies if networked. Not re-verified in this pass |

*Research-stage recommendation:* adopt lightweight 62304-style practices from day one: requirements traceability, versioned datasets and models, a risk log in 14971 style, and formative usability notes in 62366 style. Retrofitting these later is expensive.

## 10. EU MDR Rule 11 (Annex VIII)

- Software that provides information used to make decisions for diagnosis or therapy is **at least Class IIa**. It is IIb if those decisions could cause serious deterioration of health or surgical intervention, and III if they could cause death or irreversible deterioration. Software that monitors physiological processes is IIa (IIb for vital parameters where variations could cause immediate danger). All other software is Class I.
- **MDCG 2019-11 Rev.1** (qualification and classification of software) was published **17 Jun 2025**. Commentators largely describe it as clarifying rather than changing Rule 11. https://health.ec.europa.eu/latest-updates/update-mdcg-2019-11-rev1-qualification-and-classification-software-regulation-eu-2017745-and-2025-06-17_en
- A **December 2025 European Commission proposal to revise Rule 11** (targeted MDR revision) is reported by COCIR. **Adoption status [unverified].** https://www.cocir.org/wp-content/uploads/COCIR-Position-Paper-EU-MDR-Targeted-Revision-Classification-Rule-11_FINAL-.pdf
- An acquisition-guidance tool that conditions which images are used for diagnosis would likely be argued as at least IIa under current Rule 11. That makes notified-body involvement and, for AI, EU AI Act high-risk obligations relevant. The AI Act's application to medical devices was not re-verified in this pass.

## 11. Bottom line for a research platform

1. Keep SonoGuide labelled and operated as **research or education only**: simulators, phantoms and retrospective de-identified data, or IRB-approved prospective studies.
2. The closest US pathway, should a clinical product ever be pursued, is **510(k) under QJU / 21 CFR 892.2100**. Its special controls work as a design checklist even now: clinical testing across users and patients, a human-factors and training report, and a change-control protocol.
3. Image-analysing functions **cannot** use the non-device CDS route.
4. Nothing here is cleared, and nothing here constitutes regulatory advice.
