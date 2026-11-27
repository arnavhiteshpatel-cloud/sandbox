# SonoGuide Staged Research Protocol

> **Results update (2026-11-27, v0.1).** The `[see results/…]` placeholders below are now filled by `docs/results_summary.md` (auto-generated from `results/`) and the PDF report. Key facts for this document: view recognition balanced accuracy 0.941 (95% CI 0.933–0.948, unseen patients) and 0.868 on the external African set; TT/TC/TV sub-plane 0.80; skull-segmentation HC error mean 2.40 mm (median 1.48 mm); technical-quality metrics only partly track expert quality (best AUROC 0.78 on CAMUS); **in simulation, single-frame probe-direction was identifiable for only 2 of 5 degrees of freedom and no image-only navigation policy reached the target plane** (oracle-pose bound 100%; perfect-quality hill climbing 28%), while windowed Level-2 trend feedback was 85–92% precise. Real-time numbers were measured on a Linux cloud CPU, not on Apple Silicon. These are offline-retrospective and simulation results only.
## Acquisition assessment and guidance for the fetal trans-thalamic (TT) head plane, with exam-agnostic extensions

| Field | Value |
|---|---|
| Document | `docs/clinical_research_protocol.md` |
| Version | 0.1 (DRAFT, for discussion with a faculty sponsor and IRB staff) |
| Date | 2026-11-27 |
| Software under study | SonoGuide v0.1 (experimental research software) |
| Status | **Not submitted to any IRB. No human-subject research has been done. No participant has been enrolled.** |
| Sponsor / PI | To be determined. An undergraduate cannot normally serve as responsible PI; a faculty PI is assumed (see §13). |

> **Disclaimers.**
> 1. This is a research-planning document. It is **not legal or regulatory advice** and does not replace review by an Institutional Review Board (IRB), an institutional conflict-of-interest office, or qualified regulatory counsel.
> 2. SonoGuide is **not FDA-cleared, approved or authorised, and not CE-marked**. It is for **research use only**. It must not be used for clinical decisions or on patients outside an IRB-approved protocol [12][21].
> 3. All performance figures for SonoGuide in this document are **placeholders** (`[see results/…]`). They will be filled in from versioned experiment outputs by the CTO. No number here should be read as a measured result.
> 4. **Simulation results, retrospective-dataset results, phantom results and human-subject results are separate evidence tiers** (§3). They must never be pooled or presented as one claim.

---

## Contents
1. Summary
2. Background and rationale
3. Evidence tiers and the separation rule
4. Research questions and hypotheses
5. Target view and expert criteria (ISUOG-based rubric)
6. Stage 0: bench and simulation (possible now)
7. Stage 1: phantom study (technical validation + randomised education pilot)
8. Stage 2: simulation-centre study with trainees and healthy volunteer models
9. Stage 3: future clinical research (not planned within 24 months)
10. Outcomes (definitions)
11. Statistical analysis plan
12. Sample size and power (worked)
13. Approvals, regulatory determinations and registration
14. Safety, failure analysis and adverse-event handling
15. Data management, privacy and sharing
16. Operator variability and device generalisation
17. Threats to validity
18. Stage gates (go / no-go)
19. References

---

## 1. Summary

**Primary research question.** Under controlled conditions, does real-time acquisition assessment and guidance from SonoGuide improve novices' ability to acquire an adequate target view, compared with conventional training, and does any improvement **transfer** to unguided performance and persist over 1 to 2 weeks?

**Design in one paragraph.** The work is staged. **Stage 0** (bench and simulation) is possible today. It covers the synthetic simulator, the retrospective public datasets and the 10-policy navigation benchmark. **Stage 1** has two parts on a commercial fetal training phantom with a 6-DoF tracked probe. Part 1A is technical: expert-acquired tracked sweeps, expert ratings with an ISUOG-based rubric, and agreement between SonoGuide's assessment and the experts. Part 1B is a randomised, assessor-blinded education pilot in which novices scan only the phantom. **Stage 2** repeats the education trial at larger scale in a simulation centre. It extends to a non-obstetric view scanned on healthy, non-pregnant adult volunteer models, using SonoGuide's exam-agnostic protocol definitions. **Stage 3** (future clinical research) is described only to show what it would require. It is not planned.

**Why the TT plane first.** The TT plane was chosen because the best openly licensed, patient-labelled, multi-device, externally validatable data exist for it. These are FETAL_PLANES_DB (CC BY 4.0, 12,400+ images, 1,792 patients, with TT/TC/TV brain sub-planes) [3], HC18 (CC BY 4.0, skull ellipses with pixel size) [4] and the African fetal planes set (CC BY 4.0, 5 countries, 5 devices) for external testing [5]. **The choice is not a claim that clinical fetal guidance is an open market.** That market is crowded: GE SonoLyst/SonoLystLive (incorporating Intelligent Ultrasound ScanNav) and Samsung/Sonio Detect, which is vendor-agnostic and FDA-cleared with quality-criteria verification [22]. The TT plane is a **methods testbed**. Stage 2 deliberately moves the education question to a non-OB view that can be scanned ethically on non-pregnant volunteers.

---

## 2. Background and rationale

- **Guidance devices exist and are regulated.** Real-time acquisition guidance is regulated in the US under 21 CFR 892.2100 (product code QJU, Class II, special controls). The special controls include clinical performance testing across representative users and patients, human-factors analysis, a change protocol, and "a training program with usability testing" [12]. Cleared QJU devices now cover cardiac (Caption/GE, UltraSight, HeartFocus), DVT (ThinkSono) and lung (GE) [22].
- **The learning-transfer evidence gap.** Pivotal and published guidance studies show novices *can acquire* adequate images *while guided*. Narang et al. reported diagnostic quality in 98.8% of patients for LV size, LV function and effusion with 8 novice nurses and 240 patients [23]. Mor-Avi et al. explicitly did not test whether novices can later scan without AI [24]. Trost et al. had no unguided control group [25]. **Whether AI feedback improves learning (performance once the tool is removed) is largely untested.** A small, well-controlled randomised education study is therefore a real scientific contribution, independent of any product.
- **The validity of simulator metrics is mixed.** In a study of ScanTrainer, only 37 of 60 automated metrics discriminated novices from experts [26]. Any automated SonoGuide score therefore needs validation against blinded experts and cannot serve as its own outcome measure (see the circularity rule in §10).
- **Simulation-trained navigation generalises poorly across patients.** In Li K. et al., RL success was 92% intra-patient but 46% inter-patient [34]. SonoGuide's simulator results (Stage 0) are expected to overstate real-world performance, and the protocol treats them that way.

---

## 3. Evidence tiers and the separation rule

