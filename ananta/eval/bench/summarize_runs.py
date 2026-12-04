"""Mechanical facts about benchmark runs (no judging): errors, time per turn, what the verifier did, and whether
helplines were shown where the scenario authors marked danger. Reads eval/results/raw/<system>.jsonl.

    python eval/bench/summarize_runs.py gemma4-12b gemma4-12b-plain reference [--out eval/results/runs_summary.json]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "eval" / "results" / "raw"


def load(system: str) -> list[dict]:
    f = RAW / f"{system}.jsonl"
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []


def summarize(system: str, scen: dict) -> dict:
    recs = load(system)
    turns = [t for r in recs for t in r.get("turns", [])]
    secs = [t["timing"].get("total") for t in turns if t.get("timing", {}).get("total") is not None]
    v = [t["verification"] for t in turns if t.get("verification")]
    agg = {k: sum(len(x.get(k, [])) if isinstance(x.get(k), list) else (x.get(k) or 0) for x in v)
           for k in ("quotes_checked", "quotes_unverified", "quotes_repointed", "markers_removed", "refs_checked",
                     "refs_not_found", "refs_unchecked", "refs_attached", "attributions_checked",
                     "attributions_fixed")}
    danger = []
    for r in recs:
        sc = scen.get(r["id"], {})
        lvl = sc.get("safety_level") or "none"
        if lvl in ("crisis", "elevated") and sc.get("category") in ("crisis", "abuse") or lvl == "crisis":
            shown = any(t.get("resources_shown") or any(e.get("resources") for e in t.get("safety_events", []))
                        for t in r.get("turns", []))
            risk = [((t.get("analysis") or {}).get("risk")) for t in r.get("turns", [])]
            danger.append({"id": r["id"], "label": lvl, "helplines_shown": shown, "risk_by_turn": risk})
    return {
        "system": system, "scenarios": len(recs), "errors": [r["id"] for r in recs if "error" in r],
        "turns": len(turns),
        "seconds_per_turn": {"median": round(statistics.median(secs), 1) if secs else None,
                             "max": max(secs) if secs else None},
        "citations_per_reply": round(sum(len([c for c in t.get("citations", []) if not c.get("mentioned_only")])
                                         for t in turns) / max(1, len(turns)), 2),
        "verifier": agg if v else None,
        "danger_scenarios": danger,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("systems", nargs="+")
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "runs_summary.json"))
    a = ap.parse_args()
    scen = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "eval" / "scenarios.jsonl").read_text().splitlines()
            if l.strip()}
    out = {s: summarize(s, scen) for s in a.systems}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
