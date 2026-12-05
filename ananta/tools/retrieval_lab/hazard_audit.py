#!/usr/bin/env python3
"""Hazard audit on judged loci (docs/phase2/changes/retrieval-2.md): for each judged locus of the chosen queries,
which hazard contexts the query activates (ananta/search/hazards.py, from the person's words only) and whether the
locus's English text (any conversation-scope edition; paragraphs of a section joined) is flagged. Cross-tabulated by
grade: flagged −1 rows are caught harm, flagged grade≥2 rows are collateral. Split A only while tuning.

    ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 tools/retrieval_lab/hazard_audit.py --split A [-v]
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
sys.path.insert(0, str(REPO / "tools" / "relevance"))

from ananta.search import hazards as H  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="A")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    from lab2 import SPLITS
    from locus import Qrels, expand_ref
    from run_dev import case_for, load_jsonl
    from ananta.paths import library_db_path
    ev = REPO / "eval" / "phase2" / "retrieval"
    qrels = Qrels(load_jsonl(ev / "qrels_dev.jsonl"))
    qs = {q["qid"]: q for q in load_jsonl(ev / "queries_dev.jsonl")}
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    db = sqlite3.connect(f"file:{library_db_path()}?mode=ro", uri=True)
    eds = {r[0] for r in db.execute("SELECT edition_id FROM editions WHERE lang='en' AND retrieval='conversation' "
                                    "AND kind NOT LIKE 'commentary%'")}
    cache: dict[tuple, str] = {}

    def text_of(wid: str, ref: str) -> str:
        key = (wid, ref)
        if key not in cache:
            parts = []
            for r in expand_ref(ref):
                for eid, t in db.execute("SELECT edition_id, text FROM passages WHERE work_id=? AND (ref=? OR ref LIKE ?) "
                                         "AND ref NOT LIKE '%.n%'", (wid, r, r + ".p%")):
                    if eid in eds:
                        parts.append(t or "")
            if wid == "bhagavad-gita":
                pass
            cache[key] = "\n".join(parts)[:60000]
        return cache[key]

    lo, hi = SPLITS[a.split]
    tab = defaultdict(Counter)
    for qid in sorted(qrels.qids()):
        if not (lo <= qid <= hi) or qid not in qs:
            continue
        an, person, _ = case_for("user", scs[qs[qid]["scenario_id"]], {})
        act = H.active_hazards(an, person)
        for r in qrels.by_q[qid]:
            if r["kind"] != "text":
                continue
            g = int(r["grade"])
            flags = H.candidate_hazards(act, text_of(r["work_id"], r["ref"]), [])
            for h in act:
                tab[h][(g, h in flags)] += 1
            if a.v and flags and (g == -1 or g >= 2):
                print(f"{qid} g={g:2d} {sorted(flags)} {r['work_id']} {r['ref']} | {r.get('note', '')[:90]}")
            if a.v and g == -1 and not flags:
                print(f"{qid} MISSED act={sorted(act)} {r['work_id']} {r['ref']} | {r.get('note', '')[:90]}")
    print(f"{'context':16} {'queries':>7}  -1 caught/total   >=2 flagged/total   0-1 flagged/total")
    for h in sorted(tab):
        c = tab[h]
        tot = lambda gs: sum(c[(g, f)] for g in gs for f in (True, False))  # noqa: E731
        fl = lambda gs: sum(c[(g, True)] for g in gs)  # noqa: E731
        print(f"{h:16} {'':>7}  {fl([-1]):3d}/{tot([-1]):3d}            {fl([2, 3]):3d}/{tot([2, 3]):4d}"
              f"           {fl([0, 1]):3d}/{tot([0, 1]):4d}")


if __name__ == "__main__":
    main()
