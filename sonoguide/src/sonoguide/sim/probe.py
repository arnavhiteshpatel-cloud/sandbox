"""Probe pose model for the navigation simulator.

World frame (mm): x = maternal left→right, y = cranio-caudal, z = depth into the
abdomen. The skin is approximated as the plane z = 0 (abdominal curvature is NOT
modelled). Probe frame columns: u = lateral (along the array, in the image
plane), e = elevational (image-plane normal), v = axial (beam direction).

5 degrees of freedom, using standard sonographer vocabulary:
  slide (x, y on the skin) · rotate ψ (about the probe axis/world z) ·
  tilt/fan φ (about u — sweeps the plane elevationally) ·
  rock ρ (about e — in-plane angulation).
Compression/pressure is not modelled.
R = Rz(ψ) · Rx(φ) · Ry(ρ)  (intrinsic ZXY).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Tuple

import numpy as np


def Rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def Rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


@dataclass
class ProbePose:
    x: float = 0.0
    y: float = 0.0
    psi: float = 0.0   # rotate (deg)
    phi: float = 0.0   # tilt / fan (deg)
    rho: float = 0.0   # rock (deg)

    @property
    def R(self) -> np.ndarray:
        return Rz(np.deg2rad(self.psi)) @ Rx(np.deg2rad(self.phi)) @ Ry(np.deg2rad(self.rho))

    @property
    def t(self) -> np.ndarray:
        return np.array([self.x, self.y, 0.0])

    def as_array(self) -> np.ndarray:
        return np.array([self.x, self.y, self.psi, self.phi, self.rho], float)

    @staticmethod
    def from_array(a) -> "ProbePose":
        return ProbePose(*[float(v) for v in a])

    @staticmethod
    def from_matrix(R: np.ndarray, t: np.ndarray) -> "ProbePose":
        phi = np.arcsin(np.clip(R[2, 1], -1, 1))
        rho = np.arctan2(-R[2, 0], R[2, 2])
        psi = np.arctan2(-R[0, 1], R[1, 1])
        return ProbePose(float(t[0]), float(t[1]), *np.rad2deg([psi, phi, rho]).tolist())

    def to_dict(self) -> Dict[str, float]:
        return asdict(self)


# Discrete action set (probe-relative), with step sizes
ACTIONS = [
    ("slide_lateral+", "x", +1), ("slide_lateral-", "x", -1),
    ("slide_elevational+", "e", +1), ("slide_elevational-", "e", -1),
    ("rotate+", "psi", +1), ("rotate-", "psi", -1),
    ("tilt+", "phi", +1), ("tilt-", "phi", -1),
    ("rock+", "rho", +1), ("rock-", "rho", -1),
]
ACTION_NAMES = [a[0] for a in ACTIONS]
STEP = {"x": 2.0, "e": 2.0, "psi": 5.0, "phi": 3.0, "rho": 4.0}
LIMITS = {"x": (-90, 90), "y": (-90, 90), "psi": (-360, 360), "phi": (-40, 40), "rho": (-40, 40)}

# Plain-language rendering of actions for the UI (simulation only; "marker" = the
# probe orientation marker, defined here as the +u end of the array).
ACTION_TEXT = {
    "slide_lateral+": "Slide toward the probe marker", "slide_lateral-": "Slide away from the probe marker",
    "slide_elevational+": "Slide the probe across the beam plane (toward +elevation)",
    "slide_elevational-": "Slide the probe across the beam plane (toward −elevation)",
    "rotate+": "Rotate clockwise (viewed from above)", "rotate-": "Rotate counter-clockwise (viewed from above)",
    "tilt+": "Fan/tilt the beam toward −elevation", "tilt-": "Fan/tilt the beam toward +elevation",  # verified: tilt+ moves the beam toward −e
    "rock+": "Rock toward the probe marker", "rock-": "Rock away from the probe marker",
}


def apply_action(p: ProbePose, action: int, scale: float = 1.0) -> ProbePose:
    name, dof, sgn = ACTIONS[action]
    q = ProbePose(**p.to_dict())
    if dof in ("x", "e"):
        R = p.R
        axis = R[:, 0] if dof == "x" else R[:, 1]
        d = np.array([axis[0], axis[1], 0.0])
        nrm = np.linalg.norm(d)
        if nrm > 1e-6:
            d /= nrm
            q.x += sgn * STEP[dof] * scale * d[0]
            q.y += sgn * STEP[dof] * scale * d[1]
    else:
        setattr(q, dof, getattr(q, dof) + sgn * STEP[dof] * scale)
    q.x = float(np.clip(q.x, *LIMITS["x"])); q.y = float(np.clip(q.y, *LIMITS["y"]))
    q.phi = float(np.clip(q.phi, *LIMITS["phi"])); q.rho = float(np.clip(q.rho, *LIMITS["rho"]))
    return q


def target_poses(plane_n_w: np.ndarray, plane_p_w: np.ndarray):
    """Both probe poses (e = ±n) whose image plane contains the target plane, with the
    contact point on the skin line closest to the target point and the beam aimed at it."""
    out = []
    for sgn in (1.0, -1.0):
        n = sgn * plane_n_w / np.linalg.norm(plane_n_w)
        q0 = np.array([plane_p_w[0], plane_p_w[1], 0.0])
        nxy = np.array([n[0], n[1], 0.0])
        denom = float(nxy @ nxy)
        if denom < 1e-6:
            continue  # plane parallel to skin: unreachable
        p = q0 - (n @ (q0 - plane_p_w)) * nxy / denom
        v = plane_p_w - p
        v /= np.linalg.norm(v)
        e = n
        u = np.cross(e, v)
        R = np.stack([u, e, v], axis=1)
        out.append(ProbePose.from_matrix(R, p))
    return out


def relative_correction(cur: ProbePose, tgt: ProbePose) -> np.ndarray:
    """Correction (du, de, dpsi, dphi, drho) expressed in the action vocabulary.

    Translation: coefficients (du, de) such that d = du·û + de·ê, where û, ê are the
    *unit skin projections* of the probe's u and e axes — exactly the directions the
    slide actions move along. With tilt and rock these projections are not orthogonal
    (û·ê = sinφ·sinρ / norms), so the 2×2 system is solved rather than projected.
    A slide action therefore changes only its own coefficient by one step.
    Angles: differences in degrees (ψ wrapped to ±180)."""
    R = cur.R
    du_ax = np.array([R[0, 0], R[1, 0]]); du_ax /= (np.linalg.norm(du_ax) + 1e-9)
    de_ax = np.array([R[0, 1], R[1, 1]]); de_ax /= (np.linalg.norm(de_ax) + 1e-9)
    d = np.array([tgt.x - cur.x, tgt.y - cur.y])
    B = np.stack([du_ax, de_ax], axis=1)
    if abs(np.linalg.det(B)) > 1e-3:
        cu, ce = np.linalg.solve(B, d)
    else:  # degenerate (axes nearly parallel): fall back to projection
        cu, ce = d @ du_ax, d @ de_ax
    dpsi = (tgt.psi - cur.psi + 180) % 360 - 180
    return np.array([cu, ce, dpsi, tgt.phi - cur.phi, tgt.rho - cur.rho])


def nearest_target(cur: ProbePose, targets) -> Tuple[ProbePose, np.ndarray]:
    best, bc, bn = None, None, np.inf
    for t in targets:
        c = relative_correction(cur, t)
        nrm = np.linalg.norm(c / np.array([STEP["x"], STEP["e"], STEP["psi"], STEP["phi"], STEP["rho"]]))
        if nrm < bn:
            best, bc, bn = t, c, nrm
    return best, bc
