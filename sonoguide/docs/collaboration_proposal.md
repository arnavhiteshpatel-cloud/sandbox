# SonoGuide Collaboration Proposal

> **Results update (2026-11-27, v0.1).** The `[see results/…]` placeholders below are now filled by `docs/results_summary.md` (auto-generated from `results/`) and the PDF report. Key facts for this document: view recognition balanced accuracy 0.941 (95% CI 0.933–0.948, unseen patients) and 0.868 on the external African set; TT/TC/TV sub-plane 0.80; skull-segmentation HC error mean 2.40 mm (median 1.48 mm); technical-quality metrics only partly track expert quality (best AUROC 0.78 on CAMUS); **in simulation, single-frame probe-direction was identifiable for only 2 of 5 degrees of freedom and no image-only navigation policy reached the target plane** (oracle-pose bound 100%; perfect-quality hill climbing 28%), while windowed Level-2 trend feedback was 85–92% precise. Real-time numbers were measured on a Linux cloud CPU, not on Apple Silicon. These are offline-retrospective and simulation results only.
## Open tools for measuring and improving ultrasound acquisition: phantom and simulation-centre research partnership

| Field | Value |
|---|---|
| Document | `docs/collaboration_proposal.md` |
| Version | 0.1 (DRAFT). **Not sent to anyone.** |
| Date | 2026-11-27 |
| Companion documents | `docs/clinical_research_protocol.md`, `docs/commercialization_roadmap.md`, `docs/research/collaborators.md` |

> **Disclaimers.**
> - SonoGuide is **experimental research software**. It is **not FDA-cleared or CE-marked**, it is for **research use only**, and it is not for clinical use.
> - This proposal is **not legal, regulatory or IP advice**.
> - Every person and unit named below was identified from public pages in `docs/research/collaborators.md`. **None has expressed interest, and willingness to collaborate is not assumed.** Titles may be out of date.
> - No human-subject research has been done. All SonoGuide performance figures are placeholders (`[see results/…]`).

---

## Part A: One-page summary

**What SonoGuide is.**
- An open, exam-agnostic research platform that measures how well an ultrasound view has been acquired and tests ways to guide acquisition. It was built by an undergraduate near UIUC, runs locally on an Apple Silicon laptop, and is designed to plug into existing scanners. Scanner inputs:
  - video or HDMI frame grabber;
  - DICOM with region calibration;
  - Clarius Cast;
  - OpenIGTLink/PLUS with tracked pose.
- **Current target: the fetal trans-thalamic (TT) head plane.** It was chosen because the best openly licensed (CC BY 4.0), patient-labelled, multi-device data exist for it, not because fetal guidance is an open clinical market. That market is crowded: GE SonoLyst, Samsung/Sonio.

**What exists today (simulation and retrospective data only).**
- View recognition with calibration, out-of-distribution detection and **abstention**, externally tested on five-country African data.
- Skull segmentation and ellipse biometry (HC18).
- A **four-dimension quality report** (technical / anatomical adequacy / temporal / model reliability) with no hidden aggregate score.
- Guidance levels L1–L2 on real images, and L3–L4 **only in a synthetic simulator**.
- A **10-policy navigation benchmark** with oracle bounds.
- A training module.
- A real-time ONNX/INT8 pipeline.
- Results: `[see results/…]`.

**What is missing, and what we are asking for.**
- Access to **anatomical phantoms and tracked acquisitions**.
- **Expert ratings** against ISUOG-based criteria.
- A **faculty PI and IRB pathway** for a small, phantom-only, randomised education pilot.
- Later, a simulation-centre study.

**What partners get.**
- A free, open (permissively licensed) assessment and benchmark toolkit.
- Co-authored publications.
- A licence-clean tracked phantom dataset.
- Preliminary data for internal grants such as Jump ARCHES.
- Partners keep control of data collected at their site.

**The central scientific question.** Does automated acquisition feedback help novices **learn**, meaning they perform better *after it is switched off*, compared with conventional practice? Published guidance studies did not test this. Mor-Avi 2023 did not test unaided performance, and Trost 2025 had no unguided control [1][2].

