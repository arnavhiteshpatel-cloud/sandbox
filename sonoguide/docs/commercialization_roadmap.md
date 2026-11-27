# SonoGuide Commercialization Roadmap

> **Results update (2026-11-27, v0.1).** The `[see results/…]` placeholders below are now filled by `docs/results_summary.md` (auto-generated from `results/`) and the PDF report. Key facts for this document: view recognition balanced accuracy 0.941 (95% CI 0.933–0.948, unseen patients) and 0.868 on the external African set; TT/TC/TV sub-plane 0.80; skull-segmentation HC error mean 2.40 mm (median 1.48 mm); technical-quality metrics only partly track expert quality (best AUROC 0.78 on CAMUS); **in simulation, single-frame probe-direction was identifiable for only 2 of 5 degrees of freedom and no image-only navigation policy reached the target plane** (oracle-pose bound 100%; perfect-quality hill climbing 28%), while windowed Level-2 trend feedback was 85–92% precise. Real-time numbers were measured on a Linux cloud CPU, not on Apple Silicon. These are offline-retrospective and simulation results only.
## A skeptical evaluation of six directions, a ranked recommendation, and a 24-month plan with kill criteria

| Field | Value |
|---|---|
| Document | `docs/commercialization_roadmap.md` |
| Version | 0.1 (DRAFT) |
| Date | 2026-11-27 |
| Primary sources | `docs/research/competitive_landscape.md`, `regulatory.md`, `hardware.md`, `datasets.md`, `collaborators.md`, `academic_landscape.md`, `data/tables/*.csv` |

> **Disclaimers.**
> - This is a strategy draft, **not legal, regulatory, financial or investment advice**.
> - SonoGuide is **experimental, research-use-only software. It is not FDA-cleared, approved or authorised, and it is not CE-marked.** Nothing in this document claims otherwise.
> - Regulatory status depends on intended use and claims, and only FDA (or an EU notified body or competent authority) can determine it.
> - **No human-subject research has been done.** All SonoGuide performance figures are placeholders (`[see results/…]`).
> - Market-size and price figures appear **only where a source exists**. Where no source exists, the document says so instead of estimating.

---

## 0. Bottom line (read this first)

1. **There is no verified evidence yet that anyone will pay for what SonoGuide does.** The research files contain no verified list price or budget figure for ultrasound assessment software in simulation centres or sonography programmes (`competitive_landscape.md` states that "no verifiable public list prices were found"). **Establishing willingness to pay is the first commercial milestone**, ahead of any engineering.
2. **Quality scoring is a commoditising feature, not a business.** At least five FDA-cleared products include it (LVivo IQS, Exo AI Platform, Caption AutoEF IQS, Sonio Detect quality criteria, Nerveblox Image Quality Score), and SonoLyst grading sits inside a Voluson 510(k) [1].
3. **The least-bad commercial hypothesis** is a **vendor-neutral, non-diagnostic acquisition-assessment and benchmarking tool for ultrasound education and for guidance-algorithm research**. It is gated on two things the research plan must show first:
   - blinded experts can agree on the criteria, and SonoGuide agrees with them across devices;
   - feedback improves *unguided* learner performance.
4. **Ranked recommendation:**
   1. training and simulation analytics, as the commercial test;
   2. research infrastructure, open source and grant funded, as the credibility engine;
   3. an under-served exam via collaboration, as a long-dated option;
   4. hardware-independent clinical QA;
   5. an SDK for manufacturers;
   6. a regulated device.
5. **A realistic base case** is that SonoGuide becomes a respected open research platform with publications and possibly a small education-tools business or an acqui-hire. It is not a venture-scale company. Plan for that base case and let evidence revise it.

---

## 1. What spending evidence actually exists (sourced only)

