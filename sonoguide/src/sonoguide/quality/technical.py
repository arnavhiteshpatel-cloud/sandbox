"""Technical image-quality metrics (pixel-level; independent of anatomy).

Each metric is a documented, deterministic heuristic computed inside the FOV mask.
Thresholds used to produce flags are ENGINEERING DEFAULTS, not clinically
validated cut-offs; they are exposed in ``THRESHOLDS`` so studies can calibrate
them against expert ratings. Validation performed so far: monotonic response to
controlled degradations (results/quality/degradation_validation.json) and, where
available, association with expert quality labels (see docs/failure_analysis.md).

Ultrasound-specific notes
* Speckle is signal, not noise: generic 'noise' estimators over-report noise in
  speckle-rich images. The noise metric here therefore measures *excess* high-
  frequency energy relative to the local mean, and is interpreted comparatively.
* Dark regions can be anatomy (fluid is anechoic) or artefact (shadowing,
  poor contact). The shadow metric flags *potential* shadowing only.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional

import cv2
import numpy as np

THRESHOLDS = {
    "echo_fill_min": 0.35,          # fraction of FOV above the visibility floor
    "visibility_floor": 18,         # grey level considered 'signal present'
    "median_low": 25, "median_high": 170,
    "saturation_max": 0.06,
    "contrast_min": 0.25,
    "sharpness_min": 0.0025,
    "noise_max": 0.30,
    "penetration_min": 0.6,
    "shadow_max": 0.25,
    "motion_max": 0.12,
}


@dataclass
class TechnicalQuality:
    echo_fill: float          # fraction of FOV pixels with signal above floor
    median_level: float       # median grey level in FOV (gain proxy)
    saturation: float         # fraction of FOV pixels ≥ 250
    contrast: float           # (p95 − p5)/255 within FOV
    sharpness: float          # normalised Laplacian energy (resolution/focus proxy)
    noise: float              # excess high-frequency residual relative to local mean
    penetration: float        # fraction of FOV depth with meaningful mean echo
    shadow_fraction: float    # fraction of FOV width with beam-aligned deep signal loss
    motion: Optional[float] = None  # mean |Δ| to previous frame / 255 (None for single images)
    flags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


def _noise_residual(a: np.ndarray, mask: np.ndarray) -> float:
    """Immerkær-style Laplacian-difference residual normalised by local mean."""
    k = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], np.float32)
    r = np.abs(cv2.filter2D(a, -1, k))
    m = cv2.blur(a, (7, 7)) + 8.0
    v = (r / m)[mask]
    return float(np.median(v) / 6.0) if v.size else 0.0


def shadow_fraction(a: np.ndarray, mask: np.ndarray) -> float:
    """Fraction of FOV columns where the deep 50% of the FOV is near-empty while the
    shallow part has signal (beam-aligned loss below a reflector). Columns
    approximate beam lines; adequate for linear and mildly diverging sectors."""
    h, w = a.shape
    rows = np.where(mask.any(1))[0]
    if rows.size < 10:
        return 0.0
    y0, y1 = rows[0], rows[-1]
    mid = y0 + (y1 - y0) // 2
    cols = np.where(mask[mid])[0]
    if cols.size < 10:
        return 0.0
    med = np.median(a[mask]) + 1e-3
    def colmean(y_a, y_b):
        m = mask[y_a:y_b][:, cols]; v = a[y_a:y_b][:, cols] * m; n = m.sum(0)
        return np.where(n > 0, v.sum(0) / np.maximum(n, 1), 0.0)
    shallow, deep = colmean(y0, mid), colmean(mid, y1)
    s = (deep < 0.25 * med) & (shallow > 0.5 * med)
    # require contiguity ≥ 3% of width
    run, best_runs = 0, 0
    total = 0
    for v in s:
        if v:
            run += 1
        else:
            if run >= max(2, int(0.03 * cols.size)):
                total += run
            run = 0
    if run >= max(2, int(0.03 * cols.size)):
        total += run
    return float(total / cols.size)


WORK_SIZE = 256   # metrics are computed at a standard working resolution (long side), for speed and cross-device comparability


def _to_work(x: np.ndarray, interp) -> np.ndarray:
    h, w = x.shape
    sc = WORK_SIZE / max(h, w)
    if sc >= 1.0:
        return x
    return cv2.resize(x, (max(1, int(round(w * sc))), max(1, int(round(h * sc)))), interpolation=interp)


def technical_quality(img: np.ndarray, fov_mask: Optional[np.ndarray] = None, prev: Optional[np.ndarray] = None) -> TechnicalQuality:
    img = _to_work(img, cv2.INTER_AREA)
    if fov_mask is not None:
        fov_mask = _to_work(fov_mask.astype(np.uint8), cv2.INTER_NEAREST) > 0
    if prev is not None:
        prev = _to_work(prev, cv2.INTER_AREA)
    a = img.astype(np.float32)
    mask = fov_mask if fov_mask is not None else (cv2.GaussianBlur(img, (0, 0), 2) > 4)
    if mask.sum() < 50:
        mask = np.ones_like(img, bool)
    v = a[mask]
    th = THRESHOLDS
    fill = float((v > th["visibility_floor"]).mean())
    med = float(np.median(v))
    sat = float((v >= 250).mean())
    p5, p95 = np.percentile(v, [5, 95])
    contrast = float((p95 - p5) / 255.0)
    lap = cv2.Laplacian(cv2.GaussianBlur(a, (0, 0), 0.8), cv2.CV_32F)
    sharp = float(np.mean((lap[mask] / 255.0) ** 2))
    noise = _noise_residual(a, mask)
    rows = np.where(mask.any(1))[0]
    cnt = mask.sum(1)
    rm = ((a * mask).sum(1)[rows] / cnt[rows])
    good = rm > max(th["visibility_floor"], 0.15 * (np.percentile(rm, 90) if rm.size else 0))
    penetration = float((np.where(good)[0].max() + 1) / len(rows)) if good.any() else 0.0
    shadow = shadow_fraction(a, mask)
    motion = None
    if prev is not None and prev.shape == img.shape:
        motion = float(np.mean(np.abs(a - prev.astype(np.float32))[mask]) / 255.0)
    tq = TechnicalQuality(fill, med, sat, contrast, sharp, noise, penetration, shadow, motion)
    f = tq.flags
    if fill < th["echo_fill_min"]:
        f.append("low_signal_fill")
    if med < th["median_low"]:
        f.append("possible_undergain")
    if med > th["median_high"] or sat > th["saturation_max"]:
        f.append("possible_overgain_or_saturation")
    if contrast < th["contrast_min"]:
        f.append("low_contrast")
    if sharp < th["sharpness_min"]:
        f.append("low_sharpness")
    if noise > th["noise_max"]:
        f.append("high_noise")
    if penetration < th["penetration_min"]:
        f.append("limited_penetration")
    if shadow > th["shadow_max"]:
        f.append("potential_shadowing")
    if motion is not None and motion > th["motion_max"]:
        f.append("motion_instability")
    return tq


METRIC_DOCS = {
    "echo_fill": "Fraction of FOV pixels above a visibility floor. Low values: poor contact, very low gain, or mostly anechoic content.",
    "median_level": "Median grey level in FOV; a proxy for overall gain (device- and preset-dependent).",
    "saturation": "Fraction of FOV pixels at ≥250; high values suggest over-gain or compressed dynamic range.",
    "contrast": "Spread between 5th and 95th percentile grey levels (0–1).",
    "sharpness": "Mean squared Laplacian after light smoothing — focus/resolution proxy; also lowered by blur and depth.",
    "noise": "Excess high-frequency residual relative to local brightness; comparative, speckle-aware heuristic.",
    "penetration": "Fraction of FOV depth before row-mean echo falls below floor — attenuation/penetration proxy.",
    "shadow_fraction": "Fraction of FOV width with deep signal loss beneath echogenic shallow signal (potential acoustic shadow).",
    "motion": "Mean absolute frame difference (/255) to the previous frame — probe/subject motion proxy (sequences only).",
}
