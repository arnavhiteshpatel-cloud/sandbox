#!/usr/bin/env python3
"""retrieval-3 offline situation-matching lab (docs/phase2/changes/retrieval-3.md).

    # once, under the CPU lock: embed split-A query texts (exactly as GuideRetriever.queries builds them) and the
    # situation fields under both e5 prefixes; written to --cache (an .npz outside the repo)
    flock /home/user/ananta-data/cpu.lock nice -n 10 env ANANTA_HOME=... PYTHONPATH=. \
        python3 tools/retrieval_lab/lab3_match.py embed --cache /tmp/x.npz
    # then cheap evaluations (numpy only): where the oracle-sufficient situation ranks under each matching scheme
    PYTHONPATH=. python3 tools/retrieval_lab/lab3_match.py eval --cache /tmp/x.npz

Split A (D001-D060) only. The oracle (situation_oracle.py) is generous: it says a situation's curated loci *could*
make a hit. Nothing here edits knowledge or qrels.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
sys.path.insert(0, str(REPO / "tools" / "relevance"))
sys.path.insert(0, str(REPO / "eval" / "phase2" / "retrieval"))
EV = REPO / "eval" / "phase2" / "retrieval"

FIELDS = ("title", "phrasings", "underlying_questions", "tensions", "why", "pitfalls")


def sit_docs(sits):
    docs = []
    for i, s in enumerate(sits):
        for f in FIELDS:
            if f == "title":
                vals = [s.get("title")]
            elif f == "why":
                vals = [l.get("why") for l in s.get("loci") or []]
            else:
                vals = list(s.get(f) or [])
            for t in vals:
                if t and str(t).strip():
                    docs.append((i, f, str(t).strip()))
    return docs


def load_queries():
    from run_dev import case_for, load_jsonl
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    qs = {q["qid"]: q for q in load_jsonl(EV / "queries_dev.jsonl")}
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    cfg = RetrievalConfig()
    fake = SimpleNamespace(cfg=cfg)
    out = {}
    for qid in sorted(qs):
        if not ("D001" <= qid <= "D060"):
            continue
        an, person, last = case_for("user", scs[qs[qid]["scenario_id"]], {})
        q = GuideRetriever.queries(fake, an, person)
        texts = list(dict.fromkeys(t for t in ([q["case"]] + q["plan"] + q["segments"]) if t))[:cfg.max_queries]
        out[qid] = {"texts": texts, "person": person, "last": last}
    return out


def cmd_embed(a):
    from ananta.search.embed import EmbedConfig, Embedder
    from ananta.search.knowledge_index import KnowledgeIndex
    emb = Embedder(EmbedConfig())
    k = KnowledgeIndex()
    docs = sit_docs(k.situations)
    qs = load_queries()
    qtexts, qown = [], []
    for qid, q in qs.items():
        for t in q["texts"]:
            qtexts.append(t)
            qown.append(qid)
    qv = emb.embed_queries(qtexts)
    dtexts = [d[2] for d in docs]
    dv_p = emb.embed_docs(dtexts)
    dv_q = emb.embed_queries(dtexts)
    # background for hubness: the reading notes' applies_to situations and concept triggers (knowledge layer's own
    # descriptions of life situations; never evaluation text)
    bg = []
    for n in k.notes:
        for x in n.get("applies_to") or []:
            s = x.get("situation") if isinstance(x, dict) else str(x)
            if s:
                bg.append(str(s))
    bg = list(dict.fromkeys(bg))
    bv = emb.embed_queries(bg)
    np.savez(a.cache, qv=qv.astype(np.float16), qown=np.array(qown), dv_p=dv_p.astype(np.float16),
             dv_q=dv_q.astype(np.float16), d_owner=np.array([d[0] for d in docs]),
             d_field=np.array([d[1] for d in docs]), bv=bv.astype(np.float16))
    print("queries", len(qtexts), "docs", len(docs), "background", len(bg))


# ---------------------------------------------------------------------------------------------------- scoring
_W = re.compile(r"[a-z]{3,}")
_STOP = set("the and for that this with from have they them their what when which would could should there these "
            "those into about does said says your more also than then only such very been were will shall just like "
            "feel want know dont really even still much because how who why can not but all our out are was has had "
            "you she her him his its it's i'm i've didn't don't can't won't one get got now any some way being "
            "make made other over own same too yes yet ever never every most much many".split())


def toks_v0(t: str) -> list[str]:
    """first tokenizer (fold, then stop words; 7 letters): the first offline table in retrieval-3.md"""
    from ananta.textutil import fold
    return [w[:7] for w in _W.findall(fold(str(t)).lower()) if w not in _STOP]


def toks(t: str) -> list[str]:
    from ananta.search.knowledge_index import lex_tokens
    return (toks_v0 if "--toks-v0" in sys.argv else lex_tokens)(t)


class BM25:
    def __init__(self, docs: list[list[str]], k1=1.2, b=0.75):
        self.docs = docs
        self.N = len(docs)
        self.avg = sum(map(len, docs)) / max(1, self.N)
        self.df = Counter(w for d in docs for w in set(d))
        self.tf = [Counter(d) for d in docs]
        self.k1, self.b = k1, b

    def idf(self, w):
        n = self.df.get(w, 0)
        return math.log(1 + (self.N - n + 0.5) / (n + 0.5))

    def scores(self, q: list[str]) -> np.ndarray:
        out = np.zeros(self.N)
        qs = set(q)
        for i, tf in enumerate(self.tf):
            L = len(self.docs[i])
            s = 0.0
            for w in qs:
                f = tf.get(w)
                if f:
                    s += self.idf(w) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * L / self.avg))
            out[i] = s
        return out


def agg_owner(sims: np.ndarray, owner: np.ndarray, n: int, top: int) -> np.ndarray:
    best = np.full(n, -1.0)
    order = np.lexsort((-sims, owner))
    so, ss = owner[order], sims[order]
    starts = np.flatnonzero(np.r_[True, so[1:] != so[:-1]])
    ends = np.r_[starts[1:], len(so)]
    for a_, b_ in zip(starts, ends):
        best[so[a_]] = float(ss[a_:min(b_, a_ + top)].mean())
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--cache", required=True)
    ap.add_argument("--toks-v0", action="store_true")
    a = ap.parse_args()
    if a.cmd == "embed":
        return cmd_embed(a)
    import score as S
    from run_dev import load_jsonl
    from situation_oracle import SituationOracle
    from ananta.search.knowledge_index import KnowledgeIndex
    k = KnowledgeIndex()
    sits = k.situations
    n = len(sits)
    z = np.load(a.cache)
    qv, qown = z["qv"].astype(np.float32), z["qown"]
    d_owner, d_field = z["d_owner"], z["d_field"]
    dv = {"p": z["dv_p"].astype(np.float32), "q": z["dv_q"].astype(np.float32)}
    bv = z["bv"].astype(np.float32)
    qrels = S.Qrels(load_jsonl(EV / "qrels_dev.jsonl"))
    orc = SituationOracle(sits, qrels)
    qs = load_queries()
    qids = [q for q in sorted(qs) if q in orc.topics]
    docs = sit_docs(sits)

    def dense(qid, prefix="p", fields=("title", "phrasings", "underlying_questions"), top=3, hub=0.0, qagg="max"):
        sel = np.isin(d_field, fields)
        M, own = dv[prefix][sel], d_owner[sel]
        Q = qv[qown == qid]
        sims = M @ Q.T                                       # docs x queries
        if qagg == "max":
            s = agg_owner(sims.max(axis=1), own, n, top)
        else:                                                # mean over query vectors of per-query owner scores
            s = np.mean([agg_owner(sims[:, j], own, n, top) for j in range(sims.shape[1])], axis=0)
        if hub:
            s = s - hub * hubness(prefix, fields, top)
        return s

    hub_cache = {}

    def hubness(prefix, fields, top):
        key = (prefix, fields, top)
        if key not in hub_cache:
            sel = np.isin(d_field, fields)
            M, own = dv[prefix][sel], d_owner[sel]
            sims = M @ bv.T                                  # docs x background
            per = np.stack([agg_owner(sims[:, j], own, n, top) for j in range(sims.shape[1])], axis=1)
            hub_cache[key] = per.mean(axis=1)
        return hub_cache[key]

    bm_cache = {}

    def lexical(qid, fields=("title", "phrasings", "underlying_questions", "tensions")):
        key = fields
        if key not in bm_cache:
            per = defaultdict(list)
            for i, f, t in docs:
                if f in fields:
                    per[i] += toks(t)
            bm_cache[key] = BM25([per.get(i, []) for i in range(n)])
        q = toks(qs[qid]["person"])
        return bm_cache[key].scores(q)

    def rrf(*scores, k=10, w=None):
        w = w or [1.0] * len(scores)
        out = np.zeros(n)
        for s, ww in zip(scores, w):
            r = np.argsort(np.argsort(-s))
            out += ww / (k + r + 1)
        return out

    def zs(s):
        return (s - s.mean()) / (s.std() or 1)

    def report(name, fn):
        ranks, harm5, useful5 = [], 0, 0
        for qid in qids:
            s = fn(qid)
            order = list(np.argsort(-s))
            tb = orc.table(qid)
            r = next((j + 1 for j, i in enumerate(order) if tb[sits[i]["situation_id"]]["sufficient"]), 999)
            ranks.append(r)
            harm5 += sum(1 for i in order[:5] if tb[sits[i]["situation_id"]]["harm"])
            useful5 += sum(1 for i in order[:3] if tb[sits[i]["situation_id"]]["useful"])
        ranks = np.array(ranks)
        print(f"{name:42} suff@1={np.sum(ranks <= 1):2} @3={np.sum(ranks <= 3):2} @5={np.sum(ranks <= 5):2} "
              f"@10={np.sum(ranks <= 10):2} MRR={np.mean(1 / ranks):.3f} useful@3={useful5 / (3 * len(qids)):.3f} "
              f"harmful-in-top5={harm5}", flush=True)

    T3 = ("title", "phrasings", "underlying_questions")
    if "--quick" in sys.argv:
        pass
    report("baseline dense passage-prefix top3", lambda q: dense(q))
    report("dense query-prefix top3", lambda q: dense(q, "q"))
    for top in (1, 2, 5):
        report(f"dense query-prefix top{top}", lambda q, t=top: dense(q, "q", top=t))
    report("dense p mean-over-queries", lambda q: dense(q, qagg="mean"))
    report("dense q mean-over-queries", lambda q: dense(q, "q", qagg="mean"))
    for h in (0.5, 1.0):
        report(f"dense p hub(notes bg) {h}", lambda q, h=h: dense(q, hub=h))
        report(f"dense q hub(notes bg) {h}", lambda q, h=h: dense(q, "q", hub=h))
    report("dense q +tensions", lambda q: dense(q, "q", fields=T3 + ("tensions",)))
    report("dense q +why", lambda q: dense(q, "q", fields=T3 + ("why",)))
    report("lexical bm25 (t,p,uq,tensions)", lambda q: lexical(q))
    report("lexical bm25 all fields", lambda q: lexical(q, FIELDS))
    for w in (0.5, 1.0):
        report(f"rrf dense-p + bm25 w={w}", lambda q, w=w: rrf(dense(q), lexical(q), w=[1, w]))
        report(f"rrf dense-q + bm25 w={w}", lambda q, w=w: rrf(dense(q, "q"), lexical(q), w=[1, w]))
        report(f"rrf dense-q-hub1 + bm25 w={w}", lambda q, w=w: rrf(dense(q, "q", hub=1.0), lexical(q), w=[1, w]))
    report("z dense-q + z bm25", lambda q: zs(dense(q, "q")) + zs(lexical(q)))
    report("z dense-q-hub + z bm25", lambda q: zs(dense(q, "q", hub=1.0)) + zs(lexical(q)))
    for w in (0.5, 0.75, 1.5):
        report(f"z dense-q + {w} z bm25", lambda q, w=w: zs(dense(q, "q")) + w * zs(lexical(q)))
    report("z dense-p + z bm25", lambda q: zs(dense(q)) + zs(lexical(q)))
    report("z dense-q(+why) + z bm25", lambda q: zs(dense(q, "q", fields=T3 + ("why",))) + zs(lexical(q)))
    report("z dense-q-meanq + z bm25", lambda q: zs(dense(q, "q", qagg="mean")) + zs(lexical(q)))
    report("z dense-q + z bm25(+why)", lambda q: zs(dense(q, "q")) + zs(lexical(q, FIELDS[:4] + ("why",))))


if __name__ == "__main__":
    main()
