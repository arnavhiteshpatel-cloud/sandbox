# Initial examination selection

*Phase 1 decision record — SonoGuide v0.1 (2026-11-27). Sources: `docs/research/competitive_landscape.md`, `docs/research/datasets.md`, `docs/research/regulatory.md`, `docs/research/collaborators.md`, `docs/research/hardware.md`.*

## 1. The decision

**First experimentally supported target: the fetal trans-thalamic (TT) head plane of second-trimester biometry**, with the other FETAL_PLANES_DB standard planes (abdomen, femur, thorax, maternal cervix, other) recognised as context and the trans-ventricular / trans-cerebellar planes as the "neighbouring wrong views".

**This is a data and science decision, not a market claim.** Clinical obstetric plane guidance is already served by large incumbents (GE HealthCare's SonoLyst, built partly on Intelligent Ultrasound's AI acquired in 2024; Samsung, which acquired Sonio; BrightHeart; Butterfly's gestational-age tool). SonoGuide does **not** plan to compete head-on for clinical fetal guidance. The TT plane is the testbed on which the platform, the evaluation methods and the navigation research are built and validated; the commercial wedge is discussed in `docs/commercialization_roadmap.md`.

## 2. Why the decision is driven by data

The project rule is to build only what can be validated. For view recognition, anatomical adequacy, external generalisation and device-shift analysis you need:

1. images labelled with the **view**,
2. **patient identifiers** (so splits are leakage-free),
3. **device/site diversity** (to measure generalisation),
4. an **independent external dataset**,
5. **structure-level or geometric ground truth** for at least one landmark task,
6. a **licence that permits the intended use**, ideally including commercial use.

Only the obstetric datasets satisfy all six openly:

| Need | FETAL_PLANES_DB | African fetal planes | HC18 |
|---|---|---|---|
| Licence | CC BY 4.0 | CC BY 4.0 | CC BY 4.0 |
| Size | 12,400 images, 1,792 patients | 450 images, 125 patients | 999 annotated images, 806 subjects |
| Views | 6 classes + 3 brain sub-planes (TT/TC/TV) | 4 classes | head (biometry plane) |
| Devices / sites | Voluson E6, Voluson S10, Aloka, other; 2 hospitals; operator labels | 5 countries, 5 devices | 1 centre |
| Use in SonoGuide | training, internal test, device/operator analysis | external test | segmentation + HC biometry |

The cardiac alternatives are good data but weaker fits: **CAMUS** (500 patients, A2C/A4C, segmentation and expert *image-quality* labels) and **CETUS** (3D echo) are CC BY-NC-SA 4.0, **non-commercial research only**; EchoNet datasets require a Stanford research agreement; MIMIC-IV-ECHO requires credentialed PhysioNet access. SonoGuide still uses CAMUS — strictly for research validation of the technical-quality metrics against expert quality labels — but nothing commercial can be built on it.

The dataset survey found **no open bladder, abdominal-aorta or FAST datasets**, and the openly licensed tracked (pose-labelled) data are limited (TUS-REC 2024/2025 are CC BY-NC-SA; the TUS-REC precursor set on Zenodo 7740734 is CC BY 4.0 forearm data). This means **no candidate exam has public data for validated directional guidance** — which is why Level-3/4 guidance is developed in simulation for every option.

## 3. Comparison of candidate examinations

Scores: ● strong · ◐ partial · ○ weak (judgements, justified in the notes).

| Candidate | Public data | Annotation quality | Competitors in acquisition guidance | Training difficulty | Feasibility now | Simulation resources | Collaborator fit (UIUC region) | Commercial value of a *guidance* product |
|---|---|---|---|---|---|---|---|---|
| Focused cardiac | ◐ (CAMUS, EchoNet: research-only/DUA) | ● | ○ crowded: Caption/GE, UltraSight, HeartFocus all FDA-cleared under QJU | hard | ● | ● (many cardiac simulators) | ● (POCUS teaching) | ◐ crowded |
| Lung | ◐ (POCUS sets with mixed licences) | ◐ | ◐ GE lung guidance cleared Oct 2026 (K261042) | moderate | ◐ | ◐ | ● | ◐ |
| Bladder | ○ none open | – | ◐ dedicated bladder scanners exist | easy | ○ | ◐ | ◐ | ○ |
| Abdominal aorta | ○ none open | – | ○ little | moderate | ○ | ◐ | ◐ | ◐ |
| FAST | ○ none open | – | ○ no cleared guidance found | moderate | ○ (no data) | ● (FAST phantoms common) | ● (emergency medicine / simulation centres) | ● under-served — *but needs data via collaboration* |
| MSK | ◐ small, task-specific | ◐ | ○ | moderate–hard | ◐ | ◐ | ◐ (orthopaedic research link) | ◐ |
| Vascular / DVT | ◐ (carotid sets) | ◐ | ◐ ThinkSono DVT guidance cleared (K260338) | moderate | ◐ | ◐ | ◐ | ◐ |
| Procedural / nerve block | ◐ (Kaggle nerve set: competition terms unverified) | ◐ | ◐ ScanNav Anatomy PNB (DEN220024, QRG), Nerveblox (K250818) | hard | ◐ | ◐ | ◐ | ◐ |
| **Obstetric biometry planes (chosen)** | **● CC BY 4.0, multi-device, external set** | **● expert plane labels; ellipse annotations** | ○ crowded: GE SonoLyst, Samsung/Sonio, BrightHeart | hard (3D head orientation, fetal motion) | **●** | ◐ (fetal phantoms $5–10k; ScanTrainer-type simulators) | ◐ (requires OB partners; IRB) | ○ for clinical guidance; ◐ for education/assessment |

## 4. What the choice buys and what it costs

**Buys**
- Real, reproducible models with commercially permissive data (training, internal and external test, device-shift).
- A clinically recognised, criteria-based target (ISUOG biometry planes) with **adjacent wrong views (TC, TV)** labelled — exactly the "how far from target / which way" structure navigation research needs.
- A natural simulator: the TT/TC/TV planes are related by small, well-defined rotations and translations of the imaging plane through the head.
- A clean demonstration of abstention: cardiac (CAMUS) data are a realistic out-of-scope exam.

**Costs / risks**
- The fetal datasets are **still images**: temporal features cannot be validated on real obstetric video (they are exercised on simulated sweeps, and on real cardiac cine only as out-of-scope input).
- No structure-level annotations (thalami, CSP, cerebellum) are public → structure-level adequacy criteria are honestly reported as **not assessed**.
- Obstetric human-subject work is ethically and logistically heavier (pregnant participants) — phantoms and non-OB transfer studies come first.
- Clinical commercialisation in obstetrics faces strong incumbents.

## 5. Modularity: how a second exam is added

Exam knowledge is isolated in (a) a **protocol definition** (`quality/anatomical.py`: criteria, thresholds, evidence sources), (b) **view/segmentation checkpoints**, and (c) a **simulator phantom** (`sim/phantom.py` shapes + standard planes). Ingestion, technical quality, temporal tracking, reliability/abstention, guidance levels, benchmarking and the UI are exam-agnostic. Adding FAST (the most promising under-served candidate) requires labelled FAST clips — obtainable only through a collaboration (see `docs/collaboration_proposal.md`) — plus a FAST phantom definition.

## 6. Revisit criteria

Re-open this decision if any of the following happens: (1) a collaborator can provide labelled, consented FAST/RUQ/renal clips with a licence allowing product use; (2) tracked acquisitions on a phantom for a non-OB exam become available; (3) education customers in discovery interviews prioritise a different exam; (4) obstetric phantom/human-study access proves infeasible within 6 months.
