# Ultrasound Physics for SonoGuide: A Founder's Learning Guide

*Version 1.0, 2026-11-27. Written for SonoGuide's founder, coming from biomedical research, medical imaging and AI and now learning ultrasound physics. Reference numbers in square brackets point to the list at the end. Items marked **[unverified]** could not be checked against a primary source when this guide was written.*

---

## 1. How to use this guide

Sections 2–9 teach the physics of B-mode imaging. Sections 10–14 connect it to SonoGuide's problem: recognising the fetal trans-thalamic (TT) plane, assessing acquisition adequacy, and giving guidance. Section 16 is a 12-week plan with simulator exercises. Each physics section ends with a **"Why it matters for SonoGuide"** note; read those even if you skip derivations. Remember throughout that **the simulator in `src/sonoguide/sim/` only shows the physics it models**: it is a ray-based renderer, not a wave solver (section 13 lists the gaps).

Equations are written in plain text with LaTeX-style notation, for example `Z = \rho c`.

> **Disclaimer.** This is an educational document for a research project. It is **not clinical training**. It does not qualify anyone to perform, interpret or teach diagnostic ultrasound, and nothing in it is medical advice. SonoGuide is an experimental research platform. It performs **no scanning of humans**, its outputs have not been clinically validated, and it is not a medical device. Formal sonography education, supervised scanning and accredited assessment are the only route to clinical competence. ISUOG, AIUM, BMUS and national bodies set the standards [14–16, 24–28].

---

## 2. Sound in tissue

### 2.1 Waves, frequency and wavelength

Diagnostic ultrasound uses **longitudinal mechanical waves**: small pressure fluctuations that travel by compressing and rarefying the medium. Frequency `f`, wavelength `\lambda` and propagation speed `c` are related by

```
c = f \lambda        =>   \lambda = c / f
```

At `c = 1540 m/s`:

