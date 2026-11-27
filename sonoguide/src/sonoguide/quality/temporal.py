"""Temporal quality: smoothing, hysteresis, stability and persistence over a sequence.

Single frames are noisy evidence. For video/live input SonoGuide smooths per-frame
target probabilities (exponential moving average on log-odds) and applies
hysteresis so the 'target acquired' state does not flicker. It reports duration
of adequate acquisition, stability, transient vs persistent detections and
flicker rate. Defaults (alpha, thresholds, minimum persistence) are engineering
choices, configurable per study.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, asdict
from typing import Deque, Dict, List, Optional

import numpy as np


@dataclass
class TemporalState:
    smoothed_target_prob: float
    acquired: bool
    current_run_frames: int
    current_run_s: Optional[float]
    longest_run_s: Optional[float]
    fraction_adequate: float
    flicker_per_s: Optional[float]
    stability: float              # 1 − std of smoothed prob over window (0..1)
    persistent: bool              # acquired for ≥ min_persist frames
    n_frames: int

    def to_dict(self):
        return asdict(self)


class TemporalTracker:
    def __init__(self, alpha: float = 0.35, on: float = 0.7, off: float = 0.5, min_persist: int = 5, window: int = 30):
        self.alpha, self.on, self.off, self.min_persist = alpha, on, off, min_persist
        self.window = window
        self.reset()

    def reset(self):
        self.logit: Optional[float] = None
        self.acquired = False
        self.run = 0
        self.run_start_t: Optional[float] = None
        self.longest = 0.0
        self.hist: Deque[float] = deque(maxlen=self.window)
        self.t_first: Optional[float] = None
        self.n = 0
        self.n_acquired = 0
        self.transitions = 0

    def update(self, target_prob: float, t: Optional[float]) -> TemporalState:
        p = float(np.clip(target_prob, 1e-4, 1 - 1e-4))
        lg = np.log(p / (1 - p))
        self.logit = lg if self.logit is None else (1 - self.alpha) * self.logit + self.alpha * lg
        sp = float(1 / (1 + np.exp(-self.logit)))
        prev = self.acquired
        if not self.acquired and sp >= self.on:
            self.acquired = True
        elif self.acquired and sp < self.off:
            self.acquired = False
        if self.acquired != prev:
            self.transitions += 1
        if self.acquired:
            self.run += 1
            if self.run == 1:
                self.run_start_t = t
        else:
            self.run = 0; self.run_start_t = None
        run_s = (t - self.run_start_t) if (self.acquired and t is not None and self.run_start_t is not None) else None
        if run_s is not None:
            self.longest = max(self.longest, run_s)
        self.hist.append(sp)
        if self.n == 0:
            self.t_first = t
        self.n += 1; self.n_acquired += int(self.acquired)
        dur = (t - self.t_first) if (t is not None and self.t_first is not None) else None
        return TemporalState(sp, self.acquired, self.run, run_s, self.longest if t is not None else None,
                             self.n_acquired / self.n, (self.transitions / dur) if dur else None,
                             float(1 - min(1.0, 2 * np.std(self.hist))) if len(self.hist) > 1 else 1.0,
                             self.acquired and self.run >= self.min_persist, self.n)


def relative_trend(scores: List[float], window: int = 8, min_delta: float = 0.5, n_boot: int = 200, seed: int = 0,
                   block: int = 4) -> Dict:
    """Level-2 'relative improvement' estimate: compare the mean log-odds of the last
    ``window`` scores with the preceding ``window``. Reports improving/worsening only
    if a *moving-block* bootstrap 90% CI of the difference excludes 0 (blocks of
    ``block`` consecutive frames, because consecutive video frames are autocorrelated)
    and |Δ| ≥ min_delta; otherwise 'no reliable change' (an explicit abstention).
    The trend says the *evidence* changed; it cannot say why (probe vs subject motion)."""
    s = np.clip(np.asarray(scores, float), 1e-4, 1 - 1e-4)
    if len(s) < 2 * window:
        return {"trend": "insufficient_history", "delta_logodds": None, "ci90": None, "n": int(len(s))}
    lo = np.log(s / (1 - s))
    a, b = lo[-2 * window:-window], lo[-window:]
    rng = np.random.default_rng(seed)
    blk = max(1, min(block, window))
    nb = int(np.ceil(window / blk))

    def resample(x):
        starts = rng.integers(0, len(x) - blk + 1, nb)
        return np.concatenate([x[s:s + blk] for s in starts])[:window].mean()
    d = [resample(b) - resample(a) for _ in range(n_boot)]
    ci = (float(np.quantile(d, 0.05)), float(np.quantile(d, 0.95)))
    delta = float(b.mean() - a.mean())
    if ci[0] > 0 and delta >= min_delta:
        tr = "improving"
    elif ci[1] < 0 and delta <= -min_delta:
        tr = "worsening"
    else:
        tr = "no_reliable_change"
    return {"trend": tr, "delta_logodds": delta, "ci90": ci, "n": int(len(s))}
