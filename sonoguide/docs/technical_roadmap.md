# Prioritised technical development roadmap

*Ordered by (expected information gain × feasibility) ÷ cost. "Kill/continue" gates are explicit. Status as of v0.1 (2026-11-27).*

## P0 — next 4–6 weeks (no hardware required)

| # | Work item | Why | Exit criterion |
|---|---|---|---|
| 1 | **Expert calibration of quality thresholds.** Have ≥2 sonographers rate a stratified sample (≈300 frames) of FETAL_PLANES_DB TT/TC/TV images on ISUOG criteria; fit thresholds; measure inter-rater agreement. | Technical/anatomical flags currently use engineering defaults. | Thresholds with documented agreement (κ/ICC) and calibration curves. |
| 2 | **Structure-level annotations for the TT plane** (thalami, CSP, cerebellum, falx) on ~500 images via a collaborator or annotated by the founder under expert review. Train a small detector. | Converts NOT_ASSESSED criteria into assessed ones; the core of defensible "anatomical adequacy". | Per-structure AP/Dice with CIs on held-out patients. |
| 2b | **Identifiability-first navigation research**: (i) ranking-trained near-target quality regressor on adjacent poses; (ii) explicit fetal-orientation estimation as a symmetry-breaking prior; (iii) re-measure per-DoF sign accuracy before any policy work. | v0.1 found elevational/rotation/tilt direction at chance from single frames; all image-only policies failed. | Per-DoF sign accuracy > 0.8 on held-out subjects, then navigation success with CIs. |
| 3 | **Improve TT/TC/TV sub-plane discrimination** (currently the weakest real-data component; ResNet18 already improves it 0.797→0.839, suggesting capacity limits): higher input resolution for brain crops, cascade (head crop from segmentation → sub-plane classifier), class-balanced sampling. | Sub-plane errors drive anatomical-adequacy errors. | Balanced accuracy improvement with non-overlapping CIs vs v0.1. |
| 4 | **Simulator realism v2**: curved abdominal surface, probe-pressure deformation of the abdominal wall, fetal head motion, side-lobe/haze model, and a learned image-translation layer (synthetic → real appearance) evaluated with held-out real images. | Shrink the sim→real gap before phantom work; test whether sim-trained policies survive realism changes. | Navigation results reported across ≥3 realism settings. |
| 5 | **Open benchmark release**: package the simulator, task definitions, metrics and baselines as a pip-installable benchmark with a leaderboard format. | Publishable contribution and community credibility independent of commercial outcome. | Public repo + preprint draft. |

## P1 — 2–4 months (low-cost hardware / collaboration)

| # | Work item | Dependencies | Exit criterion |
|---|---|---|---|
| 6 | Live screen-capture path tested with a borrowed scanner (frame grabber) on a phantom | collaborator scanner, approval to purchase a grabber | Acceptance tests 1–3 in `hardware_integration_spec.md` pass |
| 7 | PLUS + tracker on a phantom: tracked sweeps through a fetal phantom head, calibration reports | collaboration (tracker) or intermediate kit (approval) | ≥20 tracked sweeps with calibration RMS documented |
| 8 | **Real-data Level-3 test**: replay tracked phantom sweeps; evaluate whether regression/Kalman policies trained in simulation (with domain adaptation) predict the correction direction better than chance and better than hill climbing | 7 | Direction accuracy with CIs; *if not better than chance → continue Level-1/2 product, keep L3 as research* |
| 9 | Core ML export and on-device measurement on an iPhone/iPad and the Mac's Neural Engine; fix INT8 (rejected in v0.1: accuracy collapse) via QAT or partial quantisation; reduce head-frame latency (91 ms median on a 4-vCPU CPU) | Apple hardware | Measured latency/energy reported per device |
| 10 | Vendor adapter (Clarius Cast) if licence terms acceptable | purchase approval | Stream + metadata audit passes |

## P2 — 4–12 months

11. Second exam via collaboration data (FAST or renal/RUQ are the strongest under-served candidates): protocol definition, view/structure models, phantom definition.
12. Education pilot in a simulation centre (IRB-approved where needed): instructor dashboard, cohort analytics, rater-agreement tooling.
13. Sensorless relative-motion estimation from speckle decorrelation + IMU fusion (research track; compare with TUS-REC methods on licensed data).
14. Quality-management foundations if a regulated path is pursued: requirements traceability, IEC 62304-style lifecycle, risk file (ISO 14971), usability engineering (IEC 62366) — only after product-market evidence.

## Explicit non-goals for now

- No live clinical use; no diagnostic outputs; no pressure guidance.
- No reinforcement learning yet: the simulation results show the bottleneck is *identifiability* of out-of-plane direction from single frames (chance-level for 3 of 5 DoF), not policy optimisation. RL over an uninformative observation cannot fix that; first add information (orientation prior, IMU/tracking, precise near-target scoring), then revisit RL.
- No large foundation-model training (compute and licensed-data constraints); evaluate existing ultrasound foundation models as feature extractors only where licences permit.

## Gates

- **Gate A (after P0-1/2):** do expert-calibrated adequacy scores agree with experts at least as well as experts agree with each other? If not, the "objective assessment" value proposition is unproven.
- **Gate B (after P1-8):** does any image-based policy give better-than-chance directional advice on real (phantom) data? If not, Level-3 stays a research topic and product work focuses on Level-1/2 assessment.