| Frequency | Wavelength | Typical use |
|---|---|---|
| 2 MHz | 0.77 mm | deep abdominal, high-BMI patients |
| 3.5 MHz | 0.44 mm | obstetric curvilinear (SonoGuide's simulator default) |
| 5 MHz | 0.31 mm | superficial abdominal, early pregnancy |
| 10 MHz | 0.15 mm | musculoskeletal, vascular, small parts |

Resolution (section 6), speckle size (section 4) and specular-versus-diffuse behaviour (section 3) all depend on structure size relative to `\lambda`. Diagnostic pulses are short (2–3 cycles), so they are broadband around a centre frequency `f_c`; shorter pulses give better axial resolution.

### 2.2 Speed of sound and the 1540 m/s assumption

Sound travels at slightly different speeds in different soft tissues. Commonly quoted approximate values [1]:

- fat: ~1450 m/s
- water and amniotic fluid: ~1480–1540 m/s, depending on temperature and composition
- liver and muscle: ~1550–1600 m/s
- bone: ~2500–4000 m/s

Scanners assume a single **average soft-tissue speed of 1540 m/s** everywhere.

### 2.3 The range equation

A scanner measures time, not depth. For an echo returning `t` seconds after transmission:

```
d = c t / 2                         (the factor 2: the pulse travels down and back)
t_per_cm = 2 * 0.01 m / 1540 m/s ≈ 13 µs per cm of depth
```

Two consequences:

1. **Speed errors become geometry errors.** If sound travels at `c_true` but the scanner assumes `c_0 = 1540 m/s`, then `d_displayed = d_true × c_0 / c_true`. Over the portion of the path in fat (~1450 m/s), structures appear about 6% too deep. Lateral speed differences also bend beams (refraction, section 9). This is a real but small source of biometry error compared with plane-selection error.
2. **Depth limits frame rate.** Each line must wait for echoes from the maximum depth. At 13 cm one line takes about 170 µs; with 128 lines and one focal zone the ceiling is about 46 frames/s. Extra focal zones and compounding lower it further. (An echo arriving after the next pulse fires is misplaced shallow, so depth and pulse repetition frequency are coupled.)

> **Why it matters for SonoGuide.** Every pixel position is a time converted with an assumed speed, and BPD/HC inherit that assumption. The simulator has exact geometry (no speed errors), so it is optimistic about geometric fidelity.

---

## 3. Acoustic impedance, reflection and transmission

### 3.1 Impedance

**Characteristic acoustic impedance** is

```
Z = \rho c          (units: Rayl = kg m^-2 s^-1; tissue values are ~10^6 Rayl = 1 MRayl)
```

Approximate values [1]:

| Medium | Z (MRayl) |
|---|---|
| air | 0.0004 |
| fat | ~1.38 |
| water / amniotic fluid / CSF | ~1.48–1.52 |
| brain | ~1.58 |
| soft tissue (average) | ~1.63 |
| muscle | ~1.70 |
| bone (adult cortical) | ~3.7–7.8 |

The simulator's tissue table in `src/sonoguide/sim/phantom.py` (`TISSUES`) uses values of this order. The fetal skull is given a deliberately reduced impedance (3.0 MRayl) because it is under-ossified in the second trimester.

### 3.2 Reflection and transmission at normal incidence

For a plane wave hitting a flat boundary head-on, the **amplitude** and **intensity** reflection coefficients are

```
r = (Z2 - Z1) / (Z2 + Z1)
R = r^2
T = 1 - R            (intensity transmission, energy conservation)
```

An echo from deeper must cross each shallower interface twice, so the **two-way transmission factor** per interface is `(1 - r^2)^2`, which SonoGuide's renderer applies cumulatively along each line.

Worked examples:

- Brain → CSF: `r ≈ (1.51 − 1.58)/(1.51 + 1.58) ≈ −0.023`, about 33 dB below a perfect reflector: weak but visible (ventricle borders).
- Soft tissue → adult bone (Z = 7.8): `r ≈ 0.65`, `R ≈ 0.43`; with bone's high attenuation, little energy goes deeper, giving a bright surface and a shadow.
- Soft tissue → air: `r ≈ −0.9995`; essentially nothing is transmitted.

### 3.3 Specular versus diffuse reflection

- **Specular reflection** occurs at smooth boundaries large compared with `\lambda` (skull tables, falx, bladder wall). They act as mirrors: the echo is strong only when the beam is **near perpendicular**.
- **Diffuse scattering** comes from structures comparable to or smaller than `\lambda`. It goes in all directions, forms tissue texture (section 4), and is weaker and much less angle-sensitive.

### 3.4 Angle of incidence

At oblique incidence the reflected wave leaves at the mirror angle, and the transmitted wave bends according to **Snell's law**:

```
sin(\theta_1) / c_1 = sin(\theta_2) / c_2
```

Returned specular energy falls quickly away from normal incidence. SonoGuide's renderer approximates this for skull echoes with the weight

```
w(\theta) = 0.15 + 0.85 cos^2(\theta)
```

(`\theta` = angle between beam and skull normal). This reproduces **lateral skull drop-out**, where skull parallel to the beam looks faint or broken. Refraction itself is **not** modelled.

### 3.5 Why bone and air block imaging: acoustic windows

Gas (near-total reflection) and bone (reflection plus high attenuation) stop the beam, so sonographers seek **acoustic windows** that avoid them. In obstetrics, amniotic fluid (and a full bladder early in pregnancy) transmits with almost no loss; fetal limbs, spine and skull, and maternal bowel gas are obstacles.

### 3.6 Coupling gel

A thin air layer between probe and skin would reflect almost everything. **Coupling gel** displaces the air. Inside the probe, quarter-wavelength **matching layers** bridge the mismatch between the piezoelectric ceramic (~30 MRayl) and tissue [1, 3].

> **Why it matters for SonoGuide.** Boundary brightness depends on incidence angle as much as anatomy, so the same skull looks different from different poses; a faint lateral skull is normal, not poor quality. Poor probe contact (not simulated) gives dark sectors resembling shadowing, which is why `quality/technical.py` flags only *potential* shadowing.

---

## 4. Scattering and speckle

### 4.1 Rayleigh scattering

Scatterers much smaller than the wavelength (`a << \lambda`) scatter in the **Rayleigh regime**, with intensity rising roughly as `f^4` for an isolated scatterer; real tissue mixes scales, so its frequency dependence is weaker [1]. Differences in backscatter strength make the choroid plexus brighter than brain parenchyma and fluid black (anechoic).

### 4.2 Speckle formation

A resolution cell (pulse length × lateral × elevational beam width) contains many unresolved scatterers whose echoes add **coherently** as random-phase phasors: a random walk in the complex plane. With many scatterers and uniform phases the sum is circular complex Gaussian: **fully developed speckle** [4, 5].

### 4.3 Speckle statistics

For fully developed speckle, the **envelope amplitude** `A` follows a **Rayleigh distribution**:

```
p(A) = (A / \sigma^2) exp(-A^2 / (2 \sigma^2)),     A >= 0
mean(A)  = \sigma \sqrt{\pi/2}       ≈ 1.253 \sigma
std(A)   = \sigma \sqrt{2 - \pi/2}   ≈ 0.655 \sigma
SNR_A = mean/std = \sqrt{\pi / (4 - \pi)} ≈ 1.91
```

The **intensity** `I = A^2` is exponentially distributed and has `SNR_I = 1`. After log compression, the standard deviation of `10 log10(I)` for fully developed speckle is about **5.6 dB**, independent of the mean level. Wagner et al. [5] gave the classic analysis, including the point SNR of 1.91 and the dependence of speckle grain size on the system's point-spread function (PSF). Burckhardt [4] first described speckle in B-mode scans in these terms.

Two properties are especially useful:

- **Speckle grain size is set by the imaging system, not by the tissue.** Axially it is about the pulse length; laterally it is about the beam width. Grains therefore become **larger with depth**, where the beam is wider.
- **Departures from Rayleigh statistics carry information.** Few scatterers per cell (pre-Rayleigh, K-distributed: SNR < 1.91) or a coherent component (Rician: SNR > 1.91) shifts the envelope SNR, which tissue-characterisation and "speckle versus structure" detectors exploit.

### 4.4 Speckle is not "noise" to be removed blindly

Speckle is deterministic: the same probe pose on the same tissue gives the same pattern, which encodes the scatterer configuration and the system PSF. Consequences:

- Aggressive speckle-reduction filters can erase real low-contrast structure. Ultrasound-specific analysis treats speckle as informative, not as additive noise [11]. Vendors' proprietary speckle reduction also changes the statistics between devices.
- Speckle carries **motion information** (section 4.5), and its local statistics help distinguish tissue from fluid or from no signal.
- Photographic "noise" estimators over-report noise in good images. SonoGuide's `quality/technical.py` therefore measures *excess* high-frequency energy relative to the local mean, interpreted only comparatively.

### 4.5 Speckle decorrelation and motion estimation

In-plane motion mostly *translates* the speckle pattern (trackable by block matching). **Elevational motion** brings new scatterers into the slice, so the pattern **decorrelates** with displacement `\delta`, roughly following the overlap of two elevational beam profiles; for a Gaussian profile of width `s`:

```
\rho(\delta) ≈ exp(-\delta^2 / (2 s^2))       (schematic; the exact form depends on the beam and on the correlation measure)
```

Inverting a phantom-calibrated `\rho(\delta)` estimates frame spacing: the basis of **sensorless freehand 3D ultrasound** [6, 7]. Known limitations:

- the **sign** of the motion is ambiguous, because correlation is symmetric in `\delta`;
- real tissue rarely has fully developed speckle everywhere, and coherent structures bias the estimate [7];
- the calibration depends on depth, focus and probe;
- small errors **accumulate** as drift when frames are chained;
- rotation and in-plane motion contaminate the elevational estimate.

Deep-learning methods learn the relation between frame pairs or sequences and motion directly, optionally with an IMU [8]. They have the same drift problem over long sequences.

> **Why it matters for SonoGuide.** Speckle is the main texture a classifier sees, and its scale varies with depth and probe. Elevational decorrelation is the main *image-only* cue for out-of-plane motion, and its weaknesses are why Level 2 and Level 3 guidance are hard. The simulator's speckle is a complex Gaussian field anchored to the anatomy, so it decorrelates as the probe moves, but with a zero-thickness image plane the *rate* of decorrelation is not physically calibrated.

---

## 5. Attenuation

### 5.1 What attenuation is

As a pulse travels it loses energy through **absorption** (conversion to heat), **scattering** and **reflection**. Ultrasound attenuation in soft tissue is approximately **linear in frequency**:

```
A_dB = \alpha \cdot f \cdot L
```

Here `\alpha` is in dB/cm/MHz, `f` in MHz and `L` in cm. For an echo from depth `d`, the round trip is `L = 2d`. The simulator implements exactly `α[dB/cm/MHz] · f · 2 · path`.

Approximate values [1, 3]:

| Medium | \alpha (dB/cm/MHz) |
|---|---|
| water, amniotic fluid, CSF | ~0.002 (water's attenuation actually scales with f^2) |
| fat | ~0.6 |
| soft tissue (average) | ~0.5 (range ~0.3–1) |
| muscle | ~1 (anisotropic) |
| bone | ~10–20 |

### 5.2 Penetration versus resolution

Worked example: a target at 10 cm depth behind average soft tissue.

- At 3.5 MHz: `0.5 × 3.5 × 20 = 35 dB` round-trip loss.
- At 7 MHz: `0.5 × 7 × 20 = 70 dB`.

Higher frequency improves resolution but loses signal faster until echoes sink below the noise floor: the **penetration–resolution trade-off**, which is why second-trimester obstetric scanning typically uses 2–6 MHz curvilinear probes. Higher maternal BMI adds attenuating, aberrating tissue and pushes towards lower frequencies.

### 5.3 Time-gain compensation (TGC)

**Time-gain compensation** amplifies later (deeper) echoes more, via per-depth slider controls and automatic optimisation. It assumes an attenuation profile; when the real path differs, brightness is wrong:

- **Behind fluid** (amniotic fluid, bladder, cysts), attenuation is far lower than assumed, so the TGC over-amplifies. This produces **posterior acoustic enhancement**.
- **Behind bone or calcification**, attenuation is much higher than assumed. This produces **acoustic shadowing**.

In the simulator, `ImagingSettings.tgc_db_per_cm = None` selects automatic TGC, which uses the constant `TGC_AUTO = 0.25` dB/cm/MHz in `render.py`. It is lower than the soft-tissue value because the path to the fetal head is largely low-attenuation fluid. Note that the comment on the `tgc_db_per_cm` field says the automatic setting assumes 0.5 dB/cm/MHz. Reconciling that comment with the constant is a good first code-reading exercise (section 16, week 3).

> **Why it matters for SonoGuide.** Brightness is **not** an absolute tissue property: it depends on the attenuation path and on TGC and gain. Thresholds like "thalami grey level > X" do not transfer; use relative, contextual features.

---

## 6. Resolution

Resolution is the minimum separation at which two reflectors appear as two. There are three directions, and they differ by an order of magnitude [10].

### 6.1 Axial (range) resolution

```
axial resolution ≈ SPL / 2 = (n_cycles \cdot \lambda) / 2
```

SPL is the spatial pulse length. At 3.5 MHz with a 3-cycle pulse: `3 × 0.44 / 2 ≈ 0.66 mm`. Axial resolution does not change with depth (apart from the loss of high frequencies at depth, which lengthens the pulse somewhat). It is usually the best of the three.

### 6.2 Lateral resolution

Lateral resolution is set by the in-plane **beam width**. At the focus of an aperture `D` with focal distance `F`:

```
lateral beam width ≈ \lambda \cdot F / D = \lambda \cdot F#
```

Transmit focusing and **dynamic receive focusing** keep the beam narrow over a range of depths; outside it the beam widens. Lateral resolution is typically 1–3 mm for abdominal curvilinear probes and worsens with depth, and on sector images the **line density also falls with depth**. The simulator mimics this with a depth-growing lateral blur that is not tied to frequency or aperture.

### 6.3 Elevational resolution (slice thickness)

This is the **most important resolution for plane finding**, and the one most often forgotten by computer-vision practitioners. A conventional 1D array focuses in the elevational direction with a **fixed acoustic lens**, so the "slice" is a slab of tissue several millimetres thick (often 2–6 mm, varying with depth; exact values depend on the probe **[typical range; unverified for specific probes]**). Everything inside that slab contributes to the 2D image.

Consequences:

- **Partial-volume effects.** Structures thinner than the slice, or crossing it obliquely, are averaged with their surroundings. A small cyst can "fill in" with echoes. A thin bright membrane can appear in a plane that does not truly contain it.
- **Plane-identity ambiguity.** Being a few millimetres off the true TT plane may change almost nothing in the image, because the slice already integrates over a few millimetres. Being off by the same amount in a different direction may suddenly bring in the cerebellum. The "best plane" is therefore a fuzzy region in pose space, not a point.
- Matrix and 1.5D arrays can focus electronically in elevation and reduce slice thickness. Most point-of-care and many cart-based obstetric probes are still 1D in elevation.

> **Why it matters for SonoGuide.** Ground-truth labels such as "this is the TT plane" are labels on a *slab*. The simulator renders an **infinitely thin plane**: it samples anatomy exactly on the image plane and does not model elevational beam width. It therefore has **no partial-volume effects**, and it will make plane discrimination look easier than on real data. The simulator's success tolerance (`SUCCESS_ANGLE_DEG = 8.0`, `SUCCESS_DIST_MM = 3.0` in `sim/env.py`) is an engineering choice, not a clinically validated tolerance.

---

## 7. Transducers and beam geometry

| Array | Shape and steering | Footprint | Image shape | Typical use |
|---|---|---|---|---|
| **Linear** | flat; groups of elements fire sequentially, lines parallel | wide (~3–5 cm) | rectangle | superficial, vascular, MSK |
| **Curvilinear (convex)** | curved face; lines diverge radially | medium–wide | sector with curved top ("fan") | abdominal, **obstetric** |
| **Phased** | small flat face; every line electronically steered from all elements | small (~1.5–2.5 cm) | sector from a near-point apex | cardiac, intercostal |

- **Footprint** is the contact area. A small footprint fits between ribs. A large footprint gives a wider near-field view.
- **Field of view (FOV)** for curved arrays is set by the radius of curvature and the angular span. SonoGuide's simulated probe has a 45 mm radius, a 70° FOV, 130 mm depth, 128 lines and 3.5 MHz (`ProbeGeometry` in `render.py`).
- Phased arrays steer electronically. If the elements are spaced more than about `\lambda/2` apart, steering creates **grating lobes** (section 9).

**Scan conversion.** Beamforming produces data on a polar grid of (line angle, depth sample). Displays are Cartesian. **Scan conversion** interpolates the polar samples onto the pixel grid. Its effects are:

- the image outside the sector is **black**;
- near-field pixels are oversampled and far-field pixels are interpolated between widely spaced lines;
- the polar sampling pattern can leave subtle **interpolation artefacts** (radial streaks, a "Moiré" look at depth).

The simulator performs scan conversion with `cv2.remap` from a (128 lines × 300 samples) polar grid to a 160 × 160 image.

> **Why it matters for SonoGuide.** Black borders and sector shape are not anatomy, but networks use them, so a model can fail on a new probe because the borders changed (section 12).

---

## 8. The B-mode image-formation pipeline

### 8.1 From RF to pixels

1. **Transmit**: a short electrical pulse excites the elements with focusing delays.
2. **Receive and beamform**: element signals are delayed, apodised (weighted) and summed. The output is a **radio-frequency (RF) line**, an oscillating signal at about `f_c`.
3. **Demodulation and envelope detection**: the RF signal is converted to its analytic form (Hilbert transform or I/Q demodulation), and its magnitude, the **envelope** `|s(t)|`, is taken. Phase is discarded here. This is why speckle in B-mode is Rayleigh-distributed (section 4).
4. **TGC and gain**: depth-dependent and overall amplification.
5. **Log compression**: echo amplitudes span roughly 60–100 dB, and displays show about 8 bits. Compression maps `20 log10(A)` into the display range.
6. **Dynamic range**: the window of dB values mapped to black-to-white. A wide dynamic range (e.g. 70 dB) gives a soft, grey image. A narrow one (e.g. 40 dB) gives a contrasty image in which weak echoes disappear.
7. **Post-processing**: vendor-specific filtering, speckle reduction, edge enhancement, spatial compounding, grey maps.
8. **Scan conversion and display**: plus overlays (text, depth ruler, focal markers, orientation marker, calipers, measurements).

The simulator implements steps 3–6 and 8 schematically, with a fixed reference so that 0 dB corresponds to a strong specular echo. Its 60 dB default dynamic range is `ImagingSettings.dynamic_range_db`.

### 8.2 Operator controls

- **Gain** shifts all echoes; too much saturates, too little loses weak echoes.
- **Depth** sets the displayed range; deeper means lower frame rate and a smaller target. ISUOG asks for the head to be adequately magnified [14].
- **Focus** places the transmit focal zone(s); set it at the target.
- **Frequency** sets the penetration–resolution trade-off (section 5.2).
- **Tissue harmonic imaging**: nonlinear propagation generates energy at `2 f_c`. Receiving it gives a narrower beam, lower side lobes and much less near-field reverberation, because the harmonic is weak in the abdominal wall. It is common in obstetrics. **Not modelled in the simulator.**
- **Compounding** (several steering angles or frequencies) reduces speckle and angle drop-out at the cost of frame rate.

### 8.3 What exported video and DICOM do and do not contain

| Data type | Contains | Does not contain |
|---|---|---|
| **Screen capture / HDMI frame-grabber video** (SonoGuide's `live` ingest describes this as "screen video (includes UI overlays)") | scan-converted, log-compressed, post-processed 8-bit pixels; text, measurements, logos, cursor | RF data, phase, the true dB scale, settings as structured data (unless read from on-screen text), probe pose |
| **DICOM B-mode (single frame or multiframe cine)** | the same processed pixels; often burned-in overlays; metadata such as pixel spacing (Sequence of Ultrasound Regions), manufacturer, model, sometimes frequency, depth and mechanical/thermal index | RF and pre-scan-converted data, consistent settings fields across vendors, probe pose |
| **Pre-scan-converted (polar) data** (research interfaces) | envelope or log data on the native beam grid | usually still processed; vendor-dependent |
| **RF / channel data** (research platforms, some research-licensed SDKs) | the raw physics: phase, full dynamic range, per-element data | rarely available on commercial clinical scanners |

> **Why it matters for SonoGuide.** Clinical sources give **processed, scan-converted video with overlays**, on which physics-based reasoning (speckle statistics, attenuation estimation) is much weaker than on RF data. Settings metadata is optional and uncertain, which is why SonoGuide's metadata types record a **provenance** per field.

---

## 9. Artefacts

An artefact is image content that misrepresents anatomy in position, brightness or existence. Most arise from violated scanner assumptions: straight-line propagation, one echo per pulse, constant speed, uniform attenuation and a thin beam [9].

| Artefact | Cause | Appearance |
|---|---|---|
| **Acoustic shadowing** | strong reflection and/or attenuation (bone, calcification, gas) | dark band behind the object, aligned with the beam |
| **Posterior enhancement** | low attenuation (fluid) while TGC assumes tissue | bright band behind a fluid collection |
| **Reverberation** | the pulse bounces between two strong parallel reflectors, often probe face and an interface, or layers of the abdominal wall | equally spaced replicas of a strong echo at 2×, 3× ... the depth |
| **Comet tail / ring-down** | very closely spaced reverberations (small calcifications, metal) or resonance of gas bubbles | short tapering bright tail |
| **Mirror image** | a strong curved reflector (diaphragm, bladder wall) redirects the beam, so the scanner places echoes along the assumed straight path | duplicated structure on the far side of the reflector |
| **Refraction** | the beam bends at oblique boundaries with speed differences (Snell's law) | lateral displacement, duplication (e.g. "double" structures near rectus muscles), edge shadows at curved surfaces |
| **Side lobes / grating lobes** | off-axis energy from the transducer (side lobes) or from element spacing (grating lobes) | weak spurious echoes inside anechoic regions, smeared bright reflectors |
| **Anisotropy** | angle-dependent specular reflection (tendons, nerves, skull edges) | brightness changes with probe angle; lateral skull drop-out |
| **Near-field clutter** | reverberation and side lobes from the abdominal wall; acoustic noise in the first few cm | haze over shallow and fluid regions |
| **Slice-thickness (partial volume)** | finite elevational beam width (section 6.3) | echoes filling in cysts; structures appearing in planes that don't truly contain them |

### 9.1 Artefacts that matter for the TT plane

- **Near-field hemisphere obscuration.** The proximal skull reflects and attenuates strongly, and reverberation inside the skull adds clutter, so the **proximal hemisphere** is often poorly seen; assessments rely on the distal hemisphere and midline [16]. A quality assessor should not demand equally clear hemispheres.
- **Lateral skull drop-out (anisotropy)**: HC ellipse fitting must bridge the gaps.
- **Abdominal-wall reverberation**: bright near-field bands that can overlie a shallow fetal head.
- **Abdominal-wall refraction** shifts or blurs fetal structures, worse with high maternal habitus. *Not simulated.*
- **Fetal spine and limb shadows** across the head.

The simulator generates shadowing, enhancement, simple reverberation copies at 2× and 3× depth (from echoes in the top 20% of depth, not themselves shadowed: a stated heuristic), and incidence-angle drop-out. It **does not** generate refraction, mirror images, side and grating lobes, or speed-of-sound errors.

> **Why it matters for SonoGuide.** Artefacts can mimic or hide anatomy, and a classifier may learn "one dark hemisphere" as part of the TT plane. Simulator domain randomisation (`domain_shifted()` in `render.py`: gain ±8 dB, dynamic range 48–72 dB, noise, reverberation) covers only artefacts the renderer models.

---

## 10. Probe manipulation and the geometry of a 2D slice through 3D anatomy

### 10.1 Vocabulary

Terms vary between schools. SonoGuide uses the following (see `sim/probe.py`):

| Movement | Definition | Effect on the image plane |
|---|---|---|
| **Slide** | translate the probe across the skin (two directions: along the array = lateral, across it = elevational) | lateral slide shifts the anatomy sideways in the image; elevational slide moves the plane parallel to itself |
| **Rotate** | turn the probe about its own long axis (perpendicular to the skin) | the plane rotates about the beam axis (e.g. from transverse to sagittal) |
| **Tilt / fan** | angle the probe across the array, in the elevational direction | sweeps the plane through the volume like a fan; the best way to search through parallel-ish sections |
| **Rock / heel-toe** | angle the probe along the array, in the image plane | moves the anatomy within the plane; changes incidence angles; brings structures toward the centre |
| **Compress** | press into the tissue | shortens the distance to target, displaces bowel, deforms tissue; changes the image without changing orientation |

The simulator's probe has **5 degrees of freedom**: slide (x, y), rotate `\psi`, tilt `\phi`, rock `\rho`, with `R = Rz(\psi)·Rx(\phi)·Ry(\rho)`. The skin is a flat plane (z = 0). **Compression is not modelled**, and abdominal curvature is not modelled either.

### 10.2 Degrees of freedom and plane geometry

A rigid probe pose has 6 DoF; skin contact removes roughly one (it reappears as compression). An **image plane** has only **3 DoF** (normal: 2, offset: 1). The remaining freedom moves anatomy *within* the plane and changes incidence angles and beam paths, and hence artefacts.

Consequences:

1. **Many probe poses give similar images.** Any pose whose image plane coincides with the TT plane shows TT anatomy; poses differ in where the head sits, its in-plane orientation and which side shadows. SonoGuide's `target_poses()` returns **two** poses per target plane (`e = ±n`, probe turned 180°), whose images are left–right mirrors.
2. **Symmetry produces ambiguity.** The head is roughly symmetric about the midline, so an image may fit "slightly too high on the left" as well as "on the right". Without knowing which side faces the probe, "tilt toward the marker" can be wrong.
3. **Out-of-plane offset is invisible in a single frame.** 2 mm above and 2 mm below the target can look identical. Direction needs a sequence plus a motion model, or external sensing (section 11).
4. **Fetal orientation varies** (cephalic, breech, transverse; flexion; rotation), so the mapping from "the anatomy should move this way" to "the probe should move that way" depends on an unknown fetal pose. The simulator randomises head pose per subject but never moves the fetus within an episode.
5. **Maternal habitus** changes depth, attenuation, reverberation, refraction, and how far the probe can tilt before losing contact.

> **Why it matters for SonoGuide.** This is why the guidance engine has evidence levels. **L1** (visible/missing) and **L2** (improving or not) come from images. **L3** (which way to move) needs validated spatial information, which in v0.1 exists **only in simulation**; L3 abstains on recorded or live data. **L4** (closed loop) is simulation-only. SonoGuide **never gives pressure guidance**: it has no sensing for it and cannot infer it from an image.

---

## 11. Why ultrasound video is an incomplete observation of probe pose

Even a perfect image model could not recover probe pose from B-mode video alone, for several reasons:

- **No absolute reference.** The image is in the probe's frame. Two frames give at best the *relative* motion of anatomy and probe, mixing probe, maternal and fetal motion.
- **Operator settings.** Depth, zoom, gain, TGC, focus and frequency change the image without probe motion; a depth change can look like a slide.
- **Unobserved pressure.** Compression deforms tissue and changes depth without changing orientation.
- **Patient and fetal motion.** Breathing moves the abdomen by millimetres to centimetres, and the fetus can move a lot within seconds, so a "trend" may not be the operator's doing.
- **Weak elevational information** (section 4.5): direction is ambiguous and estimates drift.

### What extra sensing provides, and its limits

| Sensor | Gives | Limitations |
|---|---|---|
| **Optical tracking** (infrared markers + stereo camera) | probe pose in the room frame, sub-millimetre accuracy under good conditions | line of sight; needs probe-to-image calibration [22]; room frame ≠ anatomy frame, so maternal and fetal motion are still unobserved; cost and setup |
| **Electromagnetic (EM) tracking** | pose without line of sight | field distortion from metal and from the ultrasound probe itself; limited working volume; also needs calibration |
| **IMU** (accelerometer + gyroscope ± magnetometer) | orientation from the gyro (good short term), gravity direction (absolute tilt), heading from the magnetometer (often unreliable indoors) | **drift**: integrated gyro error grows over time; double-integrating acceleration for position is effectively unusable beyond a fraction of a second; magnetic disturbance near equipment; still no relation to fetal anatomy |
| **Sensorless image-based tracking** (speckle decorrelation, learned frame-to-frame motion) | relative motion without hardware [6–8] | direction ambiguity, accumulated drift, sensitivity to tissue type and settings, confounded by tissue motion |
| **Robot kinematics** (robotic studies) | exact probe pose and often force | not representative of handheld scanning |

Even perfect probe tracking leaves the **fetal pose** unknown, so guidance to a fetal plane still needs an anatomy-relative estimate from the images. PLUS and 3D Slicer/SlicerIGT are the standard open-source tracked-ultrasound tools [22, 23].

> **Why it matters for SonoGuide.** Directional-guidance claims must state their sensing and validation. SonoGuide's `live` ingest declares `pose: none` for screen video, so L3 abstains there.

---

## 12. Why conventional computer vision doesn't transfer directly

| Issue | What goes wrong | Better practice |
|---|---|---|
| **Speckle statistics** | the image "texture" is a multiplicative, spatially correlated, system-dependent interference pattern, not natural-image noise; ImageNet features may pick up speckle scale as a cue | expect a domain gap; vary speckle scale and resolution; evaluate across devices |
| **Depth-dependent PSF** | resolution and speckle size change with depth, so translation equivariance (the CNN's built-in assumption) is only approximate | augment depth and zoom carefully; consider position-aware models; never claim the scale invariance of natural images |
| **Sector geometry and black borders** | borders and sector shape are probe-specific; a model can recognise the device instead of the anatomy | estimate and mask the FOV (SonoGuide's `preprocess/fov.py` uses temporal variance across frames to separate live image from static UI, with a fallback for single frames, and returns a reliability flag) |
| **UI overlays and shortcut learning** | text, calipers, measurement boxes, colour bars and vendor layouts correlate with view labels (a measured HC means the image *is* a TT plane); networks learn these shortcuts [12, 13] | mask overlays, test on overlay-free frames, run counterfactual tests (paint calipers onto non-TT frames), check saliency |
| **Intensity is not absolute** | gain, TGC, dynamic range, grey maps and vendor processing change brightness and contrast | normalise per image; augment gain and dynamic range; avoid absolute thresholds |
| **Orientation conventions** | screen-left/right conventions vary between specialties (the probe marker on screen left versus right); images may be flipped; fetal orientation varies freely | treat left–right flips as plausible for symmetric views, but **do not flip where laterality matters** (e.g. situs in fetal cardiac views) |
| **Physics-respecting augmentation** | generic augmentations (colour jitter, cutout, elastic warps, additive Gaussian noise) can create images no scanner would produce | prefer augmentations with a physical counterpart: gain, dynamic range, TGC slope, resolution or PSF, shadow insertion along beam lines, speckle re-synthesis in the linear-amplitude domain |
| **Small, heterogeneous datasets** | few patients, few devices, label noise from expert disagreement | report per-device and per-site results; estimate uncertainty; use public datasets for transparency [17, 18] |
| **Patient-level splitting** | frames from the same patient or clip are near-duplicates; random frame splits leak information and inflate accuracy | split by patient (`eval/splits.py` provides `patient_split`, `check_group_leakage` and near-duplicate detection via perceptual hashes) |

A concrete self-review point: SonoGuide's current `preprocess/augment.py` applies multiplicative gamma-distributed "speckle-like" noise to the already log-compressed image. Speckle is multiplicative in the *linear amplitude* domain. After log compression it becomes approximately *additive*. Ask whether the augmentation should operate on a linearised image. This is a design question to investigate, not a known bug.

---

## 13. Physical properties that materially affect SonoGuide's guidance system

Ranked by expected impact on the TT-plane task (author's judgement, not a measured ranking).

| # | Property | Effect on images | Effect on view recognition / quality assessment / navigation | How SonoGuide handles it now | What is not handled |
|---|---|---|---|---|---|
| 1 | **Elevational slice thickness and out-of-plane geometry** | partial volume; nearby planes look similar; out-of-plane offset invisible in one frame | TT/TV/TC boundaries are fuzzy; adequacy labels are uncertain near the boundary; direction of the out-of-plane error is unobservable from images | Level 3 abstains without validated pose; simulator gives exact plane errors (ground truth used only for evaluation) | simulator has a zero-thickness slice; no partial volume; elevational decorrelation not calibrated to a beam |
| 2 | **Fetal pose variability and motion** | anatomy appears at any in-plane orientation and position; frame-to-frame changes not caused by the probe | the mapping from image to required probe motion depends on unknown fetal pose; trends can be fetal motion | random head pose per simulated subject; Level 2 trend uses a bootstrap confidence interval and can abstain | no fetal or maternal motion in simulation; no fetal pose estimate on real data |
| 3 | **Skull shadowing, reverberation and incidence-angle drop-out** | near-field hemisphere obscured; skull edges broken | quality criteria must tolerate the proximal hemisphere being obscured; segmentation of the skull is incomplete | emergent shadowing and drop-out in the renderer; shadow metric flags *potential* shadowing only | refraction, side lobes, harmonic imaging; real vendor processing |
| 4 | **Operator settings (gain, TGC, dynamic range, depth, focus, frequency)** | brightness, contrast, scale and resolution change | thresholds don't transfer; depth changes mimic probe motion | intensity augmentation (gain, gamma); `domain_shifted()` randomises gain, dynamic range, noise and reverberation in simulation | settings not reliably known on screen video; focus and frequency effects on resolution not simulated (simulator frequency affects only attenuation) |
| 5 | **Device, vendor and UI layout** | sector shape, overlays, post-processing differ | shortcut learning; cross-device failure | FOV estimation and masking; patient-level splits; leakage checks | no systematic overlay inpainting or counterfactual audit yet documented here |
| 6 | **Speckle statistics** | texture, grain size grows with depth | classifiers may key on texture scale; naive noise metrics misfire | speckle field anchored to anatomy in simulation; noise metric measures excess energy relative to local mean | vendor speckle reduction and compounding not modelled; speckle augmentation applied in the log domain (see section 12) |
| 7 | **Attenuation and maternal habitus** | depth-dependent signal loss; poor far-field quality in high-BMI patients | quality scores fall with depth for physical reasons, not acquisition errors | frequency-dependent attenuation and TGC in simulation; per-subject parameter randomisation | habitus variation beyond simple randomisation; no high-BMI-specific evaluation |
| 8 | **Depth-dependent resolution** | lateral blur grows with depth | small structures (CSP) harder to detect when the head is deep | depth-growing lateral PSF in simulation | PSF not linked to aperture, focus or frequency |
| 9 | **Probe pressure and tissue deformation** | depth and shape change; bowel displaced | unobservable cause of image change | explicitly out of scope: no pressure guidance | not modelled anywhere |
| 10 | **Speed-of-sound errors and refraction** | geometric distortion, duplication | small biometry bias; can shift structures used for plane criteria | not handled; simulator assumes exact geometry | not modelled |

Items 1–2 limit what *any* image-only system can claim about direction; items 3–6 govern generalisation across settings; items 7–10 affect fidelity and should be documented as limitations.

---

## 14. The fetal trans-thalamic (TT) plane

### 14.1 Anatomy and the three axial head planes

In the second-trimester examination, three standard axial planes of the fetal head are described [15, 16]:

- **Trans-ventricular (TV)**: slightly higher (more cranial). Shows the anterior and posterior parts of the lateral ventricles, with the atrium and choroid plexus. It is used to measure atrial width.
- **Trans-thalamic (TT)**: an axial plane at the level of the **thalami** and the **cavum septi pellucidi (CSP)**, with the **cerebellum not visible**. This is the reference plane for **BPD and HC** biometry [14].
- **Trans-cerebellar (TC)**: obtained from the TT level by angling the posterior part of the plane inferiorly, to include the **cerebellum** and **cisterna magna**.

On a TT image you expect to see a symmetric oval skull, a midline echo (falx) interrupted anteriorly by the box-like CSP, the paired thalami either side of the midline (with the third ventricle between them), and no cerebellum.

### 14.2 ISUOG criteria for head biometry

ISUOG's guideline on fetal biometry and growth (Salomon et al., *Ultrasound Obstet Gynecol* 2019;53:715–723) [14] defines the TT plane for BPD and HC. The following is a paraphrase of its quality criteria **[content paraphrased; check the exact wording and caliper conventions in the original table before using them for labelling]**:

- axial section at the level of the thalami and CSP;
- both hemispheres displayed symmetrically, i.e. the plane is not oblique;
- continuous midline echo interrupted by the CSP and thalami;
- cerebellum **not** visible;
- head adequately magnified on screen.

Caliper conventions: BPD caliper placement (outer-to-inner versus outer-to-outer) must match the reference chart used, and the HC ellipse is placed around the outer border of the skull **[convention paraphrased; verify in ref. 14]**. SonoGuide's `quality/anatomical.py::assess_tt_plane` turns criteria of this kind into an adequacy report. Its thresholds are engineering defaults, not validated clinical cut-offs.

### 14.3 Common errors

- **Oblique sections.** If the plane is tilted, hemispheres look asymmetric and the skull outline is distorted. BPD and HC can be over- or under-estimated depending on the axis of the tilt.
- **TC/TV confusion.** Too much inferior-posterior angulation brings in the cerebellum (TC). Too cranial a plane drops the thalami and shows the full ventricles (TV). Both are close in pose space (section 6.3).
- **Off-centre (too high or too low) parallel sections.** These cut the skull ellipsoid away from its widest section and underestimate size.
- **Foreshortening and head-shape effects.** The cephalic index (BPD/OFD × 100) varies, for example with dolichocephaly in breech presentation or reduced amniotic fluid. An abnormal head shape makes **BPD** a poor gestational-age estimator, while **HC** is more robust. A model that judges "a good TT plane" partly by head shape may penalise normal variation.
- **Measurement on the wrong skull border** and inconsistent caliper conventions.

### 14.4 Why TT is a reasonable first research target and why to stay modest

It is a good first target because the planes are standardised [14–16], the anatomy is compact, the neighbouring TV and TC planes give natural "near-miss" classes, public labelled data exist (FETAL_PLANES_DB [17], HC18 [18]), and prior standard-plane work such as SonoNet [19] gives baselines.

But clinical fetal plane recognition and quality checking is already a **crowded commercial area**: GE HealthCare's **SonoLyst** on Voluson (incorporating Intelligent Ultrasound's **ScanNav** technology), Samsung Medison's tools and **Sonio**, and others. See `docs/research/competitive_landscape.md` for details and sources. SonoGuide's research value is in **transparent evaluation, explicit evidence levels and abstention, and the simulation-based study of guidance**, not in claims of clinical superiority.

---

## 15. Safety basics

SonoGuide **does no human scanning**; it uses synthetic images, existing recordings or a screen feed. Safety still matters: future studies would involve qualified operators scanning people, and guidance that prolongs scans adds exposure.

### 15.1 Bioeffect mechanisms and output indices

- **Thermal effects**: absorbed acoustic energy heats tissue. The **Thermal Index** `TI = W_p / W_deg` is the ratio of the emitted acoustic power to the power estimated to raise tissue temperature by 1 °C under model assumptions. Variants:
  - **TIS** (soft tissue);
  - **TIB** (bone at the focus, relevant once fetal bone ossifies);
  - **TIC** (bone at the surface, cranial).
- **Mechanical (non-thermal) effects**: cavitation and radiation force. The **Mechanical Index** `MI = p_{r,0.3} / \sqrt{f_c}` is the derated peak rarefactional pressure in MPa divided by the square root of the centre frequency in MHz.
- Display and calculation of TI and MI on scanners are defined in IEC standards (IEC 62359, with the system safety standard IEC 60601-2-37) [31] **[standards' current editions unverified]**.
- US regulatory "Track 3" limits for diagnostic systems are commonly quoted as derated `I_SPTA.3 ≤ 720 mW/cm^2` and `MI ≤ 1.9`, as described in FDA guidance on diagnostic ultrasound 510(k)s [29] **[the existence and date (Feb 2023) of the guidance were checked; the numeric limits were not checked against the document text]**.

### 15.2 ALARA and obstetric guidance

- **ALARA** (As Low As Reasonably Achievable): use the lowest output and shortest scan time that give the diagnostic information. The AIUM's ALARA statement (reapproved 2026-08-17) recommends using the lowest power setting that gives diagnostic-quality images and keeping scanning time to what is needed [24].
- The AIUM statement on **prudent use in pregnancy** (2020) says there is insufficient justification to conclude a causal relationship between diagnostic ultrasound and adverse effects in humans. It recommends monitoring TI and MI, keeping TI as low as possible (preferably ≤ 0.7) when Doppler is used to document fetal heart rate, and it discourages non-medical "keepsake" imaging [25].
- **BMUS** safety guidelines [26] give recommended maximum obstetric scan times by displayed TI:

  | Displayed TI | Recommended maximum scan time |
  |---|---|
  | 0–0.7 | unlimited (observe ALARA) |
  | 0.7–1.0 | < 60 min |
  | 1.0–1.5 | < 30 min |
  | 1.5–2.0 | < 15 min |
  | 2.0–2.5 | < 4 min |
  | 2.5–3.0 | < 1 min |
  | > 3.0 | not recommended for obstetric scanning |

  BMUS also advises monitoring TIS up to 10 weeks after the last menstrual period and TIB thereafter (Basic Guidelines, Figure 1).
- **ISUOG** statements address Doppler use in the first trimester (11–13+6 weeks), where spectral Doppler has higher output [27], and discourage non-medical use of ultrasound [28].

> **Why it matters for SonoGuide.** Wrong or slow guidance *lengthens* exposure. Any future human study needs ethics approval, qualified operators, ALARA presets, recorded TI/MI and logged scan duration.

---

## 16. A 12-week learning curriculum

Plan 6–8 hours per week. Pass each checkpoint without notes before moving on.

### Core resources

**Textbooks**
- Szabo, *Diagnostic Ultrasound Imaging: Inside Out* [1]: rigorous, engineering-oriented. Your main physics text.
- Hedrick, Hykes and Starchman, *Ultrasound Physics and Instrumentation* [2]: clear, sonographer-oriented, good on instrumentation and artefacts.
- Kremkau, *Sonography Principles and Instruments* [3]: concise, widely used for registry-exam (SPI) preparation.

**Free resources**
- k-Wave documentation and examples (k-wave.org) [20]. Field II documentation and examples (field-ii.dk) [21]. Field II is for linear acoustic simulation of transducer fields and B-mode images.
- PLUS toolkit (plustoolkit.github.io) and SlicerIGT tutorials (slicerigt.org) for tracked ultrasound, calibration and volume reconstruction [22, 23].
- ISUOG Practice Guidelines (isuog.org): biometry [14], mid-trimester scan [15], fetal CNS [16].
- Review articles on artefacts [9] and resolution [10].
- Point-of-care ultrasound (POCUS) educational sites and video libraries for real images with explanations of artefacts and knobology. Use them for orientation and terminology only, not as a substitute for training.

### Simulator exercise starter

Run from the repository root with `PYTHONPATH=src`:

```python
import cv2
from sonoguide.sim.phantom import Phantom, make_subject
from sonoguide.sim.probe import ProbePose, target_poses, apply_action
from sonoguide.sim.env import plane_errors
from sonoguide.sim.render import Renderer, ImagingSettings, ProbeGeometry

ph = Phantom(make_subject(0))
_, _, n_w, p_w = plane_errors(ph, ProbePose(), "TT")
tt = target_poses(n_w, p_w)[0]          # a probe pose whose image plane is the TT plane
rr = Renderer(ProbeGeometry(), ImagingSettings()).render(ph, tt)
cv2.imwrite("tt_default.png", rr.image)  # rr.structures holds ground-truth labels
```

### Weekly plan

| Week | Topic | Reading | Hands-on | Checkpoint |
|---|---|---|---|---|
| 1 | Waves, speed, range equation | [1] ch. on basic acoustics; [3] intro chapters; this guide §2 | Compute wavelength and 13 µs/cm by hand; estimate the frame-rate ceiling for the simulator's geometry (130 mm, 128 lines) | Derive `d = ct/2`; explain what a 6% speed error does to a measurement |
| 2 | Impedance, reflection, Snell | [1, 2] reflection and refraction; §3 | Compute `r` for every pair of adjacent tissues in `TISSUES`; render with `speckle=False` to isolate specular echoes; identify lateral skull drop-out and relate it to `w(θ) = 0.15 + 0.85 cos²θ` | Explain why the near-field skull is bright and the lateral skull faint |
| 3 | Attenuation and TGC | [1] attenuation; §5 | Render with `ImagingSettings(tgc_db_per_cm=0.0)` at `ProbeGeometry(freq_mhz=2.0/3.5/7.0)`; plot mean brightness versus depth; then raise `TISSUES["skull"]["atten"]` in `phantom.py` and observe the shadow deepen; reconcile the `TGC_AUTO` constant with the field comment | Explain enhancement behind amniotic fluid in one paragraph with numbers |
| 4 | Speckle | [4, 5]; [1] speckle chapter | Render a region with `speckle=True`; histogram the brain-region envelope; compare its mean/std ratio with 1.91 (remember the image is log-compressed, so invert the compression first) | Derive SNR = 1.91; explain why grain size grows with depth |
| 5 | Resolution | [10]; [1] beams and focusing; §6 | Measure the apparent lateral width of a thin bright structure at two depths; note that changing `freq_mhz` in the simulator does **not** change resolution (a model limitation) | State axial, lateral and elevational resolution formulas and which matters most for plane finding |
| 6 | Transducers and image formation | [2, 3] transducers and instrumentation; §7–8 | Vary `dynamic_range_db` (40, 60, 80) and `gain_db` (−10, 0, +10); inspect the `_scan_conversion` code; write a short envelope-detection + log-compression script on a synthetic RF line (numpy + `scipy.signal.hilbert`) | Draw the RF-to-pixel pipeline from memory; list what a DICOM frame lacks |
| 7 | Artefacts | [9]; [2] artefacts chapter; §9 | Set `reverb=0` and `reverb=0.45`; locate the 2× and 3× copies; collect examples of each artefact in §9 from free image libraries and label which the simulator can and cannot produce | Classify 10 artefact images correctly; explain each with its violated assumption |
| 8 | Probe vocabulary and slice geometry | §10; ISUOG CNS guideline [16] | Use `apply_action` to step each DoF from the TT pose and save image strips; compare `target_poses(...)[0]` and `[1]` (mirror images) | Explain why a single frame cannot reveal the direction of out-of-plane error |
| 9 | Speckle decorrelation and tracking | [6–8]; §4.5, §11 | Step `slide_elevational+` (action index 2) in sub-millimetre increments with `apply_action(tt, 2, scale=δ/2)` and plot the correlation of the brain region against δ; note why it does not fall to zero (anatomy is shared); with tilt ≠ 0 a skin slide moves the plane by less than δ | Explain sign ambiguity and drift in sensorless tracking |
| 10 | Tracking hardware and calibration | [22, 23]; PLUS/SlicerIGT tutorials | Work through a SlicerIGT tutorial with sample data; write down the transform chain image → probe → tracker → reference | Draw the transform chain; list three error sources |
| 11 | CV pitfalls and evaluation | [12, 13, 17–19]; §12 | Audit SonoGuide's augmentation against §12; run a patient-level versus frame-level split comparison on a public dataset using `eval/splits.py` | Explain shortcut learning with a concrete ultrasound example |
| 12 | TT plane, safety, synthesis | [14–16, 24–28]; §13–15 | Write a one-page "limitations of the simulator" note mapping each row of the §13 table to a planned experiment | Explain the TT criteria, the L1–L4 levels and their evidence requirements, and ALARA in five minutes to a non-expert |

**Optional stretch goals:** simulate a single scan line with k-Wave or Field II and compare the speckle and PSF with the SonoGuide renderer. Read Droste et al. on probe-movement guidance in obstetric scanning [30].

---

## 17. Glossary

| Term | Meaning |
|---|---|
| Acoustic impedance (Z) | `ρc`; mismatch between media sets reflection |
| Acoustic window | path to the target free of bone and gas |
| ALARA | As Low As Reasonably Achievable (exposure principle) |
| Anechoic / hypo- / hyperechoic | no / fewer / more echoes than surroundings |
| Anisotropy | angle-dependent echo strength |
| Apodisation | weighting of array elements to reduce side lobes |
| Attenuation (α) | amplitude loss with distance, dB/cm/MHz |
| Axial / lateral / elevational | along beam / across beam in plane / perpendicular to plane |
| BPD / HC / OFD | biparietal diameter / head circumference / occipito-frontal diameter |
| Cephalic index | BPD/OFD × 100 |
| CSP | cavum septi pellucidi |
| Dynamic range | dB span mapped to the display grey scale |
| Envelope detection | extracting the RF signal's amplitude |
| Grating / side lobe | spurious off-axis beams from element spacing / aperture |
| IMU | inertial measurement unit |
| MI / TI (TIS, TIB, TIC) | mechanical / thermal index (soft tissue, bone, cranial) |
| Partial-volume effect | averaging within the slice thickness |
| PSF | point-spread function (image of a point scatterer) |
| RF data | beamformed signals before envelope detection |
| Scan conversion | polar-to-Cartesian resampling |
| Slice thickness | elevational beam width |
| Speckle | interference pattern of unresolved scatterers |
| SPL | spatial pulse length (cycles × λ) |
| TGC | time-gain compensation |
| TT / TV / TC | trans-thalamic / trans-ventricular / trans-cerebellar planes |

---

## References

Verification status: entries marked "metadata verified" had their bibliographic details (authors, title, journal, volume, pages) confirmed against Crossref by DOI or against the publisher or society web page on 2026-11-27. Some came from SonoGuide's `docs/research/academic_landscape.md`, which was verified the same day. **[unverified]** marks details not confirmed.

1. Szabo TL. *Diagnostic Ultrasound Imaging: Inside Out.* 2nd ed. Academic Press/Elsevier; 2014. **[edition/year unverified; numeric tissue values in this guide are standard textbook ranges, page numbers not checked]**
2. Hedrick WR, Hykes DL, Starchman DE. *Ultrasound Physics and Instrumentation.* 4th ed. Elsevier Mosby; 2005. **[edition/year unverified]**
3. Kremkau FW. *Sonography Principles and Instruments.* Elsevier (multiple editions; 10th ed. c. 2020). **[edition/year unverified]**
4. Burckhardt CB. Speckle in ultrasound B-mode scans. *IEEE Trans Sonics Ultrason.* 1978;25(1):1–6. doi:10.1109/T-SU.1978.30978. (metadata verified)
5. Wagner RF, Smith SW, Sandrik JM, Lopez H. Statistics of speckle in ultrasound B-scans. *IEEE Trans Sonics Ultrason.* 1983;30(3):156–163. doi:10.1109/T-SU.1983.31404. (metadata verified)
6. Tuthill TA, Krücker JF, Fowlkes JB, Carson PL. Automated three-dimensional US frame positioning computed from elevational speckle decorrelation. *Radiology.* 1998;209(2):575–582. doi:10.1148/radiology.209.2.9807593. (metadata verified)
7. Gee AH, Housden RJ, Hassenpflug P, Treece GM, Prager RW. Sensorless freehand 3D ultrasound in real tissue: speckle decorrelation without fully developed speckle. *Med Image Anal.* 2006;10(2):137–149. doi:10.1016/j.media.2005.08.001. (metadata verified)
8. Prevost R, Salehi M, Jagoda S, Kumar N, et al. 3D freehand ultrasound without external tracking using deep learning. *Med Image Anal.* 2018;48:187–202. doi:10.1016/j.media.2018.06.003. (metadata verified)
9. Feldman MK, Katyal S, Blackwood MS. US artifacts. *RadioGraphics.* 2009;29(4):1179–1189. doi:10.1148/rg.294085199. (metadata verified)
10. Ng A, Swanevelder J. Resolution in ultrasound imaging. *Contin Educ Anaesth Crit Care Pain.* 2011;11(5):186–192. doi:10.1093/bjaceaccp/mkr030. (metadata verified)
11. Noble JA, Boukerroui D. Ultrasound image segmentation: a survey. *IEEE Trans Med Imaging.* 2006;25(8):987–1010. doi:10.1109/TMI.2006.877092. (metadata verified; recommended background reading for §12)
12. Geirhos R, Jacobsen J-H, Michaelis C, Zemel R, Brendel W, Bethge M, Wichmann FA. Shortcut learning in deep neural networks. *Nat Mach Intell.* 2020;2(11):665–673. doi:10.1038/s42256-020-00257-z. (metadata verified)
13. Zech JR, Badgeley MA, Liu M, Costa AB, Titano JJ, Oermann EK. Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. *PLoS Med.* 2018;15(11):e1002683. doi:10.1371/journal.pmed.1002683. (metadata verified)
14. Salomon LJ, Alfirevic Z, Da Silva Costa F, Deter RL, Figueras F, Ghi T, et al. ISUOG Practice Guidelines: ultrasound assessment of fetal biometry and growth. *Ultrasound Obstet Gynecol.* 2019;53(6):715–723. doi:10.1002/uog.20272. PMID 31169958. (metadata verified; **the TT-plane criteria and caliper conventions in §14.2 are paraphrased and were not checked against the full text, which was not accessible**)
15. Salomon LJ, Alfirevic Z, Berghella V, Bilardo CM, Chalouhi GE, Da Silva Costa F, et al. ISUOG Practice Guidelines (updated): performance of the routine mid-trimester fetal ultrasound scan. *Ultrasound Obstet Gynecol.* 2022;59(6):840–856. doi:10.1002/uog.24888. (metadata verified)
16. Malinger G, Paladini D, Haratz KK, Monteagudo A, Pilu GL, Timor-Tritsch IE. ISUOG Practice Guidelines (updated): sonographic examination of the fetal central nervous system. Part 1: performance of screening examination and indications for targeted neurosonography. *Ultrasound Obstet Gynecol.* 2020;56(3):476–484. doi:10.1002/uog.22145. (metadata verified; the statement about the proximal hemisphere in §9.1 is general knowledge consistent with fetal CNS guidance, **exact wording unverified**)
17. Burgos-Artizzu XP, Coronado-Gutiérrez D, Valenzuela-Alcaraz B, Bonet-Carne E, Eixarch E, Crispi F, Gratacós E. Evaluation of deep convolutional neural networks for automatic classification of common maternal fetal ultrasound planes. *Sci Rep.* 2020;10:10200. doi:10.1038/s41598-020-67076-5. Dataset: doi:10.5281/zenodo.3904280. (metadata verified; **article number unverified**)
18. van den Heuvel TLA, de Bruijn D, de Korte CL, van Ginneken B. Automated measurement of fetal head circumference using 2D ultrasound images. *PLoS One.* 2018;13(8):e0200412. doi:10.1371/journal.pone.0200412. (metadata verified)
19. Baumgartner CF, Kamnitsas K, Matthew J, Fletcher TP, Smith S, Koch LM, Kainz B, Rueckert D. SonoNet: real-time detection and localisation of fetal standard scan planes in freehand ultrasound. *IEEE Trans Med Imaging.* 2017;36(11):2204–2215. doi:10.1109/TMI.2017.2712367. (metadata verified)
20. Treeby BE, Cox BT. k-Wave: MATLAB toolbox for the simulation and reconstruction of photoacoustic wave fields. *J Biomed Opt.* 2010;15(2):021314. doi:10.1117/1.3360308. https://www.k-wave.org/ (metadata verified)
21. Jensen JA. Field: a program for simulating ultrasound systems. *Med Biol Eng Comput.* 1996;34(Suppl 1). **[page numbers unverified]**; and Jensen JA, Svendsen NB. Calculation of pressure fields from arbitrarily shaped, apodized, and excited ultrasound transducers. *IEEE Trans Ultrason Ferroelectr Freq Control.* 1992;39(2):262–267. doi:10.1109/58.139123. (second item metadata verified) https://field-ii.dk/
22. Lasso A, Heffter T, Rankin A, Pinter C, Ungi T, Fichtinger G. PLUS: open-source toolkit for ultrasound-guided intervention systems. *IEEE Trans Biomed Eng.* 2014;61(10):2527–2537. doi:10.1109/TBME.2014.2322864. (metadata verified)
23. Fedorov A, Beichel R, Kalpathy-Cramer J, Finet J, et al., Kikinis R. 3D Slicer as an image computing platform for the Quantitative Imaging Network. *Magn Reson Imaging.* 2012;30(9):1323–1341. doi:10.1016/j.mri.2012.05.001. SlicerIGT: https://www.slicerigt.org/ (article metadata verified; SlicerIGT site not checked)
24. American Institute of Ultrasound in Medicine. As Low As Reasonably Achievable (ALARA) Principle. Official statement; approved 2008-03-16, reapproved 2014, 2020 and 2026-08-17. https://www.aium.org/resources/official-statements (page content verified)
25. American Institute of Ultrasound in Medicine. Prudent Use and Safety of Diagnostic Ultrasound in Pregnancy. Official statement; approved 2020-05-19. (page content verified)
26. British Medical Ultrasound Society. Guidelines for the safe use of diagnostic ultrasound equipment (2009 revision). Published in *Ultrasound.* 2010;18(2):52–59. doi:10.1258/ult.2010.100003. BMUS Basic Guidelines PDF: https://www.bmus.org/policies-statements-guidelines/safety-statements/ (metadata and the obstetric TI/scan-time figure verified from the BMUS PDF)
27. Salvesen K, Lees C, Abramowicz J, Brezinka C, ter Haar G, Maršál K. ISUOG statement on the safe use of Doppler in the 11 to 13+6-week fetal ultrasound examination. *Ultrasound Obstet Gynecol.* 2011;37(6):628. doi:10.1002/uog.9026. (metadata verified)
28. ISUOG. ISUOG statement on the non-medical use of ultrasound, 2009. *Ultrasound Obstet Gynecol.* 2009;33(5):617. doi:10.1002/uog.6389. (metadata verified)
29. U.S. Food and Drug Administration. Marketing Clearance of Diagnostic Ultrasound Systems and Transducers. Guidance for industry and FDA staff; February 2023. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-clearance-diagnostic-ultrasound-systems-and-transducers (page and date verified; **Track 3 numeric limits quoted in §15.1 not verified against the document text**)
30. Droste R, Drukker L, Papageorghiou AT, Noble JA. Automatic probe movement guidance for freehand obstetric ultrasound. MICCAI 2020, LNCS 12263:583–592. doi:10.1007/978-3-030-59716-0_56. (metadata verified)
31. IEC 62359, *Ultrasonics – Field characterization – Test methods for the determination of thermal and mechanical indices related to medical diagnostic ultrasonic fields*; IEC 60601-2-37, *Particular requirements for the basic safety and essential performance of ultrasonic medical diagnostic and monitoring equipment.* **[current editions and exact titles unverified]**
32. SonoGuide internal: `docs/research/competitive_landscape.md` (competitive and regulatory landscape for SonoLyst/ScanNav, Sonio, and others; compiled 2026-11-27).
