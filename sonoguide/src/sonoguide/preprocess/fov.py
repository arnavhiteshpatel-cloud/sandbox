"""Ultrasound-specific preprocessing.

Ultrasound frames exported from scanners contain a field of view (FOV) — a sector
(phased/curvilinear) or rectangle (linear) — surrounded by black background and
often UI text, rulers and calipers. Conventional CV pipelines that treat the
whole frame as image content will learn the UI layout (a known shortcut-learning
risk). These helpers estimate the FOV and normalise geometry.

All functions are deterministic and documented heuristics; FOV estimation is not
guaranteed for every device layout and returns a confidence flag.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np
from scipy import ndimage as ndi


@dataclass
class FOVEstimate:
    mask: np.ndarray            # bool (H, W)
    bbox: Tuple[int, int, int, int]  # y0, y1, x0, x1 (exclusive)
    area_fraction: float
    reliable: bool
    method: str


def estimate_fov(img: np.ndarray, frames: Optional[np.ndarray] = None, thresh: int = 6) -> FOVEstimate:
    """Estimate the imaging FOV.

    * With multiple frames: pixels whose intensity varies over time (speckle
      decorrelation) are inside the FOV; static UI overlays are excluded.
    * With a single frame: non-background pixels, morphologically closed, largest
      connected component, holes filled, convex hull.
    """
    h, w = img.shape
    if frames is not None and len(frames) >= 4:
        sd = np.std(np.asarray(frames, np.float32), axis=0)
        cand = sd > 2.0
        method = "temporal-variance"
    else:
        blur = cv2.GaussianBlur(img, (0, 0), 2.0)
        cand = blur > thresh
        method = "intensity-threshold"
    k = max(3, (min(h, w) // 60) | 1)
    cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8)) > 0
    lab, n = ndi.label(cand)
    if n == 0:
        return FOVEstimate(np.ones_like(img, bool), (0, h, 0, w), 1.0, False, method + " (none found: full frame)")
    sizes = ndi.sum(cand, lab, range(1, n + 1))
    comp = lab == (int(np.argmax(sizes)) + 1)
    comp = ndi.binary_fill_holes(comp)
    pts = cv2.findNonZero(comp.astype(np.uint8))
    hull = cv2.convexHull(pts)
    mask = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(mask, hull, 1)
    mask = mask > 0
    ys, xs = np.where(mask)
    bbox = (int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1)
    frac = float(mask.mean())
    reliable = 0.15 < frac < 0.98
    return FOVEstimate(mask, bbox, frac, reliable, method)


def crop_resize(img: np.ndarray, size: int = 160, fov: Optional[FOVEstimate] = None, keep_aspect: bool = True) -> np.ndarray:
    """Crop to FOV bbox (if given), pad to square, resize to ``size``×``size`` (uint8)."""
    if fov is not None:
        y0, y1, x0, x1 = fov.bbox
        img = img[y0:y1, x0:x1]
    h, w = img.shape
    if keep_aspect and h != w:
        s = max(h, w)
        pad = np.zeros((s, s), img.dtype)
        oy, ox = (s - h) // 2, (s - w) // 2
        pad[oy:oy + h, ox:ox + w] = img
        img = pad
    return cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)


def standardize(img: np.ndarray) -> np.ndarray:
    """Convert uint8 image to float32 in [0,1]. (Per-image z-scoring is deliberately
    *not* applied: absolute echo level carries gain information used by the
    technical-quality engine.)"""
    return img.astype(np.float32) / 255.0