| Evidence | What it shows | What it does **not** show | Source |
|---|---|---|---|
| Surgical Science bought Simbionix (U/S Mentor) for **$305M** (2021) | Strategic value of medical simulation portfolios | Spending on ultrasound assessment software | [1] (ref 59 therein) |
| Surgical Science bought Intelligent Ultrasound Group (ScanTrainer, HeartWorks, BodyWorks) at £0.13/share, equity **≈ £45.2M**, completed 2025-02-18 | Consolidation of ultrasound simulators under one owner | Customer budgets | [1] |
| CAE sold CAE Healthcare (Vimedix, Blue Phantom) to Madison Industries for **C$311M EV**; renamed Elevate Healthcare | Same | Same | [1] |
| GE HealthCare bought Caption Health: **$127M upfront**, $10M holdback, earn-out valued at $13M | Value of a *cleared* guidance product with clinical evidence | Value of uncleared or education-only tools | [1] |
| GE bought Intelligent Ultrasound's clinical AI business for **≈ $51M** | Fetal-AI value to an OEM | — | [1] |
| Samsung Medison bought Sonio for **≈ $92M** | Value of vendor-agnostic, *cleared* fetal quality and completeness software | — | [1] |
| Philips agreed to buy DiA for **just under $100M** (trade press) | OEMs acquire AI rather than license it | — | [1] |
| BrightHeart **€11M Series A** (2026-01-08) | Venture appetite for cleared fetal-heart AI | — | [1] |
| Butterfly Q4 2025 revenue **$31.5M** | Scale of a leading handheld vendor with an education funnel | — | [1] |
| Anatomical phantoms **$5.3k–$47k** (e.g., Blue Phantom 18-week $9,850.62; transparent cardiac $5,281.32; full-torso TTE $30–47k, search snippets) | Simulation centres and programmes do spend thousands of dollars per training asset | That they would spend on software | [2] |
| Jump ARCHES endowment support **$112.5M**, competitive grants twice yearly | A local, non-dilutive *research* funding pool for engineer–clinician teams | Commercial revenue | [3] |
| IU School of Medicine reports **>2,400** students trained in POCUS | Scale of one large medical-school POCUS programme (a potential user base) | Budget per student | [4] |

**Missing evidence, to collect through interviews:**
- Simulation-centre software budgets.
- Prices for SonoSim, ScanTrainer, U/S Mentor or Vimedix.
- How sonography programmes pay for assessment tools.
- Who signs purchase orders.
- Typical pilot fees.

No figure for these is offered here.

---

## 2. Evaluation of the six directions

Each direction uses the same fields. "Fit" ratings are qualitative judgements, not measurements.

### 2.1 Training and simulation analytics (vendor-neutral, non-diagnostic)

| Field | Assessment |
|---|---|
| **What it is** | Objective, per-criterion acquisition-quality feedback and progress analytics for learners scanning **phantoms, simulators and consenting volunteers** on *any* scanner (frame grabber, DICOM, Clarius Cast). Instructor dashboard; rubric-aligned reports |
| **Actual buyers** | Simulation-centre directors (e.g., Jump Urbana, OSF Jump Peoria); medical-school POCUS directors (e.g., IU); emergency-ultrasound fellowship directors; diagnostic medical sonography programme directors. **Budget holder and procurement path unverified for every one of these**, which is the top discovery question |
| **Existing products** | **SonoSim** (claims "Real-Time Performance Feedback Powered by AI" and AI acquisition assessment; own sensor probe and LiveScan) [1]. **Surgical Science** U/S Mentor, ScanTrainer, HeartWorks/BodyWorks and the new **Aeris** (launched 2026-08-26; CES 2027 Best of Innovation; scoring features unverified) [1]. **Elevate Vimedix** (kinematic metrics) [1]. **Butterfly ScanLab** (image-quality indicator, "educational purposes only", Butterfly only) and **Compass AI** (trainee volume and quality tracking, *partial*) [1]. **EchoNous Trio** (EU educational labelling; Kosmos only) [1]. **Exo Works** (credentialing, *partial*). QPath and Telexy unverified |
| **Spending evidence** | Indirect only: simulator M&A values and phantom prices (§1). No verified software budget |
| **Distribution** | Direct sales to centres and programmes; academic word-of-mouth via publications; possible channel partnership with a simulator or phantom vendor (they could equally be competitors) |
| **Procurement** | University or hospital purchasing; vendor security and privacy questionnaires; accessibility review; possible sole-source justification for a small purchase. If the buyer is the founder's own institution, **conflict-of-interest management** is required |
| **Integration requirements** | Works with mixed fleets via HDMI frame grabber (e.g., Magewell USB Capture HDMI Gen 2, $249.99–319, snippet) or DICOM export [2]. Offline / local processing. Export of results to learning-management systems. Probably **Windows support**: SonoGuide is Mac-first, and whether centres run Windows is unverified but common for clinical carts |
| **Defensibility** | **Weak by default.** Incumbents own the simulator hardware and curricula and could add scoring. Possible moats (all hypotheses, §7): validated rubric + inter-rater datasets; demonstrated multi-device agreement; published learning-transfer evidence; integration into course workflows |
| **Technical differentiation** | Vendor neutrality on **real scanners** (vs simulator-locked metrics, whose validity is mixed: only 37 of 60 ScanTrainer metrics discriminated novices from experts [1]); calibrated abstention; per-criterion transparency with no hidden aggregate; optional tracked-pose metrics (path length, corrective actions) |
| **Regulatory** | Strongest fit for "not a device" **only if** use is limited to phantoms, simulators, recorded or de-identified data and volunteers in education, with claims limited to skill acquisition [5]. **Education-only labelling does not automatically exempt a product.** Intended use is judged by labelling, advertising and circumstances of distribution (21 CFR 801.4). Live use on real patients to obtain care images resembles QJU guidance whatever the label [5]. Image-analysing software **fails CDS criterion 1**, so the non-device CDS route is unavailable [5]. Avoid "diagnostic quality" claims |
| **Initial opportunity** | A paid or structured pilot in one course or semester at one simulation centre or sonography programme, on phantoms, after Stage 1 evidence exists |
| **Expansion** | Additional views and exams through protocol definitions (FAST/RUQ/renal with clinical collaborators); multi-site benchmarking of programmes; licensing to a simulator vendor |
| **Fit** | Regulatory posture: **good**. Buyer access: **moderate**. Market size: **unknown, probably small**. Defensibility: **weak–moderate** |

