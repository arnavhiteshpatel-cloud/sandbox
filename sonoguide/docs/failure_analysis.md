# Failure analysis

*SonoGuide v0.1. Source data: `results/` (see `docs/results_summary.md` for the auto-generated tables). Failures are reported deliberately and in full; no example was selected to flatter the system. Evidence level for §1–4 is offline retrospective evaluation on public data; §5 is simulation.*

## 0. Engineering failures found during the project (and fixed)

| # | Failure | How it was detected | Impact if missed | Fix / guard |
|---|---|---|---|---|
| E1 | **Inference path dropped the ImageNet input normalisation** used in training (checkpoint scored ≈0.34 accuracy through `ViewRecognizer` vs 0.93 in-process) | an implausible result: ~51% of *in-distribution* test images flagged as OOD; 31.5% accuracy on undegraded images | every reliability, OOD, degradation, CAMUS and ONNX result would have been wrong | `model_from_checkpoint()`; end-to-end test that the shipped checkpoint reproduces its reported accuracy through the deployment path |
| E2 | Near-singular 576-D covariance in Mahalanobis OOD | distances ≈4,000 (expected ≈ dimension) | unstable OOD flags | PCA(64) + Ledoit–Wolf shrinkage |
| E3 | Simulator: wrong action text for tilt; correction labels biased under combined tilt+rock; two-way intensity factor applied to amplitude; start poses not checked; some targets unreachable (skull truncated by FOV) | independent code review agent + verification script | the training module would have taught the wrong motion; navigation labels/benchmarks biased | fixed, unit-tested, all simulator data regenerated (see `docs/execution_log.md`) |
| E4 | "Domain shift" benchmark used the training randomisation distribution | code review | overclaimed robustness | test settings now outside training ranges |
| E5 | Web API path check bypassable (SSRF to arbitrary hosts, unbounded reads) | code review | security exposure of a local research server | realpath allow-list, no URIs, frame cap, Host-header check, input validation |

**Lesson for the project:** two of the most consequential defects (E1, E3) produced *plausible-looking* outputs. Both were caught by (a) treating surprising numbers as bugs until proven otherwise and (b) an independent reviewer reading the code rather than the author's summary. Both practices should stay mandatory.

## 1. View recognition

**Headline (MobileNetV3-small, official patient-level test split, n = 5,271 images):** balanced accuracy 0.941 (95% CI 0.933–0.948), 370 errors.

### 1.1 Where the errors are
- **The "Other" class dominates.** The six most frequent error types all involve it: Other→Femur (105), Other→Abdomen (67), Other→Thorax (58), Thorax→Other (35), Femur→Other (29), Other→Brain (25). "Other" is a heterogeneous catch-all (non-standard planes, partial views) whose images often contain the same anatomy as a standard plane but not in the standard section. Recall for "Other" is 0.84 vs ≥0.94 for every named plane.
  *Interpretation:* this is largely a definition problem, not only a model problem — "Other" overlaps semantically with the anatomical classes. For acquisition assessment, an "Other" prediction should be treated as *not the target view* rather than as a confident alternative.
- **The highest-confidence errors are confidently wrong (calibrated confidence ≈1.00)**, e.g. "Other" images labelled abdomen/femur/thorax, and two brain images (sub-plane label "Other") predicted as abdomen. Calibration reduces average overconfidence (ECE 0.041→0.018) but does not prevent individual confident errors. Gallery: `results/failures/`, UI "Failure review".
- **Brain sub-planes (TT/TC/TV)** are the weakest real-data component: balanced accuracy 0.80. Confusion (rows true TT/TC/TV): TT→TC 56, TT→TV 75, TC→TT 44, TV→TT 84. Trans-ventricular recall is 0.69. TT and TV differ by a ~1 cm parallel shift and share most structures; at 128 px the discriminating details (ventricular atrium, choroid plexus) occupy few pixels.
  *Consequence:* the anatomical-adequacy criterion "TT level" inherits ~20% error; SonoGuide therefore reports it with explicit probabilities and an UNCERTAIN band, and never as a structure-level finding.

### 1.2 Device and operator
Balanced accuracy per device: Aloka 0.953 (n = 1,737), Voluson E6 0.873 (n = 2,406), Voluson S10 0.935 (n = 1,071), "Other" devices 0.772 (n = 57, wide uncertainty). Per operator 0.86–0.95. Device-level differences are confounded with class mix (e.g., Aloka contributes most "Other" images), so they are *descriptive*, not causal.

**Leave-one-vendor-out (`views_mobilenet_v3s_no_aloka`):** trained without any Aloka images, the same Aloka test images drop from 0.953 to **0.891** balanced accuracy — an unseen-vendor penalty of ~6 points. Overall test balanced accuracy 0.897 (CI 0.887–0.907). *Confound:* excluding Aloka removed ~41% of training images, and Voluson S10 (still in training) also dropped (0.935→0.887), so part of the penalty is reduced data rather than device shift alone. A size-matched control (random 41% removal) is the next experiment to separate the two.

