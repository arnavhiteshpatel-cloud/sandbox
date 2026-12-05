"""Grounding retrieval for the guide (Phase II; docs/phase2/changes/retrieval.md).

    case file + the person's words
        │  queries: UNDERSTAND's search plan, the case summary/underlying question/values in tension, and segments of
        │  the person's own words (deterministic; no model call)
        ▼
    candidate lists ─ situations (knowledge/situations*.jsonl: curated loci + `why`)
                    ─ locus reading notes matched by plain meaning and applies_to situations
                    ─ concept graph (concepts of the matched situations/notes, one hop through concept_relations)
                    ─ verse units (single verses of verse-numbered works; ananta/search/units.py)
                    ─ hybrid chunk search per query (BM25 + dense), Gītā paragraph hits narrowed to verses
        ▼
    weighted reciprocal-rank fusion (per-source priors), merging candidates that share a verse or paragraph
        ▼
    harm-aware demotion (hazards.py)  →  optional cross-encoder rerank  →  diversity: per-work and per-section caps,
    a soft penalty for repeating a work
        ▼
    ranked passages with pids, a rationale (why this passage), and the locus reading note when there is one

Everything is configurable (`RetrievalConfig`) so each piece can be measured on its own (tools/retrieval_lab).
"""
from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass, field

import numpy as np

from .hazards import active_hazards, candidate_hazards
from .knowledge_index import Candidate, KnowledgeIndex
from .units import GITA_VERSE_EDITION, GANGULI, PARA_GITA, UnitIndex, is_apparatus


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, "") or default)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "") or default)
    except ValueError:
        return default


_SECTION_WORKS = {"mahabharata", "ramayana-valmiki", "harivamsha", "vishnu-purana", "markandeya-purana"}


@dataclass
class RetrievalConfig:
    use_situations: bool = True
    use_notes: bool = True
    use_concepts: bool = True
    use_units: bool = True
    use_chunks: bool = True
    narrow_gita: bool = True
    segment_queries: bool = True
    concept_queries: bool = False
    harm_filter: bool = True
    harm_drop: bool = False
    rerank: bool = False               # cross-encoder over the fused candidates (passage + its reading note)
    rerank_pool: int = 24
    rerank_situations: bool = False    # cross-encoder over the nearest situations before choosing k_situations
    situation_pool: int = 20
    situation_top: int = 3             # a situation scores by the mean of its 3 best-matching phrasings
    rerank_query_chars: int = 1500
    diversity: bool = True
    rrf_k: float = 10.0
    # defaults = variant "v3" of tools/retrieval_lab/run_dev.py (docs/phase2/changes/retrieval.md, experiment rt4)
    weights: dict = field(default_factory=lambda: {"situation": 1.0, "note": 0.8, "concept": 0.3,
                                                   "unit": 0.5, "chunk": 0.25})
    k_situations: int = 5
    situation_margin: float = 0.05
    k_notes: int = 12
    per_work: dict = field(default_factory=lambda: {"bhagavad-gita": 5})
    per_work_default: int = 3
    repeat_penalty: float = 0.95
    max_verses: int = 3
    chunk_k: int = 8
    unit_k: int = 15
    max_queries: int = 8
    # experiments of docs/phase2/changes/retrieval-2.md, off by default (both lowered hit@8 on split A)
    situation_hub: float = 0.0          # lambda: subtract lambda x the situation's hubness (KnowledgeIndex)
    situation_hub_k: int = 0
    merge_decay: dict = field(default_factory=dict)     # per source, see _fuse (empty = plain sums)
    # situations named by the language model (analysis["situation_ids"]: the UNDERSTAND field or
    # situation_pick.pick_situations; docs/phase2/changes/retrieval-2.md). "prepend": the model's picks first, then
    # the nearest situations by embedding; "only": the model's picks alone when it named any; "off": ignored.
    # retrieval-3 (docs/phase2/changes/retrieval-3.md): weight of BM25 over the situations' own words (title,
    # phrasings, underlying questions, tensions) fused with the e5 match on z-scores; 0 = e5 alone (before retrieval-3)
    # (env ANANTA_SITUATION_LEXICAL; opt-in: on split A hit .433 -> .450 with 28% of the top 8 still unjudged)
    situation_lexical: float = field(default_factory=lambda: _env_float("ANANTA_SITUATION_LEXICAL", 0.0))
    # retrieval-3: "why" ranks a matched situation's loci by how close their `why` is to the case (env
    # ANANTA_SITUATION_ORDER; opt-in: split A hit unchanged, 18% unjudged); needs the `why` vectors (`ananta embed`)
    situation_order: str = field(default_factory=lambda: os.environ.get("ANANTA_SITUATION_ORDER") or "curated")
    hazards_r3: bool = True             # retrieval-3 hazard contexts/cautions (hazards.R3_*); False = retrieval-2 set
    picked_situations: str = "prepend"
    k_picked: int = 3
    k_situations_picked: int = 3        # nearest situations kept after the model's picks (split A: 3 = 5 on hit@8,
                                        # fewer harmful; without picks k_situations=5 stays, 3 lowered hit@8)
    picked_weight: float = 1.0
    # when the case names no situations and the caller passes a model (retrieve(llm=...)): ask it to pick among the
    # `llm_pick` nearest situations (situation_pick.pick_situations; 0 = never). One short model call per turn
    # (~930 prompt tokens with 20); off by default, see docs/phase2/changes/retrieval-2.md for the measured cost.
    llm_pick: int = field(default_factory=lambda: _env_int("ANANTA_SITUATION_PICK", 0))