| Tier | Source of data | Human participants? | What it can support | What it cannot support |
|---|---|---|---|---|
| **T0-sim** | Synthetic fetal-head phantom with ray-based renderer (SonoGuide simulator) | No | Algorithm comparisons; upper and lower bounds (oracle policies); debugging L3 and L4 guidance | Any claim about real images, real probes, or human learning |
| **T0-retro** | Public de-identified datasets (FETAL_PLANES_DB, HC18, African planes) [3][4][5] | No (secondary use of public data) | View recognition, calibration, abstention, segmentation and biometry accuracy on still images | Real-time acquisition; guidance; learning |
| **T1-tech** | Phantom, expert-acquired tracked sweeps | Experts as operators (IRB determination needed; see §13) | Assessment agreement with experts on phantom images; directional-cue correctness against tracked ground truth | Patient anatomy variability; novice learning |
| **T1-edu** | Phantom, novice operators, randomised | Yes (novices as operators) | Learning effects **on a phantom** | Transfer to live humans |
| **T2** | Simulation centre: phantom (TT) + healthy non-pregnant volunteer models (non-OB view) | Yes | Learning effects on live anatomy (non-OB); multi-device behaviour | Clinical performance; any obstetric claim on humans |
| **T3** | Clinical setting | Yes (patients) | Not planned | — |

**Separation rule (mandatory in every report, slide and paper):**
1. Every number is labelled with its tier.
2. No pooled estimates across tiers.
3. L3 (directional) and L4 (closed-loop) guidance results exist **only in T0-sim** until T1-tech validates directional cues against tracked ground truth. L4 is never used with human operators in this protocol.
4. **As of 2026-11-27, only T0-sim and T0-retro results exist.** Statements such as "SonoGuide improves acquisition" are not supported by any evidence yet.

---

## 4. Research questions and hypotheses

**RQ1 (primary, T1-edu, then T2).** Compared with conventional training, does practice with SonoGuide real-time assessment feedback (L1 per-criterion feedback plus L2 relative-improvement trend) increase the proportion of novices who acquire an expert-rated adequate TT plane in an **unguided** post-training test?
- H1₀: p_SG = p_CONV. H1₁: p_SG ≠ p_CONV (two-sided; superiority is the hypothesis of interest).

**RQ2 (key secondary).**
- Time to first adequate view in the unguided test.
- Retention at 7 to 14 days (unguided).
- Performance during guided practice.
- Corrective actions and path length (tracked).
- Expert quality scores.

**RQ3 (technical, T1-tech).**
- Agreement between SonoGuide's anatomical-adequacy and technical-quality outputs and blinded expert ratings on phantom images, including abstention behaviour (selective accuracy at a given coverage).
- Whether L3 directional cues point the correct way relative to tracked ground-truth pose.

**RQ4 (exploratory).**
- Level-2 vs Level-3 guidance: does directional advice add learning value over relative-improvement feedback? This is tested only if T1-tech shows L3 cues are correct often enough (§18).
- Device effects.
- Moderation by prior experience.

**RQ5 (exam-agnostic, T2).** Do RQ1 and RQ2 effects replicate for a non-OB view on volunteers? The candidate is a right-upper-quadrant (hepatorenal) or renal long-axis view, chosen with clinical collaborators.

---

## 5. Target view and expert criteria (ISUOG-based rubric)

### 5.1 Target view
The **trans-thalamic (TT) axial plane of the fetal head**, the standard plane for biparietal diameter (BPD) and head circumference (HC) per the ISUOG Practice Guidelines on fetal biometry [1].

### 5.2 SonoGuide TT-plane rating rubric v0.1 (draft for expert panel)

The criteria below are **paraphrased** from the ISUOG fetal-biometry guideline [1]. The scoring format follows the image-scoring approach for biometry quality control associated with Salomon et al. [2]. Final wording, thresholds and anchor images **must be set by a clinical expert panel** (≥2 sonographers or physicians experienced in obstetric ultrasound) before Stage 1A rating begins.

| # | Criterion (rated per image by blinded experts) | Scale |
|---|---|---|
| C1 | Axial section at the level of the thalami (thalami visible) | Met / Not met / Not assessable |
| C2 | Cavum septi pellucidi visible, interrupting the anterior midline echo | Met / Not met / Not assessable |
| C3 | Cerebellum **not** visible (i.e., not a trans-cerebellar section) | Met / Not met / Not assessable |
| C4 | Symmetric hemispheres; no obvious obliquity | Met / Not met |
| C5 | Midline echo orientation within the panel-defined tolerance of the ideal insonation angle | Met / Not met |
| C6 | Entire skull ellipse within the field of view, with magnification adequate (head occupies at least the panel-defined fraction of the image) | Met / Not met |
| G1 | **Global adequacy:** "Would you accept this image for HC/BPD measurement?" | Yes / No |
| G2 | Global image quality | 1–5 Likert, with anchor images |

- **Adequate image (operational definition).** An image is adequate if **at least 2 of 3** blinded raters answer G1 = Yes. A sensitivity analysis uses the stricter rule that all required criteria C1–C6 are met by majority.
- **Phantom caveat (must be resolved before Stage 1).** It is **not verified** that commercial fetal phantoms reproduce intracranial landmarks such as the thalami and cavum septi pellucidi. Candidates include the Blue Phantom BP1610 18-week amniocentesis trainer, the CIRS/Sun Nuclear Model 068 biometry phantom (~21-week fetus, "CRL, BPD, FL, AC" planes) and the Kyoto Kagaku SPACE FAN-ST [6][7][8]. Before purchase or loan, scan or request vendor images.
  - If C1–C3 are not assessable on the chosen phantom, the Stage 1 target becomes a **"phantom biometry head plane"** defined by C4–C6 plus vendor-documented landmarks.
  - All reports must then state that the TT plane proper was not tested.
- **Relationship to SonoGuide's own criteria.** SonoGuide's anatomical-adequacy module paraphrases the same guideline. It currently reports several intracranial structures as `NOT_ASSESSED`, because public data lack structure-level labels (`src/sonoguide/quality/anatomical.py`). The expert rubric is the **reference standard**; SonoGuide's outputs are the **index test**.

### 5.3 Exam-agnostic extension (Stage 2)
For the non-OB view, a protocol definition file (criteria, required structures, technical thresholds) will be drafted with a clinical POCUS educator. A matching expert rubric of the same format (criterion list + G1 + G2) will be used. The protocol definition and rubric are **frozen and version-hashed before enrolment**.

---

## 6. Stage 0: bench and simulation (possible now)

**Purpose.** Establish the technical baseline, pre-specify the metrics, and decide which guidance levels may be carried into human studies.

| Component | Data | Pre-specified metrics | Result |
|---|---|---|---|
| View recognition (6 classes + TT/TC/TV) | FETAL_PLANES_DB patient-level split [3] | Balanced accuracy, macro-F1, per-class sensitivity, ECE after calibration, AUROC for OOD detection, selective accuracy vs coverage | `[see results/views/views_mobilenet_v3s/metrics.json]` |
| External test | African fetal planes (4 overlapping classes) [5] | Same metrics, reported per country/device | `[see results/views/…external…]` |
| Skull segmentation + ellipse biometry | HC18 [4] | Dice, HC absolute error in mm (using the supplied pixel size) | `[see results/seg/…]` |
| Quality engine (4 dimensions) | Retrospective images + simulator | Per-dimension distributions; no aggregate score | `[see results/quality/…]` |
| Navigation benchmark (10 policies) | Synthetic simulator | Success rate, steps/path length to target, final plane error, abstention rate; oracle bounds | `[see results/nav/…]` |
| Real-time pipeline (ONNX/INT8) | Linux CPU measured in v0.1; Apple Silicon still to be measured | End-to-end latency (p50/p95), throughput, INT8-vs-FP32 agreement | `[see results/realtime/…]` |

