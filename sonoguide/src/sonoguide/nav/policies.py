"""Navigation policies for the TT-plane simulator task.

Every policy returns a dict: {action: int|None, stop: bool, abstain: bool, reason: str, text: str}.
``uses_gt`` policies read simulator ground truth and are REFERENCE BOUNDS, not deployable.

  random              — uniform random moves (lower bound)
  oracle_pose         — moves along the true pose correction (upper bound; needs GT pose)
  hc_oracle_close     — trial-and-revert hill climbing on a perfect, broad scalar view-quality signal
                         (what 'Level 2 only' could achieve with a perfect quality score)
  hc_oracle_landmarks — hill climbing on a structure-visibility score from perfect segmentation
  hc_learned          — hill climbing on an image-predicted closeness score (deployable in sim)
  retrieval_pca       — k-NN pose retrieval on PCA of downsampled pixels (non-learned features)
  regression          — single-frame ensemble regression of the 5-DoF correction, abstains when the
                         ensemble is unsure of the sign
  sequential_kf       — fuses per-frame regressions with known action odometry (Kalman filter)
  behavior_cloning    — learned action policy imitating the oracle's action labels
  hybrid_regress_explore — regression for single-frame-identifiable DoFs + trial-and-observe for ambiguous DoFs
"""
from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np

from ..sim.probe import ACTION_NAMES, ACTION_TEXT
from .data import DOF_ACTIONS, STEP_VEC, STOP, oracle_action, view_score

OPPOSITE = {i: (i ^ 1) for i in range(10)}


def _out(action=None, stop=False, abstain=False, reason="", est=None, hold=False):
    if stop:
        txt = "Hold — target view reached"
    elif hold:
        txt = "Hold still — confirming target view"
    else:
        txt = ACTION_TEXT[ACTION_NAMES[action]] if action is not None else "No directional guidance"
    return {"action": action, "stop": stop, "abstain": abstain, "hold": hold, "reason": reason, "text": txt, "estimate": est}


class Policy:
    name = "policy"
    uses_gt = False

    def reset(self, rng: np.random.Generator):
        self.rng = rng

    def act(self, img: np.ndarray, gt=None) -> Dict:
        raise NotImplementedError

    def observe_action(self, action: int):
        pass


class RandomPolicy(Policy):
    name = "random"

    def act(self, img, gt=None):
        return _out(int(self.rng.integers(0, 10)))


class OraclePosePolicy(Policy):
    name = "oracle_pose"; uses_gt = True

    def act(self, img, gt=None):
        a = oracle_action(gt.correction, gt.adequate)
        return _out(stop=True) if a == STOP else _out(a)


class HillClimbPolicy(Policy):
    """Trial-and-revert: try a move; keep it if the score improves, otherwise undo it and try
    another DoF/direction. Prefers the last successful action."""
    name = "hill_climb"

    def __init__(self, score_fn, stop_fn, name: str, uses_gt: bool, tol: float = 1e-4):
        self.score_fn, self.stop_fn, self.name, self.uses_gt, self.tol = score_fn, stop_fn, name, uses_gt, tol

    def reset(self, rng):
        super().reset(rng)
        self.last_score = None; self.pending = None; self.good = None
        self.candidates: List[int] = []
        self.stop_count = 0

    def _next_candidate(self):
        if not self.candidates:
            self.candidates = list(self.rng.permutation(10))
        return int(self.candidates.pop())

    def act(self, img, gt=None):
        s = self.score_fn(img, gt)
        if self.stop_fn(img, gt, s):
            self.stop_count += 1
            return _out(stop=True) if self.stop_count >= 2 else _out(hold=True, est={"score": s})
        self.stop_count = 0
        if self.pending is not None and self.last_score is not None:
            a = self.pending; self.pending = None
            if s > self.last_score + self.tol:
                self.good = a; self.last_score = s; self.candidates = []
                self.pending = a
                return _out(a, est={"score": s})
            # worse or no change: undo
            self.good = None
            self.last_score = None
            return _out(OPPOSITE[a], est={"score": s, "undo": True})
        self.last_score = s
        a = self.good if self.good is not None else self._next_candidate()
        self.pending = a
        return _out(a, est={"score": s})


def landmark_score(gt) -> float:
    v = gt.visible
    centered = 1.0 if gt.head_fully_in_fov else 0.0
    return (min(v["thalamus"], 0.02) * 40 + min(v["csp"], 0.005) * 100 - v["cerebellum"] * 80 - v["choroid_plexus"] * 60
            - v["orbit"] * 60 + centered + min(v["skull"], 0.05) * 10)