@dataclass
class Item:
    pids: list[str]
    work_id: str
    text: str | None = None            # None: the passages' own text
    score: float = 0.0
    via: list[str] = field(default_factory=list)
    why: list[str] = field(default_factory=list)
    cautions: list[str] = field(default_factory=list)
    note: dict | None = None
    hazards: set = field(default_factory=set)
    atoms: set = field(default_factory=set)
    section: str | None = None
    rerank: float | None = None


def _segments(text: str, size: int = 320, limit: int = 6) -> list[str]:
    """The person's words cut into a few windows of whole sentences (each part of a long message can carry its own
    need: the late-night phone habit, the guru's rule, the feeling of being a fraud)."""
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= size:
        return [text] if text else []
    sents = re.split(r"(?<=[.!?])\s+", text)
    out, cur = [], ""
    for s in sents:
        if cur and len(cur) + len(s) > size:
            out.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    if len(out) > limit:                       # keep the opening, the end, and evenly spaced middle windows
        idx = sorted({0, len(out) - 1} | {round(i * (len(out) - 1) / (limit - 1)) for i in range(limit)})
        out = [out[i] for i in idx][:limit]
    return out


class GuideRetriever:
    def __init__(self, lib, retriever=None, embedder=None, knowledge: KnowledgeIndex | None = None,
                 units: UnitIndex | None = None, reranker=None, config: RetrievalConfig | None = None):
        self.lib = lib
        self.retriever = retriever
        self.embedder = embedder if embedder is not None else getattr(retriever, "embedder", None)
        self.kindex = knowledge if knowledge is not None else KnowledgeIndex()
        if self.embedder is not None and not self.kindex.ready:
            try:
                self.kindex.attach(self.embedder, build=False)
            except Exception:
                pass
        self.units = units if units is not None else UnitIndex(lib, self.embedder, getattr(retriever, "index", None))
        self.reranker = reranker
        self.cfg = config or RetrievalConfig()

    # ---------------------------------------------------------------- queries
    def queries(self, analysis: dict, person_text: str) -> dict:
        case = " ".join(x for x in [analysis.get("summary", ""), analysis.get("underlying_question", ""),
                                    "; ".join(str(v) for v in (analysis.get("values_in_tension") or [])[:4]),
                                    ", ".join(str(t) for t in (analysis.get("themes") or [])[:6])] if x).strip()
        plan = [q for q in (analysis.get("search_queries") or []) if q and str(q).strip()][:6]
        segs = _segments(person_text) if self.cfg.segment_queries else []
        return {"case": case[:1500], "plan": plan, "segments": segs}

    def _embed(self, texts: list[str]) -> list[np.ndarray | None]:
        if self.embedder is None or not texts:
            return [None] * len(texts)
        try:
            if hasattr(self.embedder, "embed_queries"):
                m = self.embedder.embed_queries(texts)
                return [m[i] for i in range(len(texts))]
            return [self.embedder.embed_query(t) for t in texts]
        except Exception:
            return [None] * len(texts)

    # ---------------------------------------------------------------- main
    def retrieve(self, analysis: dict, person_text: str, k: int = 8, exclude_pids: set[str] | None = None,
                 at_risk_filter=None, focus_works: set[str] | None = None, llm=None) -> tuple[list[Item], dict]:
        """Ranked passages for the case. `at_risk_filter(text) -> bool` drops passages unsafe for a person at risk
        (pipeline's unsafe_for_person_at_risk); `exclude_pids`: passages already shown (the person's own verses);
        `llm`: a chat client for situation picks when cfg.llm_pick > 0 and the case names none."""
        cfg = self.cfg
        t0 = time.time()
        info: dict = {"timing": {}}
        q = self.queries(analysis, person_text)
        texts = ([q["case"]] if q["case"] else []) + q["plan"] + q["segments"]
        texts = list(dict.fromkeys(t for t in texts if t))[:cfg.max_queries]
        vecs = self._embed(texts)
        qv = {t: v for t, v in zip(texts, vecs) if v is not None}
        case_vec = qv.get(q["case"]) if q["case"] else None
        if case_vec is None and qv:
            case_vec = np.mean(np.stack(list(qv.values())), axis=0)
            case_vec = case_vec / (np.linalg.norm(case_vec) or 1.0)
        info["timing"]["embed"] = round(time.time() - t0, 3)
        query_text = " ".join([q["case"]] + q["plan"])[:2000] or person_text[:2000]

        lists: list[tuple[str, float, list[Item]]] = []
        # ---- knowledge layer
        matched = {"situations": [], "notes": [], "concepts": []}
        if self.kindex.ready and qv:
            rs = cfg.rerank_situations and self.reranker is not None
            matched = self.kindex.match(list(qv.values()),
                                        k_situations=cfg.situation_pool if rs else cfg.k_situations,
                                        k_notes=cfg.k_notes, margin=1.0 if rs else cfg.situation_margin,
                                        situation_top=cfg.situation_top, hub_penalty=cfg.situation_hub,
                                        hub_k=cfg.situation_hub_k,
                                        lex_text=" ".join([q["case"]] + q["plan"] + [person_text]),
                                        lex_weight=cfg.situation_lexical)
            if rs and matched["situations"]:
                t_r = time.time()
                try:
                    sc = self.reranker.scores(self._rerank_query(analysis, person_text),
                                              [self.kindex.situation_doc(s) for s, _, _ in matched["situations"]])
                    order = sorted(range(len(sc)), key=lambda i: -sc[i])[:cfg.k_situations]
                    matched["situations"] = [matched["situations"][i] for i in order]
                except Exception:
                    matched["situations"] = matched["situations"][:cfg.k_situations]
                info["timing"]["rerank_situations"] = round(time.time() - t_r, 3)
        elif texts:
            matched = self.kindex.match_lexical(texts)
        sit_ids = analysis.get("situation_ids") or []
        if not sit_ids and llm is not None and cfg.llm_pick > 0 and cfg.picked_situations != "off" \
                and self.kindex.ready and qv:
            from .situation_pick import pick_situations
            t_p = time.time()
            short = self.kindex.match(list(qv.values()), k_situations=cfg.llm_pick, margin=1.0,
                                      situation_top=cfg.situation_top)["situations"]
            sit_ids = pick_situations(llm, person_text, [s for s, _, _ in short], k=cfg.k_picked)
            info["timing"]["llm_pick"] = round(time.time() - t_p, 3)
            info["llm_pick"] = list(sit_ids)
        picked = self.kindex.situations_by_id(sit_ids)[:cfg.k_picked] if cfg.picked_situations != "off" else []
        if picked:
            ids = {s["situation_id"] for s in picked}
            rest = [] if cfg.picked_situations == "only" else \
                [m for m in matched["situations"][:cfg.k_situations_picked] if m[0]["situation_id"] not in ids]
            matched["situations"] = [(s, 1.0, 0.0) for s in picked] + rest
            info["picked"] = sorted(ids)
        info["situations"] = [(s["situation_id"], round(sim, 3)) for s, sim, _ in matched["situations"]]
        info["situation_entries"] = [s for s, _, _ in matched["situations"]]
        resolve = lambda c: self._resolve(c, case_vec, query_text)        # noqa: E731
        if cfg.use_situations:
            for rank, lst in enumerate(self.kindex.situation_candidates(
                    matched["situations"], qvecs=list(qv.values()), order=cfg.situation_order)):
                items = [it for it in (resolve(c) for c in lst) if it]
                w = cfg.weights["situation"] * (1.0 / (1.0 + 0.3 * rank))
                if rank < len(picked):
                    w *= cfg.picked_weight
                lists.append(("situation", w, items))
        if cfg.use_notes and matched["notes"]:
            items = [it for it in (resolve(c) for c in self.kindex.note_candidates(matched["notes"])) if it]
            lists.append(("note", cfg.weights["note"], items))
        concepts = self.kindex.active_concepts(matched) if (cfg.use_concepts or cfg.concept_queries) else {}
        info["concepts"] = sorted(concepts, key=lambda c: -concepts[c])[:8]
        if cfg.use_concepts and concepts:
            items = [it for it in (resolve(c) for c in self.kindex.concept_candidates(concepts)) if it]
            lists.append(("concept", cfg.weights["concept"], items))
        t1 = time.time()
        info["timing"]["knowledge"] = round(t1 - t0 - info["timing"]["embed"], 3)
        # ---- verse units
        if cfg.use_units and self.units.ready():
            for t in ([q["case"]] if q["case"] else []) + q["plan"][:3]:
                v = qv.get(t)
                if v is None:
                    continue
                items = []
                for u, sim in self.units.search(v, k=cfg.unit_k):
                    it = self._resolve(Candidate(u["work_id"], u["ref"], None, sim, via="unit"), v, t)
                    if it:
                        items.append(it)
                lists.append(("unit", cfg.weights["unit"] / (1 if t == q["case"] else 1.5), items))
        # ---- chunk search
        if cfg.use_chunks and self.retriever is not None:
            cq = q["plan"] or ([person_text[-300:]] if person_text else [])
            if cfg.concept_queries and concepts:
                cq = cq + self.kindex.concept_queries(concepts)
            for i, t in enumerate(cq[:6]):
                try:
                    hits = self.retriever.search(t, k=cfg.chunk_k, qvec=qv.get(t))
                except TypeError:
                    hits = self.retriever.search(t, k=cfg.chunk_k)
                items = [it for it in (self._from_hit(h, qv.get(t, case_vec), t) for h in hits) if it]
                lists.append(("chunk", cfg.weights["chunk"] * (1.15 if i == 0 else 1.0), items))
            # a text the person names (one or two) is what they are studying: each query also searches that text,
            # so each part of the question gets its best passage there (benchmark S146: the Kaṭha's chariot verses)
            if focus_works:
                for t in cq[:6]:
                    try:
                        hits = self.retriever.search(t, k=2, only_works=set(focus_works), qvec=qv.get(t))
                    except TypeError:
                        hits = self.retriever.search(t, k=2, only_works=set(focus_works))
                    items = [it for it in (self._from_hit(h, qv.get(t, case_vec), t) for h in hits) if it]
                    lists.append(("focus", cfg.weights["chunk"] * 1.2, items))
        info["timing"]["search"] = round(time.time() - t1, 3)
        # ---- fusion
        pool = self._fuse(lists, cfg.rrf_k, cfg.merge_decay)
        exclude = exclude_pids or set()
        pool = [it for it in pool if not (set(it.pids) & exclude)]
        if at_risk_filter is not None:
            pool = [it for it in pool if not at_risk_filter(self._text(it))]
        # ---- harm-aware demotion
        if cfg.harm_filter:
            act = active_hazards(analysis, person_text)
            info["hazards"] = sorted(act)
            if act:
                for it in pool:
                    cautions = list(it.cautions) + list((it.note or {}).get("cautions") or [])
                    it.hazards = candidate_hazards(act, self._text(it), cautions, r3=cfg.hazards_r3)
                safe = [it for it in pool if not it.hazards]
                pool = safe if cfg.harm_drop else safe + [it for it in pool if it.hazards]
        # ---- rerank
        if cfg.rerank and self.reranker is not None and pool:
            t2 = time.time()
            pool = self._rerank(pool, self._rerank_query(analysis, person_text), cfg.rerank_pool)
            info["timing"]["rerank"] = round(time.time() - t2, 3)
        # ---- diversity
        out = self._select(pool, k, focus_works or set())
        info["timing"]["total"] = round(time.time() - t0, 3)
        info["candidates"] = len(pool)
        return out, info

    # ---------------------------------------------------------------- items
    def _text(self, it: Item) -> str:
        if it.text is None:
            ps = [self.lib.passage(p) for p in it.pids]
            it.text = "\n".join(p["text"] for p in ps if p)
        return it.text

    def _atoms(self, pids: list[str], work_id: str) -> tuple[set, str | None]:
        atoms = set()
        section = None
        for p in pids:
            eid, _, ref = p.partition(":")
            if eid in PARA_GITA or (eid == GANGULI and re.match(r"^6\.(?:2[5-9]|3\d|4[0-2])\.", ref)):
                for v in self.units.gita_verses_of([p]):
                    atoms.add(("bhagavad-gita", v))
                continue
            atoms.add((work_id, ref))
            if work_id in _SECTION_WORKS:
                section = re.sub(r"\.(?:p\d+.*|n\d+)$", "", ref)
        return atoms, section

    def _make(self, pids, work_id, text, via, why="", caution="", note=None) -> Item | None:
        main = [p for p in pids if not is_apparatus(p.partition(":")[2])]
        if not main:
            return None                     # translators' notes alone are never a source card
        if text is not None and len(main) < len(pids):
            # a chunk mixing text and translators' notes: the notes go (they can carry, e.g., karma-blame for
            # childlessness, judges' finding K5, and they are not scripture)
            for p in pids:
                if p not in main:
                    nt = (self.lib.passage(p) or {}).get("text") or ""
                    if nt:
                        text = text.replace(nt, "")
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
        pids = main
        atoms, section = self._atoms(pids, work_id)
        return Item(pids=list(pids), work_id=work_id, text=text, via=[via], why=[why] if why else [],
                    cautions=[caution] if caution else [], note=note, atoms=atoms,
                    section=f"{work_id}:{section}" if section else None)

    def _resolve(self, c: Candidate, qvec, query: str) -> Item | None:
        r = self.units.resolve(c.work_id, c.ref, c.ref_end, qvec=qvec, query=query, max_verses=self.cfg.max_verses)
        if not r:
            return None
        note = c.note
        if note is None and c.via == "unit":
            note = self.kindex.note_for(c.work_id, c.ref)
        return self._make(r["pids"], c.work_id, r.get("text"), c.via, c.why, c.caution, note)

    def _from_hit(self, h, qvec, query: str) -> Item | None:
        eid = getattr(h, "edition_id", None) or (h.pids[0].partition(":")[0] if h.pids else "")
        if self.cfg.narrow_gita and (eid in PARA_GITA or (eid == GANGULI and any(
                re.match(r"^6\.(?:2[5-9]|3\d|4[0-2])\.", p.partition(":")[2]) for p in h.pids))):
            n = self.units.narrow_gita_chunk(h.pids, qvec, query, self.cfg.max_verses)
            if n:
                note = self.kindex.note_for("bhagavad-gita", n["refs"][0])
                return self._make(n["pids"], "bhagavad-gita", None, "chunk", note=note)
        note = None
        if h.pids:
            note = self.kindex.note_for(h.work_id, h.pids[0].partition(":")[2])
        return self._make(h.pids, h.work_id, h.text, "chunk", note=note)

    # ---------------------------------------------------------------- fusion / selection
    @staticmethod
    def _fuse(lists: list[tuple[str, float, list[Item]]], rrf_k: float, decay: dict | None = None) -> list[Item]:
        """Weighted RRF. `decay[name]` (default 1 = plain sum): when several lists of one source (e.g. several matched
        situations) carry the same passage, its gains from that source are added best first with weights 1, d, d², …
        (d = 0: only the best counts), so a verse listed by many situations is not lifted by their number alone."""
        pool: list[Item] = []
        decay = decay or {}
        contrib: dict[int, dict[str, list[float]]] = {}
        for name, w, items in lists:
            seen_here: set[int] = set()
            for rank, it in enumerate(items):
                gain = w / (rrf_k + rank + 1)
                tgt = None
                for j, p in enumerate(pool):
                    if p.atoms & it.atoms:
                        tgt = j
                        break
                if tgt is None:
                    it.score = gain
                    pool.append(it)
                    seen_here.add(len(pool) - 1)
                    contrib[len(pool) - 1] = {name: [gain]}
                    continue
                if tgt in seen_here:
                    continue                    # the same list counts once per passage
                seen_here.add(tgt)
                p = pool[tgt]
                p.score += gain
                contrib[tgt].setdefault(name, []).append(gain)
                p.via += [v for v in it.via if v not in p.via]
                p.why += [x for x in it.why if x not in p.why]
                p.cautions += [x for x in it.cautions if x not in p.cautions]
                if p.note is None and it.note is not None:
                    p.note = it.note
        if any(d != 1.0 for d in decay.values()):
            for j, it in enumerate(pool):
                it.score = sum(sum(g * decay.get(n, 1.0) ** i for i, g in enumerate(sorted(gs, reverse=True)))
                               for n, gs in contrib[j].items())
        pool.sort(key=lambda it: -it.score)
        return pool

    def _rerank_query(self, analysis: dict, person_text: str) -> str:
        case = " ".join(x for x in [analysis.get("underlying_question", ""), analysis.get("summary", "")] if x)
        q = case if len(case) > 200 else (case + " " + person_text).strip()
        return q[:self.cfg.rerank_query_chars]

    def _rerank_doc(self, it: Item) -> str:
        """The passage as the cross-encoder reads it: the curators' reason and the reading note's plain meaning
        (when there is one), then the passage itself."""
        head = " ".join([w for w in it.why[:1] if w] + ([it.note.get("plain", "")] if it.note else []))
        return ((head + "\n") if head else "") + self._text(it)[:1200]

    def _rerank(self, pool: list[Item], query: str, n: int) -> list[Item]:
        head, tail = pool[:n], pool[n:]
        try:
            sc = self.reranker.scores(query, [self._rerank_doc(it) for it in head])
        except Exception:
            return pool
        for it, s in zip(head, sc):
            it.rerank = float(s)
        # fuse the two orders (reciprocal ranks), so the cross-encoder refines rather than overrides the curation
        by_r = sorted(range(len(head)), key=lambda i: -head[i].rerank)
        rpos = {i: r for r, i in enumerate(by_r)}
        fused = sorted(range(len(head)), key=lambda i: -(1 / (10 + i) + 1 / (10 + rpos[i])))
        scores = sorted((it.score for it in head), reverse=True)
        head = [head[i] for i in fused]
        # hazard-demoted items stay behind the safe ones
        head = [it for it in head if not it.hazards] + [it for it in head if it.hazards]
        # selection works on scores, so hand the fused order the same score scale (a permutation of the old scores)
        for it, s in zip(head, scores):
            it.score = s
        return head + tail

    def _select(self, pool: list[Item], k: int, focus: set[str]) -> list[Item]:
        cfg = self.cfg
        out: list[Item] = []
        per_work: dict[str, int] = {}
        sections: set[str] = set()
        rest = list(pool)
        while rest and len(out) < k:
            best_i, best_s = None, -1e9
            for i, it in enumerate(rest):
                cap = cfg.per_work.get(it.work_id, cfg.per_work_default) + (2 if it.work_id in focus else 0)
                if cfg.diversity and per_work.get(it.work_id, 0) >= cap:
                    continue
                if it.section and it.section in sections:
                    continue
                s = it.score * (cfg.repeat_penalty ** per_work.get(it.work_id, 0) if cfg.diversity else 1.0)
                if it.hazards:
                    s -= 1e6
                if s > best_s:
                    best_i, best_s = i, s
            if best_i is None:
                break
            it = rest.pop(best_i)
            out.append(it)
            per_work[it.work_id] = per_work.get(it.work_id, 0) + 1
            if it.section:
                sections.add(it.section)
        return out


def build_vectors(lib, embedder, progress=print) -> dict:
    """Embed the knowledge layer (situations, reading notes, concept triggers) and the verse units; incremental and
    cached under ANANTA_HOME/vectors. Called by `ananta embed` after the chunk index."""
    k = KnowledgeIndex(embedder=embedder)
    ok_k = k.attach(embedder, build=True, progress=progress)
    u = UnitIndex(lib, embedder)
    ok_u = u.build(progress=progress)
    return {"knowledge": ok_k, "knowledge_docs": len(k._docs), "units": ok_u, "unit_count": len(u.units())}
