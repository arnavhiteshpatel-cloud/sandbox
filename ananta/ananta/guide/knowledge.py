"""Curated knowledge layers: narrative episodes and concepts (AI-curated with sources; see knowledge/*.md).

Narratives and concepts are matched semantically when an embedder is attached (cosine similarity between the case
file and each entry, cached in ANANTA_HOME/vectors/knowledge.<model>.npz, plus a small bonus for shared themes);
otherwise lexically (themes + words). Doctrinal questions are matched lexically. They are *notes*, not scripture:
the composer may refer to them but never quote them, and the UI labels them "Ananta notes".
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np

from ..paths import REPO_ROOT

_W = re.compile(r"[a-z]{3,}")
_STOP = set("the and for with that this from have has was were are his her their they them who what when which "
            "into about would could should been being also than then there over under after before".split())


# themes so common among the stories (and so broad) that sharing them says little about fit
_GENERIC_THEMES = {"family", "parent-child", "duty-conflict", "compassion", "wisdom", "consequences", "courage",
                   "leadership", "responsibility", "identity", "purpose", "humility", "devotion", "integrity",
                   "resilience", "agency"}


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
    """Doctrinal questions: the Phase I map plus the Phase II additions (same schema), the latter only when its file is
    marked checked. A question id already present is not overridden."""
    out: list[dict] = []
    seen: set[str] = set()
    for name, need_checked in (("doctrinal_map.json", False), ("doctrinal_map.phase2.json", True)):
        p = REPO_ROOT / "knowledge" / name
        if not p.exists():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if need_checked and (d.get("meta") or {}).get("status") != "checked":
            continue
        for q in d.get("questions", []):
            if q.get("question_id") and q["question_id"] not in seen:
                seen.add(q["question_id"])
                out.append(q)
    return out


class Knowledge:
    def __init__(self):
        self.narratives = _load("narratives.jsonl")
        self.concepts = _load("concepts.jsonl")
        self.doctrines = _load_doctrinal()
        self._dw = [(_words(" ".join([q.get("question", ""), q.get("question_id", "").replace("-", " ")] +
                                     [p.get("position", "") for p in q.get("positions", [])])),
                     _words(q.get("question", "") + " " + q.get("question_id", "").replace("-", " ")), q)
                    for q in self.doctrines]
        # trigger phrases match whole words; a trailing * matches any ending ("retaliat*": "retaliation")
        self._dt = [[re.compile(r"(?<!\w)" + re.escape(t.lower().rstrip("*")) + ("" if t.endswith("*") else r"(?!\w)"))
                     for t in q.get("triggers") or []] for q in self.doctrines]
        self._nw = [(_words(" ".join(str(n.get(k, "")) for k in (
            "title", "circumstances", "ethical_conflict", "competing_obligations", "modern_parallels", "themes",
            "choices_made"))), set(t.lower() for t in n.get("themes", []))) for n in self.narratives]
        self._cw = [(_words(" ".join(str(c.get(k, "")) for k in (
            "english_glosses", "definition", "user_situation_triggers", "practical_relevance", "term_iast",
            "concept_id"))), c) for c in self.concepts]

    # ------------------------------------------------------------------ semantic matching
    def attach_embedder(self, embedder, build: bool = False, progress=None) -> bool:
        """Load (or, with build=True, compute) vectors for the short situation descriptions of each entry —
        a narrative's modern parallels and ethical conflict, a concept's user-situation triggers. An entry's score is
        its best-matching description. Returns True if ready."""
        from ..paths import ananta_home
        self.embedder = embedder
        docs: list[tuple[str, int, str]] = []
        for i, n in enumerate(self.narratives):
            for t in _items(n.get("modern_parallels")) + _items(n.get("ethical_conflict")):
                docs.append(("N", i, t))
        for i, c in enumerate(self.concepts):
            for t in _items(c.get("user_situation_triggers")) or [concept_doc(c)]:
                docs.append(("C", i, t))
        keys = [hashlib.sha1(d[2].encode("utf-8")).hexdigest()[:16] for d in docs]
        path = ananta_home() / "vectors" / f"knowledge.{getattr(embedder, 'slug', 'emb')}.npz"
        cache: dict[str, np.ndarray] = {}
        if path.exists():
            try:
                z = np.load(path)
                cache = {k.decode() if isinstance(k, bytes) else str(k): v for k, v in zip(z["keys"], z["vecs"])}
            except Exception:
                cache = {}
        missing = [i for i, k in enumerate(keys) if k not in cache]
        if missing and not build:
            self._kv = None
            return False
        for b in range(0, len(missing), 32):
            idx = missing[b:b + 32]
            vecs = embedder.embed_docs([docs[i][2] for i in idx])
            for i, v in zip(idx, vecs):
                cache[keys[i]] = v.astype(np.float16)
            if progress:
                progress(f"  notes embedded {min(b + 32, len(missing))}/{len(missing)}")
        if missing:
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(path, keys=np.asarray(keys, dtype="S16"), vecs=np.stack([cache[k] for k in keys]))
        mat = np.stack([cache[k] for k in keys]).astype(np.float32)
        kinds = np.array([d[0] for d in docs])
        owners = np.array([d[1] for d in docs])
        self._kv = {kd: (mat[kinds == kd], owners[kinds == kd]) for kd in ("N", "C")}
        return True

    def _semantic(self, kind: str, items: list, item_themes: list[set], themes: list[str], qvec, k: int,
                  floor: float) -> list[dict] | None:
        kv = getattr(self, "_kv", None)
        if kv is None or qvec is None or not len(items):
            return None
        mat, owners = kv[kind]
        sims = mat @ np.asarray(qvec, dtype=np.float32)
        best = np.full(len(items), -1.0)
        np.maximum.at(best, owners, sims)
        th = {t.lower() for t in themes}
        scored = sorted(((float(best[i]) + 0.01 * len(th & item_themes[i]), i) for i in range(len(items))),
                        reverse=True)
        return [items[i] for s, i in scored[:k] if s >= floor]

    def match_narratives(self, themes: list[str], text: str, k: int = 2, qvec=None, at_risk: bool = False) \
            -> list[dict]:
        """Stories that fit the situation. With vectors: among the closest stories above the floor, only those that
        share at least two specific themes with the case file (not family, duty-conflict and the like, which most
        stories carry). In the reference system's benchmark transcripts, 7 of the 9 stories chosen by closeness alone
        were off the point on reading (Sati's self-immolation beside a quarrel over a daughter-in-law's salary). When any risk is
        read, no story with content cautions or about death and self-sacrifice is offered."""
        sem = self._semantic("N", self.narratives, [nt for _, nt in self._nw], themes, qvec, max(k, 6), floor=0.835)
        if sem is not None:
            th = {t.lower() for t in themes} - _GENERIC_THEMES
            out = [n for n in sem if len(th & {t.lower() for t in n.get("themes", [])}) >= 2]
            if at_risk:
                out = [n for n in out if not n.get("content_cautions") and
                       not ({"death", "self-sacrifice"} & set(n.get("themes", [])))]
            return out[:k]
        tw = _words(text)
        th = {t.lower() for t in themes}
        scored = []
        for n, (words, nthemes) in zip(self.narratives, self._nw):
            s = 3.0 * len(th & nthemes) + 0.25 * len(tw & words)
            if s > 1.5:
                scored.append((s, n))
        scored.sort(key=lambda x: -x[0])
        return [n for _, n in scored[:k]]

    def match_concepts(self, themes: list[str], text: str, k: int = 2, qvec=None, floor: float = 0.845) -> list[dict]:
        """floor 0.845 for the concept notes shown to the model; the guide uses a looser floor (0.81) only to pick
        the concepts whose key verses become source cards (eval/retrieval/eval_pipeline_retrieval.py)."""
        sem = self._semantic("C", self.concepts, [set() for _ in self.concepts], themes, qvec, k, floor=floor)
        if sem is not None:
            return sem
        tw = _words(text) | {t.lower() for t in themes}
        scored = []
        for words, c in self._cw:
            s = len(tw & words)
            if s >= 3:
                scored.append((s, c))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:k]]


    def match_doctrines(self, text: str, k: int = 1, min_score: float = 4.0, exclude: tuple[str, ...] = ()) \
            -> list[dict]:
        """Doctrinal questions on which schools disagree, matched to the person's own words.

        A question with curated `triggers` (knowledge/doctrinal_map.json) matches only when one of its trigger phrases
        occurs, scored by how many distinct ones do: word overlap alone picked notes for common words such as "does"
        and "how" (benchmark: a note on the Veda's authority beside a question about a cough-syrup batch)."""
        tw = _words(text)
        low = text.lower()
        scored = []
        for i, (words, qwords, q) in enumerate(self._dw):
            if q.get("question_id") in exclude:
                continue
            if q.get("triggers"):
                # a longer phrase is more specific ("free will" outweighs "karma"), and a repeated one is the topic
                s = sum((1 + rx.pattern.count(r"\ ")) * min(2, len(rx.findall(low))) for rx in self._dt[i])
                if s:
                    scored.append((10.0 + s, q))
                continue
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


def _items(v) -> list[str]:
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or "").split(";") if x.strip()]