**Stage 0 limitations to state in every report:**
- The simulator is synthetic, with one geometric phantom family and a ray-based renderer, not acoustic physics.
- Public datasets are still frames from curated clinical archives, not live acquisition.
- Navigation success in simulation is **not** evidence of human benefit [34].

---

## 7. Stage 1: phantom study

### 7.1 Setting and equipment (per `hardware.md`)

| Item | Primary option | Notes |
|---|---|---|
| Phantom | CIRS/Sun Nuclear **Model 068** (biometry planes; quote) or CAE **Blue Phantom BP1610 18-week** ($9,850.62 at one reseller; 2–3-month lead time) or Kyoto Kagaku **SPACE FAN-ST** (≈$9,800, search snippet) [6][7][8] | Prefer **borrowing** from a simulation centre or sonography programme. Resolve the landmark caveat in §5.2 first. |
| Probe | Clarius **C3 HD3** (curvilinear) via the BSD-3 **Cast API** (scan-converted and pre-scan B-mode, IMU) [9]; or a borrowed cart system with HDMI out + frame grabber | Pin the app/API version: Cast has no backward compatibility [9]. |
| 6-DoF tracking (ground truth) | 3–4× OptiTrack Flex 13 ($1,199 per camera, search snippet) or NDI Polaris Lyra (quote) [10] | **Not** webcam ArUco: single-marker error was median 20.0 mm / 4.1° [11]. Report pivot-calibration RMS and temporal calibration. |
| Software | SonoGuide v0.1 ingestion (OpenIGTLink/PLUS client with tracked pose) [13] | Freeze model weights and protocol definitions (hash) before each sub-study. |

**Ground-truth plane on the phantom.** An expert acquires repeated tracked sweeps. The panel marks the reference TT (or phantom-biometry) plane. The reference pose is the mean of ≥5 expert-confirmed acquisitions, with its dispersion reported. That dispersion sets the floor for any "plane error" metric.

### 7.2 Stage 1A: technical validation (T1-tech)

- **Operators.** 2–3 experienced sonographers or physicians, who act as experts, not subjects of study. An IRB determination is still required, because their performance data are collected (§13).
- **Acquisitions.**
  - Tracked free-hand sweeps through and around the target plane.
  - Deliberate off-plane variations: tilt, rotation, translation, depth and gain changes.
  - At least 2 devices if available (handheld + cart).
- **Rating set.**
  - A stratified sample of frames: near-plane, off-plane, technically degraded.
  - Overlays and SonoGuide outputs are removed.
  - The set is shuffled and rated by 3 blinded raters using the §5.2 rubric.
  - 10–15% of frames are duplicated for intra-rater reliability.
- **Index tests.**
  - SonoGuide view probabilities and abstention.
  - Anatomical-adequacy criteria.
  - Technical-quality dimension.
  - L3 directional cue (predicted direction of the corrective move) compared with the tracked relative pose to the reference plane.
- **Analyses.**
  - Inter-rater ICC and κ.
  - SonoGuide vs expert-majority agreement (κ, sensitivity and specificity for G1 adequacy, AUROC).
  - Selective accuracy vs coverage (abstention).
  - Directional-cue accuracy: angular error between the suggested and true corrective direction, and the proportion of cues within ±45° of the true direction.
  - Calibration curves.

### 7.3 Stage 1B: randomised education pilot (T1-edu)

- **Design.**
  - Parallel-group, two-arm, 1:1 randomised, assessor-blinded pilot.
  - Phantom only: **no participant is scanned**.
  - A pilot sample (§12.3) estimates variance, success rates, recruitment, adherence and rater logistics, and tests procedures for the definitive Stage 2 trial.
- **Participants.**
  - *Inclusion:*
    - Adult (≥18 years) medical students (e.g., Carle Illinois) or diagnostic medical sonography students.
    - No or minimal prior obstetric ultrasound scanning, operationalised as ≤5 self-reported supervised fetal-head acquisitions.
    - Able to attend both sessions.
  - *Exclusion:*
    - Prior formal obstetric ultrasound training beyond an introductory lecture.
    - Involvement in SonoGuide development.
    - Being a direct supervisee of the study instructor (to reduce coercion).
- **Recruitment.**
  - By email or flyer from a party who is **not** the participants' course director or grader.
  - Participation is voluntary and has no effect on grades.
  - Compensation (if any) must be IRB-approved.
- **Randomisation and allocation concealment.**
  - Computer-generated, permuted blocks of variable size (2/4), stratified by cohort (medical vs sonography student) and prior ultrasound experience (none vs some).
  - The sequence is generated by a person not involved in recruitment or testing.
  - Allocation is revealed only after baseline assessment, via a concealed electronic system (e.g., a REDCap randomisation module if institutionally available) or sequentially numbered opaque sealed envelopes.
- **Procedure (both arms identical except the practice phase):**
  1. Consent and a baseline questionnaire (experience, demographics needed for stratification only).
  2. **Common instruction (~15 min, scripted):**
     - a standard didactic on fetal-head anatomy and the TT plane;
     - the ISUOG criteria;
     - reference images;
     - a live demonstration on the phantom by the instructor.
  3. **Baseline unguided test (pre-test):** up to 3 min (see §10 for the time cap rationale), recorded.
  4. **Practice phase (20 min, fixed time on task):**
     - **Intervention (SG):** SonoGuide on-screen **L1 per-criterion feedback** (pass/fail/uncertain for each criterion, technical quality, model-reliability/abstention indicator) plus **L2 relative-improvement trend**. The instructor is present for safety and equipment only and gives no technique coaching.
     - **Control (CONV):** conventional self-directed practice with the same reference images and the printed ISUOG criteria checklist. The instructor gives the scripted demonstration only and the same equipment-only support.
     - **Choice of comparator.** This "reference images + checklist" comparator isolates the effect of automated feedback. A live-coaching comparator is more realistic but highly instructor-dependent. A three-arm extension adds a **live instructor-feedback** arm (CONV-I) for Stage 2 (§8) if resources allow; that comparison would be framed as non-inferiority of SG vs CONV-I.
  5. **Immediate unguided post-test (primary endpoint):**
     - SonoGuide display off in both arms; recording continues invisibly.
     - Up to 3 image saves within the time cap.
     - The phantom is re-positioned between pre-test and post-test (e.g., rotated within its housing, if feasible) to reduce memorisation.
     - The proctor is a person blinded to allocation where feasible.
  6. **Retention test at 7–14 days:** same as the post-test, unguided.
  7. **Questionnaires:** NASA-TLX workload, perceived usefulness and trust, and open comments.
- **Exploratory L2-vs-L3 sub-study.** Only if the Stage 1A gate for directional cues is met (§18). A third arm (SG-L3: L1 + L2 + L3 directional cues) is added, or a separate small within-subject crossover on different phantom start poses. L4 (closed-loop) is never used with humans.

### 7.4 Blinding

