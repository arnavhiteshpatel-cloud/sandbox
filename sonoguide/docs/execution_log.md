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
