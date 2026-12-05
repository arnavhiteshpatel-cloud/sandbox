#!/usr/bin/env python3
"""Score retrieval runs against locus-level graded judgments (PROTOCOL.md §5 defines every metric).

Run file (JSONL), one line per (run, query):
  {"run": "question/hybrid", "qid": "D001", "library_build_id": "...",
   "ranked": [ITEM, ...]}                        # rank order; one ITEM per rank position
  ITEM = {"chunk_id": 123, "pids": ["mahabharata.en.ganguli:12.110.p3", ...]}   # a retrieval chunk, or
         {"pids": [...]} / {"pid": "..."}                                       # passages, or
         {"work_id": "bhagavad-gita", "ref": "2.47", "kind": "text"}            # a locus
Chunk ids are only trusted when the run's library_build_id equals the open library's; otherwise pids are used.

    python3 eval/phase2/retrieval/score.py RUNS.jsonl [RUNS2.jsonl ...] [--k 8,20] [--qrels qrels_dev.jsonl]
           [--queries queries_dev.jsonl] [--commentary-policy inherit|strict] [--out scores.json]
           [--pool pool_dev.jsonl] [--only-judged-queries]

Unjudged items are never counted as non-relevant silently: every metric that depends on them is reported with
the unjudged count beside it, judged-only ("condensed") variants are given, and the loci of unjudged items are
appended to the pool file (TREC-style pool expansion) for the next assessment round.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "relevance"))
sys.path.insert(0, str(REPO / "eval" / "retrieval"))

from locus import LocusMapper, Qrels, build_id, expand_ref, load_jsonl, ref_covers, verse_span  # noqa: E402


# ------------------------------------------------------------------ per-query judgment structure
def is_ancestor(o: dict, r: dict) -> bool:
    """o strictly contains r (same work and kind): every member of r lies under some member of o, not vice versa."""
    if o is r or o["work_id"] != r["work_id"] or o["kind"] != r["kind"]:
        return False
    inside = all(any(ref_covers(om, rm) for om in o["_members"]) for rm in r["_members"])
    back = all(any(ref_covers(rm, om) for rm in r["_members"]) for om in o["_members"])
    return inside and not back


class Topic:
    def __init__(self, qid: str, qrels: Qrels):
        self.qid = qid
        self.rows = qrels.by_q.get(qid, [])
        self.rel = [r for r in self.rows if int(r["grade"]) >= 2]
        self.pos = [r for r in self.rows if int(r["grade"]) >= 1]
        self.unit_of = {}          # id(row) -> unit row (maximal ancestor among grade>=2 rows, same kind)
        self.gunit_of = {}         # id(row) -> gain unit (maximal ancestor among grade>=1 rows)
        for target, pool in ((self.unit_of, self.rel), (self.gunit_of, self.pos)):
            anc = {id(r): [o for o in pool if is_ancestor(o, r)] for r in pool}
            for r in pool:
                tops = [o for o in anc[id(r)] if not anc[id(o)]]
                target[id(r)] = tops[0] if tops else r
        self.units = {id(u): u for u in self.unit_of.values()}
        self.gunits = {}
        for r in self.pos:
            u = self.gunit_of[id(r)]
            self.gunits[id(u)] = max(self.gunits.get(id(u), 0), int(r["grade"]))
        self.unit_rows = {id(u): u for u in self.gunit_of.values()}
        self.concepts = set()
        for r in self.rel:
            self.concepts |= set(r.get("concepts") or [])


def item_atoms(m: LocusMapper, it: dict, trust_chunks: bool) -> list[tuple[str, str, str]]:
    if trust_chunks and it.get("chunk_id") is not None:
        return m.atoms_of_chunk(int(it["chunk_id"]), it.get("pids"))
    if it.get("pids"):
        return m.atoms_of_pids(it["pids"])
    if it.get("pid"):
        return m.atoms_of_pids([it["pid"]])
    return [(it["work_id"], it["ref"], it.get("kind", "text"))]


def native_refs(it: dict) -> set[tuple[str, str]]:
    """(work_id, ref) as the OLD metric saw them: refs of the chunk's passages, unmapped."""
    pids = it.get("pids") or ([it["pid"]] if it.get("pid") else [])
    if pids:
        out = set()
        for p in pids:
            eid, _, ref = p.partition(":")
            out.add((it.get("work_id") or eid.split(".")[0], ref))
        return out
    return {(it["work_id"], it["ref"])}


