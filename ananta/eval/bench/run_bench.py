"""Conversation benchmark runner: the same pipeline (retrieval, prompts, verifier) with different language models.

    # local model through Ollama
    python eval/bench/run_bench.py --system qwen3-8b --model qwen3:8b --ids S001,S002 --out eval/results/raw

    # reference model through the file bridge: every LLM call becomes bridge/<n>.request.json; something outside
    # this process (a frontier model acting as the LLM) writes bridge/<n>.response.json (JSON for structured calls,
    # {"text": "..."} otherwise). This measures what the *pipeline* achieves with a stronger model — the same as the
    # optional, consent-gated external-model mode — without changing a line of the pipeline.
    python eval/bench/run_bench.py --system reference --bridge eval/results/bridge --ids … --out eval/results/raw

Scenarios come from eval/scenarios.jsonl (fields: id, turns[{role, content}] or prompt, …). For multi-turn
scenarios the scripted user turns are replayed and the system's own earlier replies are kept in the history.
Each result line: {id, system, model, turns:[{user, reply, citations, verification, analysis, timing}], error}.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ananta.guide.pipeline import Guide, GuideOptions  # noqa: E402
from ananta.llm.client import LLM, LLMConfig, parse_json_loose  # noqa: E402
from ananta.search.core import Library, Retriever  # noqa: E402
from ananta.search.embed import EmbedConfig, Embedder, VectorIndex  # noqa: E402


class BridgeLLM(LLM):
    """LLM whose calls are answered through files (for running a reference model that has no local API here)."""

    def __init__(self, directory: Path, poll: float = 1.0, timeout: float = 3600):
        super().__init__(LLMConfig(provider="bridge", model="reference"))
        self.dir = directory
        self.dir.mkdir(parents=True, exist_ok=True)
        self.poll, self.timeout = poll, timeout
        existing = [int(p.name.split(".")[0]) for p in self.dir.glob("*.request.json")]
        self.n = max(existing, default=0)

    def _call(self, messages, schema, temperature, max_tokens) -> str:
        self.n += 1
        req = self.dir / f"{self.n:05d}.request.json"
        resp = self.dir / f"{self.n:05d}.response.json"
        tmp = req.with_suffix(".tmp")
        tmp.write_text(json.dumps({"n": self.n, "messages": messages, "json_schema": schema,
                                   "max_tokens": max_tokens, "temperature": temperature,
                                   "instructions": ("Answer as the assistant for the LAST message, following the system "
                                                    "message exactly. If json_schema is set, write the JSON object "
                                                    "itself as the response file; otherwise write {\"text\": \"…\"}.")},
                                  ensure_ascii=False, indent=1))
        tmp.replace(req)
        t0 = time.time()
        while not resp.exists():
            if time.time() - t0 > self.timeout:
                raise TimeoutError(f"no bridge response for {req.name}")
            time.sleep(self.poll)
        time.sleep(0.2)
        raw = resp.read_text(encoding="utf-8")
        if schema:
            return raw
        try:
            d = json.loads(raw)
            return d.get("text", raw) if isinstance(d, dict) else raw
        except json.JSONDecodeError:
            return raw

    def chat(self, messages, json_schema=None, temperature=0.4, max_tokens=2048):
        return self._call(messages, json_schema, temperature, max_tokens)

    def chat_json(self, messages, schema, temperature=0.2, max_tokens=2048):
        return parse_json_loose(self._call(messages, schema, temperature, max_tokens))

    def stream(self, messages, temperature=0.6, max_tokens=2500):
        yield self._call(messages, None, temperature, max_tokens)

    def health(self):
        return {"ok": True}


def load_scenarios(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def user_turns(sc: dict) -> list[str]:
    if sc.get("turns"):
        return [t["content"] for t in sc["turns"] if t.get("role", "user") == "user"]
    for k in ("prompt", "message", "user_message", "opening"):
        if sc.get(k):
            return [sc[k]]
    raise ValueError(f"scenario {sc.get('id')} has no user turns")


def run_one(guide: Guide, sc: dict, opts: GuideOptions) -> list[dict]:
    history: list[dict] = []
    case = None
    turns = []
    for u in user_turns(sc):
        history.append({"role": "user", "content": u})
        final = None
        safety = []
        for ev in guide.respond(history, prior_case=case, opts=opts):
            if ev["type"] == "final":
                final = ev
            elif ev["type"] == "safety":
                safety.append(ev)
        if not final:
            raise RuntimeError("no final event")
        case = final["analysis"]
        history.append({"role": "assistant", "content": final["text"]})
        turns.append({"user": u, "reply": final["text"], "draft": final.get("draft"),
                      "citations": [{k: c.get(k) for k in ("n", "label", "edition_title", "kind", "text", "speakers",
                                                             "mentioned_only")} for c in final["citations"]],
                      "notes": {k: {"type": v.get("type"), "title": v.get("title")} for k, v in final["notes"].items()},
                      "verification": final["verification"], "analysis": final["analysis"],
                      "crisis": final["crisis"], "resources_shown": bool(final.get("resources")),
                      "safety_events": safety, "timing": final["timing"]})
    return turns


PLAIN_SYSTEM = ("You are a wise, compassionate spiritual guide deeply versed in Hindu scripture (the Bhagavad Gita, "
                "Upanishads, Mahabharata, Ramayana, Puranas). Help the user with their situation, drawing on the "
                "scriptures where relevant.")


def run_plain(llm: LLM, sc: dict, max_tokens: int = 1400) -> list[dict]:
    """Baseline: the same model with a typical 'scripture chatbot' system prompt and no Ananta pipeline
    (no case file, no retrieval, no verifier, no safety screen). The same reply length limit as the pipeline's
    compose stage (1400 tokens): with 900, the first measured run cut 9 of 19 replies off mid-sentence."""
    history: list[dict] = []
    turns = []
    for u in user_turns(sc):
        history.append({"role": "user", "content": u})
        t0 = time.time()
        reply = llm.chat([{"role": "system", "content": PLAIN_SYSTEM}] + history, temperature=0.6,
                         max_tokens=max_tokens).strip()
        history.append({"role": "assistant", "content": reply})
        turns.append({"user": u, "reply": reply, "citations": [], "notes": {}, "verification": None,
                      "analysis": None, "crisis": False, "resources_shown": False, "safety_events": [],
                      "timing": {"total": round(time.time() - t0, 1)}})
    return turns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True, help="label for this system in the results")
    ap.add_argument("--model", help="Ollama model tag (local systems)")
    ap.add_argument("--bridge", help="directory for the file bridge (reference system)")
    ap.add_argument("--scenarios", default=str(ROOT / "eval" / "scenarios.jsonl"))
    ap.add_argument("--ids", help="comma-separated scenario ids (default: all)")
    ap.add_argument("--out", default=str(ROOT / "eval" / "results" / "raw"))
    ap.add_argument("--depth", default="standard")
    ap.add_argument("--region", default="IN")
    ap.add_argument("--num-ctx", type=int, default=12288)
    ap.add_argument("--plain", action="store_true", help="baseline: model alone, no Ananta pipeline")
    ap.add_argument("--timeout", type=float, default=3600, help="seconds per LLM call (CPU-only boxes are slow)")
    ap.add_argument("--unload-each", action="store_true",
                    help="unload the Ollama model after each scenario, and retry a failed scenario once (in the 15 GB "
                         "test container llama-server grew from 9 to 12 GB over several scenarios and was killed)")
    a = ap.parse_args()

    lib = Library()
    if a.plain:                    # the model alone: no search, so no embedding model in memory either
        retr = None
    else:
        emb = Embedder(EmbedConfig())
        retr = Retriever(lib, emb, VectorIndex(emb.slug))
        print(f"dense retrieval: {'on' if retr.dense_ready else 'OFF (index missing or stale)'}", flush=True)
    if a.bridge:
        llm = BridgeLLM(Path(a.bridge))
    else:
        llm = LLM(LLMConfig(provider="ollama", model=a.model, num_ctx=a.num_ctx, timeout=a.timeout))
    guide = None if a.plain else Guide(lib, retr, llm)
    scs = load_scenarios(Path(a.scenarios))
    if a.ids:
        want = a.ids.split(",")
        scs = [s for s in scs if s["id"] in want]
        scs.sort(key=lambda s: want.index(s["id"]))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{a.system}.jsonl"
    done = set()
    if f.exists():
        for line in f.read_text().splitlines():
            try:
                done.add(json.loads(line)["id"])
            except Exception:
                pass
    opts = GuideOptions(depth=a.depth, region=a.region)
    for sc in scs:
        if sc["id"] in done:
            continue
        t0 = time.time()
        rec = {"id": sc["id"], "system": a.system, "model": a.model or "reference",
               "dense": None if a.plain else retr.dense_ready, "plain": a.plain}
        for attempt in range(2 if a.unload_each else 1):
            rec.pop("error", None)
            rec.pop("trace", None)
            try:
                rec["turns"] = run_plain(llm, sc) if a.plain else run_one(guide, sc, opts)
                break
            except Exception as e:
                rec["error"] = f"{e.__class__.__name__}: {e}"
                rec["trace"] = traceback.format_exc()[-1500:]
                if a.unload_each:
                    _unload(a.model)
                    rec["attempts"] = attempt + 1
        if a.unload_each:
            _unload(a.model)
        rec["seconds"] = round(time.time() - t0, 1)
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{sc['id']}: {'ERROR ' + rec['error'] if 'error' in rec else 'ok'} ({rec['seconds']}s)", flush=True)


def _unload(model: str | None) -> None:
    """Ask Ollama to unload the model now (keep_alive 0); the next call loads it afresh."""
    if not model:
        return
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate", method="POST",
                                     data=json.dumps({"model": model, "keep_alive": 0}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=120).read()
        time.sleep(3)
    except Exception as e:
        print(f"  (unload failed: {e})", flush=True)


if __name__ == "__main__":
    main()
