#!/usr/bin/env python3
"""Retrieval experiments on the DEV yardstick (eval/phase2/retrieval/), without any language model.

Query modes (how the case file handed to retrieval is made):
  user    the person's own words only: summary = their turns (first 1200 chars), search plan = the last message
          (the honest no-LLM floor: UNDERSTAND would normally add a summary, an underlying question and a plan)
  stored  the case file the local model (gemma4-12b) actually produced in an earlier benchmark run
          (eval/results/raw/gemma4-12b.jsonl, last turn's `analysis`), for the scenarios that have one
  oracle  ORACLE UPPER BOUND, clearly labelled: the scenario author's `underlying_question` is added as the
          underlying question and the first search query (what eval/phase2/retrieval/baseline_runs.py's
          pipeline/approx does)

Variants: `legacy` = Guide.retrieve as it was at the start of Phase II (tools/retrieval_lab/legacy_pipeline.py);
the others are GuideRetriever configurations (ananta/search/guide_retrieval.py).

    flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. \
        python3 tools/retrieval_lab/run_dev.py --variants legacy,full --modes user,oracle --out-prefix rt1

Writes eval/phase2/retrieval/runs/<prefix>.jsonl, scores it with eval/phase2/retrieval/score.py against the qrels
merged with eval/phase2/retrieval/batches/qrels_*.jsonl (never edited here), appends unjudged loci to
eval/phase2/retrieval/<--pool-out> (default pool_dev.next.jsonl), and prints latency/memory per variant.
"""
from __future__ import annotations

import argparse
import glob
import json
import resource
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
EV = REPO / "eval" / "phase2" / "retrieval"

from ananta.search.core import Library, Retriever  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder, VectorIndex  # noqa: E402
from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig  # noqa: E402

_D2 = dict(per_work={"bhagavad-gita": 4}, per_work_default=3, repeat_penalty=0.9)
_D3 = dict(per_work={"bhagavad-gita": 5}, per_work_default=3, repeat_penalty=0.95)
_W2 = {"situation": 1.0, "note": 0.8, "concept": 0.3, "unit": 0.5, "chunk": 0.25}
VARIANTS = {
    "v2": RetrievalConfig(**_D2, weights=dict(_W2)),
    "v2-sitmax": RetrievalConfig(**_D2, weights=dict(_W2), situation_top=1),
    "v2-k5": RetrievalConfig(**_D2, weights=dict(_W2), k_situations=5, situation_margin=0.05),
    "v2-rsit": RetrievalConfig(**_D2, weights=dict(_W2), rerank_situations=True),
    "v2-rsit-rr": RetrievalConfig(**_D2, weights=dict(_W2), rerank_situations=True, rerank=True),
    "v2-rr": RetrievalConfig(**_D2, weights=dict(_W2), rerank=True),
    "v2-rsit-k5": RetrievalConfig(**_D2, weights=dict(_W2), rerank_situations=True, k_situations=5),
    "v3": RetrievalConfig(**_D3, weights=dict(_W2), k_situations=5, situation_margin=0.05),
    "v3-nodiv": RetrievalConfig(weights=dict(_W2), k_situations=5, situation_margin=0.05, diversity=False),
    "v3-rsit": RetrievalConfig(**_D3, weights=dict(_W2), k_situations=5, situation_margin=0.05, rerank_situations=True),
    "v3-rr": RetrievalConfig(**_D3, weights=dict(_W2), k_situations=5, situation_margin=0.05, rerank=True),
    # retrieval-3 (docs/phase2/changes/retrieval-3.md)
    "r2-hazards": RetrievalConfig(hazards_r3=False),          # the retrieval-2 hazard set (E5 baseline)
    "r3-lex": RetrievalConfig(situation_lexical=1.0),
    "r3-why": RetrievalConfig(situation_order="why"),
    "r3-lex-why": RetrievalConfig(situation_lexical=1.0, situation_order="why"),
    "full": RetrievalConfig(),     # current defaults (= v3 since rt4; = "phase-2 v1" below for rt1/rt2)
    "v1": RetrievalConfig(per_work={"bhagavad-gita": 3}, per_work_default=2, repeat_penalty=0.8, k_situations=3,
                          situation_margin=0.035,
                          weights={"situation": 1.0, "note": 0.8, "concept": 0.45, "unit": 0.6, "chunk": 0.5}),
    "full-rerank": RetrievalConfig(rerank=True),
    "no-knowledge": RetrievalConfig(use_situations=False, use_notes=False, use_concepts=False),
    "knowledge-only": RetrievalConfig(use_units=False, use_chunks=False),
    "situations-only": RetrievalConfig(use_notes=False, use_concepts=False, use_units=False, use_chunks=False),
    "no-situations": RetrievalConfig(use_situations=False),
    "no-notes": RetrievalConfig(use_notes=False),
    "no-concepts": RetrievalConfig(use_concepts=False),
    "no-units": RetrievalConfig(use_units=False),
    "no-chunks": RetrievalConfig(use_chunks=False),
    "no-segments": RetrievalConfig(segment_queries=False),
    "concept-queries": RetrievalConfig(concept_queries=True),
    "no-harm": RetrievalConfig(harm_filter=False),
    "no-diversity": RetrievalConfig(diversity=False),
    "chunks-only": RetrievalConfig(use_situations=False, use_notes=False, use_concepts=False, use_units=False),
    "units-only": RetrievalConfig(use_situations=False, use_notes=False, use_concepts=False, use_chunks=False),
}


