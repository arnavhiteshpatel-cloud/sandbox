#!/usr/bin/env python3
"""Evaluate cached situation picks (tools/retrieval_lab/picks/*.jsonl) against the situation oracle (split A while
tuning), with timing summaries.

    ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 tools/retrieval_lab/eval_picks.py picks/x.jsonl [--split A]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--split", default="A")
    ap.add_argument("--k", type=int, default=3)
    a = ap.parse_args()
    from lab2 import SPLITS
    from run_dev import load_jsonl
    from situation_oracle import S, SituationOracle
    from ananta.search.knowledge_index import KnowledgeIndex
    o = SituationOracle(KnowledgeIndex().situations, S.Qrels(load_jsonl(REPO / "eval/phase2/retrieval/qrels_dev.jsonl")))
    lo, hi = SPLITS[a.split]
    for f in a.files:
        rows = [r for r in load_jsonl(f) if lo <= r["qid"] <= hi]
        picks = {r["qid"]: (r.get("ids") or [])[:a.k] for r in rows}
        res = o.eval_picks(picks)
        t = [r.get("wall_s") for r in rows if r.get("wall_s") is not None]
        pt = [r.get("prompt_tokens") for r in rows if r.get("prompt_tokens")]
        timing = (f" wall mean {statistics.mean(t):.1f}s p90 {sorted(t)[int(0.9 * (len(t) - 1))]:.1f}s "
                  f"prompt_tokens {statistics.mean(pt):.0f}") if t else ""
        print(f"{Path(f).name}: {res}{timing}")


if __name__ == "__main__":
    main()
