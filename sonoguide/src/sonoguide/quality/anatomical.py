"""Anatomical adequacy: protocol-defined criteria for a target view.

A frame can be technically excellent and still be the wrong view. Each criterion
reports one of PASS / FAIL / UNCERTAIN / NOT_ASSESSED together with the evidence
used. NOT_ASSESSED is used honestly where SonoGuide has no validated detector
(e.g. individual intracranial structures: public data lack structure-level labels).

Criteria for the trans-thalamic (TT) plane are paraphrased from the ISUOG
Practice Guidelines on fetal biometry (Salomon LJ et al., Ultrasound Obstet
Gynecol 2019;53:715–723): axial plane at the level of the thalami and cavum
septi pellucidi, cerebellum not visible, symmetric/oval head, appropriate
magnification. Numeric thresholds below are SonoGuide engineering choices
pending expert calibration, except the cephalic-index range which follows the
commonly cited normal range (~70–86%).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from enum import Enum
from typing import Dict, List, Optional

import numpy as np


class Status(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    UNCERTAIN = "uncertain"
    NOT_ASSESSED = "not_assessed"


@dataclass
class CriterionResult:
    key: str
    description: str
    status: Status
    evidence: str
    value: Optional[float] = None

    def to_dict(self):
        d = asdict(self); d["status"] = self.status.value
        return d


@dataclass
class AdequacyReport:
    protocol: str
    target_view: str
    criteria: List[CriterionResult]
    visible: List[str] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    unassessed: List[str] = field(default_factory=list)

    @property
    def adequate(self) -> Optional[bool]:
        """True only if every *assessed* required criterion passes and none is uncertain;
        None if any required criterion is uncertain."""
        st = [c.status for c in self.criteria if c.status != Status.NOT_ASSESSED]
        if any(s == Status.FAIL for s in st):
            return False
        if any(s == Status.UNCERTAIN for s in st):
            return None
        return True

    def to_dict(self):
        return {"protocol": self.protocol, "target_view": self.target_view, "adequate": self.adequate,
                "criteria": [c.to_dict() for c in self.criteria], "visible": self.visible, "missing": self.missing,
                "unassessed": self.unassessed}


TT_PROTOCOL = {
    "name": "Fetal biometry — trans-thalamic (TT) head plane",
    "target_view": "Fetal brain / Trans-thalamic",
    "source": "Paraphrased from ISUOG Practice Guidelines: ultrasound assessment of fetal biometry and growth (2019)",
    "p_brain_pass": 0.8, "p_brain_fail": 0.3,
    "p_tt_pass": 0.7, "p_tt_fail": 0.3,
    "head_area_min": 0.20,       # fraction of FOV area occupied by the head ellipse (magnification)
    "ci_range": (70.0, 86.0),     # cephalic index BPD/OFD × 100
    "unassessed_structures": ["thalami (individually)", "cavum septi pellucidi", "cerebellum absence (directly)",
                              "midline falx symmetry"],
}


def _band(p: float, lo: float, hi: float) -> Status:
    return Status.PASS if p >= hi else (Status.FAIL if p <= lo else Status.UNCERTAIN)


def assess_tt_plane(view, seg: Optional[Dict], fov_mask: Optional[np.ndarray], image_shape) -> AdequacyReport:
    """view: ViewPrediction; seg: HeadSegmenter.predict output (or None)."""
    P = TT_PROTOCOL
    C: List[CriterionResult] = []
    pb = view.plane_probs.get("Fetal brain", 0.0)
    C.append(CriterionResult("brain_view", "Image is a fetal brain (head) view", _band(pb, P["p_brain_fail"], P["p_brain_pass"]),
                             f"view classifier calibrated P(Fetal brain)={pb:.2f}", pb))
    ptt = view.brain_probs.get("Trans-thalamic", 0.0)
    if pb > P["p_brain_fail"]:
        st = _band(ptt, P["p_tt_fail"], P["p_tt_pass"])
        alt = max((k for k in view.brain_probs if k != "Trans-thalamic"), key=lambda k: view.brain_probs[k])
        C.append(CriterionResult("tt_level", "Section at the trans-thalamic level (not trans-cerebellar / trans-ventricular)", st,
                                 f"sub-plane classifier P(TT)={ptt:.2f}; most likely alternative {alt} ({view.brain_probs[alt]:.2f}). "
                                 "Indirect proxy for 'thalami + CSP visible, cerebellum not visible'.", ptt))
    else:
        C.append(CriterionResult("tt_level", "Section at the trans-thalamic level", Status.FAIL, "not a brain view", ptt))
    visible, missing = [], []
    if seg is not None and seg.get("ellipse") is not None and seg["ellipse"].ok:
        e = seg["ellipse"]
        mask = seg["mask"]
        fm = fov_mask if fov_mask is not None else np.ones(image_shape, bool)
        # truncation: head mask touching FOV boundary
        import cv2
        er = cv2.erode(fm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        touching = bool((mask & ~er).sum() > 0.01 * max(1, mask.sum()))
        C.append(CriterionResult("head_in_fov", "Entire skull ellipse inside the field of view",
                                 Status.FAIL if touching else Status.PASS,
                                 "segmentation mask touches FOV border" if touching else "segmentation mask clear of FOV border"))
        frac = float(mask.sum() / max(1, fm.sum()))
        C.append(CriterionResult("magnification", f"Head occupies ≥{P['head_area_min']:.0%} of the FOV (magnification)",
                                 Status.PASS if frac >= P["head_area_min"] else Status.FAIL, f"head area fraction {frac:.2f}", frac))
        ci = 100.0 * e.minor / max(e.major, 1e-6)
        lo, hi = P["ci_range"]
        C.append(CriterionResult("cephalic_index", f"Cephalic index within {lo:.0f}–{hi:.0f}% (oblique sections distort it)",
                                 Status.PASS if lo <= ci <= hi else Status.UNCERTAIN, f"BPD/OFD from fitted ellipse = {ci:.1f}%", ci))
        visible.append("skull ellipse (segmented)")
    else:
        C.append(CriterionResult("head_in_fov", "Entire skull ellipse inside the field of view", Status.UNCERTAIN if seg is None else Status.FAIL,
                                 "no segmentation available" if seg is None else "no head ellipse segmented"))
        missing.append("skull ellipse")
    for s in P["unassessed_structures"]:
        C.append(CriterionResult("struct:" + s, f"{s} identified", Status.NOT_ASSESSED,
                                 "no validated structure-level detector (public datasets lack structure annotations)"))
    if pb >= P["p_brain_pass"] and ptt >= P["p_tt_pass"]:
        visible.append("TT-plane appearance (classifier)")
    elif pb >= P["p_brain_pass"]:
        missing.append("TT-level appearance (classifier suggests " + max(view.brain_probs, key=view.brain_probs.get) + ")")
    return AdequacyReport(P["name"], P["target_view"], C, visible, missing, P["unassessed_structures"])