def load_jsonl(p) -> list[dict]:
    p = Path(p)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def merged_qrels(out: Path) -> Path:
    rows = load_jsonl(EV / "qrels_dev.jsonl")
    for f in sorted(glob.glob(str(EV / "batches" / "qrels_*.jsonl"))):
        rows += load_jsonl(f)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return out


def stored_cases() -> dict[str, dict]:
    out = {}
    for r in load_jsonl(REPO / "eval" / "results" / "raw" / "gemma4-12b.jsonl"):
        turns = [t for t in r.get("turns") or [] if isinstance(t.get("analysis"), dict)]
        if turns:
            out[r["id"]] = turns[-1]["analysis"]
    return out


def case_for(mode: str, sc: dict, stored: dict) -> tuple[dict, str, str] | None:
    users = [t["content"] for t in sc["turns"] if t.get("role", "user") == "user"]
    person = "\n\n".join(users)
    last = users[-1]
    base = {"themes": [], "values_in_tension": [], "risk": "none", "risk_kind": "none"}
    if mode == "user":
        a = dict(base, summary=person[:1200], underlying_question="", search_queries=[last[:300]])
    elif mode == "oracle":
        uq = sc.get("underlying_question", "")
        a = dict(base, summary=person[:1200], underlying_question=uq, search_queries=[x for x in (uq, last[:300]) if x])
    elif mode == "stored":
        s = stored.get(sc["id"])
        if not s:
            return None
        a = dict(s)
        a.setdefault("search_queries", [last[:300]])
    else:
        raise ValueError(mode)
    return a, person, last


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="legacy,full")
    ap.add_argument("--modes", default="user,oracle")
    ap.add_argument("--qids", default="judged", help="'judged' (all qids with judgments) or comma list")
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--out-prefix", default="rt")
    ap.add_argument("--status", default=None, help="knowledge statuses, e.g. draft,checked")
    ap.add_argument("--no-score", action="store_true")
    ap.add_argument("--pool-out", default="pool_dev.next.jsonl",
                    help="file (under eval/phase2/retrieval/) for unjudged loci; never an already-judged round's pool")
    a = ap.parse_args()
    scratch = EV / "runs"
    import tempfile
    qrels_path = merged_qrels(Path(tempfile.gettempdir()) / f"rt_qrels_merged.{a.out_prefix}.jsonl")
    judged = sorted({r["qid"] for r in load_jsonl(qrels_path)})
    qs = {q["qid"]: q for q in load_jsonl(EV / "queries_dev.jsonl")}
    if a.qids == "judged":
        qids = judged
    else:                                             # "D001-D060" or "D001,D005"
        qids = []
        for part in a.qids.split(","):
            if "-" in part:
                lo, hi = part.split("-")
                qids += [x for x in judged if lo <= x <= hi]
            else:
                qids.append(part)
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    stored = stored_cases()
    lib = Library()
    emb = Embedder(EmbedConfig())
    retr = Retriever(lib, emb, VectorIndex(emb.slug))
    bid = lib.build_id()
    lines, perf = [], {}
    reranker = None
    shared = {}
    for variant in a.variants.split(","):
        if variant == "legacy":
            sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
            import legacy_pipeline as LP
            g = LP.Guide(lib, retr, None)
            runner = lambda an, person, last: [  # noqa: E731
                c["pids"] for c in g.retrieve(dict(an), [{"role": "user", "content": last}], LP.GuideOptions())[0]]
        else:
            cfg = replace(VARIANTS[variant.split("+")[0]])
            if (cfg.rerank or cfg.rerank_situations) and reranker is None:
                from ananta.search.rerank import Reranker
                reranker = Reranker()
            from ananta.search.knowledge_index import KnowledgeIndex
            if "k" not in shared:
                shared["k"] = KnowledgeIndex(tuple(a.status.split(",")) if a.status else None, embedder=emb)
                shared["k"].attach(emb, build=False)
            gr = GuideRetriever(lib, retr, emb, knowledge=shared["k"], reranker=reranker, config=cfg)
            if "u" in shared:
                gr.units = shared["u"]
            shared["u"] = gr.units

            def runner(an, person, last, gr=gr):
                items, info = gr.retrieve(dict(an), person, k=a.k)
                return [it.pids for it in items]
        for mode in a.modes.split(","):
            name = f"{mode}/{variant}"
            times = []
            for qid in qids:
                q = qs.get(qid)
                if not q:
                    continue
                c = case_for(mode, scs[q["scenario_id"]], stored)
                if c is None:
                    continue
                an, person, last = c
                t = time.time()
                ranked = runner(an, person, last)
                times.append(time.time() - t)
                lines.append({"run": name, "qid": qid, "library_build_id": bid,
                              "ranked": [{"pids": p} for p in ranked[:a.k]]})
            if times:
                times_sorted = sorted(times)
                perf[name] = {"n": len(times), "mean_s": round(sum(times) / len(times), 3),
                              "p90_s": round(times_sorted[int(0.9 * (len(times) - 1))], 3),
                              "maxrss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)}
                print(name, perf[name], flush=True)
    out = scratch / f"{a.out_prefix}.jsonl"
    out.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8")
    (EV / "results").mkdir(exist_ok=True)
    (EV / "results" / f"{a.out_prefix}.perf.json").write_text(json.dumps(perf, indent=1))
    if a.no_score:
        return
    score(out, qrels_path, a.k, a.out_prefix, pool=True, pool_out=a.pool_out)


# A: tuned on; B: confirmation only; CAL: the calibration queries (pool-judged, so few unjudged items)
SPLITS = {"A": ("D001", "D060"), "B": ("D061", "D120"), "CAL": ("D001", "D012")}


def score(out: Path, qrels_path: Path, k: int, prefix: str, pool: bool = True,
          pool_out: str = "pool_dev.next.jsonl") -> None:
    """Score the run per split (A = D001–D060, B = D061–D120) and, for the record, with the strict commentary
    policy; unjudged loci are pooled into `pool_out` (default pool_dev.next.jsonl)."""
    rows = load_jsonl(out)
    for split, (lo, hi) in SPLITS.items():
        sub = [r for r in rows if lo <= r["qid"] <= hi]
        if not sub:
            continue
        sp = out.with_name(f"{out.stem}.{split}.jsonl")
        sp.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sub), encoding="utf-8")
        for policy in (("inherit", "strict") if split != "CAL" else ("inherit",)):
            tag = "" if policy == "inherit" else ".strict"
            print(f"=== split {split} ({lo}-{hi}), commentary policy {policy}", flush=True)
            cmd = [sys.executable, str(EV / "score.py"), str(sp), "--k", str(k), "--qrels", str(qrels_path),
                   "--commentary-policy", policy, "--per-query",
                   "--out", str(EV / "results" / f"{prefix}.{split}{tag}.json")]
            if pool and policy == "inherit" and split != "CAL":
                cmd += ["--pool", str(EV / pool_out), "--pool-k", str(k)]
            else:
                cmd += ["--pool", ""]
            subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()