class RetrievalPolicy(Policy):
    name = "retrieval_pca"

    def __init__(self, train_imgs: np.ndarray, train_corr: np.ndarray, train_adeq: np.ndarray, k: int = 10, n_comp: int = 64):
        from sklearn.decomposition import PCA
        import cv2
        self._small = lambda im: cv2.resize(im, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() / 255.0
        F = np.stack([self._small(i) for i in train_imgs])
        self.pca = PCA(n_comp, random_state=0).fit(F)
        self.emb = self.pca.transform(F)
        self.corr = train_corr / STEP_VEC; self.adeq = train_adeq; self.k = k

    def act(self, img, gt=None):
        q = self.pca.transform(self._small(img)[None])
        d = np.sum((self.emb - q) ** 2, 1)
        nn_idx = np.argpartition(d, self.k)[: self.k]
        if self.adeq[nn_idx].mean() >= 0.7:
            return _out(stop=True)
        c = np.median(self.corr[nn_idx], 0)
        k = int(np.argmax(np.abs(c)))
        agree = np.mean(np.sign(self.corr[nn_idx, k]) == np.sign(c[k]))
        if agree < 0.7 or abs(c[k]) < 0.5:
            return _out(abstain=True, reason=f"neighbours disagree on direction (agreement {agree:.0%})", est={"corr": c.tolist()})
        return _out(DOF_ACTIONS[k][0] if c[k] > 0 else DOF_ACTIONS[k][1], est={"corr": c.tolist(), "agreement": float(agree)})


class RegressionPolicy(Policy):
    name = "regression"

    def __init__(self, nets, z_min: float = 1.0, p_stop: float = 0.8):
        self.nets, self.z_min, self.p_stop = nets, z_min, p_stop

    def reset(self, rng):
        super().reset(rng); self.stop_count = 0

    def _measure(self, img):
        from .models import run_nets
        return run_nets(self.nets, img[None])

    def act(self, img, gt=None):
        o = self._measure(img)
        pa = float(o["p_adequate"][0])
        if pa >= self.p_stop:
            self.stop_count += 1
            return _out(stop=True, est={"p_adequate": pa}) if self.stop_count >= 2 else _out(hold=True, est={"p_adequate": pa})
        self.stop_count = 0
        m = o["corr_mean"][0]; s = np.sqrt(o["corr_epistemic_std"][0] ** 2 + o["corr_aleatoric_std"][0] ** 2)
        z = np.abs(m) / (s + 1e-6)
        cand = np.where((np.abs(m) >= 0.5) & (z >= self.z_min))[0]
        est = {"corr_steps": m.tolist(), "std_steps": s.tolist(), "p_adequate": pa}
        if cand.size == 0:
            return _out(abstain=True, reason="direction uncertain (|estimate| < uncertainty for all DoF)", est=est)
        k = int(cand[np.argmax(np.abs(m[cand]))])
        return _out(DOF_ACTIONS[k][0] if m[k] > 0 else DOF_ACTIONS[k][1], est=est)


class SequentialKFPolicy(RegressionPolicy):
    """Per-DoF Kalman filter over the correction (step units). Prediction uses the *known*
    commanded action (odometry); measurement = ensemble regression with its variance.
    Odometry is exact for slide/tilt/rock steps; for rotate steps the translation
    coefficients are rotated as if the skin-projected axes were orthogonal (exact at zero
    tilt/rock, approximate otherwise — error ≈0.1 step at 30°/30°)."""
    name = "sequential_kf"

    def __init__(self, nets, z_min: float = 1.0, p_stop: float = 0.8, q: float = 0.15):
        super().__init__(nets, z_min, p_stop); self.q = q

    def reset(self, rng):
        super().reset(rng); self.x = None; self.P = None

    def observe_action(self, action: int):
        if self.x is None or action is None:
            return
        k, sgn = action // 2, (1 if action % 2 == 0 else -1)
        self.x[k] -= sgn * 1.0
        if k == 2:  # rotation rotates the remaining translation correction in the probe frame
            ang = -np.deg2rad(sgn * STEP_VEC[2])
            c, s = np.cos(ang), np.sin(ang)
            u, e = self.x[0], self.x[1]
            self.x[0], self.x[1] = c * u - s * e, s * u + c * e
        self.P = self.P + self.q ** 2

    def act(self, img, gt=None):
        o = self._measure(img)
        m = o["corr_mean"][0]; r = o["corr_epistemic_std"][0] ** 2 + o["corr_aleatoric_std"][0] ** 2
        if self.x is None:
            self.x, self.P = m.copy(), r.copy()
        else:
            K = self.P / (self.P + r)
            self.x = self.x + K * (m - self.x); self.P = (1 - K) * self.P
        pa = float(o["p_adequate"][0])
        est = {"state_steps": self.x.tolist(), "state_std": np.sqrt(self.P).tolist(), "p_adequate": pa}
        if pa >= self.p_stop:
            self.stop_count += 1
            return _out(stop=True, est=est) if self.stop_count >= 2 else _out(hold=True, est=est)
        self.stop_count = 0
        z = np.abs(self.x) / np.sqrt(self.P)
        cand = np.where((np.abs(self.x) >= 0.5) & (z >= self.z_min))[0]
        if cand.size == 0:
            return _out(abstain=True, reason="fused estimate still uncertain", est=est)
        k = int(cand[np.argmax(np.abs(self.x[cand]))])
        return _out(DOF_ACTIONS[k][0] if self.x[k] > 0 else DOF_ACTIONS[k][1], est=est)


class BehaviorCloningPolicy(RegressionPolicy):
    name = "behavior_cloning"

    def __init__(self, nets, p_min: float = 0.35):
        super().__init__(nets); self.p_min = p_min

    def act(self, img, gt=None):
        o = self._measure(img)
        p = o["act_probs"][0]; a = int(p.argmax())
        est = {"action_prob": float(p[a]), "p_adequate": float(o["p_adequate"][0])}
        if a == STOP:
            self.stop_count += 1
            return _out(stop=True, est=est) if self.stop_count >= 2 else _out(hold=True, est=est)
        self.stop_count = 0
        if p[a] < self.p_min:
            return _out(abstain=True, reason=f"action probability {p[a]:.2f} < {self.p_min}", est=est)
        return _out(a, est=est)


class HybridPolicy(RegressionPolicy):
    """Designed from the simulation finding that single-frame direction is identifiable for lateral
    slide and rock but at chance for elevational slide, rotation and tilt (out-of-plane / symmetry
    ambiguity). Regression drives the identifiable DoFs; the ambiguous DoFs are explored by
    trial-and-revert on the learned view score (observe the consequence of a move instead of
    guessing its direction)."""
    name = "hybrid_regress_explore"
    IDENTIFIABLE = (0, 4)                  # du (lateral slide), drho (rock)
    AMBIGUOUS_ACTIONS = (2, 3, 4, 5, 6, 7)  # slide-elevational ±, rotate ±, tilt ±

    def reset(self, rng):
        super().reset(rng); self.last_score = None; self.pending = None; self.good = None; self.cands = []

    def act(self, img, gt=None):
        o = self._measure(img)
        pa = float(o["p_adequate"][0]); sc = float(o["close"][0])
        est = {"p_adequate": pa, "view_score": sc}
        if pa >= self.p_stop:
            self.stop_count += 1
            return _out(stop=True, est=est) if self.stop_count >= 2 else _out(hold=True, est=est)
        self.stop_count = 0
        # 1) resolve a pending exploratory move (keep if the view score improved, else undo)
        if self.pending is not None and self.last_score is not None:
            a = self.pending; self.pending = None
            if sc > self.last_score + 0.01:
                self.good, self.last_score = a, sc
                self.pending = a
                return _out(a, est={**est, "mode": "explore-keep"})
            self.good = None; self.last_score = None
            return _out(a ^ 1, est={**est, "mode": "explore-undo"})
        # 2) identifiable DoFs from single-frame regression
        m = o["corr_mean"][0]; s = np.sqrt(o["corr_epistemic_std"][0] ** 2 + o["corr_aleatoric_std"][0] ** 2)
        for k in sorted(self.IDENTIFIABLE, key=lambda k: -abs(m[k])):
            if abs(m[k]) >= 0.5 and abs(m[k]) / (s[k] + 1e-6) >= self.z_min:
                return _out(DOF_ACTIONS[k][0] if m[k] > 0 else DOF_ACTIONS[k][1], est={**est, "mode": "regress", "corr_steps": m.tolist()})
        # 3) ambiguous DoFs: trial-and-observe
        self.last_score = sc
        if self.good is not None:
            a = self.good
        else:
            if not self.cands:
                self.cands = list(self.rng.permutation(self.AMBIGUOUS_ACTIONS))
            a = int(self.cands.pop())
        self.pending = a
        return _out(a, est={**est, "mode": "explore-try"})


def build_policies(nets, train_data: Optional[Dict] = None) -> List[Policy]:
    from .models import run_nets
    cache = {}

    def _run(img):
        k = id(img)
        if cache.get("k") != k:
            cache["k"], cache["o"] = k, run_nets(nets, img[None])
        return cache["o"]
    learned_close = lambda img, gt: float(_run(img)["close"][0])
    learned_stop = lambda img, gt, s: float(_run(img)["p_adequate"][0]) >= 0.8
    P: List[Policy] = [RandomPolicy(), OraclePosePolicy(),
                       HillClimbPolicy(lambda i, g: view_score(g.plane_angle_deg, g.plane_dist_mm), lambda i, g, s: g.adequate,
                                       "hc_oracle_close", True),
                       HillClimbPolicy(lambda i, g: landmark_score(g), lambda i, g, s: g.adequate, "hc_oracle_landmarks", True),
                       HillClimbPolicy(learned_close, learned_stop, "hc_learned", False, tol=0.01)]
    if train_data is not None:
        P.append(RetrievalPolicy(train_data["img"], train_data["corr"], train_data["adequate"]))
    P += [RegressionPolicy(nets), SequentialKFPolicy(nets), BehaviorCloningPolicy(nets), HybridPolicy(nets)]
    return P
