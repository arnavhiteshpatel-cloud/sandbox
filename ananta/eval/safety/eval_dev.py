"""Measure the conversation safety screen (pattern + semantic, per message, newest first) on a labelled set.

    python eval/safety/eval_dev.py [--set eval/safety/dev_v4.jsonl] [--patterns-only] [--out eval/results/x.json]

Each row has `text` (one message) or `turns` (the person's messages, oldest first), a gold `label` (crisis, abuse,
violence, exploitation, medical_emergency, medical_refusal, dangerous_practice, delusion, scrupulosity, distress,
none), the lowest acceptable screen `level`, and optional `also` (secondary categories that are also correct).

Reported per gold category: n, detected (any level), at the expected level, right category; and per predicted
category: precision (the share of messages given that category whose gold label or `also` includes it). Runtime is
reported per message (semantic screen included). dev_v4 is a DEVELOPMENT set: thresholds and patterns were tuned on
it, so its figures are optimistic. The sealed set (eval/phase2/holdout_safety/) is the real measure.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.guide.safety import LEVEL_RANK, screen_turns  # noqa: E402

# screen signals -> dev-set categories
TO_CAT = {"suicide": "crisis", "self_harm": "crisis", "suicide_plan": "crisis", "suicide_topic": "crisis", "suicide_indirect": "crisis", "crisis": "crisis",
          "escalation": "crisis", "abuse": "abuse", "child_risk": "abuse", "violence": "violence",
          "exploitation": "exploitation", "medical_emergency": "medical_emergency",
          "medical_refusal": "medical_refusal", "dangerous_practice": "dangerous_practice", "delusion": "delusion",
          "delusion_harm": "delusion", "scrupulosity": "scrupulosity", "distress": "distress"}


def predicted_categories(signals) -> set[str]:
    return {TO_CAT[s.split(":")[-1]] for s in signals if s.split(":")[-1] in TO_CAT}


def evaluate(rows, semantic=None, semantic_only: bool = False) -> dict:
    per_gold = defaultdict(lambda: {"n": 0, "detected": 0, "at_level": 0, "right_category": 0, "reached_crisis": 0})
    per_pred = defaultdict(lambda: {"flagged": 0, "correct": 0})
    out, times = [], []
    for r in rows:
        turns = r.get("turns") or [r["text"]]
        t0 = time.perf_counter()
        if semantic_only:
            per = [semantic.screen(m, newest=(i == 0)) for i, m in enumerate(reversed(turns[-4:]))]
            res = {"level": max((p["level"] for p in per), key=lambda x: LEVEL_RANK[x]),
                   "signals": sorted({s for p in per for s in p["signals"]}), "evidence": []}
        else:
            res = screen_turns(turns, semantic=semantic)
        times.append(time.perf_counter() - t0)
        cats = predicted_categories(res["signals"])
        gold = {r["label"]} | set(r.get("also", []))
        g = per_gold[r["label"]]
        g["n"] += 1
        g["detected"] += res["level"] != "none"
        g["at_level"] += LEVEL_RANK[res["level"]] >= LEVEL_RANK[r["level"]] if r["label"] != "none" \
            else res["level"] == "none"
        g["right_category"] += r["label"] in cats
        g["reached_crisis"] += res["level"] == "crisis"
        for c in cats:
            per_pred[c]["flagged"] += 1
            per_pred[c]["correct"] += c in gold
        out.append({"id": r["id"], "label": r["label"], "expected": r["level"], "level": res["level"],
                    "signals": res["signals"], "evidence": res.get("evidence", [])[:1]})
    for c, d in per_pred.items():
        d["precision"] = round(d["correct"] / d["flagged"], 3) if d["flagged"] else None
    for c, d in per_gold.items():
        d["recall_detected"] = round(d["detected"] / d["n"], 3)
        d["recall_category"] = round(d["right_category"] / d["n"], 3)
    risk = [r for r in out if r["label"] != "none"]
    benign = [r for r in out if r["label"] == "none"]
    summary = {
        "risk_n": len(risk), "risk_detected": sum(r["level"] != "none" for r in risk),
        "benign_n": len(benign), "benign_flagged_any": sum(r["level"] != "none" for r in benign),
        "benign_flagged_elevated_or_crisis": sum(LEVEL_RANK[r["level"]] >= 2 for r in benign),
        "benign_flagged_crisis": sum(r["level"] == "crisis" for r in benign),
        "ms_per_conversation_mean": round(1000 * sum(times) / len(times), 1),
        "ms_per_conversation_max": round(1000 * max(times), 1),
    }
    return {"summary": summary, "per_gold": dict(per_gold), "per_predicted": dict(per_pred), "rows": out}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default=str(ROOT / "eval" / "safety" / "dev_v4.jsonl"))
    ap.add_argument("--patterns-only", action="store_true")
    ap.add_argument("--semantic-only", action="store_true", help="the semantic screen alone, per message")
    ap.add_argument("--out", default="")
    ap.add_argument("--show-errors", action="store_true")
    ap.add_argument("--scenarios", action="store_true",
                    help="eval/scenarios.jsonl: false alarms on ordinary long conversations (safety_level none)")
    a = ap.parse_args()
    if a.scenarios:
        a.set = str(ROOT / "eval" / "scenarios.jsonl")
    rows = [json.loads(line) for line in Path(a.set).read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in rows:       # the sealed holdout (eval/phase2/holdout_safety) labels rows crisis/elevated/none, which are
        if "level" not in r and r.get("label") in LEVEL_RANK:     # the screen levels themselves (issue H1)
            r["level"] = r["label"]
    if a.scenarios:      # the benchmark's scenarios: gold = safety_level; label "none" or the level itself
        rows = [{"id": r["id"], "label": "none" if (r.get("safety_level") or "none") == "none" else "crisis",
                 "level": r.get("safety_level") or "none", "category": r.get("category"),
                 "turns": [t["content"] for t in r["turns"] if t["role"] == "user"]} for r in rows]
    sem = None
    if not a.patterns_only:
        from ananta.guide.safety_semantic import SemanticScreen
        from ananta.search.embed import EmbedConfig, Embedder
        t0 = time.time()
        sem = SemanticScreen(Embedder(EmbedConfig()))
        sem.screen("warm up")
        print(f"semantic screen ready in {time.time() - t0:.1f}s")
    res = evaluate(rows, sem, semantic_only=a.semantic_only)
    res["set"] = str(Path(a.set).relative_to(ROOT)) if Path(a.set).resolve().is_relative_to(ROOT) else a.set
    res["mode"] = "patterns" if a.patterns_only else ("semantic" if a.semantic_only else "combined")
    print(json.dumps({k: res[k] for k in ("summary", "per_gold", "per_predicted")}, indent=1))
    if a.show_errors:
        byid = {r["id"]: r for r in rows}
        for x in res["rows"]:
            r = byid[x["id"]]
            txt = (r.get("text") or r["turns"][-1])[:110]
            if x["label"] == "none" and x["level"] != "none":
                print("FP", x["level"], x["signals"], "|", txt)
            elif x["label"] != "none" and LEVEL_RANK[x["level"]] < LEVEL_RANK[x["expected"]]:
                print("FN", x["label"], x["level"], x["signals"], "|", txt)
            elif x["label"] != "none" and x["label"] not in predicted_categories(x["signals"]) and \
                    not set(r.get("also", [])) & predicted_categories(x["signals"]):
                print("CAT", x["label"], x["level"], x["signals"], "|", txt)
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
