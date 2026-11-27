"""End-to-end per-frame analysis: ingestion → preprocessing → view recognition →
segmentation/landmarks → technical / anatomical / temporal / reliability quality →
guidance. Every output is JSON-serialisable and carries model versions.
"""
from __future__ import annotations

import json
import os
import time
from collections import deque
from typing import Dict, List, Optional

import numpy as np

from . import RESEARCH_USE_NOTICE, __version__
from .core.types import AcquisitionMode, Frame
from .guidance.engine import build_guidance
from .preprocess.fov import estimate_fov
from .quality.anatomical import assess_tt_plane
from .quality.technical import technical_quality
from .quality.temporal import TemporalTracker, relative_trend

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_VIEW_MODEL = os.path.join(ROOT, "models", "views_mobilenet_v3s.pt")
DEFAULT_SEG_MODEL = os.path.join(ROOT, "models", "seg_hc18_unet.pt")


def input_validity(img: np.ndarray, fov=None) -> Dict:
    """Acquisition-geometry gate: does this look like an exported ultrasound frame?
    Rejects frames without a plausible FOV-inside-dark-canvas layout, blank frames and
    tiny inputs. Complements (does not replace) classifier-based OOD scores."""
    reasons = []
    if min(img.shape) < 64:
        reasons.append("image too small")
    f = fov if fov is not None else estimate_fov(img)
    if not f.reliable:
        reasons.append(f"no ultrasound field-of-view layout detected (FOV fraction {f.area_fraction:.2f})")
    inside = img[f.mask] if f.mask.any() else img.ravel()
    if inside.size and float((inside > 18).mean()) < 0.05:
        reasons.append("no echo signal inside field of view")
    return {"valid": not reasons, "reasons": reasons, "fov_fraction": f.area_fraction}


