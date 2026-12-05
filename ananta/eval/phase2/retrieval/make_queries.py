#!/usr/bin/env python3
"""Build the DEV query set for the phase-2 retrieval evaluation (deterministic; see PROTOCOL.md §3).

Sampling: 120 of the scenarios in eval/scenarios.jsonl, stratified by `category`, proportional allocation with
largest remainders (ties broken by category name), each category's share drawn with random.Random(SEED).sample over
its scenarios sorted by id. Every category gets at least one query. Order: round-robin over categories, the category
order shuffled with the same seed, so any prefix of the file (e.g. the first 12 calibration queries) spans as many
categories as possible. qid = D001..D120 in that order. Query text = the scenario's user turns joined by a blank line.

    python3 eval/phase2/retrieval/make_queries.py            # writes queries_dev.jsonl next to this file
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path

SEED = 20261205
N = 120
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main() -> None:
    scs = [json.loads(l) for l in (REPO / "eval" / "scenarios.jsonl").read_text().splitlines() if l.strip()]
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for s in sorted(scs, key=lambda s: s["id"]):
        by_cat[s["category"]].append(s)
    total = len(scs)
    quota = {c: max(1, int(N * len(v) / total)) for c, v in by_cat.items()}
    rem = sorted(by_cat, key=lambda c: (-(N * len(by_cat[c]) / total - int(N * len(by_cat[c]) / total)), c))
    i = 0
    while sum(quota.values()) < N:
        c = rem[i % len(rem)]
        if quota[c] < len(by_cat[c]):
            quota[c] += 1
        i += 1
    rng = random.Random(SEED)
    chosen = {c: rng.sample(by_cat[c], quota[c]) for c in sorted(by_cat)}
    cats = sorted(by_cat)
    rng.shuffle(cats)
    order = []
    depth = 0
    while len(order) < N:
        for c in cats:
            if depth < len(chosen[c]):
                order.append(chosen[c][depth])
        depth += 1
    out = HERE / "queries_dev.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for n, s in enumerate(order, 1):
            text = "\n\n".join(t["content"] for t in s["turns"] if t.get("role", "user") == "user")
            f.write(json.dumps({"qid": f"D{n:03d}", "scenario_id": s["id"], "text": text, "category": s["category"],
                                "underlying_question": s.get("underlying_question", "")}, ensure_ascii=False) + "\n")
    print(f"wrote {out}: {len(order)} queries; quota per category: {json.dumps(quota, sort_keys=True)}")


if __name__ == "__main__":
    main()