### 1.3 External data (five African countries)
4-way balanced accuracy 0.868 vs internal 0.94; 6-way accuracy 0.76 — under shift the model often predicts "Other" (25/125 abdomen and 40/125 femur images). Per centre 4-way accuracy ranged from 0.83 (Egypt) to 0.97 (Uganda). Abstention partly helps: accepted images 0.917 accuracy vs 0.804 for the 148 abstained ones — errors are concentrated but not eliminated.

## 2. Reliability and abstention

- **Far-OOD input is caught**: natural images, simulator frames and noise reach Mahalanobis AUROC 0.988–0.996 and 98.5–100% abstention.
- **Near-OOD (new sites/devices) is only weakly detectable**: Mahalanobis AUROC 0.71 (African), 0.62 (HC18). Feature-space OOD scores cannot tell "different scanner, same anatomy" from "same distribution". This is a fundamental limitation, not a threshold-tuning issue.
- **In-distribution false-alarm rate ≈9%** per detector at thresholds set for 5% on validation — a measurable validation→test shift. Combined with the 0.6 confidence floor the system abstains on ~16% of undegraded test images (accuracy on the accepted images: 95.8%). This is a usability cost a human-factors study would need to evaluate.
- **Silent failure under acoustic shadowing**: at maximum synthetic shadow severity, accuracy on *accepted* images falls to 57% while only 60% are abstained on. The model stays confident when part of the anatomy is blanked out. Contrast with contact loss (abstention → 100%) and blur (accuracy on accepted ≥0.90). *Priority fix:* train with shadow augmentation and develop a better shadow detector — the current technical `shadow_fraction` metric responds only weakly to this degradation (mean ρ 0.44; correct direction in 72% of images), so it cannot yet serve as the gate.
- **The geometry input-validity gate** rejects 87.5% of natural images and 93% of noise, but also 20% of genuine FETAL_PLANES exports that are tightly cropped (no dark border). It is therefore used as a *combined* signal, not as a hard gate on its own (`results/views/abstention_rules_raw_inputs.json`).
- **Cardiac images (CAMUS, out-of-scope exam)**: the fetal model abstained on 95% of 400 real echocardiography frames — out-of-scope *ultrasound* mostly does not receive fetal labels, but 5% did.

## 3. Segmentation and biometry (HC18)

- Dice 0.968 (CI 0.961–0.974), HC absolute error mean 2.40 mm (CI 1.94–2.93), median 1.48 mm; 8.8% of images exceed 5 mm.
- **Worst case**: `022_2HC.png` (reference HC 64 mm, early gestation) — Dice 0.63, error 29.5 mm: the network segmented a larger structure than the small skull. Small, low-contrast early heads are the hardest cases (mean error 2.6 mm for HC < 100 mm), while the largest absolute errors in the remaining tail occur in large third-trimester heads (mean 4.0 mm for HC ≥ 250 mm; relative error ≈1.6% overall) where skull edges are partly shadowed.
- **Uncertainty does not predict error** (Spearman 0.03 between MC-dropout uncertainty and HC error). The flagged top-20% have higher mean error (3.4 vs 2.2 mm), but the ranking is weak. MC-dropout at one bottleneck layer is not a reliable failure detector here; ensembles or a learned quality head should be evaluated next.
- Measurement conventions: the HC18 reference HC is derived from an annotated ellipse; clinical BPD conventions (outer–inner) differ from the geometric outer–outer BPD reported. Nothing here validates clinical measurement.

## 4. Technical-quality metrics

- Monotonic response to controlled degradation was near-perfect for gain, saturation, blur→sharpness, noise and contact loss (|ρ| ≥ 0.99, 100% of 300 images in the expected direction) — this validates the *direction* of those metrics, not clinical thresholds.
- **Exception — shadowing:** `shadow_fraction` responds weakly (ρ 0.44, 72% correct direction). Column-wise detection is a poor model of beam-aligned shadows in sector images; a polar (beam-coordinate) detector is needed.
- **Simulator gain sweep** (known ground-truth gain): ρ = 0.72 between gain and the median-level metric — lower than on real-image degradations because the renderer's log compression saturates bright regions and large anechoic fluid regions dominate the median.
- **Miscalibrated thresholds:** on undegraded clinical test images `low_sharpness` fires on 62% and `possible_undergain` on 18%. The defaults are wrong for these devices; flags must be treated as comparative indicators until calibrated against expert ratings (roadmap P0-1).
- **Against expert quality labels** (CAMUS: 1,000 images, 500 patients, one device, cardiac): the best single metric is contrast (AUROC 0.778 good vs poor); several metrics carry no signal (noise 0.505, penetration 0.534, echo-fill 0.39 — i.e., *inversely* related). A patient-grouped cross-validated logistic combination reaches AUROC 0.713 for acceptable-vs-poor. Expert quality depends on anatomical visibility (e.g., endocardial border definition) that global pixel statistics cannot capture — the anatomical-adequacy dimension is essential, and it needs structure-level annotations SonoGuide does not yet have.
- **Out-of-scope exam**: the fetal view model abstained on 95% of CAMUS cardiac frames (Mahalanobis flag 67%); the remaining 5% received a confident fetal label — a residual risk if an operator ran the wrong protocol.