| Role | Blinded? | How |
|---|---|---|
| Participants | No | Not possible for a visible feedback intervention |
| Instructor (demonstration) | No | Scripted content; fidelity checklist audited |
| Test proctor (pre/post/retention) | Yes, where staffing allows | Different person from the practice-phase facilitator; the SonoGuide display is off in tests |
| **Image-quality raters** | **Yes** | Saved images are exported without overlays, filenames or timestamps; arm, session and participant IDs are replaced by random codes; images from all arms and sessions are interleaved |
| Statistician | Yes, until the primary analysis is locked | Arms coded A/B |
| Founder/developer | Not blinded | Must not rate images, proctor tests or run the primary analysis (COI; §13.5) |

---

## 8. Stage 2: simulation-centre study with trainees and healthy volunteer models (T2)

**Venue options (from `collaborators.md`; no willingness assumed).**
- Jump Simulation Center (Urbana, HCESC / Carle Illinois), which "provides all the simulation needs of the new Carle Illinois College of Medicine" [36].
- OSF HealthCare Jump Trading Simulation & Education Center (Peoria), whose emergency-ultrasound fellowship page lists Mindray TE7, SonoSite X-Porte, SonoSite MicroMaxx and GE LOGIQ systems [35].

**Stage 2A: TT plane, phantom, definitive trial.**
- Same design as Stage 1B, powered as in §12.
- Multi-cohort: medical students and sonography students; possibly 2 sites.
- ≥2 devices (handheld + cart via frame grabber) to test device generalisation.
- Optional third arm CONV-I (live instructor feedback).

**Stage 2B: non-OB view on healthy non-pregnant adult volunteer models.**
- **Why non-OB.** Testing on live anatomy is needed to study variability that phantoms cannot reproduce. For the TT plane that would require **pregnant volunteers**, which this protocol excludes from Stages 1–2:
  - Pregnant people and fetuses have additional protections under US human-subjects rules (45 CFR 46 Subpart B) [17].
  - The AIUM "strongly discourages the nonmedical use of ultrasound" in pregnancy. It recommends that fetal exams be performed by "appropriately trained and credentialed medical professionals", with documentation and a signed report [19]. The only training-related keepsake scenario it supports is images given to volunteers in diagnostic ultrasound **education programs** [19], which implies an established, supervised programme, not an ad-hoc study.
  - Novice fetal scanning creates incidental-finding and psychological-harm risks (e.g., an apparent anomaly) that require qualified clinical review.
  - **Any obstetric scanning of humans** would therefore happen only under an IRB-approved protocol at a clinical partner, with credentialed sonographer and physician supervision, an incidental-findings pathway, ALARA practice, and scan-time limits. That makes it Stage 3, not Stage 2.
- **Volunteer models.**
  - Healthy, non-pregnant adults.
  - Exclusion of known pregnancy: self-report; the IRB decides whether testing is needed for abdominal views.
  - Recruited and consented separately from trainee participants.
  - Paid per IRB rules.
  - Each model is scanned by a limited number of trainees per session, with a cumulative scan-time cap per model per session set by the clinical lead.
