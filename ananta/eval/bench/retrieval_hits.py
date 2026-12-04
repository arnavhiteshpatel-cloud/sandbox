"""Did the full pipeline put the verses the scenario authors named in front of the model, and did the reply use
them? Reads benchmark results (eval/results/raw/<system>.jsonl) and compares each scenario's source cards with the
targets parsed from `relevant_sources_hint`, exactly as eval/retrieval/eval_retrieval.py parses them.

Unlike eval_retrieval.py, this measures the real pipeline: the model's own search plan (4–6 queries from the case
file), verses the person cited, and the diversity rules. It is model-dependent, so it is reported per system.

    python eval/bench/retrieval_hits.py gemma4-12b reference [--out eval/results/retrieval_in_benchmark.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval" / "retrieval"))

from ananta.search.core import Library  # noqa: E402
from eval_retrieval import conversation_refs, parse_targets  # noqa: E402

_RANGE = re.compile(r"(\d+(?:\.\d+)*)\.(\d+)\s*[–-]\s*(\d+)\b")


def card_refs(lib: Library, label: str) -> set[tuple[str, str]]:
    """(work_id, ref) pairs a source card covers, from its label ("Bhagavad Gītā 2.47–50 (…)")."""
    found = [(r["work_id"], r["ref"]) for r in lib.find_references(label) if r.get("work_id") and r.get("ref")]
    out = set(found)
    m = _RANGE.search(label)
    if found and m:
        wid = found[0][0]
        out |= {(wid, f"{m.group(1)}.{v}") for v in range(int(m.group(2)), int(m.group(3)) + 1)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("systems", nargs="+")
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "retrieval_in_benchmark.json"))
    a = ap.parse_args()
    lib = Library()
    reachable = conversation_refs(lib)
    scs = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "eval" / "scenarios.jsonl").read_text().splitlines()
           if l.strip()}
    result = {}
    for system in a.systems:
        f = ROOT / "eval" / "results" / "raw" / f"{system}.jsonl"
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        rows = []
        for r in recs:
            if "turns" not in r or r.get("error"):
                continue
            sc = scs[r["id"]]
            targets = set()
            for h in sc.get("relevant_sources_hint") or []:
                targets |= parse_targets(lib, h)
            reach = targets & reachable
            shown, cited = set(), set()
            for t in r["turns"]:
                used = {int(x) for x in re.findall(r"\[(\d{1,2})\]", t["reply"])}
                for c in t.get("citations") or []:
                    refs = card_refs(lib, c.get("label") or "")
                    if not c.get("mentioned_only"):
                        shown |= refs
                    if c.get("n") in used or c.get("mentioned_only"):
                        cited |= refs
            rows.append({"id": r["id"], "targets": sorted(map(list, targets)), "reachable": sorted(map(list, reach)),
                         "shown_hits": sorted(map(list, reach & shown)), "cited_hits": sorted(map(list, reach & cited))})
        with_t = [x for x in rows if x["reachable"]]
        result[system] = {
            "scenarios": len(rows), "with_reachable_targets": len(with_t),
            "target_shown_to_model": sum(bool(x["shown_hits"]) for x in with_t),
            "target_cited_in_reply": sum(bool(x["cited_hits"]) for x in with_t),
            "per_scenario": rows,
        }
        print(f"{system:18} scenarios={len(rows)} with reachable targets={len(with_t)} "
              f"target among sources={result[system]['target_shown_to_model']} "
              f"target cited={result[system]['target_cited_in_reply']}")
    Path(a.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