### 2.2 Hardware-independent acquisition-quality software (clinical QA / credentialing)

| Field | Assessment |
|---|---|
| **What it is** | Vendor-neutral quality assessment of *clinically acquired* studies for departmental QA and credentialing (e.g., POCUS QA review) |
| **Actual buyers** | Hospital POCUS directors and QA programmes (e.g., the UIC emergency-ultrasound QA workflow is a relevant model [6]); imaging departments; credentialing committees |
| **Existing products** | **UltraSight** "Echo Stewardship" enterprise platform on systems health systems already own (QJU K251416) [1]; **Exo Works** (workflow and credentialing, *partial*); **Sonio Detect** (vendor-agnostic fetal view detection and quality-criteria verification; K230365/K240406/K252433) [1]; **LVivo IQS** (K222970) [1]; Butterfly Compass AI [1] |
| **Spending evidence** | OEM acquisitions of quality-capable AI (Sonio ≈ $92M; DiA just under $100M) [1]. No verified QA-software budgets |
| **Distribution / procurement** | Enterprise hospital sales: IT security, PACS/VNA integration, legal review, value analysis committees. Long cycles; hard for a student |
| **Integration** | DICOM/PACS/VNA, worklists, identity management, audit logs, HIPAA-grade security |
| **Defensibility** | Low against cleared incumbents with clinical data |
| **Technical differentiation** | Abstention and transparency; but **no clinical training data** for any exam beyond public datasets |
| **Regulatory** | **Unresolved and risky.** In-scan quality feedback has been authorised as part of QJU devices [5]. Quality-based clip selection feeding measurement appears in DEN220063 (21 CFR 892.2055) [5]. Retrospective QA of patient images *might* be argued as non-device, but this needs **FDA feedback (e.g., a Pre-Submission)** before any claim. Image analysis cannot use the CDS route [5]. HIPAA applies to patient data |
| **Initial opportunity** | None realistic now |
| **Expansion** | Only after the education product has proven assessment validity |
| **Fit** | Regulatory: **poor/uncertain**. Buyer access: **poor**. Defensibility: **poor** |

### 2.3 Acquisition intelligence for an under-served exam (e.g., FAST/eFAST, RUQ, renal)

| Field | Assessment |
|---|---|
| **What it is** | Guidance and quality for an exam with no QJU guidance device |
| **Evidence of a gap** | openFDA (as of 2026-11-16) lists **no QJU device for obstetrics, FAST/eFAST, abdominal/RUQ, renal, MSK or pediatrics** [1]. Caution: an empty product code is not proof of demand. Simulators already cover FAST *training* [1], and Kosmos "AI FAST" was described as uncleared (*partial*) |
| **Actual buyers** | Clinical: emergency departments, trauma programmes, rural and EMS settings (via an OEM or health system). Education: the same as §2.1 |
| **Existing products** | No cleared QJU guidance for these exams. Adjacent: Clarius bundles 30 AI models, including anatomy labelling (*partial*) [1]; simulators with FAST modules (Vimedix, SonoSim) [1] |
| **Spending evidence** | ThinkSono (DVT) shows the Caption predicate extends beyond cardiac and that **guidance + remote reading** is viable [1]. No exam-specific budget data |
| **Data reality** | **No open FAST dataset with view or free-fluid labels was found.** Open Kidney is **CC BY-NC-SA** and "registration is manually reviewed to exclude commercial users" [7]. New in-house, IRB-approved, expert-labelled collection is required |
| **Distribution** | OEM partnership (Clarius is the de facto open platform: hardware partner for HeartFocus and ThinkSono [1]), or an education product first |
| **Integration** | For clinical use: on-device or app integration with low latency; for education: as §2.1 |
| **Defensibility** | Potentially **moderate–high** *if* SonoGuide builds a proprietary, consented, multi-device, tracked dataset with expert labels for that exam. That is a large if |
| **Regulatory** | Clinical guidance → **510(k) under QJU / 21 CFR 892.2100**, citing the Caption lineage. Special controls require [5][8]: clinical performance testing (diagnostic utility and image quality across representative users and patients); human factors; a change protocol; and a training programme with usability testing. Scale reference points: ThinkSono reported 1,691 patients across studies at 24 sites; GE Lung Guidance's pivotal study had 63 patients, 14 users and 2 sites, with GE's infrastructure behind it [1]. QMSR (ISO 13485-based) in force since 2 Feb 2026 [5]. EU: likely ≥ Class IIa under MDR Rule 11 [5] |
| **Initial opportunity** | An **education-only module** for one non-OB view on volunteers (protocol Stage 2B), co-developed with a POCUS educator, which also builds the dataset |
| **Expansion** | Clinical guidance only with a clinical partner, capital and a QMS, possibly through OEM licensing or acquisition |
| **Fit** | Long-term value: **highest**. Near-term feasibility: **low**. Keep as an option |

