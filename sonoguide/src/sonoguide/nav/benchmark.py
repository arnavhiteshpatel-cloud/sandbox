"""Navigation benchmark: policies × held-out synthetic subjects × random starts.

SIMULATION RESULTS ONLY — synthetic anatomy, ray-based rendering, flat skin, no
tissue deformation, no fetal motion. They test algorithmic hypotheses; they are
not evidence of clinical or real-world navigation performance.
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List

import numpy as np

from ..eval.metrics import bootstrap_ci
from ..sim.env import NavigationEnv
from ..sim.probe import ProbePose, apply_action
from ..sim.render import ImagingSettings, out_of_range_imaging
from .data import NAV_GEOMETRY, STEP_VEC


def run_episode(env: NavigationEnv, policy, seed: int, subject: int, max_steps: int, post_hold: int = 5) -> Dict:
    rng_explore = np.random.default_rng(seed + 7)     # exploratory moves after abstentions
    rng_jitter = np.random.default_rng(seed + 13)     # post-stop hand tremor (identical across policies)
    obs = env.reset(seed, subject_seed=subject)
    policy.reset(np.random.default_rng(seed + 11))
    start = {"angle": obs.gt.plane_angle_deg, "dist": obs.gt.plane_dist_mm}
    reached_at, moves, abstains, holds, actions = None, 0, 0, 0, []
    path_mm, path_deg = 0.0, 0.0
    declared, stop_adequate = False, None
    t_policy = 0.0
    if obs.gt.adequate:
        reached_at = 0
    for t in range(max_steps):
        t0 = time.perf_counter()
        out = policy.act(obs.image, obs.gt if policy.uses_gt else None)
        t_policy += time.perf_counter() - t0
        if out["stop"]:
            declared, stop_adequate = True, bool(obs.gt.adequate)
            break
        if out.get("hold"):
            holds += 1          # operator holds still; the policy re-examines the (same-pose) view
            continue
        if out["abstain"]:
            abstains += 1
            a = int(rng_explore.integers(0, 10))   # simulated operator explores when no guidance is given
        else:
            a = out["action"]
        policy.observe_action(a)
        actions.append(a)
        p_before = env.pose
        obs, _, _, _ = env.step(a)
        p_after = env.pose
        path_mm += float(np.hypot(p_after.x - p_before.x, p_after.y - p_before.y))   # executed (after clipping)
        path_deg += float(np.sum(np.abs(np.array([p_after.psi - p_before.psi, p_after.phi - p_before.phi, p_after.rho - p_before.rho]))))
        moves += 1
        if obs.gt.adequate and reached_at is None:
            reached_at = moves
    final = {"angle": obs.gt.plane_angle_deg, "dist": obs.gt.plane_dist_mm, "adequate": bool(obs.gt.adequate)}
    # post-stop stability: small hand tremor; does the view stay adequate and does guidance stay 'hold'?
    hold_adequate, spurious = [], 0
    if declared:
        pose = env.pose
        for k in range(post_hold):
            jit = ProbePose(pose.x + rng_jitter.normal(0, 0.5), pose.y + rng_jitter.normal(0, 0.5), pose.psi + rng_jitter.normal(0, 1.0),
                            pose.phi + rng_jitter.normal(0, 0.7), pose.rho + rng_jitter.normal(0, 0.7))
            o2 = env.set_pose(jit)
            hold_adequate.append(bool(o2.gt.adequate))
            r = policy.act(o2.image, o2.gt if policy.uses_gt else None)
            if not r["stop"] and not r["abstain"] and not r.get("hold"):
                spurious += 1   # recommended a move although the operator is holding at the declared view
    reversals = sum(1 for i in range(1, len(actions)) if actions[i] == (actions[i - 1] ^ 1))
    return {"seed": seed, "subject": subject, "start": start, "final": final, "reached": reached_at is not None,
            "steps_to_reach": reached_at, "declared_stop": declared, "stop_adequate": stop_adequate,
            "success": bool(declared and stop_adequate), "false_stop": bool(declared and not stop_adequate),
            "moves": moves, "holds": holds, "abstain_rate": abstains / max(1, moves + holds), "path_mm": path_mm, "path_deg": path_deg,
            "reversal_rate": reversals / max(1, len(actions) - 1), "policy_ms_per_step": 1000 * t_policy / max(1, moves + 1),
            "hold_adequate_frac": float(np.mean(hold_adequate)) if hold_adequate else None,
            "hold_spurious_moves": spurious if declared else None}


def summarize(eps: List[Dict]) -> Dict:
    n = len(eps)
    arr = lambda k: np.array([e[k] for e in eps], float)
    subj = np.array([e["subject"] for e in eps])
    s = {"n_episodes": n, "n_subjects": int(len(np.unique(subj)))}
    for k in ("success", "reached", "false_stop"):
        v = arr(k)
        s[k + "_rate"] = float(v.mean())
        s[k + "_rate_ci"] = bootstrap_ci(lambda i: float(v[i].mean()), n, subj, n_boot=500)
    r = [e["steps_to_reach"] for e in eps if e["steps_to_reach"] is not None]
    s["median_steps_to_reach"] = float(np.median(r)) if r else None
    for k in ("moves", "path_mm", "path_deg", "abstain_rate", "reversal_rate", "policy_ms_per_step"):
        s["mean_" + k] = float(arr(k).mean())
    s["median_final_angle_deg"] = float(np.median([e["final"]["angle"] for e in eps]))
    s["median_final_dist_mm"] = float(np.median([e["final"]["dist"] for e in eps]))
    h = [e["hold_adequate_frac"] for e in eps if e["hold_adequate_frac"] is not None]
    s["hold_adequate_frac"] = float(np.mean(h)) if h else None
    sp = [e["hold_spurious_moves"] for e in eps if e["hold_spurious_moves"] is not None]
    s["hold_spurious_moves_mean"] = float(np.mean(sp)) if sp else None
    return s


def run_benchmark(policies, subjects: List[int], starts_per_subject: int = 2, max_steps: int = 80,
                  shifted: bool = False, out_path: str = None) -> Dict:
    res = {"disclaimer": "SIMULATION ONLY — synthetic phantom; not evidence of clinical performance",
           "condition": ("imaging settings OUTSIDE the training randomisation ranges (gain, dynamic range, noise, reverberation)"
                         if shifted else "nominal imaging settings"),
           "note": "held-out subjects share the phantom template; they differ in size, pose, depth, wall thickness, tissue backscatter and per-structure jitter",
           "subjects": subjects, "starts_per_subject": starts_per_subject, "max_steps": max_steps, "policies": {}}
    for pol in policies:
        eps = []
        t0 = time.time()
        for si, subj in enumerate(subjects):
            for k in range(starts_per_subject):
                seed = 10_000 + subj * 10 + k
                settings = out_of_range_imaging(ImagingSettings(), np.random.default_rng(seed)) if shifted else ImagingSettings()
                env = NavigationEnv(NAV_GEOMETRY, settings, max_steps=max_steps)
                eps.append(run_episode(env, pol, seed, subj, max_steps))
        res["policies"][pol.name] = {"summary": summarize(eps), "uses_ground_truth": pol.uses_gt,
                                     "wall_s": time.time() - t0, "episodes": eps}
        print(pol.name, json.dumps({k: v for k, v in res["policies"][pol.name]["summary"].items() if not k.endswith("_ci")}), flush=True)
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        json.dump(res, open(out_path, "w"), indent=1, default=float)
    return res
