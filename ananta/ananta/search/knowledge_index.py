"""Situation / concept layer for retrieval (Phase II; docs/phase2/changes/retrieval.md, knowledge/phase2/SPEC.md).

Bridges how people describe their lives ("obsessed with getting promoted", "dhokha diya") to the passages a teacher
would reach for, through the curated, library-checked knowledge files — never by keyword lists:

  knowledge/situations*.jsonl      life situations: phrasings, underlying questions, concepts, curated loci + `why`,
                                   practical wisdom, pitfalls
  knowledge/loci/*.jsonl           reading notes per locus: plain meaning, applies_to situations, cautions, concepts
  knowledge/concept_relations.jsonl  the concept graph (remedy_for, means_to, part_of, leads_to …)
  knowledge/concepts*.jsonl        concepts with user-situation triggers

Situation phrasings, titles and underlying questions, and each locus note's plain meaning and applies_to situations,
are embedded with the library's embedder (multilingual-e5; cache ANANTA_HOME/vectors/kindex.<model>.npz). At query
time the case file (summary, underlying question, values in tension, the person's own words) is matched to the
nearest situations and notes; their curated loci become retrieval candidates carrying a rationale (the curator's
`why`), and the concepts they carry are expanded one hop through the concept graph.

Only entries whose `status` is in the configured set are used (default: checked only;
ANANTA_KNOWLEDGE_STATUS=draft,checked adds drafts for experiments).
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

from ..paths import REPO_ROOT, vectors_dir

DEFAULT_STATUS = ("checked",)  # runtime uses checked entries only (LEDGER decision); ANANTA_KNOWLEDGE_STATUS=draft,checked for experiments
USE_WEIGHT = {"primary": 1.0, "supporting": 0.8, "contrast": 0.45}
# concept-graph edges followed from an active concept, with the weight passed on (one hop)
EDGE_WEIGHT = {("remedy_for", "in"): 0.8,    # X remedy_for ACTIVE  → X
               ("means_to", "in"): 0.6,      # X means_to ACTIVE    → X
               ("part_of", "out"): 0.5,      # ACTIVE part_of Y     → Y
               ("part_of", "in"): 0.4,       # X part_of ACTIVE     → X
               ("depends_on", "out"): 0.4,
               ("leads_to", "in"): 0.35}     # X leads_to ACTIVE    → X (the cause behind the active concept)
# works whose concepts.jsonl key-verse numbering is the library's (MBh key loci there are BORI-numbered)
_KEY_LOCI_WORKS = re.compile(r"^(?:bhagavad-gita|yoga-sutra|[a-z-]+-upanishad)$")


def status_filter() -> tuple[str, ...]:
    env = os.environ.get("ANANTA_KNOWLEDGE_STATUS")
    if env:
        return tuple(s.strip() for s in env.split(",") if s.strip())
    return DEFAULT_STATUS


def _load_jsonl(pattern: str) -> list[dict]:
    out = []
    for f in sorted(glob.glob(str(REPO_ROOT / "knowledge" / pattern))):
        try:
            for line in open(f, encoding="utf-8"):
                line = line.strip()
                if line and not line.startswith("//"):
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        except OSError:
            pass
    return out


def _key(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def _norm_ref(ref) -> str:
    return str(ref or "").strip().replace("–", "-").replace(":", ".")


_LEX_W = re.compile(r"[a-z]{3,}")
_LEX_STOP = frozenset("the and for that this with from have they them their what when which would could should there "
                      "these those into about does said says your more also than then only such very been were will "
                      "shall just like feel want know dont really even still much because how who why can not but all "
                      "our out are was has had you she her him his its it's i'm i've didn't don't can't won't one get "
                      "got now any some way being make made other over own same too yes yet ever never every most many"
                      .split())


_LEX_RAW = re.compile(r"[^\W\d_]+(?:'[a-z]+)?")


def lex_tokens(text: str) -> list[str]:
    """Content words for situation BM25 (retrieval-3): lower-cased words, English stop words dropped, then each
    word folded to the library's phonetic key (textutil.fold: 'Kṣamā' = 'kshama', 'dharm' = 'dharma'), 3+ letters,
    cut to 6 letters (a crude stem: 'inheritance'/'inherited' -> 'inhert')."""
    from ..textutil import fold
    out = []
    for w in _LEX_RAW.findall(str(text or "").lower()):
        if w in _LEX_STOP:
            continue
        f = fold(w).replace(" ", "")
        if len(f) >= 3 and _LEX_W.fullmatch(f):
            out.append(f[:6])
    return out


class _BM25:
    """Okapi BM25 over one bag of words per owner (k1 1.2, b .75); query terms counted once."""

    def __init__(self, docs: list[list[str]], k1: float = 1.2, b: float = 0.75):
        self.n = len(docs)
        self.len = np.array([len(d) for d in docs], dtype=np.float32)
        avg = float(self.len.mean()) if self.n else 1.0
        self.norm = k1 * (1 - b + b * self.len / (avg or 1.0))
        self.k1 = k1
        df: dict[str, int] = defaultdict(int)
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        for i, d in enumerate(docs):
            tf: dict[str, int] = defaultdict(int)
            for w in d:
                tf[w] += 1
            for w, f in tf.items():
                df[w] += 1
                self.postings[w].append((i, f))
        self.idf = {w: float(np.log(1 + (self.n - c + 0.5) / (c + 0.5))) for w, c in df.items()}

    def scores(self, terms) -> np.ndarray:
        out = np.zeros(self.n, dtype=np.float32)
        for w in set(terms):
            idf = self.idf.get(w)
            if idf is None:
                continue
            for i, f in self.postings[w]:
                out[i] += idf * f * (self.k1 + 1) / (f + self.norm[i])
        return out


# situation fields read by the lexical matcher (the curated descriptions of the life situation; not the loci)
LEX_FIELDS = ("title", "phrasings", "underlying_questions", "tensions")


@dataclass
class Candidate:
    work_id: str
    ref: str
    ref_end: str | None
    score: float
    via: str                                  # situation:<id> | note | concept:<id>
    why: str = ""
    caution: str = ""
    note: dict | None = None                  # the locus reading note, if one exists
    extra: dict = field(default_factory=dict)


class KnowledgeIndex:
    def __init__(self, statuses: tuple[str, ...] | None = None, embedder=None):
        self.statuses = tuple(statuses) if statuses else status_filter()
        ok = lambda r: (r.get("status") or "draft") in self.statuses          # noqa: E731
        self.notes = [n for n in _load_jsonl("loci/*.jsonl") if ok(n) and n.get("work_id") and n.get("ref")]
        self.situations = [s for s in _load_jsonl("situations*.jsonl") if ok(s) and s.get("situation_id")]
        self.relations = [r for r in _load_jsonl("concept_relations*.jsonl") if ok(r)]
        self.concepts = {c["concept_id"]: c for c in _load_jsonl("concepts*.jsonl") if c.get("concept_id")}
        # extra phrasings for existing situations (knowledge/phrasings*.jsonl: {situation_id, phrasings, status}),
        # e.g. retrieval-2's narrative-register phrasings; like every entry, used only when their status is allowed
        # (the runtime default, checked, ignores drafts until independently checked)
        self.extra_phrasings: dict[str, list[str]] = defaultdict(list)
        for r in _load_jsonl("phrasings*.jsonl"):
            if ok(r) and r.get("situation_id"):
                self.extra_phrasings[r["situation_id"]] += [str(x) for x in r.get("phrasings") or [] if x]
        self.embedder = embedder
        self._note_at: dict[tuple[str, str], list[int]] = defaultdict(list)
        for i, n in enumerate(self.notes):
            self._note_at[(n["work_id"], _norm_ref(n["ref"]))].append(i)
        self._notes_by_concept: dict[str, list[int]] = defaultdict(list)
        for i, n in enumerate(self.notes):
            for c in n.get("concepts") or []:
                self._notes_by_concept[c].append(i)
        self._out_edges: dict[str, list[dict]] = defaultdict(list)
        self._in_edges: dict[str, list[dict]] = defaultdict(list)
        for r in self.relations:
            self._out_edges[r.get("from")].append(r)
            self._in_edges[r.get("to")].append(r)
        self._docs = self._make_docs()
        self._mat: np.ndarray | None = None
        # retrieval-3: the curators' `why` of each situation locus, embedded separately so that a cache without them
        # (vectors built before retrieval-3) leaves the rest of the index working; see situation_candidates(order=)
        self._wdocs = [(i, j, str(l["why"]).strip()) for i, s in enumerate(self.situations)
                       for j, l in enumerate(s.get("loci") or []) if l.get("why") and str(l["why"]).strip()]
        self._wmat: np.ndarray | None = None
        self._wrow: dict[tuple[int, int], int] = {}

    # ---------------------------------------------------------------- documents to embed
    def _make_docs(self) -> list[tuple[str, int, str]]:
        docs: list[tuple[str, int, str]] = []
        for i, s in enumerate(self.situations):
            for t in ([s.get("title")] + list(s.get("phrasings") or []) + list(s.get("underlying_questions") or []) +
                      self.extra_phrasings.get(s["situation_id"], [])):
                if t and str(t).strip():
                    docs.append(("S", i, str(t).strip()))
        for i, n in enumerate(self.notes):
            docs.append(("L", i, f"{n.get('title', '')}. {n.get('plain', '')}".strip()))
            for a in n.get("applies_to") or []:
                sit = a.get("situation") if isinstance(a, dict) else str(a)
                if sit:
                    docs.append(("L", i, str(sit)))
        cids = list(self.concepts)
        self._concept_ids = cids
        for i, cid in enumerate(cids):
            c = self.concepts[cid]
            trig = c.get("user_situation_triggers") or []
            trig = trig if isinstance(trig, list) else [t for t in str(trig).split(";") if t.strip()]
            for t in trig[:8]:
                docs.append(("C", i, str(t).strip()))
        return docs

    def _path(self):
        return vectors_dir() / f"kindex.{getattr(self.embedder, 'slug', 'emb')}.npz"

    def attach(self, embedder=None, build: bool = False, progress=None) -> bool:
        """Load (or with build=True compute) the vectors. Returns True when semantic matching is ready."""
        if embedder is not None:
            self.embedder = embedder
        if self.embedder is None:
            return False
        keys = [_key(d[2]) for d in self._docs]
        cache: dict[str, np.ndarray] = {}
        p = self._path()
        if p.exists():
            try:
                z = np.load(p)
                cache = {(k.decode() if isinstance(k, bytes) else str(k)): v for k, v in zip(z["keys"], z["vecs"])}
            except Exception:
                cache = {}
        missing = [i for i, k in enumerate(keys) if k not in cache]
        if missing and not build:
            # a few new entries (files still arriving) are embedded on the fly; a cold cache needs a build
            if len(missing) > 64:
                self._mat = None
                return False
        texts = [self._docs[i][2] for i in missing]
        wkeys = [_key(d[2]) for d in self._wdocs]
        wmissing = sorted({t for k, (_, _, t) in zip(wkeys, self._wdocs) if k not in cache})
        if build or len(wmissing) <= 64:
            texts += wmissing                     # else: no `why` vectors until the next build (curated order)
        for b in range(0, len(texts), 32):
            chunk = texts[b:b + 32]
            vecs = self.embedder.embed_docs(chunk)
            for t, v in zip(chunk, vecs):
                cache[_key(t)] = np.asarray(v, dtype=np.float16)
            if progress:
                progress(f"knowledge docs embedded {min(b + 32, len(texts))}/{len(texts)}")
        if texts:
            try:
                p.parent.mkdir(parents=True, exist_ok=True)
                allk = sorted(cache)
                tmp = p.with_suffix(".tmp.npz")
                np.savez(tmp, keys=np.asarray(allk, dtype="S16"), vecs=np.stack([cache[k] for k in allk]))
                tmp.replace(p)
            except OSError:
                pass
        if not self._docs:
            return False
        self._mat = np.stack([cache[k] for k in keys]).astype(np.float32)
        self._kind = np.array([d[0] for d in self._docs])
        self._owner = np.array([d[1] for d in self._docs])
        if self._wdocs and all(k in cache for k in wkeys):
            self._wmat = np.stack([cache[k] for k in wkeys]).astype(np.float32)
            self._wrow = {(i, j): r for r, (i, j, _) in enumerate(self._wdocs)}
        else:
            self._wmat, self._wrow = None, {}
        return True

    def situation_lexical(self, text: str) -> np.ndarray:
        """BM25 of each situation (title, phrasings, underlying questions, tensions as one bag of words) against the
        text (retrieval-3)."""
        if getattr(self, "_bm25", None) is None:
            docs = []
            for s in self.situations:
                words: list[str] = []
                for f in LEX_FIELDS:
                    v = s.get(f)
                    for t in ([v] if isinstance(v, str) else list(v or [])):
                        words += lex_tokens(t)
                for t in self.extra_phrasings.get(s["situation_id"], []):
                    words += lex_tokens(t)
                docs.append(words)
            self._bm25 = _BM25(docs)
        return self._bm25.scores(lex_tokens(text))

    @property
    def ready(self) -> bool:
        return self._mat is not None

    # ---------------------------------------------------------------- matching
    def _best_per_owner(self, qvecs: list[np.ndarray], kind: str, n: int, top: int = 1) -> np.ndarray:
        """For each owner of this doc kind: its best cosine over the query vectors (max over queries per doc), then
        over its docs — the maximum (top=1) or the mean of its `top` best docs. The mean of the best three keeps a
        situation with many loosely worded phrasings from matching everything (hubness: measured on DEV split A,
        tools/retrieval_lab, docs/phase2/changes/retrieval.md)."""
        best = np.full(n, -1.0, dtype=np.float32)
        if not n or self._mat is None:
            return best
        sel = self._kind == kind
        if not sel.any():
            return best
        mat, own = self._mat[sel], self._owner[sel]
        sims = np.max(mat @ np.stack([np.asarray(q, dtype=np.float32) for q in qvecs]).T, axis=1)
        if top <= 1:
            np.maximum.at(best, own, sims)
            return best
        order = np.lexsort((-sims, own))            # by owner, best first
        so, ss = own[order], sims[order]
        starts = np.flatnonzero(np.r_[True, so[1:] != so[:-1]])
        ends = np.r_[starts[1:], len(so)]
        for a, b in zip(starts, ends):
            best[so[a]] = float(ss[a:min(b, a + top)].mean())
        return best

    def situation_hubness(self, k: int = 0, top: int = 3) -> np.ndarray:
        """Per situation: how close it sits to everything (hubness). The background is the knowledge layer's own
        situation phrasings (never evaluation queries): for each situation, its score (mean of its `top` best docs)
        against every phrasing of the *other* situations, averaged over all of them (k=0) or over its k nearest
        (CSLS-style). A situation whose phrasings are generic scores high on any person's words; subtracting
        lambda times this from its match score counters that (docs/phase2/changes/retrieval-2.md)."""
        key = (k, top)
        cache = getattr(self, "_hub_cache", {})
        if key in cache:
            return cache[key]
        n = len(self.situations)
        out = np.zeros(n, dtype=np.float32)
        if self._mat is None or not n:
            return out
        sel = np.flatnonzero(self._kind == "S")
        mat, own = self._mat[sel], self._owner[sel]
        sims = mat @ mat.T                                    # docs x docs (a few thousand: small)
        for s_i in range(n):
            rows = np.flatnonzero(own == s_i)
            if not len(rows):
                continue
            sub = np.sort(sims[rows], axis=0)[::-1][:top].mean(axis=0)     # this situation's score per doc
            bg = sub[own != s_i]
            out[s_i] = float(np.sort(bg)[::-1][:k].mean()) if k else float(bg.mean())
        cache[key] = out
        self._hub_cache = cache
        return out

    def match(self, qvecs: list[np.ndarray], k_situations: int = 3, k_notes: int = 12, k_concepts: int = 4,
              margin: float = 0.035, situation_top: int = 3, hub_penalty: float = 0.0, hub_k: int = 0,
              lex_text: str = "", lex_weight: float = 0.0) -> dict:
        """Situations, locus notes and concepts nearest to the case. A match is kept only within `margin` cosine of
        the best of its kind (e5 cosines are compressed into ~0.75–0.92, so relative closeness is what tells).
        Situations score by the mean of their `situation_top` best-matching phrasings."""
        out = {"situations": [], "notes": [], "concepts": []}
        if self._mat is None or not qvecs:
            return out
        for kind, items, k, key, top_n in (("S", self.situations, k_situations, "situations", situation_top),
                                           ("L", self.notes, k_notes, "notes", 1),
                                           ("C", self._concept_ids, k_concepts, "concepts", 1)):
            if not len(items):
                continue
            best = self._best_per_owner(qvecs, kind, len(items), top=top_n)
            if kind == "S" and hub_penalty:
                best = best - hub_penalty * self.situation_hubness(hub_k, top_n)
            if kind == "S" and lex_weight and lex_text:
                # retrieval-3: dense and lexical evidence on one scale (z-scores over all situations), so a
                # situation whose own words the person uses ("inheritance", "boss", "miscarriage") is not outvoted by
                # the few generic situations that sit close to every text in e5 space (hubness)
                lex = self.situation_lexical(lex_text)
                z = lambda x: (x - x.mean()) / (x.std() or 1.0)          # noqa: E731
                fused = z(best) + lex_weight * (z(lex) if lex.std() > 0 else 0.0)
                order = np.argsort(-fused)[:k]
                top = float(max(best[i] for i in order)) if len(order) else 0.0
                out[key] = [(items[i], float(best[i]), float(best[i]) - top) for i in order]
                continue
            order = np.argsort(-best)[:k]
            top = float(best[order[0]]) if len(order) else 0.0
            out[key] = [(items[i], float(best[i]), float(best[i]) - top) for i in order
                        if float(best[i]) >= top - margin]
        return out

    def situations_by_id(self, ids) -> list[dict]:
        """The (status-filtered) situations with these ids, in the given order; unknown ids are skipped."""
        if not hasattr(self, "_sit_by_id"):
            self._sit_by_id = {s["situation_id"]: s for s in self.situations}
        out, seen = [], set()
        for i in ids if isinstance(ids, (list, tuple)) else [ids]:
            s = self._sit_by_id.get(str(i).strip())
            if s is not None and s["situation_id"] not in seen:
                seen.add(s["situation_id"])
                out.append(s)
        return out

    @staticmethod
    def situation_doc(s: dict) -> str:
        """What the cross-encoder reads for a situation: title, underlying questions, a few phrasings."""
        return (f"{s.get('title', '')}. " + " ".join((s.get("underlying_questions") or [])[:3]) + " " +
                "; ".join((s.get("phrasings") or [])[:5]))[:1200]

    @staticmethod
    def note_doc(n: dict) -> str:
        app = "; ".join(a.get("situation", "") for a in (n.get("applies_to") or []) if isinstance(a, dict))
        return f"{n.get('title', '')}. {n.get('plain', '')} Applies to: {app}"[:1200]

    _W = re.compile(r"[a-z]{4,}")
    _STOP = set("that this with from have they them their what when which would could should there these those into "
                "about does said says your more also than then only such very been were will shall just like feel "
                "want know dont really even still much because".split())

    def match_lexical(self, texts: list[str], k_situations: int = 2, k_notes: int = 8, min_shared: int = 3) -> dict:
        """Fallback without vectors (no embedder, or the index not built yet): situations and notes sharing the most
        content words (6-letter stems) with the case. Coarse; kept strict (min_shared) so it rarely misfires."""
        stem = lambda t: {w[:6] for w in self._W.findall(str(t).lower()) if w not in self._STOP}   # noqa: E731
        want = set().union(*[stem(t) for t in texts]) if texts else set()
        out = {"situations": [], "notes": [], "concepts": []}
        if not want:
            return out
        best: dict[tuple[str, int], int] = {}
        for kind, i, doc in self._docs:
            if kind == "C":
                continue
            n = len(want & stem(doc))
            if n > best.get((kind, i), 0):
                best[(kind, i)] = n
        for kind, items, k, key in (("S", self.situations, k_situations, "situations"),
                                    ("L", self.notes, k_notes, "notes")):
            sc = sorted(((n, i) for (kd, i), n in best.items() if kd == kind and n >= min_shared), reverse=True)[:k]
            if sc:
                top = sc[0][0]
                out[key] = [(items[i], 0.0, (n - top) / 100.0) for n, i in sc]
        return out

    def note_for(self, work_id: str, ref: str, ref_end: str | None = None) -> dict | None:
        """The reading note for this locus: exact start ref, else a note whose range contains it."""
        r = _norm_ref(ref)
        hit = self._note_at.get((work_id, r))
        if hit:
            return self.notes[hit[0]]
        m = re.fullmatch(r"(.*?)(\d+)", r)
        if not m:
            return None
        head, v = m.group(1), int(m.group(2))
        for n in self.notes:
            if n["work_id"] != work_id:
                continue
            nr = _norm_ref(n["ref"])
            mm = re.fullmatch(r"(.*?)(\d+)", nr)
            if not mm or mm.group(1) != head or not n.get("ref_end"):
                continue
            end = _norm_ref(n["ref_end"])
            end = end[len(head):] if end.startswith(head) else end
            if end.isdigit() and int(mm.group(2)) <= v <= int(end):
                return n
        return None

    # ---------------------------------------------------------------- candidates
    def situation_candidates(self, situations: list[tuple[dict, float, float]], qvecs=None, order: str = "curated",
                             use_bonus: float = 0.05) -> list[list[Candidate]]:
        """One ranked list per matched situation: its curated loci in curated order, weighted by use.
        order="why" (retrieval-3): ranked instead by how close the curator's `why` is to the case (best cosine over
        the query vectors) plus `use_bonus` x the use weight, so that of a situation's ten loci the ones whose reason
        fits this person come first; falls back to curated order when the `why` vectors are not built."""
        lists = []
        by_why = order == "why" and self._wmat is not None and qvecs is not None and len(qvecs) > 0
        if by_why:
            qm = np.stack([np.asarray(q, dtype=np.float32) for q in qvecs])
            sit_index = {id(x): i for i, x in enumerate(self.situations)}
        for s, sim, rel in situations:
            lst = []
            wsim: dict[int, float] = {}
            if by_why and id(s) in sit_index:
                si = sit_index[id(s)]
                for j in range(len(s.get("loci") or [])):
                    r = self._wrow.get((si, j))
                    if r is not None:
                        wsim[j] = float(np.max(qm @ self._wmat[r]))
            fill = float(np.mean(list(wsim.values()))) if wsim else 0.0
            for j, l in enumerate(s.get("loci") or []):
                if not l.get("work_id") or not l.get("ref"):
                    continue
                w = USE_WEIGHT.get(l.get("use") or "supporting", 0.7)
                if wsim:
                    w = wsim.get(j, fill) + use_bonus * w
                lst.append(Candidate(l["work_id"], _norm_ref(l["ref"]), l.get("ref_end"), score=w, via=
                                     f"situation:{s['situation_id']}", why=l.get("why") or "",
                                     caution=l.get("caution") or "",
                                     note=self.note_for(l["work_id"], l["ref"], l.get("ref_end")),
                                     extra={"use": l.get("use"), "sim": sim, "rel": rel}))
            lst.sort(key=lambda c: -c.score)          # stable: curated order within the same use
            lists.append(lst)
        return lists

    def note_candidates(self, notes: list[tuple[dict, float, float]]) -> list[Candidate]:
        out = []
        for n, sim, rel in notes:
            app = [a.get("situation") for a in (n.get("applies_to") or []) if isinstance(a, dict)]
            out.append(Candidate(n["work_id"], _norm_ref(n["ref"]), n.get("ref_end"), score=sim, via="note",
                                 why=n.get("title") or "", note=n, extra={"sim": sim, "rel": rel,
                                                                          "applies": app[:2]}))
        return out

    def active_concepts(self, matched: dict) -> dict[str, float]:
        """Concept weights from the matched situations, notes and concept triggers, expanded one hop."""
        w: dict[str, float] = defaultdict(float)
        for s, sim, rel in matched.get("situations", []):
            for c in s.get("concepts") or []:
                w[c] = max(w[c], 1.0 + rel * 10)
        for n, sim, rel in matched.get("notes", [])[:6]:
            for c in n.get("concepts") or []:
                w[c] = max(w[c], 0.7 + rel * 10)
        for cid, sim, rel in matched.get("concepts", []):
            w[cid] = max(w[cid], 0.9 + rel * 10)
        base = dict(w)
        for c, cw in base.items():
            for r in self._in_edges.get(c, []):
                ew = EDGE_WEIGHT.get((r.get("relation"), "in"))
                if ew and r.get("from"):
                    w[r["from"]] = max(w[r["from"]], cw * ew)
            for r in self._out_edges.get(c, []):
                ew = EDGE_WEIGHT.get((r.get("relation"), "out"))
                if ew and r.get("to"):
                    w[r["to"]] = max(w[r["to"]], cw * ew)
        return {c: v for c, v in w.items() if v > 0}

    def concept_candidates(self, concepts: dict[str, float], limit: int = 30) -> list[Candidate]:
        """Loci attached to the active concepts: notes tagged with them (more shared concepts rank higher), the
        concept graph's own loci, and concepts.jsonl key verses where the numbering is the library's."""
        score: dict[tuple, float] = defaultdict(float)
        meta: dict[tuple, Candidate] = {}
        for c, cw in concepts.items():
            for i in self._notes_by_concept.get(c, []):
                n = self.notes[i]
                key = (n["work_id"], _norm_ref(n["ref"]), n.get("ref_end"))
                score[key] += cw
                meta.setdefault(key, Candidate(n["work_id"], _norm_ref(n["ref"]), n.get("ref_end"), 0.0,
                                               via=f"concept:{c}", why=n.get("title") or "", note=n))
            for r in self._out_edges.get(c, []) + self._in_edges.get(c, []):
                for l in r.get("loci") or []:
                    if l.get("work_id") and l.get("ref"):
                        key = (l["work_id"], _norm_ref(l["ref"]), l.get("ref_end"))
                        score[key] += 0.5 * cw
                        meta.setdefault(key, Candidate(l["work_id"], key[1], l.get("ref_end"), 0.0, via=f"concept:{c}",
                                                       why=r.get("note") or "", note=self.note_for(*key)))
            con = self.concepts.get(c) or {}
            for l in con.get("key_loci") or []:
                cand = self._key_locus(l)
                if cand:
                    key = (cand[0], cand[1], cand[2])
                    score[key] += 0.6 * cw
                    meta.setdefault(key, Candidate(cand[0], cand[1], cand[2], 0.0, via=f"concept:{c}",
                                                   why=l.get("why") or "", note=self.note_for(*key)))
        ranked = sorted(score, key=lambda k: -score[k])[:limit]
        out = []
        for k in ranked:
            c = meta[k]
            c.score = score[k]
            out.append(c)
        return out

    @staticmethod
    def _key_locus(l: dict) -> tuple[str, str, str | None] | None:
        """concepts.jsonl key locus {"work": "Bhagavad Gītā", "ref": "2.47–50"} → (work_id, ref, ref_end), only for
        works whose numbering there is the library's (Gītā outside chapter 13, Yoga-sūtra, Upaniṣads)."""
        from ..textutil import fold
        name = fold(l.get("work") or "")
        wid = None
        if "gita" in name and "bhagavad" in name or name in ("gita", "bhagavad gita"):
            wid = "bhagavad-gita"
        elif "yoga sutra" in name:
            wid = "yoga-sutra"
        else:
            m = re.search(r"\b(katha|kena|isha|isa|mundaka|prashna|prasna|aitareya|chandogya)\b.*upani", name)
            if m:
                wid = {"isa": "isha", "prasna": "prashna"}.get(m.group(1), m.group(1)) + "-upanishad"
        if not wid or not _KEY_LOCI_WORKS.match(wid):
            return None
        first = re.split(r"\s*[;,]\s*", (l.get("ref") or "").strip())[0]
        m = re.fullmatch(r"(\d+(?:\.\d+)*?)(?:\.(\d+))?(?:\s*[–-]\s*(\d+))?(?:\s*ff\.?)?", first)
        if not m:
            return None
        head, v, end = m.group(1), m.group(2), m.group(3)
        if wid == "bhagavad-gita" and head.split(".")[0] == "13":
            return None
        if not v:
            return None
        return wid, f"{head}.{v}", (f"{head}.{end}" if end else None)

    def concept_queries(self, concepts: dict[str, float], k: int = 2) -> list[str]:
        """Deterministic query expansion: the glosses and definition of the strongest concepts."""
        out = []
        for c in sorted(concepts, key=lambda x: -concepts[x])[:k]:
            con = self.concepts.get(c)
            if not con:
                continue
            gl = ", ".join((con.get("english_glosses") or [])[:3])
            out.append(f"{gl}: {con.get('definition', '')}"[:300])
        return out
