"""Acquisition-training module (simulation exercises + recorded-session review).

Exercises run in the synthetic simulator: the learner moves the virtual probe to
obtain the TT plane. Scoring uses simulator ground truth — this measures skill
*in the simulator* and has not been validated as a measure of real scanning skill
(that is precisely what the proposed study protocol would test).

Intended use: education research. Whether a future product built on this would be
a medical device depends on intended use and claims; see docs/regulatory.md.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STORE = os.path.join(ROOT, "sessions", "training")

EXERCISES = {
    "tt_easy": {"title": "Find the trans-thalamic plane (small offset)", "start_range": {"x": 10, "e": 6, "psi": 15, "phi": 8, "rho": 8},
                "max_moves": 60, "guidance_levels": [1, 2, 3]},
    "tt_standard": {"title": "Find the trans-thalamic plane (standard)", "start_range": {"x": 25, "e": 15, "psi": 45, "phi": 15, "rho": 15},
                    "max_moves": 100, "guidance_levels": [1, 2]},
    "tt_unguided": {"title": "Find the trans-thalamic plane (no guidance — assessment)", "start_range": {"x": 25, "e": 15, "psi": 45, "phi": 15, "rho": 15},
                    "max_moves": 100, "guidance_levels": []},
}


@dataclass
class Attempt:
    attempt_id: str
    learner: str
    exercise: str
    subject_seed: int
    seed: int
    started: float
    events: List[Dict] = field(default_factory=list)
    finished: Optional[float] = None
    score: Optional[Dict] = None
    instructor_notes: List[Dict] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def score_attempt(events: List[Dict], declared_final: Dict, started: float, finished: float) -> Dict:
    """Objective simulator metrics. 'success' = learner submitted while the GT plane criteria were met."""
    moves = sum(1 for e in events if e.get("type") == "move")
    acts = [e["action"] for e in events if e.get("type") == "move"]
    reversals = sum(1 for i in range(1, len(acts)) if acts[i] == (acts[i - 1] ^ 1))
    first_ok = next((i for i, e in enumerate(e for e in events if e.get("type") == "move") if e.get("adequate")), None)
    return {"success": bool(declared_final.get("adequate")), "final_plane_angle_deg": declared_final.get("angle"),
            "final_plane_offset_mm": declared_final.get("dist"), "moves": moves, "reversals": reversals,
            "reversal_rate": reversals / max(1, moves - 1), "time_s": finished - started,
            "moves_to_first_adequate": first_ok + 1 if first_ok is not None else None,
            "efficiency": None if first_ok is None else float((first_ok + 1) / max(1, moves)),
            "note": "simulator ground-truth metrics; not validated against real scanning skill"}


class TrainingStore:
    def __init__(self, root: str = STORE):
        self.root = root
        os.makedirs(root, exist_ok=True)

    def _path(self, aid):
        return os.path.join(self.root, f"{aid}.json")

    def new(self, learner: str, exercise: str) -> Attempt:
        seed = int(np.random.default_rng().integers(0, 1_000_000))
        a = Attempt(uuid.uuid4().hex[:10], learner, exercise, 2000 + seed % 500, seed, time.time())
        self.save(a)
        return a

    def save(self, a: Attempt):
        json.dump(a.to_dict(), open(self._path(a.attempt_id), "w"), indent=1, default=float)

    def load(self, aid: str) -> Attempt:
        return Attempt(**json.load(open(self._path(aid))))

    def all(self) -> List[Dict]:
        out = []
        for f in sorted(os.listdir(self.root)):
            if f.endswith(".json"):
                d = json.load(open(os.path.join(self.root, f)))
                d.pop("events", None)
                out.append(d)
        return sorted(out, key=lambda d: d["started"])

    def progress(self, learner: str) -> Dict:
        att = [a for a in self.all() if a["learner"] == learner and a.get("score")]
        if not att:
            return {"learner": learner, "attempts": 0}
        sc = [a["score"] for a in att]
        return {"learner": learner, "attempts": len(att), "success_rate": float(np.mean([s["success"] for s in sc])),
                "series": [{"t": a["started"], "exercise": a["exercise"], **a["score"]} for a in att]}