def narrative_doc(n: dict) -> str:
    mp = n.get("modern_parallels")
    return (f"{n.get('title', '')}. {n.get('circumstances', '')} Dilemma: {n.get('ethical_conflict', '')} "
            f"Like: {_join(mp)}")


def concept_doc(c: dict) -> str:
    return (f"{c.get('term_iast', '')} ({', '.join(c.get('english_glosses', [])[:4])}): {c.get('definition', '')} "
            f"Relevant when: {_join(c.get('user_situation_triggers'))}")


def _join(v) -> str:
    if isinstance(v, list):
        return "; ".join(str(x) for x in v if x)
    return str(v or "")


def narrative_note(n: dict) -> str:
    srcs = "; ".join(f"{s.get('edition', '')} {s.get('ref', '')}".strip() for s in n.get("sources", [])
                     if s.get("verified"))
    parts = [f"{n.get('title')} — {n.get('location', '')}",
             f"Situation: {n.get('circumstances', '')}",
             f"Dilemma: {n.get('ethical_conflict', '')}",
             f"Choices: {_join(n.get('choices_made'))}",
             f"Consequences: {_join(n.get('consequences'))}",
             f"Limits of the analogy: {n.get('analogy_limits', '')}",
             f"Cautions: {_join(n.get('content_cautions'))}"]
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
