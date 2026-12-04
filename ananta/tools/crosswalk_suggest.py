"""Suggest catalog work_ids for corpus works whose work_id is not in catalog/works/*.jsonl.

Prints: corpus_work_id -> candidates (by folded title / alt-title / id match). Review by hand, then record
accepted pairs in catalog/crosswalk.json (corpus work_id -> catalog work_id).
"""
import json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ananta.textutil import fold_nospace
from ananta.paths import REPO_ROOT, library_db_path

cat = {}
for f in sorted((REPO_ROOT / "catalog" / "works").glob("*.jsonl")):
    for l in f.read_text(encoding="utf-8").splitlines():
        if l.strip():
            w = json.loads(l); cat.setdefault(w["work_id"], w)
keys = {}
for wid, w in cat.items():
    names = [w.get("title") or "", wid.replace("-", " ")] + list(w.get("alt_titles") or [])
    for n in names:
        k = fold_nospace(n.split("(")[0])
        if k:
            keys.setdefault(k, set()).add(wid)
xw = json.loads((REPO_ROOT / "catalog" / "crosswalk.json").read_text()) if (REPO_ROOT / "catalog" / "crosswalk.json").exists() else {}
xw = xw.get("map", xw)
corpus = {}
for p in sorted(Path(sys.argv[1] if len(sys.argv) > 1 else library_db_path().parent / "corpus").glob("*.meta.json")):
    m = json.loads(p.read_text())
    corpus.setdefault(m["work_id"], m.get("title", ""))
miss = 0
for wid, title in sorted(corpus.items()):
    if wid in cat or wid in xw:
        continue
    miss += 1
    cands = set()
    for n in (title.split(" — ")[0], wid.replace("-", " ")):
        k = fold_nospace(n.split("(")[0])
        cands |= keys.get(k, set())
        if not cands and len(k) > 6:
            cands |= {w for kk, ws in keys.items() if kk.startswith(k[:max(7, len(k) - 3)]) for w in ws}
    print(f"{wid}\t{title.split(' — ')[0]}\t{sorted(cands)[:6]}")
print(f"# {miss} of {len(corpus)} corpus works need a crosswalk entry", file=sys.stderr)
