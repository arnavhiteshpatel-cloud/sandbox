# Execution log and research journal

Chronological record of decisions, experiments, failures and fixes. Times are UTC on 2026-11-27 (single development session in a Linux cloud container: 4 vCPU, 15 GB RAM, no GPU). Each entry: what was done → what was observed → what changed.

## Phase 0 — environment
- Container has Python 3.13, no GPU. Installed PyTorch 2.15 (CPU), torchvision, OpenCV, scikit-learn/-image, pydicom, FastAPI, ONNX/ONNX Runtime, reportlab, openpyxl.
- Network probe: Zenodo, PyPI, PyTorch model hub, CREATIS Girder reachable; Kaggle and some GitHub raw paths not reachable → Kaggle-hosted datasets are out of scope for this session regardless of licence.

## Phase 1 — investigation (parallel research agents)
- Four research tracks run in parallel, each instructed to verify from primary sources and mark unverified items: competitive landscape (`docs/research/competitive_landscape.md`), datasets (`datasets.md`), hardware/SDKs (`hardware.md`), academic + regulatory + collaborators (`academic_landscape.md`, `regulatory.md`, `collaborators.md`).
- Key findings that changed plans:
  - AI acquisition guidance is an established FDA product code (QJU, 21 CFR 892.2100, from Caption Guidance DEN190040); cardiac guidance has several cleared products; GE cleared lung guidance (K261042, Oct 2026); nerve-block anatomy recognition has its own code (QRG).
  - Fetal/obstetric AI is also crowded (GE SonoLyst with Intelligent Ultrasound's AI; Samsung/Sonio; Butterfly GA).
  - Quality scoring is already present in several cleared products — "quality scoring" alone is not novel.
  - CAMUS/CETUS/TUS-REC are CC BY-NC-SA (non-commercial); FETAL_PLANES_DB, HC18 and the African fetal planes set are CC BY 4.0.
  - Clarius Cast API is the most open SDK route for a Mac user; PLUS prebuilt binaries are Windows-only.
- **Decision**: first target = fetal TT plane, explicitly as a data-justified research testbed; commercial wedge to be evaluated separately (education/assessment, research tooling). Recorded in `docs/exam_selection.md`.

## Phase 2 — data
- Downloaded FETAL_PLANES_DB (2.09 GB), HC18 training set, African planes (Zenodo, checksums via HTTPS). Built 160×160 caches with FOV masking.
- Observation: image sizes differ by device (e.g., 661×959 Voluson E6, 392×640 Aloka) → geometry can leak device identity; mitigated by FOV crop + pad-to-square + resize; residual risk documented.
- Observation: file names (`PatientXXXXX_PlaneY_k_of_N`) show multiple near-identical frames per patient → patient-level splitting is mandatory. Used official (patient-level) train/test split; validation = 15% of training *patients*. Leakage check: 0 patients shared across splits (`results/data_preparation.json`).
- HC18: grouped by subject prefix (806 subjects / 999 images) for a subject-level 70/15/15 split.
- CAMUS subset (cfg + ED frames for 500 patients, 6 cine loops) downloaded for research-only validation of quality metrics.

## Phase 3 — ingestion
- Implemented provenance-tagged metadata, video/image/DICOM sources, simulated-live replay with drop accounting, capture devices, OpenIGTLink IMAGE/TRANSFORM client with CRC-64. Unit tests cover video round-trip, DICOM region calibration and timing, drop behaviour and an OpenIGTLink socket round trip.

## Phase 7 (started early) — simulator
- First render: geometry correct (expected structures intersect TT/TV/TC planes) but echo calibration wrong — TGC amplified the noise floor to saturation and diffuse scatter was only ~15 dB below specular echoes. Fixed: noise floor added post-TGC, diffuse level −30 dB re specular, auto-TGC assumes 0.25 dB/cm/MHz (mostly fluid path), reduced skull attenuation (under-ossified fetal skull). Increased contrast of discriminating intracranial structures.
- Oracle-pose policy reached the TT plane in 6/6 smoke episodes (~16 moves).
- **Finding**: hill climbing on a narrow Gaussian "closeness" score failed completely (0/6) because the score is flat far from the target. With a broad monotone score it reached 2/6: it fixes out-of-plane distance but stalls in plane angle (coupled tilt/rotation create local optima). This motivates explicitly separating Level-2 (relative improvement) from Level-3 (directional) guidance.

## Phase 4 — view recognition
- MobileNetV3-small (ImageNet init, grayscale stem, multi-head 6-plane + TT/TC/TV), 12 epochs, 128 px: test balanced accuracy 0.941 (95% CI 0.933–0.948; patient-bootstrap), macro-AUROC 0.992, ECE 0.041 → 0.018 after temperature scaling (T = 0.74). TT/TC/TV sub-plane balanced accuracy 0.80 (TV recall 0.69). External African set: 4-way balanced accuracy 0.868; 6-way accuracy 0.76 (the model often assigns shifted images to "Other").
- From-scratch SmallCNN was ~30× the compute of MobileNetV3-small at 128 px and too slow under CPU contention; reconfigured to 96 px / width 24. ResNet18 trimmed to 112 px / 5 epochs. *(Results appended below when complete.)*

## Running notes / open issues
- CPU oversubscription (several torch jobs × 4 threads) slowed all jobs; queue restructured so segmentation (needed by the app) is not blocked by the optional CNN comparisons.

## Independent review pass #1 (code + claims) and fixes
An independent reviewer agent read the code (not my conclusions) and confirmed several defects by running code. All confirmed items were fixed and covered by regression tests (31 tests passing after fixes):

| Finding | Severity | Fix |
|---|---|---|
| `/api/session` path guard bypassable (URI schemes, prefix match), unbounded frame read | high (security) | realpath + commonpath against `data/demo` and `sessions/uploads` only; no URIs/devices via web API; 3,000-frame cap; Host-header check; upload size limit; bounded session stores; lock on simulator state |
| `tilt±` action text pointed the wrong way | high (training module would teach the opposite motion) | strings swapped; geometric unit test |
| `relative_correction` projected onto non-orthogonal skin axes → biased oracle/regression labels when tilted and rocked | high (labels) | solve the 2×2 system; slide steps now change exactly one coefficient (test) |
| Renderer applied two-way *intensity* transmission to amplitude; TGC docstring/user-TGC inconsistent; speckle grid period 44.8 mm < head | medium (physics) | amplitude factor (1−r²); documented auto-TGC; user TGC slope semantics fixed; 76.8 mm speckle period |
| `env.reset` did not ensure skull visibility; could start already adequate | medium | rejection sampling: skull visible and not adequate (test) |
| "Domain-shifted" benchmark used the training randomisation distribution | high (overclaim) | test now uses imaging settings *outside* training ranges; wording changed |
| Held-out subjects shared one exact anatomy (only scale/pose varied) | medium (overclaim) | per-structure anatomical jitter per subject; claim narrowed in docs |
| Policies moved the probe between their two stop votes | medium (biased comparison) | explicit "hold" output; benchmark counts holds separately |
| Benchmark details: shared RNG for exploration and tremor; commanded vs executed path; spurious-move count | low | separate RNGs; executed path; all post-stop steps counted |
| FOV estimation crashed on changing frame sizes; temporal-variance FOV applied to unrelated stills | medium | per-shape reset; temporal FOV only for a genuine cine (test) |
| Anisotropic pixel spacing ignored; DICOM first region used blindly; scalar sidecar spacing crashed | medium | (row, col) spacing carried through; ellipse refit in mm space; largest 2-D tissue region chosen |
| Level-2 trend used an i.i.d. bootstrap on autocorrelated frames; wording implied known probe motion | medium (overclaim) | moving-block bootstrap; neutral wording ("evidence increased/decreased; cause unknown") |
| Missing reliability file silently disabled OOD | low | explicit reason added to every prediction |
| Segmentation CIs resampled images though subjects repeat | low | subject-grouped bootstrap |

Additional finding during the fixes: at the ideal TT pose, 2/62 synthetic subjects had the skull truncated by the 130 mm field of view (deep + large heads), making those episodes unwinnable. Head depth is now capped as a function of head size; all 448 target poses across 224 subjects verified adequate. All simulator data were regenerated and the simulator ensemble retrained after these fixes; earlier smoke-test numbers are superseded.

## Critical bug found by an unexpected result (input normalisation)
- **Symptom**: the out-of-distribution evaluation flagged ~51% of *in-distribution* test images, and the degradation experiment reported 31.5% accuracy at severity 0 (undegraded images) — inconsistent with the 0.941 balanced accuracy measured at training time.
- **First hypothesis (partly right)**: the 576-D Mahalanobis covariance from ~6k samples is near-singular (distances ≈4,000 instead of ≈576). Fixed by PCA(64) + Ledoit–Wolf shrinkage (`scripts/fit_ood_stats.py`); test/val distance distributions now match the expected scale.
- **Root cause**: `build_model(..., pretrained=False)` used at inference/export also disabled the ImageNet input normalisation that training used (`pretrained=True`). The checkpoint, evaluated through `ViewRecognizer`, therefore scored ≈0.34 accuracy. The training-time evaluation (in-process model) was correct; everything computed through the inference path — reliability thresholds, OOD results, degradation curves, failure cases, abstention-rule and CAMUS model analyses, and the first ONNX export — was invalid.
- **Fix**: `model_from_checkpoint()` rebuilds the network with the normalisation used in training; ONNX/Core ML export use it too. Two regression tests added, including an end-to-end test that the shipped checkpoint reproduces its reported test accuracy through the inference path. All affected analyses were re-run; earlier numbers are superseded and were never reported.
- **Lesson**: evaluate deployed artefacts through the deployment code path, not only in the training process. This is now enforced by a test.

## Phase 5–6 results (after fixes)
- Segmentation (U-Net, HC18, 30 epochs, 106 min under CPU contention): Dice 0.968; HC error mean 2.40 mm (subject-bootstrap CI 1.94–2.93), median 1.48 mm. MC-dropout uncertainty does not rank errors (Spearman 0.03) — logged as a failure of the chosen uncertainty method.
- Reliability (corrected path): far-OOD detection strong (Mahalanobis AUROC 0.988–0.996), near-OOD (new sites/devices) weak (0.62–0.71). Abstention concentrates external errors (accepted 91.7% vs abstained 80.4%). **Silent failure under acoustic shadowing** identified (accuracy on accepted images 57% at max severity).
- Input-validity gate: geometry-based check rejects 87.5% of natural images but also 20% of real tightly-cropped exports → adopted only as a soft condition combined with classifier confidence (rule chosen from `results/views/abstention_rules_raw_inputs.json`).
- Technical-quality metrics: near-perfect monotonic response for gain, saturation, blur, noise, contact loss; weak for shadow (ρ 0.44). Default thresholds miscalibrated (low-sharpness flag fires on 62% of clean images). Against CAMUS expert labels: best single metric contrast AUROC 0.78; combined CV AUROC 0.71.

## Phase 7–8 results — navigation (simulation)
- Simulator ensemble: member 0 trained 6 epochs (54 min under contention); the run hit the 2-hour background limit during member 1, so training was made resumable and members 1–2 were trained with 4 epochs (heterogeneous ensemble, documented).
- **Central finding**: single-frame direction sign accuracy is 0.88 (lateral slide) and 1.00 (rock) but 0.48–0.50 — chance — for elevational slide, rotation and tilt, on held-out subjects, consistently across all ensemble members. No image-only policy solved the TT task (all 0–1.7% vs oracle 100%; perfect-signal hill climbing 28%). A hybrid policy designed from this finding (regression for identifiable DoFs, trial-and-observe for ambiguous DoFs) was tested and also failed (0%), because near-target score resolution (ρ 0.60) is below single-step changes.
- Safety: uncertainty-aware policies abstained (46–59% of steps) with zero false stops; behaviour cloning made 27% false stops nominally.
- Level-2 windowed trend: 52% of windows reported; precision 92% (improving) / 85% (worsening); wrong-direction 3.1%.
- Claims written before these results ("regression + fusion approaches the oracle") were removed from the report generator, roadmap and README; the strategy documents received a dated results-update box.