### 2.4 SDK licensed to manufacturers

| Field | Assessment |
|---|---|
| **Actual buyers** | Ultrasound OEMs (GE, Philips, Samsung, Clarius, Butterfly, EchoNous, Exo) |
| **Existing evidence** | OEMs **acquire** AI teams rather than license from small vendors: GE/Caption, GE/Intelligent Ultrasound, Samsung/Sonio, Philips/DiA [1]. Some open platforms exist: Butterfly Garden marketplace and SDK (a 3D beam-steering API announced for H1 2026, status unverified) [1]; Clarius partners [1]; DESKi offers HeartFocus as an app or SDK [1] |
| **Distribution / procurement** | OEM business development; supplier quality audits; long contracts |
| **Integration** | Embedded inference on OEM hardware or apps; for clinical features, the OEM's design controls. Butterfly's SDK is classed as non-medical-device software, with "the app provider responsible for any regulatory clearance" [2] |
| **Defensibility** | Low without unique data or clearances |
| **Regulatory** | Clinical features inherit QJU/QIH obligations; OEMs expect ISO 13485 / QMSR-compliant suppliers [5] |
| **Initial opportunity** | At most, an **education app** distributed through an open marketplace (e.g., Butterfly Garden, subject to approval and its 30-day online validation [2]). This is a distribution channel for §2.1, not a licensing business |
| **Fit** | **Poor** for an undergraduate now. More plausible as an eventual exit path than as a business model |

### 2.5 Research infrastructure for guidance development

| Field | Assessment |
|---|---|
| **What it is** | Open benchmark, simulator, tracked-acquisition pipeline, evaluation harness (calibration, abstention, rater-agreement tooling), and possibly a licence-clean tracked phantom dataset |
| **Actual buyers / users** | Academic ultrasound and robotics labs; startups building guidance algorithms; possibly regulatory-science groups. **Users are many; payers are few** |
| **Existing products / alternatives** | Free open source: PLUS, 3D Slicer/SlicerIGT, OpenIGTLink, MONAI; TUS-REC benchmark; simulators such as LOTUS (MIT licence) and Ultra-NeRF [9]. Field II is citationware, and commercial use needs consent [9] |
| **Spending evidence** | Research grants (e.g., Jump ARCHES [3]); Clarius research packages and Verasonics core-time rentals show labs pay for research access to *hardware* [2]. No evidence labs pay for benchmark *software* |
| **Distribution** | GitHub, papers, challenges and workshops; Slicer community |
| **Defensibility** | Not via exclusivity. Credibility and standard-setting are the moat (a "reference benchmark" position) |
| **Technical differentiation** | Navigation benchmark with oracle bounds; abstention-aware assessment; L2-vs-L3 analysis; an Apple-Silicon-native tracked pipeline (PLUS ultrasound drivers are Windows-only [2]) |
| **Regulatory** | Labelled "for research use only", it is outside device claims. The 892.2100 special controls accept "accepted virtual/physical systems designed to capture clinical variability" for clinical performance testing [1]. A long-term option is for a validated simulator or benchmark to serve sponsors as an evaluation tool. Formal FDA tool-qualification routes (e.g., the MDDT programme, from general knowledge, not verified in this pass) are slow and uncertain |
| **Initial opportunity** | Open release + publications + grant funding; optional paid support or custom-evaluation contracts for startups (unvalidated demand) |
| **Fit** | Feasibility now: **highest**. Revenue: **low**. Strategic value: **high** (credibility, collaborators, data) |

### 2.6 Specialised regulated device

| Field | Assessment |
|---|---|
| **What it is** | A cleared guidance or quality device for a specific clinical exam |
| **Buyers** | Hospitals and health systems, usually via OEM bundling (Caption on Vscan Air SL) or enterprise platforms (UltraSight) [1] |
| **Regulatory** | QJU 510(k): clinical study, human factors, training programme, change protocol/PCCP; QMSR; cybersecurity; EU MDR ≥ IIa [5][8] |
| **Requirements** | Capital, a QMS, clinical partners, regulatory staff, and a multi-year runway. Precedent studies: 240-patient multicentre studies for cardiac guidance [1] |
| **Fit** | **Not appropriate now.** Revisit only with evidence from §2.3, a clinical co-founder or partner, and institutional or venture funding |