- **View.**
  - One non-OB view chosen with a POCUS educator, e.g., the RUQ hepatorenal (Morison's pouch) view or a renal long-axis view.
  - This needs a SonoGuide protocol definition and **model validation on that view before the trial** (T0-retro or T1-tech equivalent).
  - Open data are scarce. `datasets.md` found **no open FAST dataset with view or free-fluid labels**. The Open Kidney dataset is CC BY-NC-SA and excludes commercial users.
  - So this stage likely needs an **IRB-approved in-house expert acquisition and labelling sub-study** first.
- **Outcomes.** As §10, with the non-OB rubric.

---

## 9. Stage 3: future clinical research (not planned)

Stage 3 would test SonoGuide on patients in a clinical workflow (e.g., supervised trainees scanning patients with clinical indications). It would require, at minimum:
1. A clinical partner and an IRB of record at that site.
2. A formal significant-risk / non-significant-risk (SR/NSR) determination for the investigational software. If SR, an FDA-approved IDE (21 CFR 812) [14][15][16].
3. Design controls and quality-system practices consistent with the QMSR (in force from 2 Feb 2026; incorporates ISO 13485) [21].
4. A plan aligned with the 892.2100 special controls:
   - clinical performance across representative users and patients;
   - human factors;
   - a training programme with usability testing;
   - a change protocol [12].
5. Evaluation of whether the trial is an "applicable device clinical trial" requiring ClinicalTrials.gov registration [18].

**Stage 3 is out of scope** until Stages 1–2 meet their gates (§18) and a funded clinical collaborator leads it.

---

## 10. Outcomes (definitions)

**Circularity rule.** Primary and key secondary outcomes are determined by **blinded human experts** or by **tracking hardware**, never by SonoGuide's own quality engine. SonoGuide's assessments are evaluated *against* the experts (RQ3) but are never the yardstick for RQ1 and RQ2.

| Outcome | Type | Definition | Session(s) |
|---|---|---|---|
| **Primary: unguided success** | Binary | ≥1 of up to 3 saved images in the **immediate unguided post-test** is adequate (≥2/3 raters G1 = Yes) within the time cap | Post-test |
| Time to adequate view | Time-to-event | Seconds from the "start" signal (probe on phantom) to the save of the first image later rated adequate; censored at the cap (proposed 180 s on phantom; to be confirmed in a dry run so the control-arm success rate is not near 0% or 100%) | Pre, post, retention |
| Retention success | Binary | As primary, at 7–14 days | Retention |
| Guided-practice performance | Binary/time | Adequate images saved during practice (both arms save images on request) | Practice |
| Number of corrective actions | Count | Number of discrete probe-motion segments from tracking. A segment is bounded by pauses >0.5 s or by sign reversal of the dominant motion axis; algorithm frozen before unblinding | All tracked sessions |
| Path length | Continuous | Cumulative translation (mm) and cumulative rotation (degrees) of the tracked probe tip from start to first adequate save (or to the cap) | Tracked sessions |
| Final plane error | Continuous | Distance (mm) and angle (degrees) between the saved image's tracked plane and the reference plane | Tracked sessions |
| Expert quality score | Ordinal / count | Criteria met (0–6) and G2 Likert, averaged across raters | All saved images |
| Inter-rater reliability | Agreement | ICC for criteria count and G2; Fleiss' κ for G1; intra-rater κ on duplicates | Rating set |
| SonoGuide–expert agreement (RQ3) | Agreement | κ, sensitivity/specificity, AUROC for G1; selective accuracy vs coverage | Stage 1A rating set + all trial images |
| Transfer | Derived | Primary outcome *is* transfer (unguided). A transfer ratio (post-test vs guided-practice success) is exploratory | Post-test |
| Workload / usability | Scales | NASA-TLX; usefulness and trust items; System Usability Scale (SG arm) | End of practice |
| Safety / device events | Count, narrative | §14 | All |

---

## 11. Statistical analysis plan (SAP)

The SAP will be finalised and **pre-registered before unblinding** (§13.6). The draft principles are below.

**Analysis populations.**
- **ITT:** all randomised participants, analysed as allocated.
- **Per-protocol:** completed ≥15 of 20 practice minutes and the post-test, with no protocol deviations affecting exposure. Used as a sensitivity analysis.

**Primary analysis (RQ1).**
- Logistic regression of post-test success on arm, adjusted for the stratification factors (cohort, prior experience) and baseline pre-test success.
- Report the adjusted odds ratio and the **risk difference with 95% CI** (Newcombe hybrid score interval for the unadjusted difference [31]; marginal standardisation for the adjusted difference).
- Two-sided α = 0.05.
- *Pilot (Stage 1B):* report point estimates and 95% CIs only. **No confirmatory hypothesis test is claimed.**

**Key secondary analyses (fixed-sequence hierarchy to control type I error in Stage 2):**
1. Time to adequate view in the post-test: Kaplan–Meier curves and a Cox model (arm + strata + baseline). The proportional-hazards assumption is checked with Schoenfeld residuals. If it is violated, use a restricted mean survival time difference.
   - For completers, an accelerated-failure-time (log-normal) model gives a time ratio, which is the log-time contrast in §12.2.
2. Retention success: as primary, at the 7–14-day visit.
3. Number of corrective actions: negative binomial regression.
4. Path length and plane error: linear models on log-transformed values. Mixed-effects models (random intercept for participant) when multiple attempts per participant are analysed.
5. Expert quality score: ordinal (proportional-odds) mixed model with random effects for participant and rater.

**Learning curves (exploratory).** Mixed-effects models of attempt-level outcomes over practice time × arm.

**Reliability.**
- **ICC(2,1)** and **ICC(2,k)** (two-way random effects, absolute agreement) for continuous and ordinal rating summaries, interpreted with Koo & Li's guidance (<0.5 poor, 0.5–0.75 moderate, 0.75–0.9 good, >0.9 excellent) [27].
- **Fleiss' κ** for G1 across 3 raters; **Cohen's κ** for intra-rater duplicates and SonoGuide-vs-majority; descriptive bands per Landis & Koch [28].
- All with 95% CIs (bootstrap over images).

**SonoGuide agreement (RQ3).**
- Sensitivity, specificity and κ at a pre-specified operating point.
- AUROC.
- Risk–coverage curves for abstention.
- Calibration (ECE, reliability diagrams).
- Stratified by device and phantom.

**Missing data.**
- Primary ITT with missing post-tests treated as failures (conservative).
- Sensitivity analysis by multiple imputation (stratification factors + baseline).
- Retention losses described, and handled with mixed models under missing-at-random plus tipping-point sensitivity analysis.

**Pre-specified subgroups (exploratory, interaction tests only):** cohort, prior experience, device.

**Reporting.** CONSORT 2010 with the simulation-research extension [33].

---

## 12. Sample size and power (worked)

All calculations use normal approximations. They are **assumption-driven**, and the assumptions must be replaced with Stage 1B pilot estimates before the Stage 2 sample size is fixed. z₀.₉₇₅ = 1.960; z₀.₈₀ = 0.842; z₀.₉₀ = 1.282.

### 12.1 Primary: two-sample comparison of success proportions

Formula (unpooled alternative, pooled null; per group) [30]:

```
n = [ z_{1-α/2} · sqrt(2·p̄·(1-p̄)) + z_{1-β} · sqrt(p1(1-p1) + p2(1-p2)) ]²  /  (p1 - p2)²
p̄ = (p1 + p2)/2
Fleiss continuity correction:  n_cc = (n/4) · [1 + sqrt(1 + 4/(n·|p1 - p2|))]²
```

**Assumptions (illustrative, not data):**
- Unguided post-test success under conventional training is p₁ = 0.50.
- The smallest educationally meaningful improvement is +25 percentage points (p₂ = 0.75).
- Two-sided α = 0.05, power 80%.

**Worked:**
- p̄ = 0.625, so 2p̄(1−p̄) = 0.46875 and √ = 0.6847. 1.960 × 0.6847 = 1.3419.
- p₁q₁ + p₂q₂ = 0.25 + 0.1875 = 0.4375, so √ = 0.6614. 0.842 × 0.6614 = 0.5567.
- n = (1.3419 + 0.5567)² / 0.25² = 3.6047 / 0.0625 = **57.7 → 58 per group**.
- With continuity correction: n_cc = (57.7/4) × [1 + √(1 + 4/(57.7 × 0.25))]² = 14.42 × 4.538 = **65.4 → 66 per group**.
- Allowing ~10% attrition: **≈ 73 per group, ≈ 146 total.**

**Sensitivity of n per group (no attrition):**

| p₁ → p₂ | 80% power | 80% power (cont. corr.) | 90% power | 90% power (cont. corr.) |
|---|---|---|---|---|
| 0.50 → 0.75 | 58 | 66 | 77 | 85 |
| 0.40 → 0.65 | 62 | 70 | 82 | 90 |
| 0.50 → 0.80 | 39 | 45 | 52 | 58 |
| 0.60 → 0.85 | 49 | 57 | 65 | 73 |

**Implication.** A definitive binary-outcome trial needs roughly **90–170 novices**, which is likely more than one local cohort can supply. Stage 2A is therefore planned as multi-cohort or multi-site, or it switches the primary endpoint to the more efficient continuous outcome (§12.2) if the pilot supports that and it is pre-registered.

### 12.2 Key secondary: two-sample comparison of log-time

For time to adequate view, analysed on the log scale (ratio of geometric means, R) [30]:

```
n per group = 2 · (z_{1-α/2} + z_{1-β})² · σ²  /  (ln R)²
```

**Assumptions:**
- SD of log-time σ = 0.6 (roughly a coefficient of variation of 65%, plausible for novice task times; to be replaced by pilot data).
- Target R = 0.70, i.e. a 30% shorter geometric-mean time.
- α = 0.05, power 80%.

**Worked:**
- (1.960 + 0.842)² = 7.849; ln 0.70 = −0.3567, squared = 0.1272.
- n = 2 × 7.849 × 0.36 / 0.1272 = **44.4 → 45 per group**.
- Using t quantiles: **≈ 46 per group**.
- Sensitivity:
  - σ = 0.5 → 31 per group; σ = 0.7 → 61 per group.
  - R = 0.75 with σ = 0.6 → 69 per group.
- **Censoring caveat.** This formula ignores censoring at the time cap. If many control participants fail to reach an adequate view, power should instead be based on events (Schoenfeld [32]): required events D = 4(z_{1−α/2} + z_{1−β})² / (ln HR)². For HR = 1.8 that is D ≈ **91 events** (HR = 2.0 → ≈ 66; HR = 1.5 → ≈ 191).

### 12.3 Stage 1B pilot size
- **20 participants per arm (40 total)**, above the common "12 per group" pilot rule of thumb [29], to give usable precision. With p ≈ 0.5, the 95% CI half-width for a single arm's success proportion is ≈ ±0.22 at n = 20 (±0.28 at n = 12).
- The pilot is **not powered** for efficacy. Its purposes are to:
  - estimate p₁, σ and the proportion censored;
  - check rater logistics;
  - test feasibility: recruitment rate, ≥80% retention-visit attendance, protocol fidelity.

### 12.4 Rater reliability sample
To estimate an ICC of 0.75 with 3 raters and a 95% CI of total width 0.20, Bonett's formula [34b] gives:

```
n = 8·z²·(1-ρ)²·(1+(k-1)ρ)² / (k(k-1)w²) + 1
  = 8 × 3.841 × 0.0625 × 6.25 / (6 × 0.04) + 1 ≈ 51 images
```

With 2 raters the requirement is ≈ 75 images. **Plan: ≥100 images in the Stage 1A reliability set** (stratified near-plane/off-plane), plus 10–15% duplicates.

---

## 13. Approvals, regulatory determinations and registration

### 13.1 IRB
- **UIUC.** The Office for the Protection of Research Subjects (OPRS) administers IRB review [20].
  - **Every stage involving people requires an IRB submission**, including Stage 1A (experts as operators) and Stage 1B (novices scanning a phantom). Collecting performance data on identifiable individuals for research is human-subjects research even when nobody is scanned.
  - Whether a stage qualifies for exemption is **the IRB's determination, not the investigators'**. Candidate exemption categories include research in established educational settings or involving tests, surveys or observation under 45 CFR 46.104(d) [17].
  - FDA-regulated research is generally not exempt in the same way (see §13.2).
- **Carle.** The OPRS website announces a "Streamlined IRB Process for Illinois–Carle Health Research (Effective January 2026)" and a "Research With Carle" reliance page [20]. Confirm which IRB is of record for any study involving Carle personnel, facilities or the Carle Illinois College of Medicine.
- **OSF HealthCare / UICOMP (Peoria).** Any Stage 2 activity at OSF Jump would need OSF's IRB review or a reliance agreement. The specific OSF IRB process was **not verified** in this pass.
- **Responsible PI.** Students typically conduct research under a faculty PI. Confirm with OPRS.

### 13.2 FDA considerations (from `regulatory.md`; not regulatory advice)
- **Device status depends on intended use and claims.** FDA lists medical-training and education software among examples of functions that are not devices [37].
  - However, education-only labelling **does not automatically exempt** a function. Intended use is judged by labelling, advertising and circumstances of distribution (21 CFR 801.4) [21].
  - Real-time guidance on real anatomy is functionally similar to QJU devices [12][21].
  - Image-analysing software **cannot** qualify as non-device clinical decision support, because it fails statutory criterion 1 [21].
- **Stage 1 (phantom only).** No human is exposed to the investigational software's influence on their own care, and no human is scanned. Investigators should still document the IRB's view on whether the activity is an FDA-regulated clinical investigation.
- **Stage 2B (volunteers scanned with a commercially available scanner within its labelling, plus SonoGuide).** If the IRB or FDA regards SonoGuide as an investigational device in this context, the study must be classified **SR or NSR**:
  - **SR device** (21 CFR 812.3(m)): implant; life-supporting; "of substantial importance in diagnosing, curing, mitigating, or treating disease"; or "otherwise presents a potential for serious risk to the health, safety, or welfare of a subject" [15].
  - A non-diagnostic educational overlay on volunteers, with images not used for care, plausibly fits **NSR**. NSR studies follow the **abbreviated requirements** of 21 CFR 812.2(b) (IRB approval, informed consent, labelling, monitoring, records) [14][16].
  - The IRB makes and documents the NSR determination; FDA's 2006 information sheet provides guidance [16]. When in doubt, **ask FDA** (e.g., a study-risk determination request).
  - The **diagnostic-device exemption** in 812.2(c)(3) **does not fit**: one of its conditions is that testing "does not intentionally introduce energy into a subject", and ultrasound does [14].
- **Stage 3.** Likely SR if images influence care. Requires an FDA-approved IDE and is out of scope.

### 13.3 Informed consent (key elements)
- The research purpose. The fact that SonoGuide is experimental and not cleared.
- For volunteer models:
  - **images are not diagnostic and will not be reviewed for health purposes**;
  - the incidental-findings policy (§14.3);
  - scan-time limits;
  - the right to stop at any time.
- For trainees:
  - voluntariness;
  - no effect on grades;
  - who sees performance data;
  - video and tracking recording;
  - the data-sharing scope, with separate optional consent for public release of de-identified performance and image data.
- Compensation, risks (minimal), and contacts.

### 13.4 Other institutional approvals
- Simulation-centre use agreement.
- Equipment loan agreements (phantoms, scanners).
- Data-use agreements for any partner-held data.
- Information-security review for any cloud component. The default design is **local-only processing**.
- Export or vendor EULA checks for captured scanner data [9].

### 13.5 Conflict of interest
- The software developer is also a prospective commercial founder. Institutional COI disclosure and a management plan are required.
- Mitigations:
  - an independent faculty PI;
  - the developer excluded from recruitment, rating, proctoring and primary analysis;
  - a pre-registered SAP;
  - an independent statistician;
  - open release of the analysis code.
- Any later commercial pilot at the same institution must be separated from the research study.

### 13.6 Registration
- **OSF Registries** pre-registration for Stage 1A, Stage 1B and Stage 2 (hypotheses, outcomes, SAP, frozen software hashes) before data collection [33a].
- **ClinicalTrials.gov.** Under 42 CFR 11.10, an "applicable device clinical trial" is a prospective study comparing a device product "subject to section 510(k), 515, or 520(m)" against a control. Small feasibility studies are excluded [18].
  - Stage 1–2 education studies of uncleared research software are probably not applicable clinical trials, but the **IRB and institution should confirm**.
  - Many journals expect prospective registration of any study that assigns people to interventions. Register Stage 2 on ClinicalTrials.gov voluntarily if the target journal requires it (check the journal's policy).

---

## 14. Safety, failure analysis and adverse-event handling

### 14.1 Risk assessment (ISO 14971-style log, maintained from Stage 0)

| Hazard | Stage | Severity | Mitigation |
|---|---|---|---|
| Misleading guidance (wrong direction, false "adequate") | 1–2 | Low (phantom/volunteers; no care decisions) but educationally harmful | Abstention; per-criterion transparency; the Stage 1A gate; logged device events; debrief corrects misconceptions |
| Learner over-reliance (performance collapses without the tool) | 1–2 | Educational | The primary endpoint is unguided; L2 trend rather than step-by-step commands by default |
| Musculoskeletal strain, fatigue | 1–2 | Low | Session length limits; ergonomic set-up |
| Gel / probe-cover skin irritation (volunteers, trainees) | 2 | Low | Screen for allergies; standard cleaning per centre policy |
| Ultrasound bio-effects (volunteers) | 2 | Very low at diagnostic output | Commercially available scanner within labelling; ALARA; B-mode only; cumulative scan-time cap per volunteer [19] |
| Incidental findings (volunteers) | 2 | Psychological / medical | §14.3 |
| Psychological stress / evaluation anxiety (trainees) | 1–2 | Low | Voluntary; no grade impact; confidential results |
| Privacy breach (video, tracking, performance) | 1–2 | Moderate | §15 |
| Coercion (students recruited by teachers) | 1–2 | Ethical | Third-party recruitment; exclusion of direct supervisees |
| Software crash / latency spikes | 1–2 | Low | Pre-session checklist; fallback is to continue unguided and record as deviation |

### 14.2 Device-event and failure logging
- All SonoGuide malfunctions are logged with timestamp, software hash and context:
  - crash, frozen display, latency > pre-specified threshold;
  - a wrong-view label that persisted for more than 5 s;
  - an L3 cue contradicting tracked ground truth.
- A **failure analysis** after each stage classifies errors (perception, calibration, abstention failure, UI/human factors) and feeds the change log.
- Any software change during an enrolled study is **prohibited** except safety fixes. A safety fix requires an IRB amendment and a documented version hash.

### 14.3 Incidental findings (Stage 2B)
- Volunteers are told that scans are **not diagnostic**, are performed by novices, and will not be reviewed for health purposes.
- If the supervising clinician nevertheless observes something potentially significant, the IRB-approved pathway is followed: a private conversation and advice to consult the volunteer's own physician. No diagnosis is made and no record goes into a medical chart.
- The pathway is described in the consent.

### 14.4 Adverse-event reporting
- Adverse events, device deficiencies and protocol deviations are recorded on standardised forms.
- **Unanticipated problems involving risks to participants or others** are reported to the IRB per institutional policy (timelines per OPRS policy; confirm).
- If an IDE or abbreviated IDE applies, investigators report unanticipated adverse device effects to the sponsor and IRB per 21 CFR 812.150 (the 10-working-day timeline is from general knowledge; confirm) [16a].
- **Stopping rules:**
  - any serious adverse event plausibly related to study procedures → pause and IRB notification;
  - repeated misleading-guidance events above a pre-specified rate in Stage 1A → do not proceed to Stage 1B.

---

## 15. Data management, privacy and sharing

| Data | Identifiability | Storage | Retention / sharing |
|---|---|---|---|
| Phantom images, tracking streams | Not PHI. Linked to participant code | Encrypted, institution-approved storage; local processing on the study workstation | Candidate for open release (CC BY 4.0) **only with participant consent and partner approval** |
| Participant performance and questionnaires | Identifiable educational / research data | Coded; key held separately by the PI | De-identified aggregate results published. Raw shared only under consent. Kept apart from course records. Confirm FERPA implications with the registrar or IRB if course data are touched |
| Room / overhead video (if used) | Identifiable (faces, voices) | Restricted access; deleted after annotation unless consent for retention | Not shared publicly by default |
| Volunteer ultrasound images (Stage 2B) | Potentially identifiable; health-related if linked | Strip metadata (DICOM tags, burned-in text) at capture; code-key separate | Share only with explicit consent and IRB approval. If acquired in a HIPAA covered entity's environment, follow its de-identification rules |
| Software, model weights, protocol definitions | n/a | Version control with hashes | Hashes recorded in the pre-registration |

**Further rules:**
- **Dataset licences.** Models trained on FETAL_PLANES_DB, HC18 and the African planes set carry CC BY 4.0 attribution obligations [3][4][5].
- **Restricted data.** Non-commercial datasets (e.g., ACOUSLIC-AI, Open Kidney) are not used in any artefact intended for commercial use (`datasets.md`).
- **Audit trail.** Every analysis is reproducible from raw logs with versioned scripts. The primary analysis code is archived before unblinding.

---

## 16. Operator variability and device generalisation

- **Operator variability.**
  - Participant is modelled as a random effect. Between-participant variance and the participant-level ICC of performance are reported.
  - Effect heterogeneity is examined by cohort and prior experience.
  - Expert variability: ≥2 expert operators in Stage 1A; rater effects in the ordinal models.
- **Device generalisation.**
  - SonoGuide's view model was trained on FETAL_PLANES_DB (multiple machines) [3] and externally tested on 5 devices in 5 countries [5]. Phantom images from a different handheld or cart system are a **new domain**.
  - Stage 1A reports agreement **per device**, plus abstention rates.
  - Stage 2A uses ≥2 devices, with device as a stratification or blocking factor if feasible.
  - **No claim of device-independence will be made** without per-device agreement meeting the gate in §18.
- **Phantom-to-human gap.** A single static phantom geometry inflates learnability and model performance (`hardware.md`). Stage 2B exists to measure this gap on live anatomy for a non-OB view.

---

## 17. Threats to validity

| Threat | Type | Mitigation / disclosure |
|---|---|---|
| Single static phantom; participants memorise it | External / construct | Re-position between tests; report; Stage 2B on live anatomy |
| Phantom lacks TT landmarks | Construct | §5.2 caveat and fallback definition, stated in all outputs |
| SonoGuide's score used as the outcome (circularity) | Construct | Circularity rule (§10): experts and tracking define outcomes |
| Novelty / Hawthorne effect in the SG arm | Internal | Identical session length and attention; usability measures; retention test |
| Contamination (students share tips) | Internal | Schedule arms in separate blocks where possible; ask participants not to discuss; record suspected contamination |
| Instructor effects | Internal | Scripted demonstration; fidelity checklist; same instructor across arms |
| Rater drift / unblinding via image appearance | Measurement | Anchor images; interleaved rating; duplicates; overlay removal |
| Ceiling / floor effects | Statistical | Dry run to set the time cap |
| Small samples, multiplicity | Statistical | Pilot labelled as such; fixed-sequence testing; CIs emphasised |
| Volunteer self-selection | External | Report recruitment funnel; compare with cohort demographics where allowed |
| Developer COI | Bias | §13.5 |
| Domain shift (device, phantom) | External | Per-device reporting; abstention |
| Paraphrased criteria and engineering thresholds | Construct | Expert panel finalises rubric; thresholds frozen pre-registration |
| Simulation optimism (T0) | External | Tier separation rule (§3) |
| Generalisation to clinical practice | External | Explicitly not claimed. Stage 3 required |

---

## 18. Stage gates (go / no-go)

| Gate | Criterion (pre-register exact thresholds) | If not met |
|---|---|---|
| G0 → Stage 1A | Stage 0 metrics reported with tier labels. Real-time latency acceptable for display (`[see results/realtime/…]`). IRB determination obtained. Phantom landmark question resolved | Fix pipeline; choose another phantom |
| G1A-raters | Expert G1 Fleiss' κ lower 95% bound ≥ 0.40 and criteria-count ICC(2,1) ≥ 0.60 (proposed) | Revise rubric and anchors; re-rate. **If experts cannot agree, automated assessment cannot be validated** |
| G1A-assessment | SonoGuide vs expert-majority κ for G1 ≥ 0.60 with lower 95% bound ≥ 0.40 on phantom images, **per device** (proposed) | Use L1 technical feedback only, or recalibrate on phantom data (new hash; re-test on held-out sweeps) |
| G1A-L3 | Directional cue within ±45° of the true corrective direction in ≥ 70% of non-abstained frames, with abstention ≤ 30% (proposed) | L3 excluded from human studies; L2-vs-L3 remains simulation-only |
| G1B → Stage 2 | Recruitment and retention feasible (≥ 80% retention attendance). No safety signals. Effect estimate's CI does not exclude a meaningful benefit | Redesign the intervention or stop the education claim |
| G2 → Stage 3 | Not before a funded clinical collaborator, a QMS-aligned process and a regulatory strategy exist | — |

---

## 19. References

*Items marked "(not re-verified)" are cited from general knowledge or from the repository's own source code. The web-search budget for this session was exhausted before they could be re-checked.*

1. Salomon LJ, Alfirevic Z, Da Silva Costa F, et al. ISUOG Practice Guidelines: ultrasound assessment of fetal biometry and growth. *Ultrasound Obstet Gynecol.* 2019;53:715–723. doi:10.1002/uog.20272 (DOI resolves to Wiley; full text not read in this pass). https://doi.org/10.1002/uog.20272
2. Salomon LJ, et al. Feasibility and reproducibility of an image-scoring method for quality control of fetal biometry in the second trimester. *Ultrasound Obstet Gynecol.* 2006;27:34–40 (not re-verified).
3. Burgos-Artizzu XP, et al. Evaluation of deep convolutional neural networks for automatic classification of common maternal fetal ultrasound planes. *Sci Rep.* 2020;10:10200. Dataset FETAL_PLANES_DB (CC BY 4.0): https://zenodo.org/records/3904280
4. van den Heuvel TLA, et al. *PLoS ONE.* 2018;13(8):e0200412. HC18 dataset (CC BY 4.0): https://zenodo.org/records/1327317
5. Sendra-Balcells C, et al. *Sci Rep.* 2023;13:2728. African fetal planes (CC BY 4.0): https://zenodo.org/records/7540448
6. Anatomy Warehouse, Blue Phantom Amniocentesis (BP1610) listing. https://anatomywarehouse.com/Amniocentesis-Ultrasound-Training-Model-A-108331
7. Sun Nuclear (CIRS) Model 065 and 068 datasheets. https://www.sunnuclear.com/uploads/documents/datasheets/065-DS-121720.pdf ; https://www.sunnuclear.com/uploads/documents/datasheets/068-DS-072120.pdf
8. GT Simulators, Kyoto Kagaku SPACE FAN-ST (US-7A). https://gtsimulators.com/products/fetus-ultrasound-exam-phantom-space-fan-st-kkus-7a
9. Clarius Cast API (BSD-3). https://github.com/clariusdev/cast
10. OptiTrack Flex 13. https://optitrack.com/cameras/flex-13/buy ; NDI Polaris. https://www.ndigital.com/polaris/
11. Asselin M, Lasso A, Ungi T, Fichtinger G. Towards webcam-based tracking for interventional navigation. *Proc SPIE* 10576, 2018. https://labs.cs.queensu.ca/perklab/wp-content/uploads/sites/3/2024/02/Asselin2018a.pdf
12. Federal Register FR Doc 2025-09837 (21 CFR 892.2100, QJU). https://www.govinfo.gov/content/pkg/FR-2025-06-02/html/2025-09837.htm
13. Lasso A, et al. PLUS: open-source toolkit for ultrasound-guided intervention systems. *IEEE TBME.* 2014;61(10):2527–2537. https://plustoolkit.github.io/
14. 21 CFR 812.2 (applicability; abbreviated requirements; exemptions). https://www.law.cornell.edu/cfr/text/21/812.2
15. 21 CFR 812.3 (definitions; significant risk device). https://www.law.cornell.edu/cfr/text/21/812.3
16. FDA. Significant Risk and Nonsignificant Risk Medical Device Studies (Information Sheet Guidance, January 2006). https://www.fda.gov/regulatory-information/search-fda-guidance-documents/significant-risk-and-nonsignificant-risk-medical-device-studies
16a. 21 CFR 812.150 (reports) (not re-verified). https://www.law.cornell.edu/cfr/text/21/812.150
17. 45 CFR 46 (Common Rule), including §46.104 exemptions and Subpart B (pregnant women, fetuses) (not re-verified). https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-46
18. 42 CFR 11.10 (definition of applicable device clinical trial). https://www.law.cornell.edu/cfr/text/42/11.10
19. AIUM. Prudent Use and Safety of Diagnostic Ultrasound in Pregnancy (approved 19 May 2020). https://www.aium.org/resources/official-statements/view/prudent-use-and-safety-of-diagnostic-ultrasound-in-pregnancy
20. UIUC Office for the Protection of Research Subjects (OPRS) homepage, including the Illinois–Carle streamlined IRB notice (effective January 2026). https://oprs.research.illinois.edu/
21. SonoGuide `docs/research/regulatory.md` (2026-11-27): CDS criteria, education-software boundaries, QMSR, 21 CFR 801.4.
22. SonoGuide `docs/research/competitive_landscape.md` (2026-11-27): QJU list, Sonio Detect, SonoLyst.
23. Narang A, et al. *JAMA Cardiol.* 2021;6(6):624–632. https://pmc.ncbi.nlm.nih.gov/articles/PMC8204203
24. Mor-Avi V, et al. *Circ Cardiovasc Imaging.* 2023;16(11):e015569. https://pmc.ncbi.nlm.nih.gov/articles/PMC10659245
25. Trost B, et al. *JACC Adv.* 2025;4(8):102005. https://pmc.ncbi.nlm.nih.gov/articles/PMC12308015/
26. Teslak et al. *BMC Med Educ.* 2024;24:15. https://link.springer.com/10.1186/s12909-023-05018-1
27. Koo TK, Li MY. A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *J Chiropr Med.* 2016;15(2):155–163 (not re-verified). https://doi.org/10.1016/j.jcm.2016.02.012
28. Landis JR, Koch GG. The measurement of observer agreement for categorical data. *Biometrics.* 1977;33:159–174 (not re-verified).
29. Julious SA. Sample size of 12 per group rule of thumb for a pilot study. *Pharm Stat.* 2005;4:287–291 (not re-verified).
30. Chow SC, Shao J, Wang H. *Sample Size Calculations in Clinical Research.* 2nd ed. Chapman & Hall/CRC; 2008 (not re-verified).
31. Newcombe RG. Interval estimation for the difference between independent proportions. *Stat Med.* 1998;17:873–890 (not re-verified).
32. Schoenfeld DA. Sample-size formula for the proportional-hazards regression model. *Biometrics.* 1983;39:499–503 (not re-verified).
33. Cheng A, et al. Reporting guidelines for health care simulation research: extensions to the CONSORT and STROBE statements. *Adv Simul.* 2016;1:25 (not re-verified).
33a. OSF Registries. https://osf.io/registries
34. Li K, et al. Autonomous navigation of an ultrasound probe towards standard scan planes with deep reinforcement learning. ICRA 2021. https://arxiv.org/abs/2103.00718
34b. Bonett DG. Sample size requirements for estimating intraclass correlations with desired precision. *Stat Med.* 2002;21:1331–1335 (not re-verified).
35. UIC College of Medicine Peoria, Advanced Emergency Ultrasound Fellowship (equipment at Jump). https://peoria.medicine.uic.edu/depts/academic/emergency-medicine/advanced-emergency-ultrasound-fellowship/
36. Jump Simulation Center (Urbana). https://publish.illinois.edu/jumpsimulation/
37. FDA. Examples of software functions that are not medical devices. https://www.fda.gov/medical-devices/device-software-functions-including-mobile-medical-applications/examples-mobile-apps-are-not-medical-devices
