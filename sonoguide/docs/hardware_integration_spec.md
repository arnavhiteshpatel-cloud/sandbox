# Hardware integration specification

*SonoGuide v0.1. Device facts, prices and licence terms come from `docs/research/hardware.md` (verification tags [V]/[S]/[U] there). **Nothing is to be purchased without the founder's explicit approval.** This document specifies how hardware plugs into the existing hardware abstraction layer (HAL) and what must be verified at each step.*

## 1. Integration principles

1. **Use only documented, licensed interfaces.** No reverse-engineering of apps, no traffic interception, no circumvention of SDK access control.
2. **Owning a probe is not the same as having data access.** Before buying, confirm in writing what the SDK/research licence exposes (scan-converted vs pre-scan vs RF/IQ; IMU; frame timing) and on which OS.
3. **Provenance end-to-end.** Every metadata field and every pose sample is tagged KNOWN / ESTIMATED / UNAVAILABLE with its source (`core/types.py`).
4. **Tracking quality must exceed the task tolerance.** The TT-plane success tolerance in the simulator is 8° plane angle and 3 mm offset; a tracker used to *label* navigation data needs errors well below that (target ≤1 mm / ≤0.5° after calibration). Webcam ArUco tracking (reported median 20 mm / 4.1° for a single marker in PerkLab's evaluation, [S]) is not suitable for labels.

## 2. HAL contract (implemented)

| Capability | Interface | Status |
|---|---|---|
| Recorded video / sequences / DICOM | `VideoFileSource`, `ImageSequenceSource`, `DicomSource` | implemented, tested |
| Real-time replay of recorded data | `SimulatedLiveSource` (wall-clock, drop counting) | implemented, tested |
| Frame grabber / OS capture | `CaptureDeviceSource("capture:N")` | implemented; not tested with a physical grabber |
| Tracked image stream | `OpenIGTLinkSource("igtl://host:port")`: IMAGE (uint8/16, int16, float32) + TRANSFORM, CRC-64 check | implemented; tested against a local synthetic server, **not yet against PLUS** |
| Vendor SDK | `DeviceSDKAdapter` (`connect`, `set_imaging_parameters`, `capabilities`) | interface only; `ClariusCastAdapter` placeholder |

Message profile expected from PLUS (configurable): `IMAGE` device `Image_Reference` (pixel spacing taken from the IGTL image matrix → KNOWN), `TRANSFORM` device `ProbeToReference` (attached to subsequent frames as KNOWN pose). Temporal alignment between image and tracker streams is the responsibility of PLUS temporal calibration; SonoGuide records header timestamps and does not re-synchronise.

## 3. Integration paths

### Path A — screen capture (any scanner with a permitted video output)
Cart scanner HDMI/DVI → USB frame grabber → `capture:N`. Provides Level-1/2 feedback on live video. Depth, probe and settings are UNAVAILABLE (on-screen text OCR could later supply ESTIMATED values). UI overlays are in the image — FOV masking (`preprocess/fov.py`) uses temporal variance to exclude static overlays.

### Path B — vendor SDK on the Mac (Clarius Cast, recommended first SDK per hardware.md)
Clarius Cast API (BSD-3 per [V]) streams scan-converted and pre-scan B-mode plus IMU. Adapter to implement: `ClariusCastAdapter(DeviceSDKAdapter)` mapping image + IMU quaternion to `Frame`/`Pose` with provenance `ESTIMATED` for IMU orientation (IMU gives orientation only, with drift; no position). Verify: API/app version match requirement [V], licence terms for redistribution, frame-timestamp semantics.

### Path C — PLUS "box" + tracker (research-grade spatial ground truth)
Windows PC running PLUS (prebuilt binaries are Windows-only [V]) with a supported ultrasound device and an optical/EM tracker → OpenIGTLink → SonoGuide on the Mac. Enables pose-supervised datasets and Level-3 validation on phantoms.

Required calibrations (performed in PLUS/fCal, recorded with results):
1. Stylus pivot calibration (tracker → stylus tip).
2. Spatial calibration of the image (image → probe marker), e.g. fCal with a calibration phantom; record RMS error.
3. Temporal calibration (image ↔ tracker latency).
4. Phantom registration (phantom fiducials → reference marker) so target planes can be defined in phantom coordinates.

## 4. Configurations (summary — costs from hardware.md; verify before purchase)

| Tier | Bill of materials (indicative) | What it enables | Main risks |
|---|---|---|---|
| Low-cost (≈$1–3k) | Butterfly iQ+ (iOS SDK, gated) **or** a capture path from a borrowed scanner; IMU breakout (e.g. BNO085); DIY gelatin/agar phantoms; ArUco markers | Level-1/2 on live images; data-collection workflow; IMU-orientation experiments (no position) | SDK access/re-validation; no pose ground truth; DIY phantoms unrealistic for fetal head |
| Intermediate (≈$10–20k) | Clarius probe + research licence (quote); NDI Lyra or OptiTrack; commercial fetal training phantom (e.g. Blue Phantom 18-week ≈$9.9k [V]) | Tracked phantom acquisitions; pose-supervised training; Level-3 offline validation on a phantom | Calibration accuracy; phantom realism; PLUS driver OS limits |
| Research-grade (via collaboration) | Verasonics/us4us research systems, NDI Polaris Vega/Aurora, full-torso phantoms, simulation-centre access | RF-level studies, sensorless tracking, human-subject studies under IRB | Dependence on partner time and agreements |

## 5. Acceptance tests for any new device

1. **Stream test** — 10 min continuous capture: frames received, dropped, mean/95th-percentile inter-frame interval; timestamps monotonic.
2. **Metadata audit** — table of every `AcquisitionMetadata` field with provenance; confirm pixel spacing against a ruler phantom (error < 1%).
3. **Latency** — glass-to-result latency using a visual event (e.g. LED in phantom view) recorded by an external camera.
4. **Pose accuracy** (tracked setups) — pivot RMS, calibration RMS, repeated-pose reproducibility.
5. **Model behaviour** — run SonoGuide on device data; report OOD/abstention rates *before* any accuracy claims (device shift is expected; see `results/views/*/metrics.json` per-device results).
6. **Regression** — add a recorded clip from the device to the test fixtures (if licence/consent allow).

## 6. Data governance for hardware data

Phantom data: no consent required; store with calibration files and device/firmware versions. Any human data (even healthy volunteers) requires IRB approval first (see `docs/clinical_research_protocol.md`); never connect SonoGuide to a scanner during clinical care.
