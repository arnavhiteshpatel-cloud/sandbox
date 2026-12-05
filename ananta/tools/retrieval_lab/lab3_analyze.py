#!/usr/bin/env python3
"""retrieval-3: where do the oracle-sufficient situations rank for each split-A query? (docs/phase2/changes/retrieval-3.md)

Split A only. Uses tools/retrieval_lab/situation_oracle.py (generous upper bound) and the retriever's own query
vectors. Read-only: touches neither knowledge nor qrels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
from lab2 import Lab, variant  # noqa: E402
from situation_oracle import SituationOracle  # noqa: E402


def main():
    base = {}
    if len(sys.argv) > 1:
        for l in open(sys.argv[1]):
            r = json.loads(l)
            base[r["qid"]] = r
    lab = Lab()
    cfg = variant("full")
    gr = lab.retriever(cfg)
    orc = SituationOracle(lab.kindex.situations, lab.scorer.qrels)
    out = []
    for qid in lab.qids("A"):
        an, person, last = lab.case(qid)
        q = gr.queries(an, person)
        texts = list(dict.fromkeys(t for t in ([q["case"]] + q["plan"] + q["segments"]) if t))[:cfg.max_queries]
        vecs = [v for v in gr._embed(texts) if v is not None]
        m = lab.kindex.match(vecs, k_situations=500, margin=1.0, situation_top=cfg.situation_top)["situations"]
        order = [s["situation_id"] for s, _, _ in m]
        tb = orc.table(qid)
        suff = [sid for sid in order if tb[sid]["sufficient"]]
        ranks = [order.index(s) + 1 for s in suff]
        harm_in_top5 = [s for s in order[:5] if tb[s]["harm"]]
        hit = (base.get(qid, {}).get("per_query") or {}).get("hit")
        out.append({"qid": qid, "hit": hit, "suff_ranks": ranks[:5], "suff": suff[:5], "top5": order[:5],
                    "harm_top5": harm_in_top5})
        print(qid, "hit" if hit else "MISS", "first sufficient rank:", ranks[:5], suff[:3], "| top5:", order[:5],
              "| harmful in top5:", harm_in_top5, flush=True)
    n = len(out)
    for K in (1, 3, 5, 10, 20, 40):
        print(f"sufficient situation within top {K}: {sum(1 for o in out if o['suff_ranks'] and o['suff_ranks'][0] <= K)}/{n}")
    miss_in5 = [o["qid"] for o in out if not o["hit"] and o["suff_ranks"] and o["suff_ranks"][0] <= 5]
    print("misses with a sufficient situation already in top5:", len(miss_in5), miss_in5)


if __name__ == "__main__" and not (len(sys.argv) > 1 and sys.argv[1] == "depth"):
    main()


def depth():
    """Hit at deeper cut-offs of the same ranking (is the relevant passage in the candidate pool at all?)."""
    lab = Lab()
    cfg = variant("full")
    ranked, infos, _ = lab.run(cfg, lab.qids("A"), keep_info=True, k=60)
    for K in (8, 12, 16, 24, 40, 60):
        r = lab.scorer.score({q: v[:K] for q, v in ranked.items()}, k=K)["summary"]
        print(f"k={K} hit={r['hit']:.3f} R={r['recall']:.3f} unj={r['unjudged_frac']:.3f}", flush=True)
    rows = []
    for qid, info in infos.items():
        for i, it in enumerate(info["items"]):
            at = lab.scorer.atoms(it["pids"])
            m = [lab.scorer.qrels.match(qid, x, it["pids"][0].partition(":")[0]) for x in at]
            gs = [int(x["grade"]) for x in m if x]
            g = (-1 if -1 in gs else max(gs)) if gs else None
            rows.append({"qid": qid, "rank": i + 1, "grade": g, "via": it["via"], "work": it["work_id"],
                         "pids": it["pids"][:2], "score": it["score"], "hazards": it["hazards"]})
    Path(sys.argv[2]).write_text("".join(json.dumps(r) + "\n" for r in rows))


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "depth":
    depth()