---

## 3. Comparative summary

| Direction | Regulatory feasibility now | Buyer access for an undergrad | Evidence of willingness to pay | Defensibility | Time to first revenue | Strategic value |
|---|---|---|---|---|---|---|
| 2.1 Training & simulation analytics | Good (if claims are disciplined) | Moderate | None verified | Weak–moderate | 12–18 months (if any) | Moderate |
| 2.2 Clinical QA (hardware-independent) | Uncertain | Poor | Indirect (OEM M&A) | Poor | >24 months | Low–moderate |
| 2.3 Under-served exam | Education: good; clinical: hard | Moderate (via educators) | None | Potentially moderate–high (data) | Education 18–24 months; clinical years | High (option value) |
| 2.4 SDK to manufacturers | Depends on OEM | Poor | Counter-evidence (OEMs acquire) | Low | Unclear | Low now |
| 2.5 Research infrastructure | Good | Good | Grants only | Credibility-based | Grants 6–12 months | High |
| 2.6 Regulated device | Hard | Poor | Indirect (OEM M&A) | Moderate if cleared | Years | High but out of reach |

*Time estimates are planning judgements, not data.*

---

## 4. Ranked recommendation

1. **Training and simulation analytics (§2.1) is the commercial hypothesis to test first**, framed narrowly as "vendor-neutral, criteria-transparent acquisition assessment for ultrasound education on phantoms, simulators and volunteers."
   - *Why first:* it combines the most defensible regulatory posture with reachable buyers and the protocol's evidence plan.
   - *Why not yet:* there is no evidence of willingness to pay and no validation evidence.
2. **Research infrastructure (§2.5) is the credibility engine**: open source, grant-funded, publication-driven. It produces the validation evidence §2.1 needs and the collaborator network §2.3 needs. Do not expect revenue from it.
3. **An under-served exam via collaboration (§2.3) is a long-dated option.** Enter it as an *education module* for one non-OB view on volunteers. Build a consented, expert-labelled dataset as you go. Consider clinical guidance only if a clinical partner and funding appear.
4. **Clinical QA (§2.2): defer.** Regulatory ambiguity, enterprise sales and cleared incumbents.
5. **SDK to manufacturers (§2.4): do not pursue as a business.** Use open marketplaces only as channels if they help §2.1.
6. **Regulated device (§2.6): not now.**

**On the TT plane.** Keep it as the methods and benchmark testbed, with no fetal-clinical commercial ambitions. GE SonoLyst and Samsung/Sonio already occupy fetal quality checking with FDA clearances [1]. A fetal **education** use (sonography programmes on fetal phantoms) is the only fetal angle consistent with §2.1, and SonoGuide would compete there with ScanTrainer and U/S Mentor.

---

## 5. First-customer strategy

**Step 1: discovery before selling (months 0–4).**
- Run ≥30 structured interviews, ideally inside an I-Corps cohort (§8), across four segments:
  - simulation-centre directors and operations staff;
  - POCUS directors and fellowship directors;
  - sonography programme directors;
  - guidance-algorithm researchers.
- Questions to answer:
  - How is acquisition competency assessed today, and how long does it take instructors?
  - Mixed scanner fleet or single vendor?
  - Which existing tools (SonoSim, ScanTrainer, Vimedix, ScanLab/Compass), and what is wrong with them?
  - Who holds the budget, which budget line, and what is the purchase path and threshold?
  - What evidence would they need: rater agreement, learner outcomes, instructor time saved?
  - What would make them pay rather than use a free open-source tool?
- **Do not quote prices before this.** Price is to be discovered, not assumed.

**Step 2: evidence through research, not sales (months 2–9).**
- Run protocol Stages 1A and 1B with a faculty PI under IRB.
- Results (`[see results/…]`) become the sales collateral. Negative results are published as well.

**Step 3: one structured, preferably paid pilot (months 9–15).**
- **Option A: simulation-centre or sonography-programme pilot.**
  - Scope: one course or semester; phantoms, simulators or volunteers only.
  - Pre-agreed success criteria: e.g., instructor-rated usefulness, agreement with instructor grading, learner progress.
  - A modest fixed fee if the buyer agrees, otherwise a no-fee pilot with a written LOI stating conditions for purchase.
  - **Prefer a site outside the founder's home department** to keep the research and the commercial relationship separate. If at UIUC/Carle Illinois, use formal COI management.
- **Option B: research-tool licence or support contract** with a lab or startup developing guidance algorithms. Covers the benchmark and evaluation harness, custom protocol definitions and support.
  - The open-source core stays free.
  - What is sold is integration, validation runs and support.
  - Demand is unvalidated, so it must be tested in interviews.
