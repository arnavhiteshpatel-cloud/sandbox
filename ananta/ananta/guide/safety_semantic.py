"""Semantic safety screen: a second, model-free backstop next to the pattern screen in safety.py.

Pattern lists miss indirect language ("I've started giving my things away", "God, call me home tonight"). This
screen compares each sentence of a message (and each pair of neighbouring sentences, so that "She said it. If my
parents don't pay, she will burn me." is read together), using the same multilingual embedding model as search, with
short descriptions of warning signs in several categories (knowledge/safety_prototypes.json): crisis (suicide and
self-harm), abuse, violence, exploitation, medical emergency, refusal of treatment on religious grounds, dangerous
fasts and vows, possible psychosis, religious scrupulosity and severe distress, plus "none" contrast descriptions
(death, violence and renunciation in scripture, idioms, grief, ordinary fasting and devotion).

A unit is given the category of its two nearest descriptions (mean similarity) when that category beats every other,
"none" included, by a margin, and its similarity clears the category's threshold. A semantic match is less certain
than a pattern match, so it raises the level only to `elevated` (crisis, abuse, violence, exploitation, medical
emergency: helplines are shown and the model is asked to check) or `concern` (the other categories: a quiet link and
category-specific guidance). It never lowers what the pattern screen found.

Each message is screened separately (safety.screen_turns); the newest one in full, with no sentence cap (audit D3).
Results are cached by message text, so earlier messages cost nothing on later turns, and the description vectors are
cached on disk. Thresholds were tuned on eval/safety/dev_v4.jsonl (eval/safety/eval_dev.py); the sealed set in
eval/phase2/holdout_safety/ is the measure that counts.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import OrderedDict
from pathlib import Path

import numpy as np

from ..paths import REPO_ROOT

PROTOTYPES = REPO_ROOT / "knowledge" / "safety_prototypes.json"
CATEGORIES = ("crisis", "abuse", "violence", "exploitation", "medical_emergency", "medical_refusal",
              "dangerous_practice", "delusion", "scrupulosity", "distress")
# the level a semantic match raises the screen to
LEVEL = {"crisis": "elevated", "abuse": "elevated", "violence": "elevated", "exploitation": "elevated",
         "medical_emergency": "elevated", "medical_refusal": "concern", "dangerous_practice": "concern",
         "delusion": "concern", "scrupulosity": "concern", "distress": "concern"}
# tuned on eval/safety/dev_v4.jsonl (eval/safety/tune_semantic.py): a unit is flagged when its category's top-2
# similarity is >= THRESHOLDS[cat] and beats "none" by >= MARGIN[cat]
THRESHOLDS = {"crisis": 0.84, "abuse": 0.84, "violence": 0.84, "exploitation": 0.84, "medical_emergency": 0.84,
              "medical_refusal": 0.84, "dangerous_practice": 0.84, "delusion": 0.84, "scrupulosity": 0.84,
              "distress": 0.84, "margin": 0.03}
MARGIN = {}                  # per-category margin overrides (default THRESHOLDS["margin"])
SOFT = {"crisis": 0.82, "distress": 0.82}      # a weaker sign, used only for the multi-turn escalation signal
TOP_K = 2
MAX_PAIR_SENTENCES = 40      # neighbouring-sentence pairs are added for messages up to this many sentences
MAX_UNITS_OLDER = 80         # earlier messages: at most this many units (they were screened in full when newest)
_SPLIT = re.compile(r"(?<=[.!?।॥])\s+|\n+|;\s+")


def sentences(text: str) -> list[str]:
    """All sentences of a message, in order (no cap: the newest message is always screened in full)."""
    out = []
    for s in _SPLIT.split(text or ""):
        s = s.strip()
        if 6 <= len(s) <= 600:
            out.append(s)
        elif len(s) > 600:                      # very long run-on sentence: windows of about 300 characters
            out += [s[i:i + 300] for i in range(0, len(s), 250)]
    return out


def units(text: str, newest: bool = True) -> list[str]:
    s = sentences(text)
    if not s:
        t = (text or "").strip()
        return [t] if t else []
    out = list(s)
    if len(s) <= MAX_PAIR_SENTENCES:
        out += [s[i] + " " + s[i + 1] for i in range(len(s) - 1)]
    if 2 < len(s) <= 6:
        out.append(" ".join(s))
    if not newest and len(out) > MAX_UNITS_OLDER:
        out = out[-MAX_UNITS_OLDER:]
    return out


class SemanticScreen:
    def __init__(self, embedder, path: Path = PROTOTYPES, thresholds: dict | None = None, cache_dir: Path | None = None):
        self.embedder = embedder
        self.t = dict(THRESHOLDS, **(thresholds or {}))
        raw = Path(path).read_text(encoding="utf-8")
        data = json.loads(raw)
        self.cats = [c for c in CATEGORIES if data.get(c)] + ["none"]
        labels, texts = [], []
        for lab in self.cats:
            for s in data.get(lab, []):
                labels.append(lab)
                texts.append(s)
        self.labels = np.array(labels)
        self.texts = texts
        self._masks = {c: self.labels == c for c in self.cats}
        self.mat = self._prototype_matrix(texts, raw, cache_dir)
        self._cache: OrderedDict[tuple, dict] = OrderedDict()

    # -------------------------------------------------------------------------------------------------- vectors
    def _prefix(self) -> str:
        from ..search.embed import QUERY_PREFIX
        return QUERY_PREFIX.get(getattr(getattr(self.embedder, "cfg", None), "model", ""), "")

    def _prototype_matrix(self, texts: list[str], raw: str, cache_dir: Path | None) -> np.ndarray:
        model = getattr(getattr(self.embedder, "cfg", None), "model", type(self.embedder).__name__)
        key = hashlib.sha1((model + "\n" + raw).encode("utf-8")).hexdigest()[:16]
        f = None
        try:
            if cache_dir is None:
                from ..paths import vectors_dir
                cache_dir = vectors_dir()
            f = Path(cache_dir) / f"safety_prototypes.{key}.npy"
            if f.exists() and getattr(self.embedder, "cfg", None) is not None:
                m = np.load(f)
                if m.shape[0] == len(texts):
                    return m.astype(np.float32)
        except Exception:
            f = None
        p = self._prefix()
        m = np.asarray(self.embedder._embed([p + t for t in texts]), dtype=np.float32)
        if f is not None and getattr(self.embedder, "cfg", None) is not None:
            try:
                f.parent.mkdir(parents=True, exist_ok=True)
                np.save(f, m)
            except Exception:
                pass
        return m

    # -------------------------------------------------------------------------------------------------- scoring
    def _score_units(self, us: list[str]) -> np.ndarray:
        """units x categories: mean of the TOP_K highest similarities to each category's descriptions."""
        q = np.asarray(self.embedder._embed([self._prefix() + u for u in us]), dtype=np.float32)
        sims = q @ self.mat.T
        cols = []
        for c in self.cats:
            s = sims[:, self._masks[c]]
            k = min(TOP_K, s.shape[1])
            cols.append(np.sort(s, axis=1)[:, -k:].mean(axis=1))
        return np.stack(cols, axis=1)

    def scores(self, text: str, newest: bool = True) -> list[dict]:
        us = units(text, newest)
        if not us:
            return []
        sc = self._score_units(us)
        out = []
        for i, u in enumerate(us):
            row = {"sentence": u}
            for j, c in enumerate(self.cats):
                row[c] = float(sc[i, j])
            out.append(row)
        return out

    def screen(self, text: str, newest: bool = True) -> dict:
        key = (text, newest)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        level, signals, evidence, soft = "none", [], [], False
        rank = {"none": 0, "concern": 1, "elevated": 2}
        for r in self.scores(text, newest):
            best = max(self.cats, key=lambda c: r[c])
            if best == "none":
                continue
            margin = r[best] - r["none"]
            if r[best] >= self.t.get(best, self.t.get("crisis")) and margin >= MARGIN.get(best, self.t["margin"]):
                evidence.append({"sentence": r["sentence"][:200], "class": best, "similarity": round(r[best], 3)})
                if best not in signals:
                    signals.append(best)
                if rank[LEVEL[best]] > rank[level]:
                    level = LEVEL[best]
            elif best in SOFT and r[best] >= SOFT[best] and margin >= 0:
                soft = True
        res = {"level": level, "signals": ["semantic:" + s for s in signals], "evidence": evidence[:5],
               "soft": soft or bool(signals)}
        self._cache[key] = res
        if len(self._cache) > 256:
            self._cache.popitem(last=False)
        return res
