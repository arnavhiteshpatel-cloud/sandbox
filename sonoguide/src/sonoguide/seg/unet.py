"""Compact U-Net for fetal head (skull ellipse) segmentation, plus ellipse-based landmarks.

Landmarks derived from the fitted ellipse: centre, biparietal endpoints (minor axis),
occipito-frontal endpoints (major axis), head circumference (Ramanujan). These are
geometric constructions on the segmentation, NOT independently detected anatomical
landmarks, and HC18 masks delineate the outer skull ellipse (HC18 convention).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Optional, Tuple

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def _cbr(i, o):
    return nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                         nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True))


class UNet(nn.Module):
    def __init__(self, base: int = 16, dropout: float = 0.1):
        super().__init__()
        b = base
        self.e1, self.e2, self.e3, self.e4 = _cbr(1, b), _cbr(b, 2 * b), _cbr(2 * b, 4 * b), _cbr(4 * b, 8 * b)
        self.bott = _cbr(8 * b, 8 * b)
        self.drop = nn.Dropout2d(dropout)
        self.u4, self.d4 = nn.ConvTranspose2d(8 * b, 8 * b, 2, 2), _cbr(16 * b, 4 * b)
        self.u3, self.d3 = nn.ConvTranspose2d(4 * b, 4 * b, 2, 2), _cbr(8 * b, 2 * b)
        self.u2, self.d2 = nn.ConvTranspose2d(2 * b, 2 * b, 2, 2), _cbr(4 * b, b)
        self.u1, self.d1 = nn.ConvTranspose2d(b, b, 2, 2), _cbr(2 * b, b)
        self.out = nn.Conv2d(b, 1, 1)

    def forward(self, x):
        e1 = self.e1(x); e2 = self.e2(F.max_pool2d(e1, 2)); e3 = self.e3(F.max_pool2d(e2, 2)); e4 = self.e4(F.max_pool2d(e3, 2))
        bt = self.drop(self.bott(F.max_pool2d(e4, 2)))
        d4 = self.d4(torch.cat([self.u4(bt), e4], 1))
        d3 = self.d3(torch.cat([self.u3(d4), e3], 1))
        d2 = self.d2(torch.cat([self.u2(d3), e2], 1))
        d1 = self.d1(torch.cat([self.u1(d2), e1], 1))
        return self.out(d1)


@dataclass
class EllipseFit:
    cx: float
    cy: float
    major: float      # full axis lengths in pixels (of the coordinate system used)
    minor: float
    angle_deg: float
    circumference: float
    ok: bool

    def to_dict(self):
        return asdict(self)


def ramanujan(a: float, b: float) -> float:
    """Perimeter of an ellipse with semi-axes a, b."""
    h = ((a - b) / (a + b)) ** 2
    return float(np.pi * (a + b) * (1 + 3 * h / (10 + np.sqrt(4 - 3 * h))))


def fit_ellipse(mask: np.ndarray, sx: float = 1.0, sy: float = 1.0) -> EllipseFit:
    """Fit an ellipse to the largest component's contour. (sx, sy) rescale x/y to the
    original image grid before fitting (masks are often predicted at reduced, anisotropic size)."""
    m = (mask > 0).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts:
        return EllipseFit(0, 0, 0, 0, 0, 0, False)
    c = max(cnts, key=cv2.contourArea)
    if len(c) < 5:
        return EllipseFit(0, 0, 0, 0, 0, 0, False)
    pts = c[:, 0, :].astype(np.float32) * np.array([sx, sy], np.float32)
    (cx, cy), (d1, d2), ang = cv2.fitEllipse(pts)
    a, b = max(d1, d2) / 2, min(d1, d2) / 2
    if d2 > d1:
        ang = ang + 90.0
    return EllipseFit(float(cx), float(cy), 2 * a, 2 * b, float(ang % 180), ramanujan(a, b), True)


def ellipse_landmarks(e: EllipseFit) -> Dict[str, Tuple[float, float]]:
    """End-points of the major (OFD) and minor (BPD) axes, image coordinates.
    Note: clinical BPD is commonly measured outer-to-inner skull edge; this
    geometric BPD is outer-to-outer on the fitted ellipse."""
    if not e.ok:
        return {}
    t = np.deg2rad(e.angle_deg)
    # OpenCV angle: rotation of the first axis (width) from x-axis
    ux, uy = np.cos(t), np.sin(t)
    vx, vy = -uy, ux
    a, b = e.major / 2, e.minor / 2
    return {"center": (e.cx, e.cy),
            "ofd_1": (e.cx + a * ux, e.cy + a * uy), "ofd_2": (e.cx - a * ux, e.cy - a * uy),
            "bpd_1": (e.cx + b * vx, e.cy + b * vy), "bpd_2": (e.cx - b * vx, e.cy - b * vy)}


class HeadSegmenter:
    """Inference wrapper (Monte-Carlo dropout optional for uncertainty)."""

    def __init__(self, ckpt_path: str):
        ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        self.model = UNet(ck.get("base", 16))
        self.model.load_state_dict(ck["state_dict"])
        self.model.eval()
        self.W, self.H = ck["W"], ck["H"]
        self.meta = {k: v for k, v in ck.items() if k != "state_dict"}

    @torch.no_grad()
    def predict(self, img: np.ndarray, mc_samples: int = 0, spacing_mm=None) -> Dict:
        """spacing_mm: optional (row_mm, col_mm). If given, the ellipse is also fitted in
        millimetre space (handles anisotropic pixels) and returned as ``ellipse_mm``."""
        h0, w0 = img.shape
        x = torch.from_numpy(cv2.resize(img, (self.W, self.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0)[None, None]
        p = torch.sigmoid(self.model(x))[0, 0].numpy()
        unc = None
        if mc_samples:
            for m in self.model.modules():
                if isinstance(m, nn.Dropout2d):
                    m.train()
            ps = np.stack([torch.sigmoid(self.model(x))[0, 0].numpy() for _ in range(mc_samples)])
            self.model.eval()
            unc = float(ps.std(0)[p > 0.5].mean()) if (p > 0.5).any() else None
        mask_small = p > 0.5
        e = fit_ellipse(mask_small, w0 / self.W, h0 / self.H)
        e_mm = fit_ellipse(mask_small, w0 / self.W * spacing_mm[1], h0 / self.H * spacing_mm[0]) if spacing_mm else None
        prob_full = cv2.resize(p, (w0, h0), interpolation=cv2.INTER_LINEAR)
        return {"prob": prob_full, "mask": prob_full > 0.5, "ellipse": e, "ellipse_mm": e_mm, "mc_uncertainty": unc,
                "mean_confidence": float(np.mean(np.maximum(p, 1 - p)))}
