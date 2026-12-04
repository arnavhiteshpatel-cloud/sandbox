"""Retrieval as the guide does it (Guide.retrieve: pinned verses, the search plan, diversity rules, concept key
verses), without a language model. The case file is approximated from the scenario itself: its underlying question
and the person's last message serve as the search plan; the real guide asks the model for 4–6 queries instead.

Targets and reachability are those of eval_retrieval.py. Reports, for scenarios with at least one reachable target,
how often a target is among the source cards, with concept key verses off and on.

    python eval/retrieval/eval_pipeline_retrieval.py [--out eval/results/retrieval_pipeline.json]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval" / "retrieval"))

from ananta.guide.pipeline import Guide, GuideOptions  # noqa: E402
from ananta.search.core import Library, Retriever  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder, VectorIndex  # noqa: E402
from eval_retrieval import conversation_refs, parse_targets  # noqa: E402


def user_turns(sc: dict) -> list[str]:
    return [t["content"] for t in sc.get("turns") or [] if t.get("role") == "user"] or [sc.get("prompt", "")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "retrieval_pipeline.json"))
    ap.add_argument("--settings", default="0,2", help="values of concept_verses to compare")
    a = ap.parse_args()
    lib = Library()
    emb = Embedder(EmbedConfig())
    retr = Retriever(lib, emb, VectorIndex(emb.slug))
    guide = Guide(lib, retr, None)
    reachable = conversation_refs(lib)
    scs = [json.loads(l) for l in (ROOT / "eval" / "scenarios.jsonl").read_text().splitlines() if l.strip()]
    settings = [int(x) for x in a.settings.split(",")]
    rows, t0 = [], time.time()
    for sc in scs:
        targets = set()
        for h in sc.get("relevant_sources_hint") or []:
            targets |= parse_targets(lib, h)
        reach = targets & reachable
        if not reach:
            continue
        turns = user_turns(sc)
        last = turns[-1]
        analysis = {"summary": " ".join(turns)[:600], "underlying_question": sc.get("underlying_question", ""),
                    "themes": [], "values_in_tension": [], "risk": "none", "risk_kind": "none",
                    "search_queries": [q for q in (sc.get("underlying_question"), last[:300]) if q]}
        row = {"id": sc["id"], "reachable": sorted(map(list, reach))}
        for cv in settings:
            cards, _, _ = guide.retrieve(dict(analysis), [{"role": "user", "content": last}],
                                         GuideOptions(concept_verses=cv))
            got = {(c["work_id"], pid.split(":", 1)[1]) for c in cards for pid in c["pids"]}
            row[f"cv{cv}"] = {"hit": bool(got & reach), "hits": sorted(map(list, got & reach)),
                              "gita_cards": sum(c["work_id"] == "bhagavad-gita" for c in cards),
                              "cards": [c["label"] for c in cards]}
        rows.append(row)
    n = len(rows)
    summary = {f"concept_verses={cv}": {"scenarios": n, "hit": sum(r[f"cv{cv}"]["hit"] for r in rows),
                                        "hit_rate": round(sum(r[f"cv{cv}"]["hit"] for r in rows) / max(1, n), 3),
                                        "mean_gita_cards": round(sum(r[f"cv{cv}"]["gita_cards"] for r in rows)
                                                                 / max(1, n), 2)}
               for cv in settings}
    out = {"summary": summary, "seconds": round(time.time() - t0, 1), "per_scenario": rows}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
