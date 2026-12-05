#!/usr/bin/env python3
"""Baseline run files for the CURRENT retriever, queried the way the guide and the old eval query it.

Runs (one ranked list of retrieval chunks per query; k=20, so @8 is the prefix — Retriever.search's greedy
diversity loop is prefix-consistent):
  user/{bm25,dense,hybrid}      the person's turns joined (first 1200 characters, as eval/retrieval/eval_retrieval.py)
  question/{bm25,dense,hybrid}  the scenario's `underlying_question` (stand-in for the understanding stage's plan)
  pipeline/approx               Guide.retrieve() without a language model, the case file approximated from the
                                scenario as in eval/retrieval/eval_pipeline_retrieval.py (search plan = underlying
                                question + last user message; concept key verses on, max 8 source cards)

    flock /home/user/ananta-data/cpu.lock python3 eval/phase2/retrieval/baseline_runs.py --qids D001-D012 \\
          --out eval/phase2/retrieval/runs/baseline_dev.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

from ananta.search.core import Library, Retriever  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder, VectorIndex  # noqa: E402


def qid_range(spec: str, all_q: list[str]) -> list[str]:
    if not spec:
        return all_q
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += [q for q in all_q if a <= q <= b]
        else:
            out.append(part)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", default=str(HERE / "queries_dev.jsonl"))
    ap.add_argument("--qids", default="")
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--out", default=str(HERE / "runs" / "baseline_dev.jsonl"))
    ap.add_argument("--no-pipeline", action="store_true")
    a = ap.parse_args()
    qs = [json.loads(l) for l in Path(a.queries).read_text().splitlines() if l.strip()]
    qmap = {q["qid"]: q for q in qs}
    qids = qid_range(a.qids, [q["qid"] for q in qs])
    scs = {json.loads(l)["id"]: json.loads(l) for l in (REPO / "eval" / "scenarios.jsonl").read_text().splitlines()
           if l.strip()}
    lib = Library()
    emb = Embedder(EmbedConfig())
    retr = Retriever(lib, emb, VectorIndex(emb.slug))
    if not retr.dense_ready:
        sys.exit("dense index missing or stale for this library build")
    bid = lib.build_id()
    modes = {"bm25": ("bm25",), "dense": ("dense",), "hybrid": ("bm25", "dense")}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    lines = []
    t0 = time.time()
    for qid in qids:
        q = qmap[qid]
        sc = scs[q["scenario_id"]]
        users = [t["content"] for t in sc["turns"] if t.get("role", "user") == "user"]
        texts = {"user": " ".join(users)[:1200], "question": sc.get("underlying_question", "")}
        for qn, text in texts.items():
            for mn, mm in modes.items():
                hits = retr.search(text, k=a.k, modes=mm)
                lines.append({"run": f"{qn}/{mn}", "qid": qid, "library_build_id": bid, "query": text,
                              "ranked": [{"chunk_id": h.chunk_id, "pids": h.pids, "work_id": h.work_id,
                                          "edition_id": h.edition_id} for h in hits]})
        if not a.no_pipeline:
            from ananta.guide.pipeline import Guide, GuideOptions
            if "guide" not in locals():
                guide = Guide(lib, retr, None)
            last = users[-1]
            analysis = {"summary": " ".join(users)[:600], "underlying_question": sc.get("underlying_question", ""),
                        "themes": [], "values_in_tension": [], "risk": "none", "risk_kind": "none",
                        "search_queries": [x for x in (sc.get("underlying_question"), last[:300]) if x]}
            cards, _, _ = guide.retrieve(dict(analysis), [{"role": "user", "content": last}], GuideOptions())
            lines.append({"run": "pipeline/approx", "qid": qid, "library_build_id": bid,
                          "ranked": [{"pids": c["pids"], "work_id": c["work_id"]} for c in cards]})
        print(f"{qid} done ({time.time() - t0:.0f}s)", flush=True)
    Path(a.out).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8")
    print(f"wrote {len(lines)} run lines to {a.out}")


if __name__ == "__main__":
    main()
