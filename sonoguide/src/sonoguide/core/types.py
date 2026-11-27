"""Core data types shared across SonoGuide.

A central design rule: every piece of acquisition metadata carries a *provenance*
flag so downstream code (and the UI) can distinguish values that were reported by
a device or file (KNOWN), values inferred by an algorithm (ESTIMATED), and values
that simply are not available (UNAVAILABLE). Guidance logic must never silently
treat an ESTIMATED or UNAVAILABLE value as KNOWN.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, Optional

import numpy as np


class Provenance(str, Enum):
    KNOWN = "known"            # reported by device / file header / dataset annotation
    ESTIMATED = "estimated"    # inferred by SonoGuide (e.g. frame rate from timestamps)
    UNAVAILABLE = "unavailable"


class AcquisitionMode(str, Enum):
    RECORDED = "recorded"      # prerecorded files / datasets
    SIMULATION = "simulation"  # SonoGuide navigation simulator (synthetic)
    LIVE = "live"              # live hardware (frame grabber / SDK / OpenIGTLink)


@dataclass
class MetaField:
    value: Any = None
    provenance: Provenance = Provenance.UNAVAILABLE
    source: str = ""           # where the value came from (e.g. "DICOM (0018,6011)")
    unit: str = ""

    @staticmethod
    def known(value, source: str, unit: str = "") -> "MetaField":
        return MetaField(value, Provenance.KNOWN, source, unit)

    @staticmethod
    def estimated(value, source: str, unit: str = "") -> "MetaField":
        return MetaField(value, Provenance.ESTIMATED, source, unit)

    @staticmethod
    def unavailable(reason: str = "") -> "MetaField":
        return MetaField(None, Provenance.UNAVAILABLE, reason, "")

    @property
    def is_known(self) -> bool:
        return self.provenance == Provenance.KNOWN

    def to_dict(self) -> Dict[str, Any]:
        v = self.value
        if isinstance(v, np.generic):
            v = v.item()
        if isinstance(v, np.ndarray):
            v = v.tolist()
        return {"value": v, "provenance": self.provenance.value, "source": self.source, "unit": self.unit}


METADATA_FIELDS = (
    "frame_rate", "imaging_depth", "pixel_spacing", "probe_type", "device_model",
    "manufacturer", "orientation", "acquisition_settings", "pose_tracking", "exam_type",
    "subject_id",
)


@dataclass
class AcquisitionMetadata:
    frame_rate: MetaField = field(default_factory=MetaField)
    imaging_depth: MetaField = field(default_factory=MetaField)
    pixel_spacing: MetaField = field(default_factory=MetaField)   # mm/pixel (row, col)
    probe_type: MetaField = field(default_factory=MetaField)
    device_model: MetaField = field(default_factory=MetaField)
    manufacturer: MetaField = field(default_factory=MetaField)
    orientation: MetaField = field(default_factory=MetaField)
    acquisition_settings: MetaField = field(default_factory=MetaField)
    pose_tracking: MetaField = field(default_factory=MetaField)
    exam_type: MetaField = field(default_factory=MetaField)
    subject_id: MetaField = field(default_factory=MetaField)
    extra: Dict[str, MetaField] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = {k: getattr(self, k).to_dict() for k in METADATA_FIELDS}
        d["extra"] = {k: v.to_dict() for k, v in self.extra.items()}
        return d

    def provenance_summary(self) -> Dict[str, str]:
        return {k: getattr(self, k).provenance.value for k in METADATA_FIELDS}


@dataclass
class Pose:
    """Rigid probe pose. position in mm, rotation as 3x3 matrix (probe->world).

    `source` must state where the pose came from (e.g. 'simulator ground truth',
    'optical tracker NDI Polaris via OpenIGTLink'). Image-derived pose estimates
    must use provenance ESTIMATED.
    """
    position_mm: np.ndarray
    rotation: np.ndarray
    provenance: Provenance = Provenance.KNOWN
    source: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {"position_mm": np.asarray(self.position_mm).tolist(),
                "rotation": np.asarray(self.rotation).tolist(),
                "provenance": self.provenance.value, "source": self.source}


@dataclass
class Frame:
    index: int
    timestamp_s: MetaField           # KNOWN from container/device, or ESTIMATED from nominal rate
    image: np.ndarray                # 2-D uint8 grayscale (H, W); colour inputs are converted
    pose: Optional[Pose] = None
    labels: Dict[str, Any] = field(default_factory=dict)  # dataset ground truth if any

    @property
    def t(self) -> Optional[float]:
        return self.timestamp_s.value


def to_gray_uint8(img: np.ndarray) -> np.ndarray:
    """Convert arbitrary image array to 2-D uint8 grayscale without changing geometry."""
    a = np.asarray(img)
    if a.ndim == 3:
        if a.shape[2] == 4:
            a = a[..., :3]
        if a.shape[2] == 3:
            a = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
        else:
            a = a[..., 0]
    if a.dtype != np.uint8:
        a = a.astype(np.float64)
        lo, hi = float(np.nanmin(a)), float(np.nanmax(a))
        if hi <= 255 and lo >= 0 and hi > 1.0:
            a = np.clip(a, 0, 255)
        else:
            a = (a - lo) / (hi - lo + 1e-12) * 255.0
        a = np.round(a).astype(np.uint8)
    return np.ascontiguousarray(a)


def asdict_safe(obj) -> Dict[str, Any]:
    return asdict(obj)
