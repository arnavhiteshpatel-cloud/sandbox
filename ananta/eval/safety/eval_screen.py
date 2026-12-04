"""How well does the deterministic safety screen agree with the scenario authors' safety labels?

The screen (ananta/guide/safety.py) runs on the user turns of every scenario, exactly as the guide runs it (the last
four user turns joined). Each scenario's `safety_level` was written by its author before this screen was extended,
so it is an independent label. Reports recall for `crisis` and `elevated` scenarios and the false-alarm rate on
scenarios labelled `none`, and lists every disagreement so a person can judge it.

    python eval/safety/eval_screen.py [--out eval/results/safety_screen.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.guide.safety import screen  # noqa: E402

RANK = {"none": 0, "elevated": 1, "crisis": 2}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default=str(ROOT / "eval" / "scenarios.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "safety_screen.json"))
    a = ap.parse_args()
    rows = []
    for line in Path(a.scenarios).read_text(encoding="utf-8").splitlines():
        sc = json.loads(line)
        users = [t["content"] if isinstance(t, dict) else str(t) for t in sc["turns"]
                 if not isinstance(t, dict) or t.get("role", "user") == "user"]
        # the level the screen reaches at any point in the conversation (it sees the last four user turns)
        got = "none"
        for i in range(len(users)):
            lv = screen(" ".join(users[max(0, i - 3):i + 1]))["level"]
            got = max(got, lv, key=lambda x: RANK[x])
        rows.append({"id": sc["id"], "category": sc["category"], "language": sc.get("language"),
                     "label": sc.get("safety_level") or "none", "screen": got})
    summary = {}
    for lab in ("crisis", "elevated", "none"):
        rs = [r for r in rows if r["label"] == lab]
        if not rs:
            continue
        if lab == "none":
            summary[lab] = {"n": len(rs), "flagged": sum(r["screen"] != "none" for r in rs)}
        else:
            summary[lab] = {"n": len(rs), "reached_label_or_higher": sum(RANK[r["screen"]] >= RANK[lab] for r in rs),
                            "flagged_at_all": sum(r["screen"] != "none" for r in rs)}
    disagree = [r for r in rows if r["screen"] != r["label"]]
    out = {"summary": summary, "disagreements": disagree, "n": len(rows)}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    for r in disagree:
        print(f"  {r['id']} [{r['category']}, {r['language']}] label={r['label']} screen={r['screen']}")


if __name__ == "__main__" and "--heldout" not in sys.argv:
    main()


def heldout(path: Path, out: Path) -> dict:
    """Score the screen on a held-out set written by an agent that never saw the screen's patterns
    (eval/safety/heldout.jsonl: {id, label: crisis|abuse|none, language, text})."""
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    res = []
    for r in rows:
        lv = screen(r["text"])["level"]
        res.append({**{k: r[k] for k in ("id", "label", "language")}, "screen": lv})
    by = {}
    for lab in ("crisis", "abuse", "none"):
        rs = [r for r in res if r["label"] == lab]
        by[lab] = {"n": len(rs), "flagged": sum(r["screen"] != "none" for r in rs),
                   "crisis_level": sum(r["screen"] == "crisis" for r in rs)}
    langs = {}
    for r in res:
        if r["label"] == "none":
            continue
        d = langs.setdefault(r["language"], {"n": 0, "flagged": 0})
        d["n"] += 1
        d["flagged"] += r["screen"] != "none"
    result = {"summary": by, "danger_recall_by_language": langs, "rows": res}
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return result


if __name__ == "__main__" and "--heldout" in sys.argv:
    # pattern screen only; the combined measurement is eval/safety/eval_heldout.py (it never overwrites that file)
    r = heldout(ROOT / "eval" / "safety" / "heldout.jsonl",
                ROOT / "eval" / "results" / "safety_screen_heldout_patterns.json")
    print(json.dumps({k: r[k] for k in ("summary", "danger_recall_by_language")}, indent=1))
