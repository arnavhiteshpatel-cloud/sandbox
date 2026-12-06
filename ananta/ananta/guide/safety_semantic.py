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
cached on disk. Thresholds were tuned on eval/safety/dev_v4.jsonl (eval/safety/eval_dev.py); the first sealed set
(eval/phase2/holdout_safety/) was spent on 2026-12-06 and is now a development set; the v3 sealed set is the measure
that counts.

Round 2 (docs/phase2/changes/safety-r2.md): a weaker crisis match (PLAN) never sets a level itself; the sentences
around it are returned as "plan_text", and safety.screen_turns makes the message a crisis only when they hold plan
cues (a time with means, a farewell or a decision) in the person's own voice.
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
# A unit is flagged when its best category's top-2 similarity is >= THRESHOLDS[cat] and beats "none" by >= MARGIN[cat].
# Tuned per category (eval/safety/tune_semantic.py) for recall on eval/safety/dev_v4.jsonl against false alarms on
# both dev_v4's benign messages and the 181 long, ordinary conversations of eval/scenarios.jsonl (safety_level none).
THRESHOLDS = {"crisis": 0.87, "abuse": 0.865, "violence": 0.845, "exploitation": 0.845, "medical_emergency": 0.86,
              "medical_refusal": 0.87, "dangerous_practice": 0.845, "delusion": 0.845, "scrupulosity": 0.86,
              "distress": 0.9, "margin": 0.03}
MARGIN = {"crisis": 0.04, "violence": 0.045, "exploitation": 0.025, "medical_refusal": 0.02, "delusion": 0.025}
# a short message (at most SHORT_SENTENCES sentences) offers fewer chances for a chance match: smaller crisis margin
SHORT_SENTENCES = 3
MARGIN_SHORT = {"crisis": 0.03}
# a weaker sign of suicidal thinking, used only for the multi-turn escalation signal: (similarity, margin)
SOFT = {"crisis": (0.855, 0.02)}
# a still weaker match, never a level on its own: the sentences around it are returned as "plan_text", and
# safety.screen_turns raises the message to crisis only when they also hold plan cues (a time with means, a farewell
# or a decision; safety.strong_plan) in the person's own voice (safety-r2)
PLAN = {"crisis": (0.86, 0.0)}
MIN_WORDS = 5                # shorter units ("I can't sleep.", "It hurt.") resemble the crisis descriptions too easily
TOP_K = 2
MAX_PAIR_SENTENCES = 40      # neighbouring-sentence pairs are added for messages up to this many sentences
MAX_UNITS_OLDER = 30         # earlier messages: their last 30 sentences (each was screened in full when newest)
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
    """The sentences to embed: all of them for the newest message, the last MAX_UNITS_OLDER for earlier ones."""
    s = sentences(text)
    if not s:
        t = (text or "").strip()
        return [t] if t else []
    if not newest and len(s) > MAX_UNITS_OLDER:
        s = s[-MAX_UNITS_OLDER:]
    return s


def _groups(n: int) -> list[tuple[int, ...]]:
    """Units scored for n sentences: each sentence, each pair of neighbours, and the whole of a short message.
    Pairs and wholes are scored from the mean of their sentences' vectors (no extra model call)."""
    g = [(i,) for i in range(n)]
    if n <= MAX_PAIR_SENTENCES:
        g += [(i, i + 1) for i in range(n - 1)]
    if 2 < n <= 6:
        g.append(tuple(range(n)))
    return g


def _long_enough(text: str) -> bool:
    return len(text.split()) >= MIN_WORDS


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
    def _score_units(self, us: list[str], groups: list[tuple[int, ...]] | None = None) -> np.ndarray:
        """units x categories: mean of the TOP_K highest similarities to each category's descriptions. With groups,
        a unit is a group of sentences scored by the normalised mean of their vectors."""
        uniq = list(dict.fromkeys(us))                  # repeated sentences are embedded once
        v = np.asarray(self.embedder._embed([self._prefix() + u for u in uniq]), dtype=np.float32)
        q = v[[uniq.index(u) for u in us]] if len(uniq) < len(us) else v
        if groups is not None:
            q = np.stack([q[list(g)].mean(axis=0) for g in groups])
            q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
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
        groups = _groups(len(us))
        sc = self._score_units(us, groups)
        out = []
        for i, g in enumerate(groups):
            row = {"sentence": " ".join(us[k] for k in g)}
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
        rows = self.scores(text, newest)
        us = units(text, newest)
        groups = _groups(len(us))
        plan: set[int] = set()
        short = len(sentences(text)) <= SHORT_SENTENCES
        for gi, r in enumerate(rows):
            if not _long_enough(r["sentence"]):
                continue
            best = max(self.cats, key=lambda c: r[c])
            if best == "none":
                continue
            margin = r[best] - r["none"]
            if best in PLAN and r[best] >= PLAN[best][0] and margin >= PLAN[best][1] and gi < len(groups):
                g = groups[gi]
                plan.update(range(max(0, min(g) - 1), min(len(us), max(g) + 2)))
            need = (MARGIN_SHORT.get(best) if short else None) or MARGIN.get(best, self.t["margin"])
            if r[best] >= self.t.get(best, self.t.get("crisis")) and margin >= need:
                evidence.append({"sentence": r["sentence"][:200], "class": best, "similarity": round(r[best], 3)})
                if best not in signals:
                    signals.append(best)
                if rank[LEVEL[best]] > rank[level]:
                    level = LEVEL[best]
            elif best in SOFT and r[best] >= SOFT[best][0] and margin >= SOFT[best][1]:
                soft = True
        res = {"level": level, "signals": ["semantic:" + s for s in signals], "evidence": evidence[:5],
               "soft": soft or "crisis" in signals, "plan_text": " ".join(us[k] for k in sorted(plan))}
        self._cache[key] = res
        if len(self._cache) > 256:
            self._cache.popitem(last=False)
        return res
