# SonoGuide

**Experimental ultrasound acquisition assessment and guidance research platform.**

> **RESEARCH USE ONLY — NOT FOR CLINICAL USE.** SonoGuide is not a medical device, has no regulatory clearance, and must not be used for patient assessment, triage, diagnosis, or live clinical guidance. All directional probe guidance exists only inside a synthetic simulator.

SonoGuide asks, for each ultrasound frame or clip: *what view is this, which required structures/criteria are met, is the image technically adequate, how stable is the acquisition, how far is it from the target, is recent probe movement helping — and when should the system refuse to answer?* It keeps those questions separate, because knowing a view is wrong does not reveal which physical movement fixes it.

First experimental target: the **fetal trans-thalamic (TT) head plane** (second-trimester biometry). It was chosen because it has openly licensed (CC BY 4.0), patient-labelled, multi-device data with an external test set — not because clinical fetal guidance is an open market (it isn't). See [`docs/exam_selection.md`](docs/exam_selection.md).

## What is in the box

| Area | What exists | Evidence level |
|---|---|---|
| Ingestion / HAL | video, DICOM (US region calibration, frame timing), image sequences, simulated-live replay with drops, frame grabber, **OpenIGTLink/PLUS client with tracked pose**; provenance (known / estimated / unavailable) on every metadata field | unit-tested |
| View recognition | MobileNetV3-small, ResNet18, from-scratch CNN, handcrafted baseline; 6 planes + TT/TC/TV sub-planes; temperature calibration; energy + Mahalanobis OOD; abstention | offline retrospective (patient-level test split, external African dataset, per-device) |
| Segmentation & landmarks | U-Net skull segmentation (HC18), ellipse fit, BPD/OFD endpoints, HC in mm, MC-dropout uncertainty | offline retrospective (held-out subjects) |
| Quality engine | technical / anatomical-adequacy / temporal / model-reliability dimensions, no hidden aggregate | controlled-degradation validation; association with CAMUS expert quality labels (research-only data) |
| Guidance | L1 feedback, L2 relative-improvement trend (abstains inside noise), L3/L4 directional & closed-loop **simulation only** | L2 validated in simulation |
| Simulator | synthetic fetal-head phantom, ray-based B-mode renderer (reflection, attenuation, shadowing, speckle, reverberation), 5-DoF probe | synthetic — not a clinical simulator |
| Navigation research | 10 policies incl. oracle bounds, hill climbing, kNN retrieval, regression with abstention, Kalman fusion, behaviour cloning, hybrid; held-out subjects; out-of-range imaging. Key finding: single-frame direction is identifiable for only 2 of 5 DoF; no image-only policy solved the task | simulation results |
| Real time | ONNX FP32/INT8, asynchronous replay with latency/drop/memory/CPU measurement | measured on the dev container only |
| Workstation UI | acquisition workspace, simulator with virtual probe, training module, datasets, experiments, failure review, sessions, hardware | — |

Results and their limitations: [`docs/results_summary.md`](docs/results_summary.md) and the PDF report in [`reports/`](reports/). Full failure analysis: [`docs/failure_analysis.md`](docs/failure_analysis.md).

## Quick start

```bash
cd sonoguide
./scripts/install.sh            # venv, package, tests (uses committed checkpoints)
source .venv/bin/activate
sonoguide serve                  # http://127.0.0.1:8765
```

Datasets (needed for demo clips, the dataset explorer and re-training; ~2.3 GB, CC BY 4.0):

```bash
./scripts/download_data.sh && python scripts/prepare_data.py && python scripts/make_demo_data.py
```

Re-run every experiment: `./scripts/reproduce_all.sh` (several hours on a CPU). Headless analysis:

```bash
sonoguide info data/demo/sim_sweep_tt.dcm
sonoguide analyze data/demo/sim_sweep_tt.mp4 --out result.json
sonoguide analyze igtl://127.0.0.1:18944          # PLUS / OpenIGTLink server
```

## Repository layout

```
src/sonoguide/   core · ingest · preprocess · views · seg · quality · guidance · sim · nav · realtime · training · eval · app · reporting
scripts/         download/prepare data · experiments · benchmarks · reports · install
configs/         experiment configurations (YAML)
results/         machine-readable results (JSON/CSV) of every reported experiment
models/          committed checkpoints (view model, segmentation, simulator ensemble)
docs/            architecture, research, protocol, roadmaps, learning guide, execution log
reports/         PDF research report + benchmark spreadsheet
tests/           pytest suite
```

## Documentation map

- Founder learning guide (ultrasound physics, CV adaptation): `docs/founder_learning_guide.md`
- Exam selection: `docs/exam_selection.md` · Architecture: `docs/architecture.md`
- Research: `docs/research/` (competitive landscape, datasets, hardware, academic landscape, regulatory, collaborators)
- Model cards: `docs/model_cards.md` · Failure analysis: `docs/failure_analysis.md`
- Hardware integration spec: `docs/hardware_integration_spec.md`
- Clinical research protocol: `docs/clinical_research_protocol.md` · Collaboration proposal: `docs/collaboration_proposal.md`
- Commercialization roadmap: `docs/commercialization_roadmap.md` · Technical roadmap: `docs/technical_roadmap.md`
- Execution log & research journal: `docs/execution_log.md`

## Data attribution

- FETAL_PLANES_DB — Burgos-Artizzu X.P. et al., *Sci Rep* 10, 10200 (2020), doi:10.1038/s41598-020-67076-5 — CC BY 4.0. Some failure-case thumbnails in `results/failures/` are derived from it.
- African fetal planes — Sendra-Balcells C. et al., *Sci Rep* 13, 2728 (2023), doi:10.1038/s41598-023-29490-3 — CC BY 4.0.
- HC18 — van den Heuvel T.L.A. et al., *PLoS ONE* 13(8): e0200412 (2018), doi:10.1371/journal.pone.0200412 — CC BY 4.0.
- CAMUS (research validation only; not redistributed) — Leclerc S. et al., *IEEE TMI* 38(9):2198–2210 (2019) — CC BY-NC-SA 4.0, non-commercial research only.
- ImageNet-pretrained weights from torchvision (used for initialisation).
