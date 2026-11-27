"""Generate supervised training data from the simulator (training subjects only).

Each sample: rendered image + ground-truth pose correction to the nearest TT target
pose, plane errors, adequacy, a smooth 'closeness' score and the oracle action.
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

import cv2
import numpy as np

from ..sim.env import SUCCESS_ANGLE_DEG, SUCCESS_DIST_MM, evaluate, plane_errors
from ..sim.phantom import Phantom, make_subject
from ..sim.probe import STEP, ProbePose, target_poses
from ..sim.render import ImagingSettings, ProbeGeometry, Renderer, domain_shifted

NAV_GEOMETRY = ProbeGeometry(n_lines=96, n_samples=240, out_size=96)
STEP_VEC = np.array([STEP["x"], STEP["e"], STEP["psi"], STEP["phi"], STEP["rho"]])
DOF_ACTIONS = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)]  # (positive, negative) action index per DoF
STOP = 10


def closeness(angle: float, dist: float) -> float:
    """Narrow Gaussian closeness (≈1 only near the target; flat — uninformative — far away)."""
    return float(np.exp(-0.5 * ((angle / SUCCESS_ANGLE_DEG) ** 2 + (dist / SUCCESS_DIST_MM) ** 2)))


def view_score(angle: float, dist: float) -> float:
    """Broad, monotone view-quality score in (0, 1]; informative up to tens of degrees away.
    Used as the learning target for the image-based quality regressor and for hill climbing."""
    return float(np.exp(-(angle / 20.0 + dist / 10.0)))


def oracle_action(correction: np.ndarray, adequate: bool) -> int:
    if adequate:
        return STOP
    z = correction / STEP_VEC
    k = int(np.argmax(np.abs(z)))
    return DOF_ACTIONS[k][0] if z[k] > 0 else DOF_ACTIONS[k][1]


def sample_pose_near(tgt: ProbePose, rng, wide: bool) -> ProbePose:
    r = (np.array([30, 20, 60, 20, 20]) if wide else np.array([5, 4, 10, 6, 6]))
    R = tgt.R
    ax_u = R[:2, 0] / (np.linalg.norm(R[:2, 0]) + 1e-9); ax_e = R[:2, 1] / (np.linalg.norm(R[:2, 1]) + 1e-9)
    d = rng.uniform(-r, r)
    xy = np.array([tgt.x, tgt.y]) + d[0] * ax_u + d[1] * ax_e
    return ProbePose(float(xy[0]), float(xy[1]), tgt.psi + d[2], float(np.clip(tgt.phi + d[3], -40, 40)),
                     float(np.clip(tgt.rho + d[4], -40, 40)))


def _gen_subject(args) -> Dict[str, np.ndarray]:
    subject_seed, n, shift = args
    rng = np.random.default_rng(subject_seed + 99991)
    settings = domain_shifted(ImagingSettings(), rng) if shift else ImagingSettings()
    rend = Renderer(NAV_GEOMETRY, settings)
    ph = Phantom(make_subject(subject_seed))
    _, _, n_w, p_w = plane_errors(ph, ProbePose())
    tgts = target_poses(n_w, p_w)
    out = {k: [] for k in ("img", "corr", "angle", "dist", "adequate", "close", "action", "subject")}
    for i in range(n):
        tgt = tgts[i % len(tgts)]
        p = sample_pose_near(tgt, rng, wide=rng.random() < 0.7)
        rr = rend.render(ph, p, seed_offset=i)
        gt = evaluate(ph, p, rr)
        out["img"].append(rr.image)
        out["corr"].append(gt.correction); out["angle"].append(gt.plane_angle_deg); out["dist"].append(gt.plane_dist_mm)
        out["adequate"].append(gt.adequate); out["close"].append(view_score(gt.plane_angle_deg, gt.plane_dist_mm))
        out["action"].append(oracle_action(gt.correction, gt.adequate)); out["subject"].append(subject_seed)
    return {k: np.asarray(v) for k, v in out.items()}


def generate(subject_seeds: List[int], per_subject: int, path: str, workers: int = 4, shift: bool = False) -> str:
    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(_gen_subject, [(s, per_subject, shift) for s in subject_seeds]))
    data = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, **data)
    return path
