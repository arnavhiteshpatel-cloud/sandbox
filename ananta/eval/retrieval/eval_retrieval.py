"""Retrieval evaluation: does search surface the passages experts would reach for?

Targets come from each scenario's `relevant_sources_hint` (written by the scenario authors before any retrieval
was run): verse references such as "Gita 16.1-3" or "Gita 3.35 and 18.47-48" are parsed and expanded to
(work_id, ref) pairs. Only targets that exist in a conversation-scope edition are counted (otherwise retrieval
could not possibly find them — those are reported separately as corpus gaps).

Queries (model-independent, so the comparison isolates retrieval):
  user       — the scenario's user turns, joined (what a naive system would search with)
  question   — the scenario's `underlying_question` (a stand-in for the understanding stage's search plan)

Modes: bm25, dense, hybrid (RRF). Metrics over scenarios with ≥1 reachable target, top-k chunks after the same
diversity rules the guide uses: hit@k (any target retrieved), recall@k (fraction of targets), MRR.

    python eval/retrieval/eval_retrieval.py --k 8 [--out eval/results/retrieval.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.search.core import Library, Retriever  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder, VectorIndex  # noqa: E402

_REF_SEQ = re.compile(r"(?P<name>[A-Z][A-Za-zāīūṛṝḷṅñṭḍṇśṣḥṃĀĪŪŚṢ' -]{1,60}?)\s+"
                      r"(?P<refs>\d+(?:\.\d+)*(?:\s*[-–]\s*\d+)?(?:\s*(?:,|and|&|;)\s*\d+(?:\.\d+)*(?:\s*[-–]\s*\d+)?)*)")


def parse_targets(lib: Library, hint: str) -> set[tuple[str, str]]:
    out = set()
    for m in _REF_SEQ.finditer(hint):
        name = m.group("name").strip()
        # drop leading filler words ("read alongside Gita" → "Gita")
        words = name.split()
        wid = None
        for i in range(len(words)):
            wid = lib.resolve_work(" ".join(words[i:]))
            if wid:
                break
        if not wid:
            continue
        parts = re.split(r"\s*(?:,|and|&|;)\s*", m.group("refs"))
        prev_prefix = None
        for part in parts:
            part = part.strip()
            if not part:
                continue
            rng = re.match(r"^(\d+(?:\.\d+)*)\s*(?:[-–]\s*(\d+))?$", part)
            if not rng:
                continue
            start, end = rng.group(1), rng.group(2)
            if "." not in start and prev_prefix and wid == "bhagavad-gita":
                start = f"{prev_prefix}.{start}"          # "2.47 and 48" style
            head, _, last = start.rpartition(".")
            prev_prefix = head or None
            if end and last.isdigit():
                for v in range(int(last), int(end) + 1):
                    out.add((wid, f"{head}.{v}" if head else str(v)))
            else:
                out.add((wid, start))
    return out


def conversation_refs(lib: Library) -> set[tuple[str, str]]:
    rows = lib.db.execute("SELECT DISTINCT p.work_id, p.ref FROM passages p JOIN editions e "
                          "ON e.edition_id=p.edition_id WHERE e.retrieval='conversation' AND e.lang='en'")
    return {(r[0], r[1]) for r in rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--scenarios", default=str(ROOT / "eval" / "scenarios.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "retrieval.json"))
    ap.add_argument("--rerank", default="", help="also evaluate hybrid + this cross-encoder model")
    a = ap.parse_args()
    lib = Library()
    emb = Embedder(EmbedConfig())
    retr = Retriever(lib, emb, VectorIndex(emb.slug))
    if not retr.dense_ready:
        print("WARNING: dense index missing or stale — dense/hybrid rows will equal bm25", file=sys.stderr)
    reachable = conversation_refs(lib)
    scs = [json.loads(l) for l in Path(a.scenarios).read_text().splitlines() if l.strip()]
    items, gaps = [], []
    for sc in scs:
        hints = sc.get("relevant_sources_hint") or []
        hints = hints if isinstance(hints, list) else [hints]
        tg = set()
        for h in hints:
            tg |= parse_targets(lib, h)
        if not tg:
            continue
        ok = {t for t in tg if t in reachable}
        if tg - ok:
            gaps.append({"id": sc["id"], "unreachable": sorted("|".join(t) for t in tg - ok)})
        if ok:
            user = " ".join(t["content"] for t in sc["turns"] if t.get("role", "user") == "user")[:1200]
            items.append({"id": sc["id"], "targets": ok, "queries": {"user": user,
                                                                       "question": sc.get("underlying_question", "")}})
    modes = {"bm25": ("bm25",), "dense": ("dense",), "hybrid": ("bm25", "dense")}
    if a.rerank:
        from ananta.search.rerank import Reranker
        retr.reranker = Reranker(a.rerank)
        modes["hybrid+rerank"] = ("bm25", "dense")
    results = {}
    per_item = {}
    for qname in ("user", "question"):
        for mname, mm in modes.items():
            hits = rec = mrr = 0.0
            t0 = time.time()
            for it in items:
                q = it["queries"][qname]
                if not q:
                    continue
                res = retr.search(q, k=a.k, modes=mm, rerank=mname.endswith("rerank"))
                found_rank = None
                got = set()
                for rank, h in enumerate(res[:a.k], 1):
                    refs = {(h.work_id, pid.split(":", 1)[1]) for pid in h.pids}
                    inter = refs & it["targets"]
                    if inter and found_rank is None:
                        found_rank = rank
                    got |= inter
                hits += 1 if found_rank else 0
                rec += len(got) / len(it["targets"])
                mrr += 1 / found_rank if found_rank else 0
                per_item.setdefault(it["id"], {})[f"{qname}/{mname}"] = found_rank
            n = len(items)
            results[f"{qname}/{mname}"] = {"hit@k": round(hits / n, 3), "recall@k": round(rec / n, 3),
                                           "mrr": round(mrr / n, 3), "n": n,
                                           "ms_per_query": round(1000 * (time.time() - t0) / n)}
            print(f"{qname:9} {mname:7} hit@{a.k}={hits / n:.3f}  recall@{a.k}={rec / n:.3f}  MRR={mrr / n:.3f}  "
                  f"({results[f'{qname}/{mname}']['ms_per_query']} ms/q, n={n})", flush=True)
    out = {"k": a.k, "dense_ready": retr.dense_ready, "library_build_id": lib.build_id(), "results": results,
           "scenarios_with_targets": len(items), "corpus_gaps": gaps, "per_scenario_first_hit_rank": per_item,
           "targets": {it["id"]: sorted("|".join(t) for t in it["targets"]) for it in items}}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"{len(gaps)} scenarios cite passages with no English conversation-scope edition (see 'corpus_gaps')")


if __name__ == "__main__":
    main()