## 5. Navigation (simulation only)

**Task:** reach the trans-thalamic plane (≤ 8° plane angle, ≤ 3 mm offset, skull fully in view) from random perturbations, on 30 held-out synthetic subjects × 2 starts, ≤ 80 decisions, success = *declared* stop while adequate.

**Result: no deployable (image-only) policy solved the task.** Oracle pose 100%; hill climbing with a *perfect* view-quality signal 28%; with *perfect* structure visibility 13%; behaviour cloning 1.7%; random, learned-score hill climbing, pixel retrieval, single-frame regression, Kalman fusion and the hybrid policy 0% (`results/nav/benchmark_nominal.json`).

### 5.1 Why — an identifiability failure, not a training failure
Held-out perception check (1,440 images, 12 unseen subjects; `results/nav/perception_heldout_check.json`):

| Quantity | Value | Meaning |
|---|---|---|
| Adequacy AUROC | 0.936 | the network can tell *whether* the view is right |
| View score Spearman (global / near target) | 0.88 / 0.60 | it knows roughly *how far*, but coarsely near the target |
| Direction sign accuracy: lateral slide / rock | 0.88 / 1.00 | in-plane corrections are visible in the image |
| Direction sign accuracy: elevational slide / rotation / tilt | 0.48 / 0.49 / 0.50 | **chance** — out-of-plane and orientation corrections are not identifiable from one frame |

The same pattern appeared in all three ensemble members and on validation subjects. The phantom is left–right symmetric and the fetal lie is randomised, so a single slice does not reveal which side of the target plane the probe is on relative to the probe's own elevational axis. This mirrors real practice: sonographers establish fetal position first, and move-and-observe to resolve out-of-plane direction.

### 5.2 Consequences of each policy's failure mode
- **Sequential Kalman fusion** could not help: fusing chance-level direction measurements with exact odometry still yields chance-level direction. Odometry helps only when measurements carry directional information.
- **Hill climbing** (Level-2-style "better/worse" navigation) is limited even with a perfect signal (28%) because tilt and rotation are coupled — coordinate-wise improvement stalls in angle (median 11° final). With the *learned* score it fails (0%) because near-target score resolution (ρ 0.60) is below single-step changes.
- **The hybrid policy** (regression for identifiable DoFs + trial-and-observe for ambiguous ones) ended closest in offset among deployable policies (median 3.0 mm) but inherited the learned-score resolution problem.
- **Safety behaviour differs sharply.** Regression and Kalman policies abstained on ~46–54% of steps and made **no false stops**. Behaviour cloning (no uncertainty model) made **27% false stops** — confidently declaring a wrong view acquired. Pixel retrieval made 8% false stops. Uncertainty-aware abstention is therefore not optional for any future Level-3 product.

### 5.3 What this means for the product and the research plan
1. Directional (Level-3) guidance for plane finding needs **information beyond a single frame**: probe pose (optical/EM tracking or IMU + speckle-based relative motion), an established fetal orientation, or active move-and-observe with a near-target score far more precise than v0.1's.
2. Level-1 feedback (is it the view? what is missing?) and honest Level-2 trend reporting are supported by the evidence; directional advice is not — consistent with SonoGuide's architectural gate that abstains on Level 3 outside simulation. **Level-2 validation (simulation, 1,470 eight-frame windows on 30 held-out trajectories):** the trend was reported in 52% of windows (abstained otherwise); precision 92% for "improving" (n = 488) and 85% for "worsening" (n = 272); wrong-direction rate 3.1% (`results/nav/level2_validation.json`). The same learned score that is too noisy to steer single steps is reliable when aggregated over a window with a block-bootstrap CI — the statistical design, not the score alone, makes Level 2 usable.
3. The most promising research levers, in order: (a) a precise near-target quality regressor (pairwise/ranking training on adjacent poses); (b) explicit fetal-orientation estimation as a prior that resolves the symmetry; (c) IMU-assisted relative motion; (d) tracked phantom data to test all of the above on real images.
4. Caveat: everything here is synthetic. A more realistic simulator could make some directions *more* identifiable (asymmetric anatomy, maternal landmarks) or *less* (noise, motion). The finding to carry forward is methodological: **test identifiability of each degree of freedom before building a navigation product on it.**

## 6. Systematic risks not yet testable

1. Real-video temporal behaviour (no public obstetric video was used).
2. Operator behaviour when guidance abstains frequently (human factors).
3. Performance on handheld point-of-care probes (all training data are from cart systems).
4. Gestational-age range effects beyond what HC18 covers.
5. Any effect of SonoGuide feedback on learning (requires the protocol in `docs/clinical_research_protocol.md`).
