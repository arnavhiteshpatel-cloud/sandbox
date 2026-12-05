"""Prompt sizes per stage in a long synthetic conversation (no model is run: a recording fake answers).

    PYTHONPATH=. python3 scripts/measure_conversation_memory.py [--words 5000] [--before old_pipeline.py]
        [--tokenizer gemma3=/path/tokenizer.json --tokenizer qwen3=/path/tokenizer.json]

--before: a copy of the earlier guide/pipeline.py (e.g. `git show 9852f79:ananta/guide/pipeline.py`), measured the
same way; with --before-prompts, its prompts.py too. Token counts: the conservative estimate (guide/memory.py) and,
when tokenizer.json files are given (the `tokenizers` library, offline), the real tokenizer counts.
Reported: tokens sent to UNDERSTAND and COMPOSE at turns 1/10/20/30, and whether the first, a middle and the last
fact of the opening message (KF1, KF3, KF6) reach each stage.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from longconv_data import RecordingLLM, StubLib, NoRetriever, conversation  # noqa: E402

from ananta.guide import memory as M  # noqa: E402
from ananta.guide.knowledge import Knowledge  # noqa: E402


def load_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(f"ananta.guide.{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def run(pipeline_mod, words: int, turns_wanted, toks: dict, fam: str = "qwen") -> list[dict]:
    full = conversation(words, max(turns_wanted))
    llm = RecordingLLM()
    g = pipeline_mod.Guide(StubLib(), NoRetriever(), llm, Knowledge())
    g.retrieve = lambda analysis, history, opts: ([], {}, [])          # no sources: prompt sizes without them
    state, case, rows = None, None, []
    for t in range(1, max(turns_wanted) + 1):
        hist = full[: 2 * t - 1]
        llm.calls.clear()
        opts = pipeline_mod.GuideOptions()
        if hasattr(opts, "state"):
            opts.state = state
        final = None
        for ev in g.respond(hist, prior_case=case, opts=opts):
            if ev["type"] == "state":
                state = ev["state"]
            elif ev["type"] == "final":
                final = ev
        case = M.merge_case(case, final["analysis"]) if hasattr(opts, "state") else \
            {k: v for k, v in final["analysis"].items() if not k.startswith("_")}
        if t not in turns_wanted:
            continue
        row = {"turn": t, "calls": [k for k, _, _ in llm.calls]}
        for stage in ("understand", "compose"):
            msgs = llm.last(stage)
            text = "\n".join(m["content"] for m in msgs)
            row[stage] = {"est": M.estimate_messages(msgs, fam), "chars": len(text),
                          "facts": {k: k in text for k in ("KF1", "KF3", "KF6")}}
            for name, tok in toks.items():
                row[stage][name] = sum(len(tok.encode(m["content"], add_special_tokens=False).ids) + 4 for m in msgs)
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", type=int, default=5000)
    ap.add_argument("--before")
    ap.add_argument("--before-prompts")
    ap.add_argument("--tokenizer", action="append", default=[])
    a = ap.parse_args()
    toks = {}
    for spec in a.tokenizer:
        from tokenizers import Tokenizer
        name, path = spec.split("=", 1)
        toks[name] = Tokenizer.from_file(path)
    out = {}
    turns = [1, 10, 20, 30]
    if a.before:
        if a.before_prompts:
            load_module("_prompts_before", a.before_prompts)
        old = load_module("_pipeline_before", a.before)
        if a.before_prompts:
            old.P = sys.modules["ananta.guide._prompts_before"]
        out["before"] = run(old, a.words, turns, toks)
    from ananta.guide import pipeline
    out["after"] = run(pipeline, a.words, turns, toks)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
