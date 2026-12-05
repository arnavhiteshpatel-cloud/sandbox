#!/usr/bin/env python3
"""Situation picks by a local model on DEV queries (docs/phase2/changes/retrieval-2.md).

For each query: the person's words (user mode) + the situation catalogue → up to 3 situation ids
(ananta/search/situation_pick.py), with Ollama's own timings (prompt tokens, prefill and generation seconds).
Picks are cached in tools/retrieval_lab/picks/<tag>.jsonl (resumable) and evaluated against the situation oracle
(tools/retrieval_lab/situation_oracle.py). Run under the shared lock, one model call at a time:

    flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. \
        python3 tools/retrieval_lab/pick_lab.py --model qwen3.5:4b-q4_K_M --split A --catalogue full

--catalogue full: all checked situations; shortlist:N: the N nearest by embedding (needs the e5 model).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import httpx

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools" / "retrieval_lab"))
PICKS = REPO / "tools" / "retrieval_lab" / "picks"

from ananta.search import situation_pick as SP  # noqa: E402

HOST = "http://127.0.0.1:11434"


def ollama_pick(model: str, messages: list[dict], ids: list[str], num_ctx: int = 8192, think: bool = False) -> dict:
    body = {"model": model, "messages": messages, "stream": False, "keep_alive": "10m", "think": think,
            "format": SP.schema(ids), "options": {"temperature": 0.0, "num_ctx": num_ctx, "num_predict": 120}}
    t = time.time()
    r = httpx.post(f"{HOST}/api/chat", json=body, timeout=1800)
    if r.status_code == 400 and "think" in r.text:
        body.pop("think")
        r = httpx.post(f"{HOST}/api/chat", json=body, timeout=1800)
    r.raise_for_status()
    j = r.json()
    raw = j["message"]["content"]
    try:
        out = json.loads(raw)
    except json.JSONDecodeError:
        out = {}
    return {"raw": raw, "ids": SP.valid_ids(out, set(ids)), "wall_s": round(time.time() - t, 2),
            "prompt_tokens": j.get("prompt_eval_count"), "prefill_s": round((j.get("prompt_eval_duration") or 0) / 1e9, 2),
            "gen_tokens": j.get("eval_count"), "gen_s": round((j.get("eval_duration") or 0) / 1e9, 2),
            "load_s": round((j.get("load_duration") or 0) / 1e9, 2)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3.5:4b-q4_K_M")
    ap.add_argument("--split", default="A")
    ap.add_argument("--qids", default="")
    ap.add_argument("--catalogue", default="full", help="full | shortlist:N")
    ap.add_argument("--no-question", action="store_true", help="catalogue lines without the underlying question")
    ap.add_argument("--tag", default="")
    ap.add_argument("--mode", default="user")
    a = ap.parse_args()
    from lab2 import SPLITS, Lab
    from ananta.search.knowledge_index import KnowledgeIndex
    need_emb = a.catalogue.startswith("shortlist")
    lab = Lab() if need_emb else None
    kindex = lab.kindex if lab else KnowledgeIndex()
    from run_dev import case_for, load_jsonl
    qs = {q["qid"]: q for q in load_jsonl(REPO / "eval" / "phase2" / "retrieval" / "queries_dev.jsonl")}
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    lo, hi = SPLITS[a.split]
    qids = a.qids.split(",") if a.qids else [q for q in sorted(qs) if lo <= q <= hi]
    tag = a.tag or f"{a.model.replace(':', '_').replace('/', '_')}.{a.catalogue.replace(':', '')}" + \
        (".noq" if a.no_question else "") + ("" if a.mode == "user" else f".{a.mode}")
    PICKS.mkdir(exist_ok=True)
    out = PICKS / f"{tag}.jsonl"
    done = {json.loads(l)["qid"] for l in out.read_text().splitlines() if l.strip()} if out.exists() else set()
    sits = kindex.situations
    for qid in qids:
        if qid in done:
            continue
        an, person, last = case_for(a.mode, scs[qs[qid]["scenario_id"]], {})
        cands = sits
        if need_emb:
            n = int(a.catalogue.split(":")[1])
            v = lab.emb.embed_queries([person[:1500]] + [s for s in __import__(
                "ananta.search.guide_retrieval", fromlist=["_segments"])._segments(person)][:6])
            m = kindex.match([v[i] for i in range(len(v))], k_situations=n, margin=1.0)
            cands = [s for s, _, _ in m["situations"]]
        text = person if a.mode == "user" else (person + "\n\n(Underlying question: " +
                                                 an.get("underlying_question", "") + ")")
        msgs = SP.pick_messages(text, cands, question=not a.no_question)
        r = ollama_pick(a.model, msgs, [s["situation_id"] for s in cands])
        r["qid"] = qid
        r["candidates"] = len(cands)
        with out.open("a") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(qid, r["ids"], r["prompt_tokens"], r["prefill_s"], r["gen_s"], r["wall_s"], flush=True)


if __name__ == "__main__":
    main()
