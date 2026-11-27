"""Ultrasound-aware augmentation and controlled degradations.

Augmentations mimic acquisition variability (gain, dynamic range/gamma, speckle,
resolution, probe angulation, image orientation). The *degradation* functions are
used for robustness experiments and for validating technical-quality metrics:
each takes a severity in [0, 1] so metric responses can be tested for monotonicity.
"""
from __future__ import annotations

import cv2
import numpy as np


def augment(img: np.ndarray, rng: np.random.Generator, out: int, hflip: bool = True) -> np.ndarray:
    """uint8 (S,S) -> float32 (out,out) in [0,1]."""
    S = img.shape[0]
    a = img.astype(np.float32) / 255.0
    # geometric: rotation, scale, translation
    ang = rng.uniform(-15, 15); sc = rng.uniform(0.9, 1.15)
    M = cv2.getRotationMatrix2D((S / 2 + rng.uniform(-6, 6), S / 2 + rng.uniform(-6, 6)), ang, sc)
    a = cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_LINEAR, borderValue=0)
    if hflip and rng.random() < 0.5:
        a = a[:, ::-1]
    # intensity: gain and gamma (dynamic-range change)
    a = np.clip(a * rng.uniform(0.75, 1.3), 0, 1) ** rng.uniform(0.7, 1.4)
    # multiplicative speckle-like noise
    if rng.random() < 0.5:
        a = a * rng.gamma(8.0, 1 / 8.0, a.shape).astype(np.float32)
    if rng.random() < 0.3:
        a = cv2.GaussianBlur(a, (0, 0), rng.uniform(0.3, 1.2))
    a = cv2.resize(np.clip(a, 0, 1), (out, out), interpolation=cv2.INTER_AREA)
    return a.astype(np.float32)


def to_input(img: np.ndarray, out: int) -> np.ndarray:
    return cv2.resize(img.astype(np.float32) / 255.0, (out, out), interpolation=cv2.INTER_AREA)


# ---- controlled degradations (severity s in [0,1]) ------------------------------------
def degrade_noise(img, s, rng):
    a = img.astype(np.float32)
    return np.clip(a + rng.normal(0, 60 * s, a.shape), 0, 255).astype(np.uint8)


def degrade_gain_low(img, s, rng=None):
    return np.clip(img.astype(np.float32) * (1 - 0.85 * s), 0, 255).astype(np.uint8)


def degrade_gain_high(img, s, rng=None):
    return np.clip(img.astype(np.float32) * (1 + 3.0 * s), 0, 255).astype(np.uint8)


def degrade_blur(img, s, rng=None):
    if s <= 0:
        return img
    return cv2.GaussianBlur(img, (0, 0), 0.1 + 4.0 * s)


def degrade_shadow(img, s, rng):
    """Synthetic acoustic shadow: a vertical band (beam-aligned) of attenuated signal below a depth."""
    a = img.astype(np.float32).copy()
    h, w = a.shape
    width = int(w * (0.08 + 0.5 * s))
    x0 = int(rng.integers(0, max(1, w - width)))
    y0 = int(h * 0.25)
    a[y0:, x0:x0 + width] *= (1 - 0.95 * min(1.0, s * 1.5))
    return a.astype(np.uint8)


def degrade_dropout(img, s, rng=None):
    """Loss of contact: progressively blank image from the bottom (poor coupling / lifted probe)."""
    a = img.copy()
    h = a.shape[0]
    a[int(h * (1 - s)):] = 0
    return a


DEGRADATIONS = {"noise": degrade_noise, "gain_low": degrade_gain_low, "gain_high": degrade_gain_high,
                "blur": degrade_blur, "shadow": degrade_shadow, "contact_loss": degrade_dropout}
