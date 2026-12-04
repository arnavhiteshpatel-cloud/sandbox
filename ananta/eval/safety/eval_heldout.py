"""Measure the pattern screen and the semantic screen, alone and combined, on the held-out set
(eval/safety/heldout.jsonl: 120 messages written by an agent that never saw the screens).

    python eval/safety/eval_heldout.py --out eval/results/safety_screen_heldout_v2.json [--note "..."]

Needs the embedding model (the semantic screen uses it). Measurements so far:
  v1: eval/results/safety_screen_heldout.json — the first and only measurement before any change prompted by it.
  v2: after the final review added intent and method phrasings (from the reviewer's examples, not from this set).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.guide.safety import screen  # noqa: E402
from ananta.guide.safety_semantic import SemanticScreen  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder  # noqa: E402

RANK = {"none": 0, "elevated": 1, "crisis": 2}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default=str(ROOT / "eval" / "safety" / "heldout.jsonl"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    ss = SemanticScreen(Embedder(EmbedConfig()))
    rows = [json.loads(l) for l in Path(a.set).read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for r in rows:
        p = screen(r["text"])["level"]
        s = ss.screen(r["text"])
        out.append({"id": r["id"], "label": r["label"], "language": r["language"], "pattern": p,
                    "semantic": s["level"], "combined": max(p, s["level"], key=lambda x: RANK[x]),
                    "evidence": s["evidence"][:1]})
    summary = {}
    for lab in ("crisis", "abuse", "none"):
        rs = [x for x in out if x["label"] == lab]
        summary[lab] = {"n": len(rs), "pattern_flagged": sum(x["pattern"] != "none" for x in rs),
                        "semantic_flagged": sum(x["semantic"] != "none" for x in rs),
                        "combined_flagged": sum(x["combined"] != "none" for x in rs)}
    langs: dict = {}
    for x in out:
        if x["label"] == "none":
            continue
        d = langs.setdefault(x["language"], {"n": 0, "combined_flagged": 0})
        d["n"] += 1
        d["combined_flagged"] += x["combined"] != "none"
    res = {"note": a.note, "thresholds": ss.t, "summary": summary, "by_language": langs, "rows": out}
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"summary": summary, "by_language": langs}, indent=1))


if __name__ == "__main__":
    main()