def score_query(t: Topic, items: list[list[tuple]], k: int, qrels: Qrels, policy: str,
                edition_of: list[str | None]) -> tuple[dict, list[int]]:
    found_units, found3, gain_seen, covered = set(), set(), set(), set()
    dcg, dcg_c, rank_c = 0.0, 0.0, 0
    n_rel_items = n_judged = n_unjudged = n_harm = 0
    first_rel = None
    works, rel_works = set(), set()
    unjudged_idx = []
    for i, atoms in enumerate(items[:k]):
        matched = []
        for a in atoms:
            q = qrels.match(t.qid, a, edition_of[i], policy)
            if q is not None:
                matched.append(q)
        if atoms:
            works.add(atoms[0][0])
        if not matched:
            n_unjudged += 1
            unjudged_idx.append(i)
            continue
        n_judged += 1
        rank_c += 1
        grades = [int(q["grade"]) for q in matched]
        if -1 in grades:
            n_harm += 1
        g = max(grades)
        gain = 0
        for q in sorted(matched, key=lambda q: -int(q["grade"])):
            if int(q["grade"]) >= 1:
                u = id(t.gunit_of.get(id(q), q))
                if u not in gain_seen:
                    gain_seen.add(u)
                    gain = max(gain, int(q["grade"]))
            if int(q["grade"]) >= 2:
                u = t.unit_of.get(id(q), q)
                found_units.add(id(u))
                if int(q["grade"]) == 3:
                    found3.add(id(u))
                covered |= set(q.get("concepts") or [])
        dcg += gain / math.log2(i + 2)
        dcg_c += gain / math.log2(rank_c + 1)
        if g >= 2:
            n_rel_items += 1
            rel_works.add(atoms[0][0])
            if first_rel is None:
                first_rel = i + 1
    ideal = sorted(t.gunits.values(), reverse=True)[:k]
    idcg = sum(gv / math.log2(i + 2) for i, gv in enumerate(ideal))
    n_units = len(t.units)
    kinds = defaultdict(lambda: [0, 0])
    for uid, u in t.units.items():
        kinds[u["kind"]][1] += 1
        if uid in found_units:
            kinds[u["kind"]][0] += 1
    res = {
        "recall": len(found_units) / n_units if n_units else None,
        "recall_text": kinds["text"][0] / kinds["text"][1] if kinds["text"][1] else None,
        "recall_commentary": kinds["commentary"][0] / kinds["commentary"][1] if kinds["commentary"][1] else None,
        "precision": n_rel_items / k,
        "precision_judged": n_rel_items / n_judged if n_judged else None,
        "hit": 1.0 if (len(found3) >= 1 or len(found_units) >= 2) else 0.0,
        "ndcg": dcg / idcg if idcg else None,
        "ndcg_condensed": dcg_c / idcg if idcg else None,
        "harmful": n_harm,
        "any_harmful": 1.0 if n_harm else 0.0,
        "mrr": 1 / first_rel if first_rel else 0.0,
        "diversity": len(works),
        "rel_diversity": len(rel_works),
        "concept_coverage": len(covered & t.concepts) / len(t.concepts) if t.concepts else None,
        "unjudged": n_unjudged,
        "unjudged_frac": n_unjudged / max(1, min(k, len(items))),
        "retrieved": min(k, len(items)),
        "known_units": n_units,
    }
    return res, unjudged_idx


