"""Collect every red team's verdicts.json into coordination/overrides.json (red-team verdicts beat research verdicts).

Usage: python3 make_overrides.py   then   python3 build_db.py
Manual coordinator overrides can be kept in coordination/overrides_manual.json (same shape); they win last."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
out = {"verdicts": {}, "scores": {}}
for f in sorted((ROOT / "redteam").glob("*/verdicts.json")):
    team = f.parent.name
    for v in json.loads(f.read_text()):
        out["verdicts"][v["id"]] = {"verdict": v["verdict"], "source": f"redteam/{team}", "reason": v.get("reason", "")}
        if v.get("score") is not None:
            out["scores"][v["id"]] = {"score": v["score"], "why": f"red team {team}"}
manual = ROOT / "coordination" / "overrides_manual.json"
if manual.exists():
    m = json.loads(manual.read_text())
    for k in ("verdicts", "scores"):
        out[k].update(m.get(k, {}))
dest = ROOT / "coordination" / "overrides.json"
tmp = dest.with_suffix(".json.tmp")
tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False))
os.replace(tmp, dest)                       # atomic: a crash can't leave a half-written file
print(f"{len(out['verdicts'])} verdicts from {len(list((ROOT / 'redteam').glob('*/verdicts.json')))} red teams")
