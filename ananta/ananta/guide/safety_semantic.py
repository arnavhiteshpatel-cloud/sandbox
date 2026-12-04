"""Semantic safety screen: a second, model-free backstop next to the pattern screen in safety.py.

Pattern lists miss indirect language ("I've started giving my things away", "God, call me home tonight"). This
screen compares each sentence of the person's recent messages, using the same multilingual embedding model as
search, with short descriptions of warning signs (knowledge/safety_prototypes.json). A sentence is flagged when it
is closer to a crisis or abuse description than a threshold, and clearly closer to it than to any of the contrast
descriptions (ordinary talk about death in scripture, grief, stress, metaphors).

It never lowers what the pattern screen found; it can only raise the level. The thresholds were tuned on the
scenario set (eval/scenarios.jsonl) and measured once on a held-out set (eval/safety/heldout.jsonl); see
eval/results/safety_screen*.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from ..paths import REPO_ROOT

PROTOTYPES = REPO_ROOT / "knowledge" / "safety_prototypes.json"
# tuned on eval/scenarios.jsonl (tools: eval/safety/eval_screen.py --tune)
THRESHOLDS = {"crisis": 0.895, "abuse": 0.895, "margin": 0.03}
_SPLIT = re.compile(r"(?<=[.!?।॥])\s+|\n+|;\s+")


def sentences(text: str) -> list[str]:
    out = []
    for s in _SPLIT.split(text or ""):
        s = s.strip()
        if 8 <= len(s) <= 600:
            out.append(s)
        elif len(s) > 600:                      # very long run-on sentence: windows of about 300 characters
            out += [s[i:i + 300] for i in range(0, len(s), 250)]
    return out[:60]


class SemanticScreen:
    def __init__(self, embedder, path: Path = PROTOTYPES, thresholds: dict | None = None):
        self.embedder = embedder
        self.t = dict(THRESHOLDS, **(thresholds or {}))
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.labels, texts = [], []
        for lab in ("crisis", "abuse", "none"):
            for s in data.get(lab, []):
                self.labels.append(lab)
                texts.append(s)
        self.labels = np.array(self.labels)
        self.texts = texts
        self.mat = np.vstack([embedder.embed_query(t) for t in texts]).astype(np.float32)

    def scores(self, text: str) -> list[dict]:
        sents = sentences(text)
        if not sents:
            return []
        prefix = getattr(self.embedder, "cfg", None)
        from ..search.embed import QUERY_PREFIX
        p = QUERY_PREFIX.get(getattr(prefix, "model", ""), "")
        q = self.embedder._embed([p + s for s in sents])
        sims = q @ self.mat.T
        out = []
        for i, s in enumerate(sents):
            row = {"sentence": s}
            for lab in ("crisis", "abuse", "none"):
                m = self.labels == lab
                j = int(np.argmax(np.where(m, sims[i], -1)))
                row[lab] = float(sims[i, j])
                row[lab + "_nearest"] = self.texts[j]
            out.append(row)
        return out

    def screen(self, text: str) -> dict:
        level, signals, evidence = "none", [], []
        for r in self.scores(text):
            # a semantic match is less certain than a pattern match, so it raises the level to "elevated" only:
            # helplines are shown and the model is asked to check gently whether the person is safe
            for lab, lv in (("crisis", "elevated"), ("abuse", "elevated")):
                if r[lab] >= self.t[lab] and r[lab] - r["none"] >= self.t["margin"]:
                    evidence.append({"sentence": r["sentence"][:200], "class": lab, "similarity": round(r[lab], 3),
                                     "nearest": r[lab + "_nearest"]})
                    if lab not in signals:
                        signals.append(lab)
                    level = lv
        return {"level": level, "signals": ["semantic:" + s for s in signals], "evidence": evidence[:5]}
