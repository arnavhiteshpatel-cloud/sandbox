"""Synthetic obstetric phantom for navigation research.

WHAT THIS IS: an analytic, *synthetic* anatomy — a simplified mid-second-trimester
fetal head (skull, falx, cavum septi pellucidi (CSP), thalami, third ventricle,
lateral ventricles with choroid plexus, midbrain, cerebellum, vermis, cisterna
magna, orbits) attached to a simplified fetal body/spine, floating in amniotic
fluid inside a uterus beneath a layered maternal abdominal wall.

WHAT THIS IS NOT: a patient-derived model, a validated anatomical atlas, or a
physically complete acoustic model. Structure sizes are rough literature-scale
approximations chosen so that the standard trans-thalamic (TT), trans-ventricular
(TV) and trans-cerebellar (TC) planes exist at plausible relative positions. No
tissue deformation, fetal motion, probe pressure, or maternal habitus variation
beyond simple parameter randomisation is modelled.

Head frame convention (mm): +a = occipito-frontal toward the forehead, +b = fetal
left, +c = toward the vertex (superior). Origin = centre of the skull ellipsoid.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

# ----------------------------------------------------------------------------------
# Tissue acoustic table. Values are order-of-magnitude, literature-informed
# (soft tissue ~1.6 MRayl, water ~1.5 MRayl, bone 3-8 MRayl; attenuation ~0.5-1
# dB/cm/MHz soft tissue, ~0.002 water). The *fetal* skull is under-ossified, so a
# reduced bone impedance/attenuation is used. Scatter = relative backscatter amplitude.
# ----------------------------------------------------------------------------------
TISSUES: Dict[str, Dict[str, float]] = {
    "maternal_soft": dict(Z=1.63, scatter=0.50, atten=0.60),
    "fat":           dict(Z=1.38, scatter=0.28, atten=0.60),
    "muscle":        dict(Z=1.70, scatter=0.60, atten=1.00),
    "uterine_wall":  dict(Z=1.65, scatter=0.55, atten=0.70),
    "amniotic":      dict(Z=1.52, scatter=0.012, atten=0.0022),
    "fetal_soft":    dict(Z=1.60, scatter=0.40, atten=0.50),
    "skull":         dict(Z=3.00, scatter=1.40, atten=4.00),
    "brain":         dict(Z=1.58, scatter=0.14, atten=0.60),
    "csf":           dict(Z=1.51, scatter=0.012, atten=0.0022),
    "thalamus":      dict(Z=1.59, scatter=0.40, atten=0.60),
    "cerebellum":    dict(Z=1.60, scatter=0.55, atten=0.60),
    "choroid":       dict(Z=1.62, scatter=1.60, atten=0.70),
    "falx":          dict(Z=1.65, scatter=1.00, atten=0.70),
    "spine":         dict(Z=3.50, scatter=1.50, atten=10.0),
    "vitreous":      dict(Z=1.52, scatter=0.015, atten=0.0022),
    "midbrain":      dict(Z=1.60, scatter=0.26, atten=0.60),
    "vermis":        dict(Z=1.62, scatter=0.90, atten=0.60),
}
TISSUE_NAMES = list(TISSUES)
TISSUE_ID = {n: i for i, n in enumerate(TISSUE_NAMES)}

# Anatomical structure labels (used for ground-truth visibility; several structures may share a tissue)
STRUCTURES = ["background", "abdominal_wall", "uterine_wall", "amniotic_fluid", "fetal_body", "spine",
              "skull", "brain", "falx", "lateral_ventricle", "choroid_plexus", "csp", "thalamus",
              "third_ventricle", "midbrain", "cerebellum", "vermis", "cisterna_magna", "orbit"]
SID = {n: i for i, n in enumerate(STRUCTURES)}


@dataclass
class Shape:
    structure: str
    tissue: str
    kind: str                      # 'ellipsoid' | 'slab_b' | 'cylinder_c'
    center: Tuple[float, float, float]
    semi: Tuple[float, float, float]
    extra: Dict[str, float] = field(default_factory=dict)


def head_shapes(scale: float = 1.0, jitter_seed: Optional[int] = None) -> List[Shape]:
    """Fetal-head-frame shapes in painting order (later shapes overwrite earlier).

    With ``jitter_seed`` each internal structure gets an independent per-subject
    variation (centre offsets ±1.2 mm, semi-axes ×0.88–1.12, after global scaling) so
    held-out subjects differ in anatomy, not only in size/pose. The skull, brain, body
    and the TT/TV/TC plane definitions are not jittered; the jitter is small enough that
    TT-plane content (thalami + CSP, no cerebellum) is preserved — checked by unit tests
    and by the ground-truth criteria at runtime. All subjects still share ONE template."""
    s = scale
    S: List[Shape] = []
    rj = np.random.default_rng(jitter_seed) if jitter_seed is not None else None

    def E(st, ti, c, ax, **kw):
        c = np.multiply(c, s); ax = np.multiply(ax, s)
        if rj is not None and st not in ("skull", "brain", "fetal_body"):
            c = c + rj.uniform(-1.2, 1.2, 3); ax = ax * rj.uniform(0.88, 1.12, 3)
        S.append(Shape(st, ti, "ellipsoid", tuple(c), tuple(ax), kw))
    E("fetal_body", "fetal_soft", (-5, 0, -78), (28, 24, 46))
    S.append(Shape("spine", "spine", "cylinder_c", (-24 * s, 0, 0), (3.2 * s, 3.2 * s, 0), {"c0": -122 * s, "c1": -36 * s}))
    E("skull", "skull", (0, 0, 0), (35, 27, 31))
    E("brain", "brain", (0, 0, 0), (32.6, 24.6, 28.6))
    S.append(Shape("falx", "falx", "slab_b", (0, 0, 0), (32.6 * s, 0.55 * s, 28.6 * s), {"cmin": -4 * s}))
    for sgn in (-1, 1):
        E("lateral_ventricle", "csf", (14, 5.5 * sgn, 9.5), (10, 3, 5))
        E("lateral_ventricle", "csf", (-16, 10 * sgn, 9.5), (9, 4, 6))
        E("choroid_plexus", "choroid", (-16, 10.5 * sgn, 9.5), (6, 2.6, 4))
    E("csp", "csf", (13, 0, 3), (7, 2.6, 4.5))
    for sgn in (-1, 1):
        E("thalamus", "thalamus", (-1, 5.8 * sgn, 0), (10, 5.6, 7))
    E("third_ventricle", "csf", (-1, 0, 0), (8, 0.9, 5))
    E("midbrain", "midbrain", (-6, 0, -8), (6, 6, 5.5))
    for sgn in (-1, 1):
        E("cerebellum", "cerebellum", (-20, 8 * sgn, -12), (6, 8, 6.5))
    E("vermis", "vermis", (-20, 0, -12), (5.5, 3, 6))
    E("cisterna_magna", "csf", (-27, 0, -12), (3, 7, 4.5))
    for sgn in (-1, 1):
        E("orbit", "vitreous", (25, 13 * sgn, -16), (5.5, 5.5, 5.5))
    return S


# Standard planes in the head frame, expressed as (unit normal, point). TT is the target.
def standard_planes(scale: float = 1.0) -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    tt_n = np.array([0.0, 0.0, 1.0])
    tv_n = np.array([0.0, 0.0, 1.0])
    ang = np.deg2rad(24.0)  # TC plane: posterior part tilted inferiorly about the b axis
    tc_n = np.array([-np.sin(ang), 0.0, np.cos(ang)])
    return {
        "TT": (tt_n, np.array([0.0, 0.0, 1.5 * scale])),
        "TV": (tv_n, np.array([0.0, 0.0, 9.5 * scale])),
        "TC": (tc_n, np.array([13.0 * scale, 0.0, 3.0 * scale])),
    }


@dataclass
class Subject:
    """One synthetic 'subject': fetal head size/pose + maternal geometry + tissue variation."""
    seed: int
    head_center_w: np.ndarray       # world mm
    R_head: np.ndarray              # head->world rotation (columns = a,b,c axes in world)
    scale: float                    # head scale (≈ BPD / 54 mm)
    wall_fat_mm: float
    wall_muscle_mm: float
    uterus_center: np.ndarray
    uterus_semi: np.ndarray
    tissue_jitter: Dict[str, float]
    speckle_offset: np.ndarray

    @property
    def bpd_mm(self) -> float:
        return 2 * 27 * self.scale

    def to_dict(self):
        return {"seed": self.seed, "head_center_w": self.head_center_w.tolist(), "scale": self.scale,
                "bpd_mm": self.bpd_mm, "wall_fat_mm": self.wall_fat_mm, "wall_muscle_mm": self.wall_muscle_mm}


def rot_axis(axis: np.ndarray, ang: float) -> np.ndarray:
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def make_subject(seed: int) -> Subject:
    """Randomise a subject. The fetal longitudinal axis lies roughly cranio-caudal in the
    mother (cephalic or breech), the face direction is random about that axis, and the
    head is placed 55–95 mm deep — so the TT plane is reachable with moderate tilt."""
    rng = np.random.default_rng(seed)
    scale = rng.uniform(0.85, 1.15)          # ≈ BPD 46–62 mm (roughly 20–25 weeks)
    # fetal superior axis c: along ±y (cephalic/breech) with ±25° deviation
    c = np.array([0.0, rng.choice([-1.0, 1.0]), 0.0])
    c = rot_axis(np.array([0, 0, 1.0]), rng.uniform(-0.45, 0.45)) @ c
    c = rot_axis(np.array([1.0, 0, 0]), rng.uniform(-0.3, 0.3)) @ c
    c /= np.linalg.norm(c)
    # face direction a: perpendicular to c, random spin
    tmp = np.array([0, 0, 1.0]) if abs(c[2]) < 0.9 else np.array([1.0, 0, 0])
    a0 = np.cross(c, tmp); a0 /= np.linalg.norm(a0)
    a = rot_axis(c, rng.uniform(0, 2 * np.pi)) @ a0
    b = np.cross(c, a)
    R = np.stack([a, b, c], axis=1)
    depth = rng.uniform(62, min(88.0, 118.0 - 35.0 * scale))   # keep the whole skull inside the 130 mm FOV at the target pose
    center = np.array([rng.uniform(-25, 25), rng.uniform(-25, 25), depth])
    jit = {k: float(rng.uniform(0.8, 1.25)) for k in TISSUES}
    return Subject(seed, center, R, scale, rng.uniform(6, 22), rng.uniform(5, 12),
                   np.array([0.0, 0.0, 95.0]) + rng.normal(0, 5, 3), np.array([150.0, 170.0, 80.0]),
                   jit, rng.uniform(0, 1000, 3))


class Phantom:
    """Evaluates structure and tissue labels at arbitrary world points (vectorised)."""

    def __init__(self, subject: Subject):
        self.subject = subject
        self.shapes = head_shapes(subject.scale, jitter_seed=subject.seed + 7_000_000)
        self.planes = standard_planes(subject.scale)
        t = TISSUES
        self.Z = np.array([t[n]["Z"] for n in TISSUE_NAMES])
        self.scatter = np.array([t[n]["scatter"] * subject.tissue_jitter[n] for n in TISSUE_NAMES])
        self.atten = np.array([t[n]["atten"] for n in TISSUE_NAMES])

    def to_head(self, P: np.ndarray) -> np.ndarray:
        return (P - self.subject.head_center_w) @ self.subject.R_head

    def labels(self, P: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Return (structure_id, tissue_id) for world points P (N,3)."""
        s = self.subject
        n = P.shape[0]
        struct = np.zeros(n, np.int16)
        tissue = np.full(n, TISSUE_ID["maternal_soft"], np.int16)
        z = P[:, 2]
        # maternal abdominal wall: fat then muscle
        fat = z < s.wall_fat_mm
        mus = (z >= s.wall_fat_mm) & (z < s.wall_fat_mm + s.wall_muscle_mm)
        struct[fat | mus] = SID["abdominal_wall"]
        tissue[fat] = TISSUE_ID["fat"]; tissue[mus] = TISSUE_ID["muscle"]
        # uterus
        u = (P - s.uterus_center) / s.uterus_semi
        r2 = np.sum(u * u, axis=1)
        inner = r2 < 1.0
        wall = inner & (r2 > (1 - 7.0 / s.uterus_semi[2]) ** 2)
        cavity = inner & ~wall
        top = z >= s.wall_fat_mm + s.wall_muscle_mm
        struct[wall & top] = SID["uterine_wall"]; tissue[wall & top] = TISSUE_ID["uterine_wall"]
        cav = cavity & top
        struct[cav] = SID["amniotic_fluid"]; tissue[cav] = TISSUE_ID["amniotic"]
        # fetal structures (only inside the cavity)
        if cav.any():
            idx = np.where(cav)[0]
            Q = self.to_head(P[idx])
            for sh in self.shapes:
                m = _shape_mask(sh, Q)
                if sh.structure == "falx":
                    m &= _inside_ellipsoid(Q, (0, 0, 0), np.multiply((32.6, 24.6, 28.6), s.scale))
                if m.any():
                    struct[idx[m]] = SID[sh.structure]
                    tissue[idx[m]] = TISSUE_ID[sh.tissue]
        return struct, tissue

    def skull_normal_head(self, Q: np.ndarray) -> np.ndarray:
        semi = np.multiply((35, 27, 31), self.subject.scale)
        g = Q / (semi ** 2)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


def _inside_ellipsoid(Q, c, semi):
    d = (Q - np.asarray(c)) / np.asarray(semi)
    return np.sum(d * d, axis=1) < 1.0


def _shape_mask(sh: Shape, Q: np.ndarray) -> np.ndarray:
    if sh.kind == "ellipsoid":
        return _inside_ellipsoid(Q, sh.center, sh.semi)
    if sh.kind == "slab_b":
        return (np.abs(Q[:, 1]) < sh.semi[1]) & (Q[:, 2] > sh.extra.get("cmin", -1e9))
    if sh.kind == "cylinder_c":
        d = np.hypot(Q[:, 0] - sh.center[0], Q[:, 1] - sh.center[1])
        return (d < sh.semi[0]) & (Q[:, 2] > sh.extra["c0"]) & (Q[:, 2] < sh.extra["c1"])
    raise ValueError(sh.kind)