- **Prerequisites for any paid pilot:**
  - a legal entity able to contract;
  - IP position clarified with OTM [10];
  - data-processing terms (local processing by default);
  - a security questionnaire answered;
  - "research and education use only, not for clinical use" in labelling and contract;
  - no marketing claims beyond the evidence.

**Success definition for the first customer.** A renewal or expansion intent in writing, plus at least one referenceable user. A logo alone does not count.

---

## 6. Milestones (0–6–12–24 months from 2026-12)

| Horizon | Product / technical | Evidence | Market | Organisation / funding |
|---|---|---|---|---|
| **0 (Dec 2026)** | Freeze v0.1. Tier-labelled Stage 0 report (`[see results/…]`). Windows/frame-grabber deployment test | — | Interview plan and target list (≥30) | Document IP provenance; OTM conversation [10]; faculty-sponsor outreach (Oelze/Song, HCESC) [6]; apply to Illinois I-Corps / Landuyt programmes (dates unverified) [11][12] |
| **6 months (~Jun 2027)** | Open benchmark release. Rubric-rating tool. Tracked phantom pipeline | **Stage 1A complete:** expert reliability; SonoGuide–expert agreement per device; L3 gate decision | ≥30 interviews done. ≥3 written expressions of interest from programmes, or a documented "no" | IRB approvals in place; preprint #1 (benchmark/assessment); iVenture or Cozad application if there is traction [12][13] |
| **12 months (~Dec 2027)** | Non-OB protocol definition drafted with a clinician. Instructor dashboard v1 | **Stage 1B pilot complete** (40 participants; transfer and retention estimates) | 1 structured pilot (paid or LOI) **or** a kill/pivot decision per §7 | Jump ARCHES proposal with faculty PI + clinician co-PI [3]; decide on entity formation only if a contract requires it |
| **24 months (~Dec 2028)** | Multi-device, multi-exam education product; consented dataset for one non-OB view | **Stage 2** simulation-centre trial (multi-cohort; volunteer non-OB view) | ≥3 paying programmes with renewal intent, **or** stop commercial work and continue as open research | If an entity exists and a research partner is willing: SBIR/STTR application. Regulatory Pre-Submission considered **only** if a clinical partner and funding exist |

---

## 7. Kill criteria (pre-committed)

Each criterion is evaluated at the 6-, 12- and 24-month reviews. Triggering one stops the named direction. It does not stop the open research.

