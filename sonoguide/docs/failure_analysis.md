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
Balanced accuracy per device: Aloka 0.953 (n = 1,737), Voluson E6 0.873 (n = 2,406), Voluson S10 0.935 (n = 1,071), "Other" devices 0.772 (n = 57, wide uncertainty). Per operator 0.86–0.95. Device-level differences are confounded with class mix (e.g., Aloka contributes most "Other" images), so they are *descriptive*, not causal. The leave-one-device-out experiment (`views_mobilenet_v3s_no_aloka`) isolates device shift; see results summary.

### 1.3 External data (five African countries)
4-way balanced accuracy 0.868 vs internal 0.94; 6-way accuracy 0.76 — under shift the model often predicts "Other" (25/125 abdomen and 40/125 femur images). Per centre 4-way accuracy ranged from 0.83 (Egypt) to 0.97 (Uganda). Abstention partly helps: accepted images 0.917 accuracy vs 0.804 for the 148 abstained ones — errors are concentrated but not eliminated.

## 2. Reliability and abstention

- **Far-OOD input is caught**: natural images, simulator frames and noise reach Mahalanobis AUROC 0.988–0.996 and 98.5–100% abstention.
- **Near-OOD (new sites/devices) is only weakly detectable**: Mahalanobis AUROC 0.71 (African), 0.62 (HC18). Feature-space OOD scores cannot tell "different scanner, same anatomy" from "same distribution". This is a fundamental limitation, not a threshold-tuning issue.
- **In-distribution false-alarm rate ≈9%** per detector at thresholds set for 5% on validation — a measurable validation→test shift. Combined with the 0.6 confidence floor the system abstains on ~16% of undegraded test images (accuracy on the accepted images: 95.8%). This is a usability cost a human-factors study would need to evaluate.
- **Silent failure under acoustic shadowing**: at maximum synthetic shadow severity, accuracy on *accepted* images falls to 57% while only 60% are abstained on. The model stays confident when part of the anatomy is blanked out. Contrast with contact loss (abstention → 100%) and blur (accuracy on accepted ≥0.90). *Priority fix:* add shadow-specific technical-quality gating (the technical `shadow_fraction` metric already responds monotonically to this degradation) and train with shadow augmentation.
- **The geometry input-validity gate** rejects 87.5% of natural images and 93% of noise, but also 20% of genuine FETAL_PLANES exports that are tightly cropped (no dark border). It is therefore used as a *combined* signal, not as a hard gate on its own (`results/views/abstention_rules_raw_inputs.json`).
- **Cardiac images (CAMUS, out-of-scope exam)**: see `results/quality/camus_quality_association.json` for how often the fetal model abstains on real echocardiography — the relevant test that an out-of-scope *ultrasound* exam does not receive confident fetal labels.

## 3. Segmentation and biometry (HC18)

- Dice 0.968 (CI 0.961–0.974), HC absolute error mean 2.40 mm (CI 1.94–2.93), median 1.48 mm; 8.8% of images exceed 5 mm.
- **Worst case**: `022_2HC.png` (reference HC 64 mm, early gestation) — Dice 0.63, error 29.5 mm: the network segmented a larger structure than the small skull. Small, low-contrast early heads are the hardest cases (mean error 2.6 mm for HC < 100 mm), while the largest absolute errors in the remaining tail occur in large third-trimester heads (mean 4.0 mm for HC ≥ 250 mm; relative error ≈1.6% overall) where skull edges are partly shadowed.
- **Uncertainty does not predict error** (Spearman 0.03 between MC-dropout uncertainty and HC error). The flagged top-20% have higher mean error (3.4 vs 2.2 mm), but the ranking is weak. MC-dropout at one bottleneck layer is not a reliable failure detector here; ensembles or a learned quality head should be evaluated next.
- Measurement conventions: the HC18 reference HC is derived from an annotated ellipse; clinical BPD conventions (outer–inner) differ from the geometric outer–outer BPD reported. Nothing here validates clinical measurement.

## 4. Technical-quality metrics

- Monotonic response to controlled degradation was excellent (|ρ| ≥ 0.99 for most degradation→metric pairs; see results summary for any exceptions), which validates the *direction* of the metrics, not their clinical thresholds.
- On undegraded clinical images several flags fire frequently (see `flags_on_undegraded_test_images`), showing that engineering default thresholds are not calibrated to these devices. Flags are therefore presented as comparative indicators, not pass/fail judgements.
- Against expert quality labels (CAMUS, cardiac, one device) pixel statistics only partly track expert-perceived quality (see results summary). Expert "quality" includes anatomical visibility and endocardial border definition that global pixel statistics cannot capture — the anatomical-adequacy dimension is needed, and it requires structure-level annotations SonoGuide does not yet have.

## 5. Navigation (simulation)

*Filled in from `results/nav/` — see the following section.*

## 6. Systematic risks not yet testable

1. Real-video temporal behaviour (no public obstetric video was used).
2. Operator behaviour when guidance abstains frequently (human factors).
3. Performance on handheld point-of-care probes (all training data are from cart systems).
4. Gestational-age range effects beyond what HC18 covers.
5. Any effect of SonoGuide feedback on learning (requires the protocol in `docs/clinical_research_protocol.md`).
