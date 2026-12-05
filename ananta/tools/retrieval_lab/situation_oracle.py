#!/usr/bin/env python3
"""Which curated situations could serve each DEV query (docs/phase2/changes/retrieval-2.md, "situation oracle").

For a query and a situation: the grade>=2 recall units (score.py's definition) that the situation's curated loci
overlap (a locus range covers a qrel ref or the qrel covers a locus ref), whether one of them is grade 3, and the
grade -1 rows they overlap. A situation is *useful* for a query when it overlaps >=1 recall unit and *sufficient*
when its loci alone could make a hit (a grade-3 unit or >=2 units). This is generous (the retriever shows a <=3-verse
window of a range, and per-work caps apply), so it is an upper bound used only to evaluate situation selection.

Used for tuning on split A only; nothing here touches the knowledge files or the qrels.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "relevance"))
sys.path.insert(0, str(REPO / "eval" / "phase2" / "retrieval"))

import score as S  # noqa: E402
from locus import expand_ref, ref_covers  # noqa: E402


def _members(ref: str, ref_end: str | None) -> tuple[str, ...]:
    ref = str(ref).replace("–", "-").replace(":", ".")
    if ref_end:
        end = str(ref_end).replace("–", "-").replace(":", ".")
        head = ref.rsplit(".", 1)[0] + "." if "." in ref else ""
        tail = end[len(head):] if head and end.startswith(head) else end
        if "." not in tail:
            return expand_ref(f"{ref}-{tail}")
        return expand_ref(f"{ref}-{end}")
    return expand_ref(ref)


def _overlap(lm: tuple[str, ...], qm: tuple[str, ...]) -> bool:
    return any(ref_covers(a, b) or ref_covers(b, a) for a in lm for b in qm)


class SituationOracle:
    def __init__(self, situations: list[dict], qrels: S.Qrels):
        self.sits = situations
        self.qrels = qrels
        self.topics = {q: S.Topic(q, qrels) for q in qrels.qids()}
        self._cache: dict[str, dict[str, dict]] = {}

    def table(self, qid: str) -> dict[str, dict]:
        """situation_id -> {"units": n, "g3": bool, "harm": n, "useful": bool, "sufficient": bool}"""
        if qid in self._cache:
            return self._cache[qid]
        t = self.topics.get(qid)
        out = {}
        for s in self.sits:
            units, g3, harm = set(), False, 0
            for lo in s.get("loci") or []:
                if not lo.get("work_id") or not lo.get("ref"):
                    continue
                lm = _members(lo["ref"], lo.get("ref_end"))
                for q in (t.rows if t else []):
                    if q["work_id"] != lo["work_id"] or q["kind"] != "text":
                        continue
                    if not _overlap(lm, q["_members"]):
                        continue
                    g = int(q["grade"])
                    if g >= 2:
                        u = t.unit_of.get(id(q), q)
                        units.add(id(u))
                        g3 = g3 or g == 3
                    elif g == -1:
                        harm += 1
            out[s["situation_id"]] = {"units": len(units), "g3": g3, "harm": harm, "useful": bool(units),
                                      "sufficient": g3 or len(units) >= 2}
        self._cache[qid] = out
        return out

    def best(self, qid: str) -> list[str]:
        """Situations ordered by what they could contribute (grade-3 first, then units)."""
        tb = self.table(qid)
        return [sid for sid, v in sorted(tb.items(), key=lambda kv: (-kv[1]["g3"], -kv[1]["units"], kv[0]))
                if v["useful"]]

    def eval_picks(self, picks: dict[str, list[str]]) -> dict:
        """picks: qid -> situation ids (ranked). Precision of picks (useful), coverage (any sufficient pick), MRR of
        the first useful/sufficient pick, harm (picked situations overlapping a -1 row)."""
        n = len(picks)
        prec, suff, mrr_u, mrr_s, harm, none = [], 0, 0.0, 0.0, 0, 0
        for qid, ids in picks.items():
            tb = self.table(qid)
            ids = [i for i in ids if i in tb]
            if not ids:
                none += 1
            prec += [1.0 if tb[i]["useful"] else 0.0 for i in ids]
            if any(tb[i]["sufficient"] for i in ids):
                suff += 1
            r = next((k for k, i in enumerate(ids, 1) if tb[i]["useful"]), None)
            mrr_u += 1 / r if r else 0
            r = next((k for k, i in enumerate(ids, 1) if tb[i]["sufficient"]), None)
            mrr_s += 1 / r if r else 0
            harm += sum(1 for i in ids if tb[i]["harm"])
        return {"n": n, "pick_precision": round(sum(prec) / len(prec), 3) if prec else None,
                "any_sufficient": round(suff / n, 3) if n else None, "mrr_useful": round(mrr_u / n, 3) if n else None,
                "mrr_sufficient": round(mrr_s / n, 3) if n else None, "harmful_picks": harm, "no_pick": none,
                "mean_picks": round(sum(len(v) for v in picks.values()) / n, 2) if n else None}
