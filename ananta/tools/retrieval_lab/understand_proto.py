#!/usr/bin/env python3
"""Prototype of the UNDERSTAND hand-off (docs/phase2/changes/retrieval-2.md): the guide's own UNDERSTAND prompt
(ananta/guide/prompts.py, read-only here) with and without the extra `situation_ids` field + situation catalogue
(ananta/search/situation_pick.py), on DEV queries, with Ollama's timings. Outputs go to
tools/retrieval_lab/picks/understand.<model>.<variant>.jsonl (the case file and the picked ids), so the case files can
also be fed to the retriever (lab2 --picks takes the ids). Run under the shared lock:

    flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. \
        python3 tools/retrieval_lab/understand_proto.py --model qwen3.5:4b-q4_K_M --qids D001,D005 --variants base,field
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


def messages(variant: str, history: list[dict], situations: list[dict]) -> tuple[list[dict], dict]:
    from ananta.guide import prompts as P
    from ananta.guide.pipeline import _transcript
    from ananta.search import situation_pick as SP
    system = P.UNDERSTAND_INSTRUCTIONS
    schema = json.loads(json.dumps(P.UNDERSTAND_SCHEMA))
    if variant == "field":
        system = system.replace("\nOutput only the JSON object.", "\n" + SP.UNDERSTAND_FIELD + "\nOutput only the JSON object.")
        system += "\n\n" + SP.understand_catalogue_block(situations)
        schema["properties"].update(SP.UNDERSTAND_SCHEMA_PROPERTY)
        schema["properties"]["situation_ids"]["items"] = {"type": "string",
                                                          "enum": [s["situation_id"] for s in situations]}
        schema["required"] = schema["required"] + ["situation_ids"]
    user = "Conversation (most recent last; the newest message is turn %d):\n" % len(history) + \
        _transcript(history, 6000, "default", turns=list(range(1, len(history) + 1)))
    return [{"role": "system", "content": system}, {"role": "user", "content": user}], schema


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3.5:4b-q4_K_M")
    ap.add_argument("--qids", required=True)
    ap.add_argument("--variants", default="base,field")
    ap.add_argument("--num-ctx", type=int, default=12288)
    a = ap.parse_args()
    from run_dev import load_jsonl
    from ananta.search.knowledge_index import KnowledgeIndex
    from ananta.search import situation_pick as SP
    sits = KnowledgeIndex().situations
    qs = {q["qid"]: q for q in load_jsonl(REPO / "eval" / "phase2" / "retrieval" / "queries_dev.jsonl")}
    scs = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}
    PICKS.mkdir(exist_ok=True)
    for qid in a.qids.split(","):
        sc = scs[qs[qid]["scenario_id"]]
        hist = [{"role": "user", "content": t["content"]} for t in sc["turns"] if t.get("role", "user") == "user"]
        for v in a.variants.split(","):
            out = PICKS / f"understand.{a.model.replace(':', '_')}.{v}.jsonl"
            if out.exists() and any(json.loads(l)["qid"] == qid for l in out.read_text().splitlines() if l.strip()):
                continue
            msgs, schema = messages(v, hist, sits)
            body = {"model": a.model, "messages": msgs, "stream": False, "keep_alive": "10m", "think": False,
                    "format": schema, "options": {"temperature": 0.2, "num_ctx": a.num_ctx, "num_predict": 2600}}
            t = time.time()
            r = httpx.post("http://127.0.0.1:11434/api/chat", json=body, timeout=3600)
            j = r.json()
            try:
                case = json.loads(j["message"]["content"])
            except Exception:
                case = {}
            rec = {"qid": qid, "variant": v, "ids": SP.valid_ids(case, {s["situation_id"] for s in sits}),
                   "wall_s": round(time.time() - t, 1), "prompt_tokens": j.get("prompt_eval_count"),
                   "prefill_s": round((j.get("prompt_eval_duration") or 0) / 1e9, 1), "gen_tokens": j.get("eval_count"),
                   "gen_s": round((j.get("eval_duration") or 0) / 1e9, 1), "case": case}
            with out.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(qid, v, rec["ids"], rec["prompt_tokens"], rec["prefill_s"], rec["gen_tokens"], rec["gen_s"],
                  rec["wall_s"], flush=True)


if __name__ == "__main__":
    main()
