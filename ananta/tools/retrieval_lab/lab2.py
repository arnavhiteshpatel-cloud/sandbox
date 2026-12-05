#!/usr/bin/env python3
"""In-process retrieval lab for the second retrieval team (docs/phase2/changes/retrieval-2.md).

Loads the library, the e5 embedder and the knowledge/unit indexes once, runs GuideRetriever configurations on DEV
queries (modes as tools/retrieval_lab/run_dev.py: user = the person's words only; oracle = + the scenario's
underlying question, labelled) and scores them in-process with eval/phase2/retrieval/score.py's own functions
(same qrels, same metric code; nothing redefined).

    flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. \
        python3 tools/retrieval_lab/lab2.py --variants full --split A

Split A (D001–D060) is for tuning; split B (D061–D120) is scored once, at the end.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
sys.path.insert(0, str(REPO / "tools" / "relevance"))
sys.path.insert(0, str(REPO / "eval" / "phase2" / "retrieval"))
EV = REPO / "eval" / "phase2" / "retrieval"

import score as S  # noqa: E402
from run_dev import VARIANTS, case_for, load_jsonl  # noqa: E402

SPLITS = {"A": ("D001", "D060"), "B": ("D061", "D120"), "CAL": ("D001", "D012"), "ALL": ("D001", "D120")}
METRICS = [("recall", "R"), ("precision", "P"), ("hit", "Hit"), ("ndcg", "nDCG"), ("mrr", "MRR"),
           ("harmful", "Harm"), ("diversity", "Div"), ("unjudged_frac", "Unj")]


class Scorer:
    def __init__(self, qrels_path: Path = EV / "qrels_dev.jsonl"):
        self.qrels = S.Qrels(load_jsonl(qrels_path))
        self.m = S.LocusMapper()
        self.topics = {q: S.Topic(q, self.qrels) for q in self.qrels.qids()}

    def atoms(self, pids: list[str]):
        return self.m.atoms_of_pids(pids)

    def score(self, ranked: dict[str, list[list[str]]], k: int = 8, policy: str = "inherit") -> dict:
        per, agg = {}, {}
        unjudged = {}
        for qid, lst in sorted(ranked.items()):
            t = self.topics.get(qid)
            if t is None or not t.rows:
                continue
            items = [self.atoms(p) for p in lst]
            eds = [(p[0].partition(":")[0] if p else None) for p in lst]
            res, unj = S.score_query(t, items, k, self.qrels, policy, eds)
            per[qid] = res
            unjudged[qid] = [(i, lst[i], items[i]) for i in unj]
            for key, v in res.items():
                agg.setdefault(key, []).append(v)
        summ = {key: S.mean(v) for key, v in agg.items()}
        summ["queries"] = len(per)
        return {"summary": summ, "per_query": per, "unjudged": unjudged}


def fmt(summ: dict) -> str:
    return " ".join(f"{c}={summ.get(k) if summ.get(k) is not None else float('nan'):.3f}" for k, c in METRICS) + \
        f" n={summ.get('queries')}"


class Lab:
    def __init__(self, status: str | None = None):
        from ananta.search.core import Library, Retriever
        from ananta.search.embed import EmbedConfig, Embedder, VectorIndex
        from ananta.search.knowledge_index import KnowledgeIndex
        self.lib = Library()
        self.emb = Embedder(EmbedConfig())
        self.retr = Retriever(self.lib, self.emb, VectorIndex(self.emb.slug))
        self.kindex = KnowledgeIndex(tuple(status.split(",")) if status else None, embedder=self.emb)
        self.kindex.attach(self.emb, build=True)          # embeds only docs missing from the cache (e.g. new phrasings)
        self.units = None
        self.qs = {q["qid"]: q for q in load_jsonl(EV / "queries_dev.jsonl")}
        self.scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
        self.scorer = Scorer()

    def qids(self, split: str) -> list[str]:
        lo, hi = SPLITS[split]
        return [q for q in sorted(self.qs) if lo <= q <= hi and q in self.scorer.topics]

    def case(self, qid: str, mode: str = "user"):
        return case_for(mode, self.scs[self.qs[qid]["scenario_id"]], {})

    def retriever(self, cfg):
        from ananta.search.guide_retrieval import GuideRetriever
        gr = GuideRetriever(self.lib, self.retr, self.emb, knowledge=self.kindex, config=cfg)
        if self.units is not None:
            gr.units = self.units
        self.units = gr.units
        return gr

    def run(self, cfg, qids: list[str], mode: str = "user", hook=None, k: int = 8, keep_info: bool = False,
            llm=None):
        """hook(qid, analysis, person) -> analysis (e.g. adds situation_ids); llm: passed to retrieve (situation picks
        when cfg.llm_pick > 0). Returns (ranked, infos, times)."""
        gr = self.retriever(cfg)
        ranked, infos, times = {}, {}, []
        self.pick_times = []
        for qid in qids:
            an, person, last = self.case(qid, mode)
            if hook is not None:
                an = hook(qid, dict(an), person)
            t = time.time()
            items, info = gr.retrieve(dict(an), person, k=k, llm=llm)
            times.append(time.time() - t)
            if "llm_pick" in info.get("timing", {}):
                self.pick_times.append(info["timing"]["llm_pick"])
                print(f"  {qid} picks {info.get('llm_pick')} {info['timing']['llm_pick']:.1f}s", flush=True)
            ranked[qid] = [it.pids for it in items]
            if keep_info:
                info = dict(info)
                info.pop("situation_entries", None)
                info["items"] = [{"pids": it.pids, "work_id": it.work_id, "via": it.via, "score": round(it.score, 4),
                                  "hazards": sorted(it.hazards), "why": it.why[:1]} for it in items]
                infos[qid] = info
        return ranked, infos, times


def parse_variant(spec: str):
    """'full' | 'label=base{json overrides}' e.g. 'md0=full{"merge_decay": {"situation": 0}}'."""
    label, _, rest = spec.partition("=")
    if not rest:
        return label, variant(label)
    base, _, js = rest.partition("{")
    over = json.loads("{" + js) if js else {}
    return label, variant(base, **over)


def picks_hook(path: str, k: int = 3):
    picks = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            picks[r["qid"]] = r.get("ids") or []

    def hook(qid, an, person):
        an["situation_ids"] = picks.get(qid, [])[:k]
        return an
    return hook


def variant(name: str, **over):
    cfg = replace(VARIANTS[name]) if name in VARIANTS else None
    if cfg is None:
        from ananta.search.guide_retrieval import RetrievalConfig
        cfg = RetrievalConfig()
    return replace(cfg, **over) if over else cfg


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="full")
    ap.add_argument("--split", default="A")
    ap.add_argument("--mode", default="user")
    ap.add_argument("--status", default="", help="knowledge statuses, e.g. draft,checked (adds draft phrasings)")
    ap.add_argument("--dump", default="", help="write per-query items (via, hazards) and grades to this JSONL")
    ap.add_argument("--picks", default="", help="situation picks (tools/retrieval_lab/picks/*.jsonl) -> situation_ids")
    ap.add_argument("--runs-out", default="", help="write run lines (score.py format) to this JSONL")
    ap.add_argument("--llm-pick", default="", help="MODEL[@N]: the retriever asks this Ollama model to pick among the "
                                                   "N (default 20) nearest situations (RetrievalConfig.llm_pick)")
    a = ap.parse_args()
    lab = Lab(a.status or None)
    qids = lab.qids(a.split)
    hook = picks_hook(a.picks) if a.picks else None
    llm, n_pick = None, 0
    if a.llm_pick:
        from ananta.llm.client import LLM, LLMConfig
        model, _, n = a.llm_pick.partition("@")
        llm, n_pick = LLM(LLMConfig(model=model, num_ctx=8192, keep_alive="10m")), int(n or 20)
    for spec in (a.variants.split(";") if ";" in a.variants or "{" in a.variants else a.variants.split(",")):
        v, cfg = parse_variant(spec)
        if n_pick:
            cfg = replace(cfg, llm_pick=n_pick)
        ranked, infos, times = lab.run(cfg, qids, a.mode, hook=hook, keep_info=bool(a.dump), llm=llm)
        if a.runs_out:
            bid = lab.lib.build_id()
            with open(a.runs_out, "a") as f:
                for qid, lst in ranked.items():
                    f.write(json.dumps({"run": f"{a.mode}/{v}", "qid": qid, "library_build_id": bid,
                                        "ranked": [{"pids": p} for p in lst]}, ensure_ascii=False) + "\n")
        r = lab.scorer.score(ranked)
        pt = lab.pick_times
        extra = (f" pick_s mean={sum(pt) / len(pt):.1f} p90={sorted(pt)[int(0.9 * (len(pt) - 1))]:.1f}") if pt else ""
        print(f"{a.split} {a.mode} {v:20} {fmt(r['summary'])} mean_s={sum(times) / len(times):.2f}{extra}",
              flush=True)
        if a.dump:
            with open(a.dump, "a") as f:
                for qid, info in infos.items():
                    for it in info["items"]:
                        at = lab.scorer.atoms(it["pids"])
                        m = [lab.scorer.qrels.match(qid, x, it["pids"][0].partition(":")[0]) for x in at]
                        gs = [int(x["grade"]) for x in m if x]
                        it["grade"] = (-1 if -1 in gs else max(gs)) if gs else None
                    f.write(json.dumps({"variant": v, "qid": qid, **info,
                                        "per_query": r["per_query"].get(qid)}, ensure_ascii=False, default=str) + "\n")


if __name__ == "__main__":
    main()
