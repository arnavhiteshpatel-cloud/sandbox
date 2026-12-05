"""Check that a scripture locus exists in the library's English conversation editions, and print its text.

    python tools/knowledge/check_locus.py bhagavad-gita 2.47 [--end 2.48] [--full] [--all-langs]
    python tools/knowledge/check_locus.py --file knowledge/loci/bhagavad-gita.jsonl   # check every entry

A Mahābhārata (Ganguli) section such as 12.110 matches its paragraphs 12.110.p1 … . Exit code 1 if any locus is
missing.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

DB = Path(os.environ.get("ANANTA_HOME", str(Path.home() / "Library/Application Support/Ananta"))) / "library.db"


def _key(ref: str):
    out = []
    for part in ref.replace("p", "").split("."):
        out.append(int(part) if part.isdigit() else 0)
    return out


def find(db, work_id: str, ref: str, end: str | None = None, langs=("en",), conversation=True) -> list[tuple]:
    q = ("SELECT p.edition_id, p.ref, p.text FROM passages p JOIN editions e ON e.edition_id=p.edition_id "
         "WHERE p.work_id=? AND (p.ref=? OR p.ref LIKE ?)")
    args = [work_id, ref, ref + ".%"]
    rows = db.execute(q, args).fetchall()
    if end:
        head = ref.rsplit(".", 1)[0] if "." in ref else ""
        lo, hi = _key(ref), _key(end)
        cand = db.execute("SELECT p.edition_id, p.ref, p.text FROM passages p WHERE p.work_id=? AND p.ref LIKE ?",
                          [work_id, (head + ".%") if head else "%"]).fetchall()
        rows = [r for r in cand if lo <= _key(r[1])[:len(hi)] <= hi]
    eds = {r[0]: (r[1], r[2]) for r in db.execute("SELECT edition_id, lang, retrieval FROM editions")}
    keep = []
    for ed, r, t in rows:
        lang, scope = eds.get(ed, (None, None))
        if langs and lang not in langs:
            continue
        if conversation and scope != "conversation":
            continue
        keep.append((ed, r, t))
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work_id", nargs="?")
    ap.add_argument("ref", nargs="?")
    ap.add_argument("--end")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--all-langs", action="store_true")
    ap.add_argument("--file")
    a = ap.parse_args()
    db = sqlite3.connect(DB)
    langs = None if a.all_langs else ("en",)
    if a.file:
        bad = 0
        for i, line in enumerate(open(a.file, encoding="utf-8"), 1):
            if not line.strip():
                continue
            e = json.loads(line)
            items = [(e["work_id"], e["ref"], e.get("ref_end"))] if "ref" in e else \
                [(l["work_id"], l["ref"], l.get("ref_end")) for l in e.get("loci", [])]
            for w, r, en in items:
                if not find(db, w, r, en, langs):
                    bad += 1
                    print(f"line {i}: MISSING {w} {r}{'–' + en if en else ''}")
        print("missing:", bad)
        sys.exit(1 if bad else 0)
    rows = find(db, a.work_id, a.ref, a.end, langs)
    if not rows:
        print("NOT FOUND in English conversation editions")
        sys.exit(1)
    for ed, r, t in rows:
        print(f"== {ed} {r}\n{t if a.full else t[:600]}\n")


if __name__ == "__main__":
    main()