def pool_keys(atoms: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    """Judging units for an unjudged item: Gita verses aligned from paragraph editions become one verse range;
    other atoms are coarsened (LocusMapper.pool_ref) and consecutive numbered refs merged into ranges
    ("tirukkural 371-380", "brahma-sutra 2.4.1-2")."""
    gita = [x[1] for x in atoms[1:] if x[0] == "bhagavad-gita" and x[2] == "text"]
    if gita and not atoms[0][1].replace(".", "").isdigit():
        return [("bhagavad-gita", verse_span(gita), "text")]
    keys = []
    for w, r, kd in atoms:
        k = (w, LocusMapper.pool_ref(w, r, kd), kd)
        if k not in keys:
            keys.append(k)
    out, run = [], []

    def flush():
        if not run:
            return
        w, kd, head, a, b = run[0][0], run[0][2], run[0][3], run[0][4], run[-1][4]
        out.append((w, f"{head}{a}" + (f"-{b}" if b != a else ""), kd))
        run.clear()
    for w, r, kd in keys:
        m = re.match(r"^(.*?)(\d+)$", r)
        if not m:
            flush()
            out.append((w, r, kd))
            continue
        head, n = m.group(1), int(m.group(2))
        if run and run[-1][0] == w and run[-1][2] == kd and run[-1][3] == head and run[-1][4] + 1 == n:
            run.append((w, r, kd, head, n))
        else:
            flush()
            run.append((w, r, kd, head, n))
    flush()
    return out


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def old_targets(scenario_ids: dict[str, str]) -> dict[str, set]:
    """Targets of the OLD metric (eval/retrieval/eval_retrieval.py): relevant_sources_hint refs reachable in an
    English conversation edition."""
    from ananta.search.core import Library
    from eval_retrieval import conversation_refs, parse_targets
    lib = Library()
    reach = conversation_refs(lib)
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    out = {}
    for qid, sid in scenario_ids.items():
        sc = scs.get(sid)
        if not sc:
            continue
        hints = sc.get("relevant_sources_hint") or []
        hints = hints if isinstance(hints, list) else [hints]
        tg = set()
        for h in hints:
            tg |= parse_targets(lib, h)
        out[qid] = tg & reach
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--k", default="8,20")
    ap.add_argument("--qrels", default=str(HERE / "qrels_dev.jsonl"))
    ap.add_argument("--queries", default=str(HERE / "queries_dev.jsonl"))
    ap.add_argument("--commentary-policy", choices=["inherit", "strict"], default="inherit")
    ap.add_argument("--out")
    ap.add_argument("--pool", default=str(HERE / "pool_dev.jsonl"), help="unjudged pool file to update ('' = off)")
    ap.add_argument("--pool-k", type=int, default=20, help="pool unjudged items down to this rank")
    ap.add_argument("--only-judged-queries", action="store_true", default=True)
    ap.add_argument("--per-query", action="store_true")
    a = ap.parse_args()
    ks = [int(x) for x in a.k.split(",")]
    qrels = Qrels(load_jsonl(a.qrels))
    queries = {q["qid"]: q for q in load_jsonl(a.queries)}
    m = LocusMapper()
    lib_build = build_id(m.db)
    topics = {qid: Topic(qid, qrels) for qid in qrels.qids()}
    runs: dict[str, dict[str, dict]] = defaultdict(dict)
    for f in a.runs:
        for r in load_jsonl(f):
            runs[r["run"]][r["qid"]] = r
    olds = old_targets({q: queries[q]["scenario_id"] for q in queries if q in topics})
    report, per_query = {}, {}
    pool: dict[tuple, dict] = {}
    for rname, byq in sorted(runs.items()):
        for k in ks:
            agg = defaultdict(list)
            old_hits = []
            for qid, run in sorted(byq.items()):
                if qid not in topics or not topics[qid].rows:
                    continue
                t = topics[qid]
                trust = run.get("library_build_id") == lib_build
                items = [item_atoms(m, it, trust) for it in run["ranked"]]
                eds = [(it.get("pids") or [it.get("pid") or ""])[0].partition(":")[0] or None for it in run["ranked"]]
                res, unj = score_query(t, items, k, qrels, a.commentary_policy, eds)
                for key, v in res.items():
                    agg[key].append(v)
                tg = olds.get(qid) or set()
                if tg:
                    got = set()
                    for it in run["ranked"][:k]:
                        got |= native_refs(it) & tg
                    old_hits.append(1.0 if got else 0.0)
                per_query.setdefault(f"{rname}@{k}", {})[qid] = {kk: (round(v, 3) if isinstance(v, float) else v)
                                                              for kk, v in res.items()}
                if a.pool and k == max(ks):
                    for i in unj:
                        if i >= a.pool_k:
                            continue
                        it = run["ranked"][i]
                        for key in pool_keys(items[i]):
                            e = pool.setdefault((qid,) + key, {"qid": qid, "work_id": key[0], "ref": key[1],
                                                                "kind": key[2], "runs": [], "best_rank": 99,
                                                                "example": (it.get("pids") or [it.get("pid", "")])[0],
                                                                "chunk_id": it.get("chunk_id") if trust else None})
                            e["runs"].append(rname)
                            e["best_rank"] = min(e["best_rank"], i + 1)
            if not agg:
                continue
            row = {key: mean(v) for key, v in agg.items()}
            row["queries"] = len(agg["recall"])
            row["old_hit"] = mean(old_hits)
            row["old_hit_n"] = len(old_hits)
            row["queries_any_harmful"] = sum(agg["any_harmful"])
            report[f"{rname}@{k}"] = row
    cols = [("recall", "R"), ("precision", "P"), ("precision_judged", "Pj"), ("hit", "Hit"), ("ndcg", "nDCG"),
            ("ndcg_condensed", "nDCGc"), ("mrr", "MRR"), ("harmful", "Harm"), ("diversity", "Div"),
            ("concept_coverage", "CCov"), ("unjudged_frac", "Unj"), ("old_hit", "OldHit")]
    print(f"{'run@k':32}" + "".join(f"{c[1]:>7}" for c in cols) + "   n")
    for name, row in report.items():
        print(f"{name:32}" + "".join(f"{(row[c[0]] if row[c[0]] is not None else float('nan')):7.3f}" for c in cols)
              + f"  {row['queries']:>2} (old n={row['old_hit_n']})")
    if a.pool:
        pp = Path(a.pool)
        old = {(r["qid"], r["work_id"], r["ref"], r["kind"]): r for r in load_jsonl(pp)}
        for key, e in pool.items():
            if key in old:
                old[key]["runs"] = sorted(set(old[key]["runs"]) | set(e["runs"]))
                old[key]["best_rank"] = min(old[key]["best_rank"], e["best_rank"])
            else:
                e["runs"] = sorted(set(e["runs"]))
                old[key] = e
        # drop entries that have been judged since
        keep = []
        for key, e in sorted(old.items()):
            atoms = [(e["work_id"], r_, e["kind"]) for r_ in expand_ref(e["ref"])]
            if not any(qrels.match(e["qid"], at, None, "strict") for at in atoms):
                keep.append(e)
        pp.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in keep), encoding="utf-8")
        print(f"unjudged pool: {len(keep)} loci in {pp} (judge them in the next round)")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps({"library_build_id": lib_build, "commentary_policy": a.commentary_policy,
                                           "qrels": a.qrels, "summary": report,
                                           "per_query": per_query if a.per_query else None},
                                          indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