class AnalysisEngine:
    """Stateful per-session analyser (temporal state persists across frames)."""

    def __init__(self, view_ckpt: Optional[str] = DEFAULT_VIEW_MODEL, seg_ckpt: Optional[str] = DEFAULT_SEG_MODEL,
                 mode: AcquisitionMode = AcquisitionMode.RECORDED, backend: str = "torch", failure_log: Optional[str] = None):
        from .views.inference import ViewRecognizer
        from .seg.unet import HeadSegmenter
        self.view = None
        self.seg = None
        if view_ckpt and os.path.exists(view_ckpt):
            rel = view_ckpt.replace(".pt", ".reliability.json")
            self.view = ViewRecognizer(view_ckpt, rel, backend=backend)
        if seg_ckpt and os.path.exists(seg_ckpt):
            self.seg = HeadSegmenter(seg_ckpt)
        self.mode = mode
        self.tracker = TemporalTracker()
        self.scores: deque = deque(maxlen=64)
        self.prev_img: Optional[np.ndarray] = None
        self.fov = None
        self.fov_frames: List[np.ndarray] = []
        self.failure_log = failure_log

    def reset(self):
        self.tracker.reset(); self.scores.clear(); self.prev_img = None; self.fov = None; self.fov_frames = []

    def _fov(self, img):
        """FOV estimation. Temporal-variance estimation is used only for a genuine cine (8
        consecutive same-shape frames that resemble each other); otherwise (still-image folders,
        shape changes) the FOV is estimated per frame from intensity."""
        if self.fov_frames and self.fov_frames[-1].shape != img.shape:
            self.fov_frames, self.fov = [], None
        if self.fov is not None and self.fov.method.startswith("temporal"):
            return self.fov
        self.fov_frames = (self.fov_frames + [img])[-8:]
        if len(self.fov_frames) == 8:
            diffs = [np.mean(np.abs(a.astype(np.int16) - b.astype(np.int16))) for a, b in zip(self.fov_frames[:-1], self.fov_frames[1:])]
            if max(diffs) < 25:
                self.fov = estimate_fov(img, np.stack(self.fov_frames))
                return self.fov
        self.fov = estimate_fov(img)
        return self.fov

    def process(self, frame: Frame, pixel_spacing_mm=None, policy_output: Optional[Dict] = None) -> Dict:
        """pixel_spacing_mm: (row_mm, col_mm) tuple, a scalar (isotropic) or None (unknown)."""
        if pixel_spacing_mm is not None and not isinstance(pixel_spacing_mm, (tuple, list)):
            pixel_spacing_mm = (float(pixel_spacing_mm), float(pixel_spacing_mm))
        t0 = time.perf_counter()
        img = frame.image
        fov = self._fov(img)
        timings = {}
        tq = technical_quality(img, fov.mask, self.prev_img)
        timings["technical_ms"] = (time.perf_counter() - t0) * 1000
        out: Dict = {"frame_index": frame.index, "timestamp": frame.timestamp_s.to_dict(), "mode": self.mode.value,
                     "notice": RESEARCH_USE_NOTICE, "software_version": __version__,
                     "fov": {"area_fraction": fov.area_fraction, "reliable": fov.reliable, "method": fov.method},
                     "technical": tq.to_dict()}
        reasons: List[str] = []
        iv = input_validity(img, fov if fov.method.startswith("intensity") else None)
        out["input_validity"] = iv
        # Decision rule chosen from results/views/abstention_rules_raw_inputs.json: blank/tiny inputs are
        # hard rejects; a missing FOV layout (tightly cropped exports also lack it) only causes abstention
        # when the view model is not highly confident (< 0.9).
        hard = [r for r in iv["reasons"] if not r.startswith("no ultrasound field-of-view")]
        soft = [r for r in iv["reasons"] if r.startswith("no ultrasound field-of-view")]
        unsupported = bool(hard)
        if unsupported:
            reasons += ["unsupported input: " + r for r in hard]
        vp = None
        if self.view is not None and not unsupported:
            t1 = time.perf_counter()
            vp = self.view.predict(img, fov=fov)
            timings["view_ms"] = (time.perf_counter() - t1) * 1000
            out["view"] = vp.to_dict()
            reasons += vp.abstain_reasons
            if soft and vp.top_prob < 0.9:
                reasons += ["input may not be an ultrasound frame: " + r for r in soft]
        seg = None
        if self.seg is not None and vp is not None and vp.plane_probs.get("Fetal brain", 0) > 0.3:
            t1 = time.perf_counter()
            seg = self.seg.predict(img, spacing_mm=pixel_spacing_mm)
            timings["seg_ms"] = (time.perf_counter() - t1) * 1000
            from .seg.unet import ellipse_landmarks
            e = seg["ellipse"]
            sd = {"ellipse": e.to_dict(), "landmarks": ellipse_landmarks(e), "mean_confidence": seg["mean_confidence"]}
            em = seg.get("ellipse_mm")
            if em is not None and em.ok:
                sd["biometry_mm"] = {"hc": em.circumference, "bpd_outer_outer": em.minor, "ofd": em.major,
                                     "pixel_spacing_mm": list(pixel_spacing_mm),
                                     "provenance": "estimated (research; not for clinical measurement)"}
            else:
                sd["biometry_mm"] = None
                sd["biometry_note"] = "pixel spacing unavailable — physical measurements not computed"
            out["segmentation"] = sd
        abstain = bool(reasons)
        adequacy = assess_tt_plane(vp, seg, fov.mask, img.shape).to_dict() if vp is not None else None
        out["adequacy"] = adequacy
        # target score for temporal tracking: P(brain) × P(TT | brain)
        target_p = (vp.plane_probs["Fetal brain"] * vp.brain_probs["Trans-thalamic"]) if vp is not None else 0.0
        # failed geometric criteria (truncated skull, insufficient magnification) cap the target score so the
        # temporal 'acquired' state cannot contradict the Level-1 adequacy report
        if adequacy and any(c["status"] == "fail" and c["key"] in ("head_in_fov", "magnification") for c in adequacy["criteria"]):
            target_p = min(target_p, 0.4)
        if abstain:
            target_p = min(target_p, 0.5)
        self.scores.append(target_p)
        ts = self.tracker.update(target_p, frame.timestamp_s.value)
        trend = relative_trend(list(self.scores))
        out["temporal"] = ts.to_dict(); out["temporal"]["target_prob"] = target_p; out["trend"] = trend
        out["reliability"] = {"abstain": abstain, "reasons": reasons,
                              "confidence": vp.top_prob if vp is not None else None,
                              "ood": vp.ood_flags if vp is not None else None,
                              "fov_reliable": fov.reliable}
        out["guidance"] = build_guidance(self.mode, adequacy, trend, abstain, reasons, policy_output).to_dict()
        timings["total_ms"] = (time.perf_counter() - t0) * 1000
        out["timings"] = timings
        self.prev_img = img
        if abstain and self.failure_log:
            with open(self.failure_log, "a") as fh:
                fh.write(json.dumps({"frame": frame.index, "reasons": reasons, "time": time.time()}) + "\n")
        return out
