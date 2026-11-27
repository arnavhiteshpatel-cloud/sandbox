# SonoGuide technical architecture (v0.1)

## 1. Pipeline

```
 Acquisition source ──► Frame (+ metadata with provenance, optional pose)
   │  recorded: video · DICOM · image sequence · dataset
   │  simulation: synthetic phantom + ray-based renderer (known pose)
   │  live: frame grabber (OpenCV) · OpenIGTLink/PLUS (image + tracker pose) · [vendor SDK adapters: planned]
   ▼
 Preprocessing ── FOV/sector estimation (temporal variance or intensity hull) · masking · crop · resize
   ▼
 Perception
   ├─ View recognition (MobileNetV3-small multi-head: 6 planes + TT/TC/TV sub-plane; temperature-scaled)
   ├─ Reliability: energy + Mahalanobis OOD scores (thresholds from validation), confidence floor, unsupported-input checks
   └─ Head segmentation (U-Net, HC18) → ellipse fit → landmarks (BPD/OFD endpoints) → HC/BPD/OFD in mm (only if pixel spacing KNOWN)
   ▼
 Quality engine (four separate dimensions, no hidden aggregate)
   ├─ Technical: echo fill, gain proxy, saturation, contrast, sharpness, speckle-aware noise, penetration, potential shadowing, motion
   ├─ Anatomical adequacy: protocol criteria → PASS / FAIL / UNCERTAIN / NOT_ASSESSED with evidence
   ├─ Temporal: log-odds EMA smoothing, hysteresis, persistence, flicker, run durations
   └─ Model reliability: calibrated confidence, OOD flags, abstention reasons
   ▼
 Guidance engine
   L1 feedback (always, unless abstaining) · L2 relative trend (bootstrap CI; abstains when change is within noise)
   L3 directional / L4 closed loop — only when the mode provides validated spatial information (v0.1: simulation only)
   ▼
 Outputs: research UI · JSON/CSV export · PDF session report · failure log · benchmark results
```

## 2. Package map (`src/sonoguide/`)

| Module | Responsibility | Key types |
|---|---|---|
| `core/types.py` | `MetaField` (value + provenance KNOWN/ESTIMATED/UNAVAILABLE + source + unit), `AcquisitionMetadata`, `Frame`, `Pose`, `AcquisitionMode` | |
| `ingest/` | `AcquisitionSource` ABC; `VideoFileSource`, `ImageSequenceSource`, `DicomSource` (US region calibration, FrameTime/FrameTimeVector), `SimulatedLiveSource` (wall-clock replay with drops), `CaptureDeviceSource`, `OpenIGTLinkSource` (IMAGE+TRANSFORM, CRC-64), `DeviceSDKAdapter` interface; `open_source(uri)` | |
| `preprocess/` | FOV estimation, crop/resize, ultrasound-aware augmentation and controlled degradations | |
| `views/` | models (SmallCNN, MobileNetV3-small, ResNet18, EfficientNet-B0 adapters), training with patient-level splits, calibration, OOD stats, `ViewRecognizer` (PyTorch or ONNX Runtime) | |
| `seg/` | U-Net, training/eval on HC18, ellipse fitting, landmarks, MC-dropout uncertainty | |
| `quality/` | technical, anatomical (protocol), temporal, trend | |
| `guidance/` | evidence-levelled guidance with explicit abstention | |
| `pipeline.py` | `AnalysisEngine`: stateful per-session analysis; JSON-serialisable output with model versions and timings | |
| `sim/` | synthetic phantom, probe model (5-DoF), renderer, navigation environment with ground truth | |
| `nav/` | simulator data generation, SimNet ensemble, 9 policies, benchmark harness | |
| `realtime/` | ONNX export, INT8 static quantisation, asynchronous replay pipeline with latency/memory/CPU measurement, Core ML export stub (untested) | |
| `training/` | exercises, attempt logging, objective scoring, progress, instructor notes | |
| `eval/` | metrics with bootstrap CIs (patient-level), ECE/Brier, risk–coverage, OOD AUROC, Dice/IoU/HD95, leakage checks | |
| `app/` | FastAPI backend + dependency-free web front-end | |
| `reporting/` | PDF session report, research report, benchmark spreadsheet | |

## 3. Hardware abstraction layer

All inputs implement `AcquisitionSource`:

```python
class AcquisitionSource:
    mode: AcquisitionMode            # RECORDED | SIMULATION | LIVE
    metadata: AcquisitionMetadata    # every field carries provenance
    def open(self) -> "AcquisitionSource"
    def frames(self) -> Iterator[Frame]   # Frame.timestamp_s is a MetaField; Frame.pose is Optional[Pose]
    def close(self) -> None
```

Device integrations additionally implement `DeviceSDKAdapter` (`connect`, `set_imaging_parameters`) and declare `capabilities` (image level, pose, raw data) **before** connection, so the UI can show what an integration can and cannot provide. Rules:

1. A value is KNOWN only if a device/file/stream reported it. Values derived by SonoGuide are ESTIMATED. Missing values are UNAVAILABLE with a reason.
2. A `Pose` must name its source (e.g. "OpenIGTLink TRANSFORM 'ProbeToReference'"). Image-derived pose is ESTIMATED and is never used to issue Level-3 guidance in recorded/live mode in v0.1.
3. No proprietary SDK is bundled or circumvented. The PLUS Toolkit + OpenIGTLink route is the vendor-neutral path for tracked live data (see `docs/hardware_integration_spec.md`).

## 4. Safety architecture (research-use controls)

- Persistent "NOT FOR CLINICAL USE" banner and per-output notice; mode badge (RECORDED / SIMULATION / LIVE).
- Abstention reasons are surfaced, logged (`sessions/failure_log.jsonl`) and drawn on the image.
- Level-3 directional guidance is architecturally gated on `AcquisitionMode.SIMULATION` (`guidance/engine.py::level3`), and covered by a unit test.
- Physical measurements are produced only when pixel spacing is KNOWN and are labelled research estimates.
- Every analysis output records software version and model version; checkpoints store a SHA-256 in their metrics files.
- Server binds to localhost; session sources are restricted to the project directories.

## 5. Performance design

- Single-slot "latest frame" buffer: when analysis is slower than acquisition, stale frames are dropped (counted), bounding latency.
- Light models (MobileNetV3-small, 128 px) and ONNX Runtime with optional INT8.
- Segmentation runs only when the view model indicates a head view.
- Measurements: `scripts/run_realtime_benchmark.py` → `results/realtime/benchmark.json` (measured on the development container; Apple-Silicon/mobile numbers must be measured there).

## 6. Extending to a new exam

1. Add a protocol (criteria + thresholds + evidence sources) beside `assess_tt_plane`.
2. Train a view checkpoint on licensed, patient-labelled data with the existing training/evaluation code.
3. (Optional) add structure segmentation and a phantom definition with the exam's standard planes for simulation.
4. Add the exam's evaluation configuration; the benchmark, reliability and UI layers are reused unchanged.