**The 6-month plan in one line.** Faculty sponsor and IRB determination → phantom access and expert rubric → tracked expert sweeps and reliability study → 40-participant phantom pilot → open benchmark release, preprint and a joint internal grant proposal.

---

## Part B: Proposal letter (template)

> *Template. Personalise each letter, keep it under one page, and send through official channels (faculty email or a centre's contact form). Attach Part A. Make one specific ask per letter (see Part C).*

---

Dear Dr [Name] / [Centre] team,

I am an undergraduate at [UIUC / program]. I have built **SonoGuide**, an open research platform that measures acquisition quality and tests guidance strategies for ultrasound. It is **experimental, research-use-only software, not a medical device**.

I am writing because of your work on [specific item from Part C, e.g., "quantitative ultrasound and image-quality metrics" / "ultrasound skills training at Jump"].

SonoGuide currently works in simulation and on public datasets. It does view recognition with calibrated abstention, an ISUOG-based adequacy checklist for the fetal trans-thalamic plane, and a benchmark of nine navigation policies in a synthetic simulator. I have not done any human-subject research. Before I do, I want an expert-led, IRB-reviewed plan.

**My specific request:** [one ask, e.g., "a 20-minute meeting for feedback on whether my phantom-only pilot design (attached, 1 page) measures the right outcomes" / "whether your centre could lend a fetal training phantom for two half-day expert scanning sessions"].

In return I can offer:
- the open-source toolkit, configured for your [course / lab];
- analysis support;
- co-authorship on any resulting publication according to standard authorship criteria.

I understand you may not have capacity. A pointer to the right person would also be very helpful.

Thank you for considering this.

[Name], [contact], [link to public repository or one-page summary]

---

## Part C: Proposed collaborators and concrete asks

The tiers follow `collaborators.md`. Asks are deliberately small and staged: **first ask → possible second ask**. Nothing beyond the first ask is proposed until the partner shows interest.

### C.1 UIUC engineering (faculty sponsor and technical rigour)

| Who (verified public page) | Why relevant | First ask | Possible later ask | What SonoGuide offers |
|---|---|---|---|---|
| **Michael L. Oelze** (ECE; Beckman Bioacoustics Research Lab; Carle Illinois) [3] | Quantitative ultrasound and RF-level physics: principled image-quality metrics and simulator realism | 20-min meeting: feedback on the technical-quality dimension and the simulator | Independent study / faculty sponsor for the phantom study; access to research scanners or phantoms (**unconfirmed**) | Quality-metric test harness; student effort on a lab-relevant subproblem |
| **Pengfei Song** (ECE, Beckman, BioE, Carle Illinois) [4] | Deep learning + ultrasound; NIH project adding 3D capability to 2D systems, which overlaps probe-pose estimation | Review of SonoGuide's pose / state-estimation approach | Tracked-acquisition expertise; co-supervision | Benchmark for pose-conditioned guidance |
| **Michael F. Insana** (Bioengineering, Ultrasonic Imaging Lab) [5] | Imaging-science rigour for task-based image quality | Pointers to task-based quality-metric literature | Advice on observer-study design (rater reliability) | Open rating tool and reliability analysis code |
| **Bioacoustics Research Laboratory (BRL)** [6] | Hub of UIUC ultrasound faculty | Attend seminars as an observer | — | — |
| **HCESC** (Coordinated Science Lab) [7] | Runs clinical-immersion and simulation programmes; co-runs **Jump ARCHES** with OSF (endowment support cited as $112.5M; proposals accepted twice annually) [7] | How undergraduates join Jump ARCHES teams; current call dates; booking and IRB expectations for a phantom-only formative study | Help forming an engineer–clinician team for a Jump ARCHES proposal (faculty PI required in practice; confirm) | A ready pilot protocol and preliminary data |
| *Kris Hauser* (CS) [8] | Robot-assisted medicine; **no ultrasound work found** | None now | Only if a robot-held probe is pursued | — |

### C.2 Simulation and medical education (participants, venue, expert ratings)

| Who | Why relevant | First ask | Possible later ask | What SonoGuide offers |
|---|---|---|---|---|
| **Jump Simulation Center, Urbana** (HCESC / Carle Illinois), which "provides all the simulation needs of the new Carle Illinois College of Medicine" [9] | Natural venue for a phantom-only education pilot with medical students | Whether ultrasound task trainers or fetal phantoms exist on site (**not stated on its public page**); booking process | Host Stage 1B (40 participants, ~1 h each + 15-min retention visit) | Free deployment; session analytics for instructors; a report for the centre |
| **Carle Illinois College of Medicine ultrasound education** (current course lead **unidentified**; the 2019 author appears to have moved) [10] | Novice learners: the target population | Ask the curriculum office who leads ultrasound teaching | Recruitment through a neutral channel; curriculum alignment | Objective, transparent formative feedback aligned to their curriculum |
| **OSF HealthCare Jump Trading Simulation & Education Center (Peoria)** [11] | Large simulation centre; the UICOMP fellowship page lists Mindray TE7 ×2, SonoSite X-Porte, SonoSite MicroMaxx and GE LOGIQ at Jump [12] | Whether existing ultrasound-skills courses could host a phantom-only pilot | Stage 2 multi-device simulation-centre study; frame-grabber capture from cart systems | Vendor-neutral assessment across their mixed fleet |
| **Martin Tremwel, MD**, Director, Advanced Emergency Ultrasound Fellowship, UICOMP / OSF Saint Francis [12] (one older directory lists a different director) | Clinical POCUS educator co-located with Jump Peoria | 15 minutes: which views and protocols novices struggle with most | Expert rater; clinical lead for a non-OB (FAST/RUQ/renal) protocol definition | Co-authorship; a rubric-based rating tool |

### C.3 Expert ratings, QA rubrics and education research (regional)

| Who | Why relevant | First ask | Possible later ask |
|---|---|---|---|
| **Joseph Colla, MD** (UIC EM, emergency-ultrasound fellowship director) [13] | QA workflow expertise | How their QA programme grades image quality | Rubric input; expert rater |
| **Pavitra Kotini-Shah, MD** (UIC, Director of Emergency Ultrasound Research) [14] | Study design and IRB experience for POCUS research | Advice on outcome measures for a phantom-based novice study | Methodological co-investigator |
| **Rob Ferre, MD** (IU School of Medicine POCUS; IU reports >2,400 students trained) [15] | Large medical-school POCUS programme | How IUSM assesses POCUS competency | Multi-site education study (Stage 2) |
| **Mark Chottiner, MD** (UChicago EM ultrasound fellowship PD) [16] | Cardiac POCUS education | Which views are hardest for learners | — |
| **Maryellen L. Giger, PhD** (UChicago Radiology) [17] | Evaluation-methodology and regulatory-science perspective on image-analysis AI | Pointer to evaluation-methodology papers | — |
| **Mark A. Anastasio, PhD** (WashU; formerly UIUC BioE) [18] | Virtual imaging trials; simulation-based evaluation | Recommended reading on virtual-trial methods to validate the simulator | — |
| **Mozziyar Etemadi, MD, PhD** (Northwestern) [19] | Led the Northwestern–Google fetal-ultrasound AI project | Informational conversation on lessons learned | — |

### C.4 International and open-source groups (engage via public artefacts)

| Group | Engagement | Ask |
|---|---|---|
| **Queen's Perk Lab** (PLUS, SlicerIGT) [20] | 3D Slicer Discourse forum, GitHub issues | Technical questions on PLUS/OpenIGTLink tracked capture from macOS. Contribute fixes upstream |
| **UCL, Yipeng Hu** (TUS-REC) [21] | Challenge channels | Data-use terms. Whether future editions accept student teams. Note: TUS-REC2025 data are restricted to challenge use |
| **TUM CAMP, Nassir Navab** (LOTUS, Ultra-NeRF) [22] | Specific question to a team member, citing their open code | Simulator-realism methods |
| **Oxford, J. Alison Noble** (PULSE, US-GuideNet) [23] | Concise email with one technical question | Comparison protocol for guidance benchmarks |
| **KCL, Alberto Gomez** [24] | As above | Open components from "smart ultrasound" work |

**Recommended sequence (from `collaborators.md`):**
1. Now: HCESC/Jump (Urbana) and one engineering faculty member (Oelze or Song).
2. Next: a clinical POCUS educator (Tremwel, or Colla/Kotini-Shah) for rubrics and ratings, plus Carle Illinois curriculum leads.
3. Then: a Jump ARCHES proposal with a faculty PI and a clinician co-PI.

---

## Part D: What SonoGuide offers partners

1. **Open assessment toolkit.** Vendor-neutral ingestion (video, frame grabber, DICOM, Clarius Cast, OpenIGTLink). It produces per-criterion, explainable adequacy reports plus technical, temporal and model-reliability dimensions, **with abstention instead of forced answers**. Licensed permissively for partner use (exact licence to be decided with OTM; see Part F).
2. **Navigation benchmark and simulator.** 10 reference policies, from random to oracle bounds, including hill-climbing on quality signals, kNN retrieval, single-frame regression with abstention, Kalman fusion and behaviour cloning, on a synthetic fetal-head phantom. **Simulation-only results are labelled as such.**
3. **Training module.** Simulated exercises, objective scoring, progress tracking and instructor notes, for formative use.
4. **Study infrastructure.**
   - A draft staged protocol (`clinical_research_protocol.md`) with a worked power calculation.
   - A blinded-rating workflow (overlay-stripped, interleaved images, duplicates).
   - Reliability analysis (ICC, κ).
   - Pre-registration templates.
5. **Engineering time.** The founder can do the integration, data engineering and analysis work that busy clinical educators rarely have time for.

**What SonoGuide does not offer:**
- clinical validation;
- regulatory status;
- money (beyond what joint grant applications might raise);
- guarantees of performance on partner devices.

---

## Part E: Data governance

| Principle | Proposal |
|---|---|
| Ownership and control | Data collected at a partner site **belong to and stay under the control of that institution**, governed by its IRB and data policies. SonoGuide receives only what a data-use agreement permits |
| Default processing | **Local processing** on study workstations. No cloud upload without institutional security review |
| De-identification | Phantom data are not PHI but are linked to participant codes. The code key stays with the site PI. Any volunteer images have metadata and burned-in text stripped at capture |
| Consent-gated sharing | Public release (e.g., a CC BY 4.0 tracked phantom dataset with expert ratings) only with **explicit participant consent, partner approval and IRB approval** |
| Separation from education records | Research performance data are kept apart from grades and course records |
| Dataset licences | Models are trained only on licence-compatible data (FETAL_PLANES_DB, HC18 and African planes are CC BY 4.0). Non-commercial datasets are kept out of anything intended for commercial use [25] |
| Reproducibility | Frozen software and model hashes per study. Analysis code archived before unblinding |
| Pregnant participants | **No scanning of pregnant people** in any joint study unless a clinical partner leads it under its own IRB-approved protocol with credentialed supervision (see protocol §8) |

---

## Part F: IP, publication and conflict-of-interest expectations

**Intellectual property (to be confirmed with the University of Illinois Office of Technology Management, OTM [26]):**
- **Background IP.** SonoGuide's existing code was developed by the founder before any collaboration. Its provenance (dates, resources used) should be documented now. Whether university resources or employment give the university any claim is a question for OTM and the founder's own advisers. **Do not assume either answer.**
- **Foreground IP.** Inventions arising jointly within a collaboration are expected to follow the partner institution's IP policy. Partners should not expect SonoGuide to assign their IP, and vice versa.
- **Open components.** The benchmark, simulator and assessment toolkit are intended to be released under a permissive open-source licence, so partners can always use and extend what they help validate. Any future commercial product would build on top and would need separate agreements.
- **Third-party licences.** Clarius Cast (BSD-3), PLUS/SlicerIGT (BSD-style), and model weights with academic-only licences (excluded from any commercial artefact) [25].

**Publications:**
- Authorship follows ICMJE-style contribution criteria, agreed in writing at project start.
- The partner PI decides on clinical claims in any manuscript.
- Pre-registration (OSF) before data collection.
- Negative results are published.
- A 30-day partner review window before submission covers confidential information and IP filings only, not results.

**Conflict of interest.**
- The founder may later commercialise SonoGuide, so this will be **disclosed to every partner and IRB**.
- The founder will not recruit participants, rate images, proctor tests or run primary analyses (protocol §13.5).
- Any paid pilot with a partner is kept contractually and procedurally separate from research studies.

---

## Part G: Six-month joint plan (from first "yes")

| Month | Work | Partner role | Deliverable |
|---|---|---|---|
| 0–1 | Faculty sponsor agreed. Scope one study. COI disclosure. OTM conversation on background IP | Faculty PI; HCESC | Signed scope note; COI disclosure |
| 1–2 | IRB submission(s) for Stage 1A and 1B (OPRS; Carle/OSF reliance if applicable). Phantom access (borrow first; buy only if necessary: Blue Phantom BP1610 ≈ $9.9k at one reseller with 2–3-month lead time; CIRS 068 by quote) [27]. Confirm the phantom shows TT landmarks | PI; simulation centre; clinical educator | IRB determination; phantom confirmed |
| 2–3 | Expert panel finalises the TT rubric and anchor images. Tracking set-up: OptiTrack or NDI, **not** webcam ArUco (median 20 mm error) [27]. Pre-register Stage 1A | Clinical educator(s) | Rubric v1.0; OSF registration |
| 3–4 | **Stage 1A:** expert tracked sweeps on ≥1 phantom × ≥2 devices. Blinded rating of ≥100 images by 3 raters | 2–3 experts (sweeps); 3 raters | Reliability (ICC/κ); SonoGuide–expert agreement; L3 direction accuracy `[see results/…]` |
| 4–5 | Gate review (protocol §18). Pre-register and run **Stage 1B pilot** (20 + 20 novices, phantom only; 7–14-day retention) | Simulation centre; recruitment via a neutral channel | Pilot dataset |
| 5–6 | Analysis by an independent statistician. Release the open benchmark and the (consented) phantom dataset. Preprint. **Jump ARCHES proposal** with faculty PI and clinician co-PI (calls twice yearly) [7] | All | Preprint; open release; grant proposal |

**Risks to the plan:**
- IRB timelines.
- Phantom lead times of 2–3 months.
- No phantom with TT landmarks.
- Rater availability.
- Recruitment during exam periods.

Each slips the plan rather than being worked around.

---

## Part H: Publishable technical contributions (candidates)

Each item states its evidence tier. None has been peer reviewed. Candidate venues include MICCAI workshops on ultrasound (e.g., ASMUS), IEEE IUS, and simulation or medical-education journals (e.g., *Advances in Simulation*, *BMC Medical Education*).

1. **Open TT-plane navigation benchmark (T0-sim).** A standardised task, simulator, metrics and 10 baselines including oracle bounds. Reports how far each policy class is from the bounds, and how results degrade under renderer and domain randomisation. Contribution: a reproducible yardstick. Inter-patient generalisation gaps are known to be large (92% → 46% in prior RL work) [28].
2. **Abstention-aware, multi-dimensional acquisition assessment (T0-retro → T1-tech).** Calibrated view recognition with OOD detection and selective prediction, externally validated across 5 countries and devices [29]. Per-criterion adequacy with `NOT_ASSESSED`/`UNCERTAIN` states and no hidden aggregate. Risk–coverage analysis. Then agreement with blinded experts on phantom images.
3. **Level-2 vs Level-3 guidance analysis.** In simulation: when does relative-improvement feedback (L2) suffice, and when do directional cues (L3) add value, as a function of state-estimation error? On phantom: directional-cue correctness against tracked ground truth. Possibly a small human comparison if the gates are met.
4. **Licence-clean tracked phantom dataset with expert ratings (T1-tech).** `datasets.md` found open per-frame 6-DoF tracked ultrasound only for forearms, phantoms and intra-operative settings, with **no fetal tracked data with expert quality labels** [25].
5. **Reliability of ISUOG-based TT-plane criteria on phantom images (T1-tech).** Inter- and intra-rater ICC and κ. A prerequisite for any automated assessment claim, and useful to educators in its own right.
6. **Sim-to-phantom gap quantification.** The same policies and assessors evaluated in simulation and on tracked phantom sweeps.
7. **Randomised education pilot with an unguided transfer and retention test (T1-edu).** Addresses the learning-transfer gap left by guided-acquisition studies [1][2].
8. **Reproducible tracked-ultrasound acquisition on Apple Silicon.** A Python/OpenIGTLink path that avoids Windows-only PLUS drivers, with measured latency and temporal calibration [27].

---

## References

1. Mor-Avi V, et al. Real-time AI-based guidance of echocardiographic imaging by novices. *Circ Cardiovasc Imaging.* 2023;16(11):e015569. https://pmc.ncbi.nlm.nih.gov/articles/PMC10659245
2. Trost B, et al. Artificial intelligence empowers novice users to acquire diagnostic-quality echocardiography. *JACC Adv.* 2025;4(8):102005. https://pmc.ncbi.nlm.nih.gov/articles/PMC12308015/
3. Michael L. Oelze, UIUC ECE faculty page. https://ece.illinois.edu/about/faculty/oelze
4. Pengfei Song, Beckman Institute directory. https://beckman.illinois.edu/directory/person/songp
5. Michael F. Insana. https://brl.illinois.edu/People/michael_f_insana.php ; https://ultrasonics.bioengineering.illinois.edu/
6. Bioacoustics Research Laboratory. https://brl.illinois.edu/About/
7. Health Care Engineering Systems Center, history (HCESC 2014; Jump ARCHES $112.5M endowment support; proposals twice annually). https://healtheng.illinois.edu/about/history
8. Kris Hauser. https://autonomy.illinois.edu/people/kris-hauser
9. Jump Simulation Center (Urbana). https://publish.illinois.edu/jumpsimulation/
10. Ultrasonography education in the first medical-engineering-based curriculum (Carle Illinois). https://experts.illinois.edu/en/publications/ultrasonography-education-in-the-first-medical-engineering-based-
11. OSF HealthCare Jump Trading Simulation & Education Center. https://jumpsimulation.org
12. UIC College of Medicine Peoria, Advanced Emergency Ultrasound Fellowship. https://peoria.medicine.uic.edu/depts/academic/emergency-medicine/advanced-emergency-ultrasound-fellowship/
13. UIC Emergency Ultrasound Fellowship. https://chicago.medicine.uic.edu/emergency-medicine/education/fellowship-programs/ultrasound-fellowship
14. Pavitra Kotini-Shah, MD, UIC profile. https://chicago.medicine.uic.edu/emergency-medicine/profiles/kotini-shah-pavitra-2
15. Indiana University School of Medicine POCUS. https://medicine.iu.edu/mse/education/pocus
16. UChicago EM Ultrasound Fellowship. https://em.uchicago.edu/?p=3866
17. Maryellen L. Giger, PhD. https://radiology.uchicago.edu/faculty/maryellen-l-giger-phd
18. Mark A. Anastasio, PhD, WashU. https://engineering.washu.edu/faculty/Mark-Anastasio.html
19. Mozziyar Etemadi, MD, PhD, Northwestern. https://news.northwestern.edu/for-journalists/faculty-experts/expert/mozziyar-etemadi-md-phd
20. Perk Lab, Queen's University. https://labs.cs.queensu.ca/perklab/
21. TUS-REC challenge (UCL). https://github-pages.ucl.ac.uk/tus-rec-challenge/
22. TUM MIRMI/CAMP, autonomous ultrasound. https://mirmi.tum.de/en/mirmi/news/article/how-autonomous-ultrasound-can-make-everyday-medical-work-easier
23. Oxford PULSE. https://eng.ox.ac.uk/pulse/
24. Alberto Gomez, KCL. https://www.kcl.ac.uk/people/alberto-gomez
25. SonoGuide `docs/research/datasets.md` and `docs/research/academic_landscape.md` (2026-11-27).
26. University of Illinois Office of Technology Management. https://otm.illinois.edu/
27. SonoGuide `docs/research/hardware.md` (2026-11-27): phantom prices and lead times, tracking accuracy, Clarius Cast, PLUS platform limits.
28. Li K, et al. Autonomous navigation of an ultrasound probe towards standard scan planes with deep reinforcement learning. ICRA 2021. https://arxiv.org/abs/2103.00718
29. Sendra-Balcells C, et al. *Sci Rep.* 2023;13:2728. African fetal planes dataset: https://zenodo.org/records/7540448