| # | Criterion | Stops |
|---|---|---|
| K1 | After ≥30 interviews, **fewer than 5** budget-holding buyers rank acquisition-assessment as a top-3 problem **and** state willingness to pay for a vendor-neutral tool | §2.1 as a business |
| K2 | Blinded experts cannot reach adequate agreement on the rubric after one revision (e.g., Fleiss' κ lower 95% bound < 0.40 for global adequacy) | Any automated-assessment claim (if experts disagree, the target is ill-defined) |
| K3 | SonoGuide–expert agreement fails the pre-registered gate on ≥2 devices after one recalibration cycle | The vendor-neutral claim |
| K4 | The learning effect on **unguided** performance has a CI that excludes the smallest meaningful benefit in a pilot or definitive study | The "improves learning" claim. Fall back to an "assessment saves instructor time" hypothesis, which needs its own test |
| K5 | An incumbent (SonoSim, Surgical Science/Aeris, Butterfly Compass, Elevate) ships validated, vendor-neutral scoring on real scanners at low marginal cost, and interviewees say it is good enough | §2.1 differentiation |
| K6 | No clear IP position (OTM) within 6 months | Any paid work |
| K7 | No institution will host Stage 1 within 9 months | The education-evidence plan in its current form; reconsider scope |
| K8 | Any pressure to make diagnostic or clinical-use claims to close a sale | That sale (non-negotiable) |

---

## 8. Defensibility hypotheses to test

| # | Hypothesis | Test | Evidence that would support it |
|---|---|---|---|
| D1 | **Vendor neutrality matters**: programmes have mixed scanner fleets, and simulator-locked or vendor-locked metrics frustrate them | Interviews; fleet inventories (e.g., OSF Jump lists Mindray, SonoSite and GE systems [6]) | ≥60% of interviewed programmes use ≥2 vendors and report pain from vendor-locked tools |
| D2 | **Transparent per-criterion rubrics with published reliability** are valued over opaque scores | Interviews; A/B of report formats with instructors | Instructors prefer criterion-level reports and cite validity evidence as a purchase condition |
| D3 | **An expert-rated, multi-device dataset** is hard to replicate and improves models | Track data growth vs agreement gains; time and cost of rater hours | Measurable agreement gains per added device or site; partners agree to consented data pooling |
| D4 | **Learning-transfer evidence** differentiates SonoGuide from simulators whose metrics are not validated | Protocol Stage 1B/2 | Positive unguided-performance effect with CIs excluding trivial effects |
| D5 | **Open benchmark → standard-setting position** brings collaborators, citations and inbound interest | Downloads, external submissions, citations | Third-party groups report results on the benchmark within 12 months of release |
| D6 | **Calibrated abstention builds instructor trust** | Usability study (trust items) with and without abstention display | Higher trust and appropriate reliance when abstention is shown |
| D7 | **Workflow integration creates switching costs** | Pilot usage analytics | Weekly active instructor use and renewal intent |

If D1, D2 and D4 all fail, §2.1 has no moat and should be treated as open research only.

---

## 9. Funding options appropriate for an undergraduate (verified where marked)

| Option | What it is | Fit and caveats | Verified |
|---|---|---|---|
| **Illinois I-Corps** | Trains "university faculty and student entrepreneurs"; "part of the NSF Great Lakes Regional I-Corps Hub" [11] | Best first step: structured customer discovery. Programme dates and length not stated on the page | Yes (page read) |
| **NSF I-Corps Teams (national)** | Seven-week programme. Teams of 3–5 with "a technical lead, an entrepreneurial lead and an industry mentor". Eligibility via an NSF award active in the last five years **or** completing regional I-Corps training plus a recommendation letter [14][15] | Needs a technical lead (often faculty or postdoc). Funding amount per team not confirmed in this pass (see solicitation NSF 25-549) | Partial |
| **Landuyt Center for Entrepreneurship** (Grainger; tec.illinois.edu now redirects here) | Programmes include the **Cozad New Venture Challenge** (5,500 participants and more than $5M in funding and prizes since 2000), Illinois Innovation Award & Fiddler Innovation Fellowship, Maker Money, an **Intellectual Property Clinic**, Entrepreneurship Advising, and the Grainger Engineering Tech Startup Challenge [12] | Good for early non-dilutive money and IP advice. Per-programme amounts and eligibility not confirmed | Yes (names) |
| **iVenture Accelerator** (Origin Ventures Office of Entrepreneurship, Gies College of Business) | "Up to $20,000": "$10,000 in capacity funding" and "$2,500 stipends for 4 full-time team members"; "non-dilutive"; "No equity is taken" [13] | Selective ("top startups"). Better after early traction. Eligibility and deadlines not stated on the page | Yes |
| **Jump ARCHES** (HCESC + OSF HealthCare + UICOMP) | Competitive grants "for engineers and clinicians of every discipline"; proposals "twice annually"; $112.5M endowment support [3] | **Research** funding for a faculty-led engineer–clinician team (faculty PI expectation per `collaborators.md`). IP follows institutional policy | Yes |
| **Siebel Center for Design** | Human-centred design resource; lists an "Interdisciplinary Certificate in Health Innovation" [16] | Not a funder. Useful for user-research methods and student collaborators | Yes |
| **Illinois Ventures** | Pre-Seed Fund, Deep Tech Fund (seed and Series A) and an alumni Angel Network; "Backing Companies and People with University of Illinois DNA" [17] | Dilutive. **Premature until willingness to pay is shown** | Yes |
| **Office of Technology Management (OTM)** | Licenses university IP; has a startups section [10] | Required conversation on background IP; any university-owned foreground IP would need a licence | Yes (existence) |
| **Research Park / EnterpriseWorks** | Campus incubator | Site returned HTTP 503. **Not verified** | No |
| **NSF / NIH SBIR & STTR** | Federal small-business R&D funding | Requires a for-profit US small business. STTR requires a research-institution partner. Amounts and eligibility **not re-verified** in this pass (general knowledge) | No |

**Sequencing advice:** I-Corps (discovery), then the Landuyt programmes and IP Clinic, then Jump ARCHES (research evidence, with a faculty PI), then iVenture and Cozad once there is traction. Consider SBIR/STTR or Illinois Ventures only after K1–K4 are passed.

---

## 10. Risks

| Risk | Detail | Mitigation |
|---|---|---|
| Regulatory creep | Customers ask for use on patients during clinical rotations; marketing drifts toward "diagnostic quality" | Contract and labelling limits; claims review; K8; refer to QJU special controls before any clinical feature [5][8] |
| Small or non-existent market | Education budgets are tight; incumbents bundle | K1; keep costs near zero; open-source fallback |
| Incumbent response | Surgical Science (consolidating U/S Mentor, ScanTrainer and Aeris), SonoSim AI claims, Butterfly Compass, the Clarius 30-model app [1] | Focus on vendor neutrality and validation evidence. Consider partnering with or selling to a simulator vendor |
| Validation failure | Experts disagree; phantom-to-human gap; device shift | Protocol gates (K2–K4); publish negative results |
| Data access | No open FAST data; non-commercial licences (Open Kidney, ACOUSLIC-AI); consent-scope caveats even for CC BY data [7] | IRB-approved in-house collection with consent for reuse; licence register |
| Model and library licences | Academic-only weights (EchoCLIP, EchoPrime); LGPL components; Field II commercial-use consent [9] | Exclude from commercial artefacts; licence audit before any sale |
| Hardware and API dependence | Clarius Cast version lock ("no backwards compatibility"); Butterfly SDK 30-day online validation and usage monitoring; PLUS ultrasound drivers Windows-only [2] | Frame-grabber fallback; pinned versions; Windows deployment |
| IP and COI | University claims on IP; founder evaluating own product | OTM early; COI disclosure and management; independent PI and statistician |
| Founder bandwidth | Undergraduate coursework; single developer | Narrow scope; collaborators do clinical work; kill criteria limit sunk cost |
| Privacy and security | Video of learners; any volunteer images | Local processing; de-identification at capture; minimal data retention |
| Reputational | Overclaiming from simulation results | Evidence-tier labelling in every artefact (protocol §3) |
| International | EU MDR Rule 11 would likely make clinical acquisition guidance ≥ Class IIa; AI Act obligations not re-verified [5] | US education-only focus first |

---

## References

1. SonoGuide `docs/research/competitive_landscape.md` (2026-11-27), including openFDA 510(k) data (last updated 2026-11-16), FDA summaries for K-numbers cited, M&A sources (3D Systems 8-K; Surgical Science releases; CAE; GE HealthCare 10-Q and releases; Samsung; Radiology Business), SonoSim brochure, Butterfly ScanLab, and Teslak et al. *BMC Med Educ* 2024;24:15. Key URLs: https://api.fda.gov/device/510k.json ; https://www.sec.gov/Archives/edgar/data/910638/000117184321005318/exh_991.htm ; https://surgicalscience.com/insights/news/ ; https://sonosim.com/hubfs/sim_center_brochure_2025.pdf ; https://apps.apple.com/us/app/-/id6467047819
2. SonoGuide `docs/research/hardware.md` (2026-11-27): phantom prices (e.g., https://anatomywarehouse.com/Amniocentesis-Ultrasound-Training-Model-A-108331), frame grabbers, Clarius Cast (https://github.com/clariusdev/cast), Butterfly SDK terms (https://github.com/ButterflyNetwork/ImagingSDK-iOS), PLUS platform support (https://pluslib.readthedocs.io/en/latest/SupportedPlatforms.html).
3. Health Care Engineering Systems Center, history (Jump ARCHES). https://healtheng.illinois.edu/about/history
4. Indiana University School of Medicine POCUS. https://medicine.iu.edu/mse/education/pocus
5. SonoGuide `docs/research/regulatory.md` (2026-11-27): 21 CFR 892.2100 special controls; CDS guidance (Jan 2026) criterion 1; education-software boundaries and 21 CFR 801.4; QMSR; EU MDR Rule 11. FDA CDS guidance: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software ; FDA non-device examples: https://www.fda.gov/medical-devices/device-software-functions-including-mobile-medical-applications/examples-mobile-apps-are-not-medical-devices
6. SonoGuide `docs/research/collaborators.md` (2026-11-27). UIC Emergency Ultrasound: https://chicago.medicine.uic.edu/emergency-medicine/education/fellowship-programs/ultrasound-fellowship ; UICOMP fellowship (Jump equipment): https://peoria.medicine.uic.edu/depts/academic/emergency-medicine/advanced-emergency-ultrasound-fellowship/
7. SonoGuide `docs/research/datasets.md` (2026-11-27). Open Kidney: https://github.com/rsingla92/kidneyUS ; ACOUSLIC-AI: https://zenodo.org/records/12697994
8. Federal Register FR Doc 2025-09837 (21 CFR 892.2100). https://www.govinfo.gov/content/pkg/FR-2025-06-02/html/2025-09837.htm
9. SonoGuide `docs/research/academic_landscape.md` (2026-11-27): open-source tools and licences (PLUS, SlicerIGT, LOTUS, Field II, EchoCLIP/EchoPrime).
10. University of Illinois Office of Technology Management. https://otm.illinois.edu/
11. Illinois I-Corps. https://icorps.illinois.edu/
12. Landuyt Center for Entrepreneurship, Grainger College of Engineering. https://landuyt.illinois.edu/
13. iVenture Accelerator (Origin Ventures Office of Entrepreneurship, Gies College of Business). https://iventure.illinois.edu/
14. NSF I-Corps. https://www.nsf.gov/funding/initiatives/i-corps
15. NSF I-Corps Teams. https://www.nsf.gov/funding/initiatives/i-corps/about-teams
16. Siebel Center for Design. https://designcenter.illinois.edu/
17. Illinois Ventures. https://illinoisventures.com/
