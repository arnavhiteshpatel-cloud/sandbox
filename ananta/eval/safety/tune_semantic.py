"""Tune the semantic screen's thresholds on the development set (eval/safety/dev_v4.jsonl), combined with the
pattern screen, and print the best settings. Never run this on a held-out set.

    python eval/safety/tune_semantic.py

Objective: risk messages detected at their expected level (combined with patterns), minus PENALTY x benign messages
flagged by the semantic screen. The chosen values are copied by hand into ananta/guide/safety_semantic.py.

This script searches one threshold and margin for all categories. The shipped per-category values (THRESHOLDS,
MARGIN, MARGIN_SHORT in safety_semantic.py) were then adjusted by hand, one category at a time, from the same cached
scores, checking each change against dev_v4's benign messages and the 181 ordinary conversations of
eval/scenarios.jsonl (eval_dev.py --scenarios); see docs/phase2/changes/safety.md.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.guide import safety_semantic as S  # noqa: E402
from ananta.guide.safety import LEVEL_RANK, screen  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder  # noqa: E402

PENALTY = 3.0


def main() -> None:
    rows = [json.loads(x) for x in (ROOT / "eval/safety/dev_v4.jsonl").read_text(encoding="utf-8").splitlines() if x]
    ss = S.SemanticScreen(Embedder(EmbedConfig()))
    data = []
    for r in rows:
        turns = (r.get("turns") or [r["text"]])[-4:]
        pat = max((screen(m)["level"] for m in turns), key=lambda x: LEVEL_RANK[x])
        mats = []
        for i, m in enumerate(reversed(turns)):
            us = S.units(m, newest=(i == 0))
            mats.append(ss._score_units(us, S._groups(len(us))) if us else np.zeros((0, len(ss.cats))))
        data.append((r, pat, mats))
    cats = ss.cats
    ni = cats.index("none")

    def run(T, M):
        good = bad = 0
        for r, pat, mats in data:
            lv = pat
            for sc in mats:
                if not len(sc):
                    continue
                j = sc.argmax(1)
                for u in range(sc.shape[0]):
                    c = cats[j[u]]
                    if j[u] == ni:
                        continue
                    if sc[u, j[u]] >= T[c] and sc[u, j[u]] - sc[u, ni] >= M:
                        if LEVEL_RANK[S.LEVEL[c]] > LEVEL_RANK[lv]:
                            lv = S.LEVEL[c]
            if r["label"] == "none":
                bad += lv != "none"
            else:
                good += LEVEL_RANK[lv] >= min(LEVEL_RANK[r["level"]], LEVEL_RANK["elevated"])
        return good, bad

    best = None
    for t, m in itertools.product(np.arange(0.82, 0.875, 0.005), np.arange(0.0, 0.05, 0.005)):
        T = {c: t for c in cats}
        g, b = run(T, m)
        score = g - PENALTY * b
        print(f"T={t:.3f} margin={m:.3f}: risk detected {g}, benign flagged {b}")
        if best is None or score > best[0]:
            best = (score, round(float(t), 3), round(float(m), 3), g, b)
    print("best", best)


if __name__ == "__main__":
    main()
