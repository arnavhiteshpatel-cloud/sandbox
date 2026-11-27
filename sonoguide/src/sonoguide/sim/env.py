"""Navigation environment: find the trans-thalamic (TT) plane from a random start.

Gym-style API without a gym dependency: ``reset(seed) -> Observation``,
``step(action) -> (Observation, reward, done, info)``.

Ground truth available ONLY because this is a simulator: probe pose, target pose,
plane-angle and out-of-plane errors, structures intersected. Policies that are
meant to be deployable must not read ``obs.gt`` (enforced by convention and by the
benchmark harness, which hands policies a filtered observation).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .phantom import Phantom, SID, make_subject
from .probe import ACTIONS, ProbePose, apply_action, nearest_target, relative_correction, target_poses
from .render import ImagingSettings, ProbeGeometry, Renderer, RenderResult

SUCCESS_ANGLE_DEG = 8.0
SUCCESS_DIST_MM = 3.0

TT_REQUIRED = ("thalamus", "csp")
TT_EXCLUDED = ("cerebellum", "orbit")


@dataclass
class GroundTruth:
    pose: ProbePose
    target: ProbePose
    correction: np.ndarray          # (du, de, dpsi, dphi, drho) to nearest target pose
    plane_angle_deg: float
    plane_dist_mm: float
    head_fully_in_fov: bool
    visible: Dict[str, float]        # structure -> pixel fraction of FOV
    adequate: bool                   # geometric success criterion
    criteria: Dict[str, bool]
    structures: np.ndarray           # scan-converted label map


@dataclass
class Observation:
    image: np.ndarray
    step: int
    last_action: Optional[int]
    gt: Optional[GroundTruth] = None   # None when handed to deployable policies


def plane_errors(phantom: Phantom, pose: ProbePose, plane: str = "TT"):
    s = phantom.subject
    n_h, p_h = phantom.planes[plane]
    n_w = s.R_head @ n_h
    p_w = s.head_center_w + s.R_head @ p_h
    e = pose.R[:, 1]
    ang = float(np.degrees(np.arccos(np.clip(abs(e @ n_w), 0, 1))))
    dist = float(abs(e @ (p_w - pose.t)))
    return ang, dist, n_w, p_w


def evaluate(phantom: Phantom, pose: ProbePose, rr: RenderResult, plane: str = "TT") -> GroundTruth:
    ang, dist, n_w, p_w = plane_errors(phantom, pose, plane)
    tgts = target_poses(n_w, p_w)
    tgt, corr = nearest_target(pose, tgts)
    st = rr.structures
    fov = rr.fov_mask
    nfov = max(1, int(fov.sum()))
    vis = {k: float((st == SID[k]).sum()) / nfov for k in ("skull", "thalamus", "csp", "cerebellum", "lateral_ventricle",
                                                              "choroid_plexus", "orbit", "falx", "spine", "fetal_body")}
    ps = rr.polar_structures
    edge = np.concatenate([ps[0], ps[-1], ps[:, -1]])
    skull_present = vis["skull"] > 0.002
    full = bool(skull_present and not np.any(np.isin(edge, [SID["skull"], SID["brain"]])))
    crit = {
        "plane_angle_ok": ang <= SUCCESS_ANGLE_DEG,
        "plane_offset_ok": dist <= SUCCESS_DIST_MM,
        "head_fully_in_fov": full,
        "thalami_visible": vis["thalamus"] > 0.002,
        "csp_visible": vis["csp"] > 0.0005,
        "cerebellum_absent": vis["cerebellum"] < 0.0005,
    }
    adequate = crit["plane_angle_ok"] and crit["plane_offset_ok"] and crit["head_fully_in_fov"]
    return GroundTruth(pose, tgt, corr, ang, dist, full, vis, adequate, crit, st)


class NavigationEnv:
    def __init__(self, geometry: ProbeGeometry = ProbeGeometry(), settings: ImagingSettings = ImagingSettings(),
                 max_steps: int = 120, start_range: Optional[Dict[str, float]] = None, subject_seeds: Optional[List[int]] = None):
        self.renderer = Renderer(geometry, settings)
        self.max_steps = max_steps
        self.start_range = start_range or {"x": 25.0, "e": 15.0, "psi": 45.0, "phi": 15.0, "rho": 15.0}
        self.subject_seeds = subject_seeds
        self.phantom: Optional[Phantom] = None
        self.pose: Optional[ProbePose] = None
        self.t = 0
        self.history: List[Dict] = []

    def reset(self, seed: int, subject_seed: Optional[int] = None) -> Observation:
        rng = np.random.default_rng(seed)
        if subject_seed is None:
            subject_seed = int(rng.choice(self.subject_seeds)) if self.subject_seeds else int(rng.integers(0, 10_000))
        self.phantom = Phantom(make_subject(subject_seed))
        _, _, n_w, p_w = plane_errors(self.phantom, ProbePose(), "TT")
        tgt = target_poses(n_w, p_w)[int(rng.integers(0, 2))]
        r = self.start_range
        # random start: perturb the target in probe-relative coordinates; accept only starts where the
        # skull is at least partly in view and the start is NOT already adequate
        for _ in range(200):
            R = tgt.R
            du, de = rng.uniform(-r["x"], r["x"]), rng.uniform(-r["e"], r["e"])
            ax_u = R[:2, 0] / (np.linalg.norm(R[:2, 0]) + 1e-9); ax_e = R[:2, 1] / (np.linalg.norm(R[:2, 1]) + 1e-9)
            xy = np.array([tgt.x, tgt.y]) + du * ax_u + de * ax_e
            p = ProbePose(float(xy[0]), float(xy[1]), tgt.psi + rng.uniform(-r["psi"], r["psi"]),
                          float(np.clip(tgt.phi + rng.uniform(-r["phi"], r["phi"]), -40, 40)),
                          float(np.clip(tgt.rho + rng.uniform(-r["rho"], r["rho"]), -40, 40)))
            ang, dist, _, _ = plane_errors(self.phantom, p)
            if ang <= SUCCESS_ANGLE_DEG and dist <= SUCCESS_DIST_MM:
                continue
            rr = self.renderer.render(self.phantom, p)
            if (rr.structures == SID["skull"]).mean() > 0.002:
                break
        else:
            raise RuntimeError("could not sample a valid start pose")
        self.pose = p
        self.t = 0
        self.history = []
        return self._observe(None)

    def _observe(self, last_action) -> Observation:
        rr = self.renderer.render(self.phantom, self.pose, seed_offset=0)
        gt = evaluate(self.phantom, self.pose, rr)
        self.history.append({"t": self.t, "pose": self.pose.to_dict(), "action": last_action,
                             "angle": gt.plane_angle_deg, "dist": gt.plane_dist_mm, "adequate": gt.adequate})
        return Observation(rr.image, self.t, last_action, gt)

    def step(self, action: int):
        prev = self.history[-1]
        self.pose = apply_action(self.pose, action)
        self.t += 1
        obs = self._observe(action)
        gt = obs.gt
        # shaped reward on normalised pose error (for RL / analysis only)
        err = lambda a, d: a / SUCCESS_ANGLE_DEG + d / SUCCESS_DIST_MM
        reward = err(prev["angle"], prev["dist"]) - err(gt.plane_angle_deg, gt.plane_dist_mm) - 0.05
        done = self.t >= self.max_steps
        return obs, float(reward), done, {"adequate": gt.adequate}

    def set_pose(self, pose: ProbePose) -> Observation:
        self.pose = pose
        return self._observe(None)


ACTION_COUNT = len(ACTIONS)
