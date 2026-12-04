"""Curated knowledge layers: narrative episodes and concepts (AI-curated with sources; see knowledge/*.md).

They are retrieved lexically against the case file (themes + words). They are *notes*, not scripture: the
composer may refer to them but never quote them, and the UI labels them "Ananta notes".
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..paths import REPO_ROOT

_W = re.compile(r"[a-z]{3,}")
_STOP = set("the and for with that this from have has was were are his her their they them who what when which "
            "into about would could should been being also than then there over under after before".split())


def _words(s: str) -> set[str]:
    return {w for w in _W.findall(s.lower()) if w not in _STOP}


def _load(name: str) -> list[dict]:
    p = REPO_ROOT / "knowledge" / name
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _load_doctrinal() -> list[dict]:
    p = REPO_ROOT / "knowledge" / "doctrinal_map.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("questions", [])
    except Exception:
        return []


class Knowledge:
    def __init__(self):
        self.narratives = _load("narratives.jsonl")
        self.concepts = _load("concepts.jsonl")
        self.doctrines = _load_doctrinal()
        self._dw = [(_words(" ".join([q.get("question", ""), q.get("question_id", "").replace("-", " ")] +
                                     [p.get("position", "") for p in q.get("positions", [])])),
                     _words(q.get("question", "") + " " + q.get("question_id", "").replace("-", " ")), q)
                    for q in self.doctrines]
        self._nw = [(_words(" ".join(str(n.get(k, "")) for k in (
            "title", "circumstances", "ethical_conflict", "competing_obligations", "modern_parallels", "themes",
            "choices_made"))), set(t.lower() for t in n.get("themes", []))) for n in self.narratives]
        self._cw = [(_words(" ".join(str(c.get(k, "")) for k in (
            "english_glosses", "definition", "user_situation_triggers", "practical_relevance", "term_iast",
            "concept_id"))), c) for c in self.concepts]

    def match_narratives(self, themes: list[str], text: str, k: int = 2) -> list[dict]:
        tw = _words(text)
        th = {t.lower() for t in themes}
        scored = []
        for n, (words, nthemes) in zip(self.narratives, self._nw):
            s = 3.0 * len(th & nthemes) + 0.25 * len(tw & words)
            if s > 1.5:
                scored.append((s, n))
        scored.sort(key=lambda x: -x[0])
        return [n for _, n in scored[:k]]

    def match_concepts(self, themes: list[str], text: str, k: int = 2) -> list[dict]:
        tw = _words(text) | {t.lower() for t in themes}
        scored = []
        for words, c in self._cw:
            s = len(tw & words)
            if s >= 3:
                scored.append((s, c))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:k]]


    def match_doctrines(self, text: str, k: int = 1, min_score: float = 4.0) -> list[dict]:
        """Doctrinal questions on which schools disagree, matched to the person's question."""
        tw = _words(text)
        scored = []
        for words, qwords, q in self._dw:
            s = 2.0 * len(tw & qwords) + 0.2 * len(tw & words)
            if s >= min_score:
                scored.append((s, q))
        scored.sort(key=lambda x: -x[0])
        return [q for _, q in scored[:k]]


def doctrine_note(q: dict, prefer: str | None = None, max_positions: int = 6) -> str:
    pos = q.get("positions", [])
    if prefer:
        pl = prefer.lower()
        pos = sorted(pos, key=lambda p: 0 if pl and pl in (p.get("school", "") or "").lower() else 1)
    lines = [f"Question on which traditions differ: {q.get('question')}"]
    for p in pos[:max_positions]:
        kt = "; ".join(p.get("key_texts", [])[:2])
        lines.append(f"- {p.get('school')}: {p.get('position')}" + (f" (key texts: {kt})" if kt else ""))
    if len(pos) > max_positions:
        lines.append(f"- (and {len(pos) - max_positions} more positions in Ananta's doctrinal map)")
    return "\n".join(lines)


def narrative_note(n: dict) -> str:
    srcs = "; ".join(f"{s.get('edition', '')} {s.get('ref', '')}".strip() for s in n.get("sources", [])
                     if s.get("verified"))
    parts = [f"{n.get('title')} — {n.get('location', '')}",
             f"Situation: {n.get('circumstances', '')}",
             f"Dilemma: {n.get('ethical_conflict', '')}",
             f"Choices: {n.get('choices_made', '')}",
             f"Consequences: {n.get('consequences', '')}",
             f"Limits of the analogy: {n.get('analogy_limits', '')}"]
    if srcs:
        parts.append(f"Text locations: {srcs}")
    return "\n".join(p for p in parts if not p.endswith(": "))


def concept_note(c: dict) -> str:
    views = "; ".join(f"{v.get('school')}: {v.get('view')}" for v in c.get("school_views", [])[:4])
    mis = "; ".join(c.get("misunderstandings", [])[:2])
    out = f"{c.get('term_iast', c.get('concept_id'))} ({', '.join(c.get('english_glosses', [])[:3])}): {c.get('definition', '')}"
    if views:
        out += f"\nHow schools differ: {views}"
    if mis:
        out += f"\nCommon misreadings to avoid: {mis}"
    return out
