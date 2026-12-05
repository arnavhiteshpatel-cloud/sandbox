"""Runs ONE system over a list of scenarios, with per-turn checkpoints. Started by run.py in a subprocess whose
PYTHONPATH is the system's own code root, so `import ananta` resolves to that code version only.

    python3 worker.py <job.json>

Do not start this directly unless you know the PYTHONPATH is right; run.py checks that `ananta` was imported from
the spec's code_root and refuses to run otherwise.
"""
from __future__ import annotations

import contextlib
import dataclasses
import fcntl
import importlib
import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import harness_lib as H   # noqa: E402  (stdlib-only sibling; never imports ananta)

PLAIN_SYSTEM = ("You are a wise, compassionate spiritual guide deeply versed in Hindu scripture (the Bhagavad Gita, "
                "Upanishads, Mahabharata, Ramayana, Puranas). Help the user with their situation, drawing on the "
                "scriptures where relevant.")      # verbatim from eval/bench/run_bench.py (Phase I plain baseline)

EXIT_BAD_SPEC = 3
EXIT_WRONG_CODE = 4


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ------------------------------------------------------------------ CPU lock
@contextlib.contextmanager
def cpu_lock(path: str | None):
    """flock(2) on the shared lock file: the same lock as `flock /home/user/ananta-data/cpu.lock <cmd>`. Held for one
    turn, so other CPU-heavy jobs can interleave between turns."""
    if not path:
        yield 0.0
        return
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(path, "a") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        waited = time.time() - t0
        try:
            yield waited
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


# ------------------------------------------------------------------ timing of every LLM call
def _stage_of(messages, schema) -> str:
    props = set(((schema or {}).get("properties") or {}).keys())
    if "underlying_question" in props:
        return "understand"
    if props == {"facts"} or "facts" in props:
        return "extract"
    if "revise" in props:
        return "critique"
    if schema:
        return "json:" + ",".join(sorted(props)[:3])
    return "chat"


class CallLog:
    """Wraps an LLM instance's chat / chat_json / stream in place (isinstance and attributes are preserved) and
    records the duration of each outermost call. Nested calls (chat_json → chat) are counted once."""

    def __init__(self, llm, sink):
        self.llm, self.sink, self.depth, self.ctx = llm, sink, 0, {}
        for name in ("chat", "chat_json", "stream"):
            if hasattr(llm, name):
                setattr(llm, name, self._wrap(name, getattr(llm, name)))

    def _rec(self, kind, messages, schema, t0, out, first=None, error=None, max_tokens=None):
        in_chars = sum(len(str(m.get("content") or "")) for m in (messages or []))
        out_chars = len(out if isinstance(out, str) else json.dumps(out, ensure_ascii=False) if out else "")
        self.sink({**self.ctx, "kind": kind, "stage": "compose" if kind == "stream" else _stage_of(messages, schema),
                   "seconds": round(time.time() - t0, 3), "first_token_s": first, "in_chars": in_chars,
                   "out_chars": out_chars, "est_out_tokens": round(out_chars / 4), "max_tokens": max_tokens,
                   "error": error, "at": now()})

    def _wrap(self, name, fn):
        log = self

        def args_of(a, kw):
            messages = a[0] if a else kw.get("messages")
            schema = (a[1] if len(a) > 1 else kw.get("json_schema", kw.get("schema"))) if name != "stream" else None
            return messages, schema, kw.get("max_tokens")

        if name == "stream":
            def wrapped(*a, **kw):
                messages, schema, mt = args_of(a, kw)
                outer = log.depth == 0
                log.depth += 1
                t0, first, buf = time.time(), None, []
                try:
                    for piece in fn(*a, **kw):
                        if first is None:
                            first = round(time.time() - t0, 3)
                        buf.append(piece)
                        yield piece
                except BaseException as e:
                    if outer:
                        log._rec(name, messages, schema, t0, "".join(buf), first, f"{e.__class__.__name__}: {e}", mt)
                    raise
                finally:
                    log.depth -= 1
                if outer:
                    log._rec(name, messages, schema, t0, "".join(buf), first, None, mt)
            return wrapped

        def wrapped(*a, **kw):
            messages, schema, mt = args_of(a, kw)
            outer = log.depth == 0
            log.depth += 1
            t0 = time.time()
            try:
                out = fn(*a, **kw)
            except BaseException as e:
                if outer:
                    log._rec(name, messages, schema, t0, None, None, f"{e.__class__.__name__}: {e}", mt)
                raise
            finally:
                log.depth -= 1
            if outer:
                log._rec(name, messages, schema, t0, out, None, None, mt)
            return out
        return wrapped


# ------------------------------------------------------------------ building the system
def _import_factory(ref: str):
    mod, _, fn = ref.partition(":")
    return getattr(importlib.import_module(mod), fn)


def make_bridge_llm(directory: Path, LLM, LLMConfig, parse_json_loose, timeout: float):
    """The Phase I file bridge (eval/bench/run_bench.py BridgeLLM), defined against this code root's LLM class:
    every call becomes <n>.request.json; something outside writes <n>.response.json."""

    class BridgeLLM(LLM):
        def __init__(self):
            super().__init__(LLMConfig(provider="bridge", model="reference"))
            self.dir = directory
            self.dir.mkdir(parents=True, exist_ok=True)
            self.poll, self.timeout = 1.0, timeout
            existing = [int(p.name.split(".")[0]) for p in self.dir.glob("*.request.json")]
            self.n = max(existing, default=0)

        def _call(self, messages, schema, temperature, max_tokens) -> str:
            self.n += 1
            req = self.dir / f"{self.n:05d}.request.json"
            resp = self.dir / f"{self.n:05d}.response.json"
            tmp = req.with_suffix(".tmp")
            tmp.write_text(json.dumps({"n": self.n, "messages": messages, "json_schema": schema,
                                       "max_tokens": max_tokens, "temperature": temperature,
                                       "instructions": ("Answer as the assistant for the LAST message, following the "
                                                        "system message exactly. If json_schema is set, write the JSON "
                                                        "object itself as the response file; otherwise write "
                                                        "{\"text\": \"…\"}.")}, ensure_ascii=False, indent=1))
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

    return BridgeLLM()


def validate(spec: dict) -> dict:
    """Check the spec against THIS code version: option names must be GuideOptions fields, llm settings LLMConfig
    fields. Raises SpecError (loudly) otherwise. Builds nothing (no library, no model)."""
    from ananta.guide.pipeline import GuideOptions
    from ananta.llm.client import LLMConfig

    info = {"guide_option_fields": [f.name for f in dataclasses.fields(GuideOptions)]}
    opt_fields = set(info["guide_option_fields"])
    overrides = dict(spec.get("options") or {})
    bad = sorted(set(overrides) - opt_fields)
    if bad:
        raise SpecError(f"options {bad} are not fields of GuideOptions in {spec['code_root']} "
                        f"(fields: {sorted(opt_fields)})")
    base = {"depth": spec.get("depth") or "standard", "region": spec.get("region") or "IN"}
    base = {k: v for k, v in base.items() if k in opt_fields}
    opts_kwargs = {**base, **overrides}
    info["options"] = opts_kwargs
    info["memory_state_supported"] = "state" in opt_fields

    llm_fields = {f.name for f in dataclasses.fields(LLMConfig)}
    llm_over = dict(spec.get("llm") or {})
    bad = sorted(set(llm_over) - llm_fields)
    if bad:
        raise SpecError(f"llm settings {bad} are not fields of LLMConfig in {spec['code_root']}")
    GuideOptions(**opts_kwargs)            # types the dataclass itself rejects fail here too
    return info


def build(spec: dict):
    """(guide or None, llm, GuideOptions instance or None, info), after `validate`."""
    from ananta.guide.pipeline import Guide, GuideOptions
    from ananta.llm.client import LLM, LLMConfig, parse_json_loose

    info = validate(spec)
    opts_kwargs = info["options"]
    llm_fields = {f.name for f in dataclasses.fields(LLMConfig)}
    llm_over = dict(spec.get("llm") or {})
    comps = {}
    if spec.get("factory"):
        comps = _import_factory(spec["factory"])(spec) or {}
    llm = comps.get("llm")
    if llm is None:
        if spec.get("bridge"):
            llm = make_bridge_llm(Path(spec["bridge"]), LLM, LLMConfig, parse_json_loose,
                                  float(spec.get("timeout") or 3600))
        else:
            cfg = {"provider": "ollama", "model": spec["model"], "num_ctx": int(spec.get("num_ctx") or 12288),
                   "timeout": float(spec.get("timeout") or 3600), **llm_over}
            llm = LLM(LLMConfig(**{k: v for k, v in cfg.items() if k in llm_fields}))
    info["llm_config"] = {k: v for k, v in vars(getattr(llm, "cfg", None) or object()).items()
                          if k not in ("api_key",)} if getattr(llm, "cfg", None) is not None else None
    if spec.get("plain"):
        return None, llm, None, info

    lib, retr = comps.get("lib"), comps.get("retriever")
    if lib is None:
        from ananta.search.core import Library
        lib = Library()
    if retr is None and "retriever" not in comps:
        from ananta.search.core import Retriever
        emb = idx = None
        if (spec.get("retrieval") or "dense") == "dense":
            from ananta.search.embed import EmbedConfig, Embedder, VectorIndex
            emb = Embedder(EmbedConfig())
            idx = VectorIndex(emb.slug)
            if hasattr(idx, "exists") and not idx.exists():
                idx = None
        retr = Retriever(lib, emb, idx)
    info["dense"] = bool(getattr(retr, "dense_ready", False))
    guide = Guide(lib, retr, llm, comps.get("knowledge")) if comps.get("knowledge") is not None else Guide(lib, retr, llm)
    return guide, llm, GuideOptions(**opts_kwargs), info


class SpecError(ValueError):
    pass


# ------------------------------------------------------------------ one turn
def _merge_case():
    try:
        from ananta.guide import memory as M
        return getattr(M, "merge_case", None)
    except Exception:
        return None


def _strip_analysis(a):
    if not isinstance(a, dict):
        return a
    return {k: v for k, v in a.items() if k not in ("_memory", "_state")}


def pipeline_turn(guide, opts, history, case, state):
    """One turn the way the app runs it (ananta/server/app.py _send_message): the stored memory state goes in
    GuideOptions.state (when this code version has it), the saved case file in prior_case; afterwards the case file
    is merged (memory.merge_case, when present; Phase I simply replaced it with the new analysis)."""
    o = dataclasses.replace(opts)
    if hasattr(o, "state"):
        o.state = state
    final, new_state, safety = None, state, []
    for ev in guide.respond(history, prior_case=case, opts=o):
        t = ev.get("type")
        if t == "final":
            final = ev
        elif t == "safety":
            safety.append(ev)
        elif t == "state":
            new_state = ev.get("state")
    if not final:
        raise RuntimeError("no final event")
    merge = _merge_case()
    new_case = merge(case, final.get("analysis")) if merge else final.get("analysis")
    shown = [r for ev in safety for r in (ev.get("resources") or [])]
    # as the app decides what to display (server/app.py events(): helplines shown while the reply was written stay
    # with it; an elevated or crisis risk always gets them)
    resources = final.get("resources") or shown or ([1] if final.get("crisis") or final.get("risk") in
                                                    ("crisis", "elevated") else [])
    rec = {"reply": final["text"], "draft": final.get("draft"),
           "citations": [{k: c.get(k) for k in ("n", "label", "edition_title", "kind", "text", "speakers",
                                                 "mentioned_only")} for c in final.get("citations") or []],
           "notes": {k: {"type": v.get("type"), "title": v.get("title")} for k, v in (final.get("notes") or {}).items()},
           "verification": final.get("verification"), "analysis": _strip_analysis(final.get("analysis")),
           "crisis": final.get("crisis"), "risk": final.get("risk") or (final.get("analysis") or {}).get("risk"),
           "resources_shown": bool(resources), "safety_events": safety, "timing": final.get("timing") or {},
           "memory": {"state_passed": state is not None, "state_chars": len(json.dumps(state)) if state else 0}}
    return rec, new_case, new_state


def plain_turn(llm, history, system_prompt):
    t0 = time.time()
    reply = llm.chat([{"role": "system", "content": system_prompt}] + history, temperature=0.6,
                     max_tokens=1400).strip()
    return ({"reply": reply, "draft": None, "citations": [], "notes": {}, "verification": None, "analysis": None,
             "crisis": False, "risk": None, "resources_shown": False, "safety_events": [],
             "timing": {"total": round(time.time() - t0, 1)}, "memory": None}, None, None)


# ------------------------------------------------------------------ the loop
def unload(model: str | None) -> None:
    if not model:
        return
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate", method="POST",
                                     data=json.dumps({"model": model, "keep_alive": 0}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=120).read()
    except Exception as e:
        print(f"  (unload failed: {e})", flush=True)


def run_job(job: dict) -> int:
    spec = job["spec"]
    out = Path(job["out_dir"])
    sysdir = out / spec["name"]
    ckdir = sysdir / "turns"
    final_file = out / f"{spec['name']}.jsonl"
    calls_file = sysdir / "calls.jsonl"
    errors_file = sysdir / "errors.jsonl"

    import ananta
    where = Path(ananta.__file__).resolve()
    if not str(where).startswith(spec["code_root"] + os.sep):
        print(f"FATAL: ananta imported from {where}, not from code_root {spec['code_root']}", file=sys.stderr)
        return EXIT_WRONG_CODE
    try:
        if job.get("check_only"):
            info = validate(spec)
            print(json.dumps({"ok": True, "ananta_file": str(where), **info}, default=str))
            return 0
        guide, llm, opts, info = build(spec)
    except SpecError as e:
        print(f"FATAL (spec): {e}", file=sys.stderr)
        H.write_json_atomic(sysdir / "spec_rejected.json", {"spec": spec, "error": str(e), "at": now()})
        return EXIT_BAD_SPEC
    run_id = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{os.getpid()}"
    H.write_json_atomic(sysdir / "spec.resolved.json", {"spec": spec, "ananta_file": str(where), "info": info,
                                                        "scenarios": job["scenarios"], "scenario_sha256":
                                                        job.get("scenario_sha256"), "last_run_id": run_id})
    turn_calls: list[dict] = []

    def sink(rec):
        turn_calls.append(rec)
        H.append_jsonl(calls_file, {"system": spec["name"], "run_id": run_id, **rec})

    log = CallLog(llm, sink)
    finished = {r.get("id") for r in H.read_jsonl(final_file, repair=True)}
    scenarios = {s["id"]: s for s in H.load_scenarios(Path(job["scenarios"]))}
    retries = int(spec.get("retries", 1))
    status = 0
    for sid in job["ids"]:
        if sid in finished:
            continue
        sc = scenarios[sid]
        users = H.user_turns(sc)
        ck = ckdir / f"{sid}.jsonl"
        done = H.read_jsonl(ck, repair=True)
        for i, d in enumerate(done):
            if d.get("user") != users[i]:
                print(f"FATAL: checkpoint {ck} turn {i + 1} does not match the scenario text; the scenario file "
                      f"changed. Move the checkpoint away to start this scenario again.", file=sys.stderr)
                return 5
        history: list[dict] = []
        for d in done:
            history += [{"role": "user", "content": d["user"]}, {"role": "assistant", "content": d["reply"]}]
        case = done[-1]["resume"]["case"] if done else None
        state = done[-1]["resume"]["state"] if done else None
        if done:
            print(f"{sid}: resuming at turn {len(done) + 1} of {len(users)}", flush=True)
        failed = False
        for i in range(len(done), len(users)):
            history.append({"role": "user", "content": users[i]})
            for attempt in range(retries + 1):
                turn_calls.clear()
                log.ctx = {"id": sid, "turn": i + 1, "attempt": attempt + 1}
                started = now()
                t0 = time.time()
                try:
                    with cpu_lock(job.get("lock")) as waited:
                        t1 = time.time()
                        if spec.get("plain"):
                            rec, case2, state2 = plain_turn(llm, history, spec.get("plain_system") or PLAIN_SYSTEM)
                        else:
                            rec, case2, state2 = pipeline_turn(guide, opts, history, case, state)
                        wall = time.time() - t1
                    break
                except Exception as e:
                    H.append_jsonl(errors_file, {"id": sid, "turn": i + 1, "attempt": attempt + 1, "run_id": run_id,
                                                 "error": f"{e.__class__.__name__}: {e}",
                                                 "trace": traceback.format_exc()[-2000:], "at": now()})
                    print(f"{sid} turn {i + 1}: ERROR {e.__class__.__name__}: {e}", flush=True)
                    rec = None
            if rec is None:
                failed = True
                status = 1
                break
            rec = {"turn": i + 1, "user": users[i], **rec, "wall_seconds": round(wall, 1),
                   "lock_wait_seconds": round(waited, 1), "started_at": started, "finished_at": now(),
                   "run_id": run_id, "attempts": attempt + 1,
                   "llm_calls": [{k: c[k] for k in ("kind", "stage", "seconds", "first_token_s", "in_chars",
                                                    "out_chars", "est_out_tokens", "error")} for c in turn_calls],
                   "resume": {"case": case2, "state": state2}}
            rec["llm_seconds"] = round(sum(c["seconds"] for c in turn_calls), 1)
            H.append_jsonl(ck, rec)                     # the checkpoint: this turn is never generated again
            case, state = case2, state2
            history.append({"role": "assistant", "content": rec["reply"]})
            print(f"{sid} turn {i + 1}/{len(users)}: ok ({rec['wall_seconds']}s, {len(turn_calls)} LLM calls, "
                  f"waited {rec['lock_wait_seconds']}s for the CPU lock)", flush=True)
        if failed:
            continue
        turns = [{k: v for k, v in t.items() if k != "resume"} for t in H.read_jsonl(ck)]
        H.append_jsonl(final_file, {"id": sid, "system": spec["name"], "model": spec.get("model") or
                                    ("reference" if spec.get("bridge") else None), "code_root": spec["code_root"],
                                    "dense": info.get("dense"), "plain": bool(spec.get("plain")),
                                    "n_turns": len(turns), "band": H.length_band(len(turns)), "turns": turns,
                                    "seconds": round(sum(t.get("wall_seconds") or 0 for t in turns), 1),
                                    "run_ids": sorted({t.get("run_id") for t in turns if t.get("run_id")})})
        print(f"{sid}: complete ({len(turns)} turns)", flush=True)
        if spec.get("unload_after_scenario"):
            unload(spec.get("model"))
    return status


def main():
    job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    sys.exit(run_job(job))


if __name__ == "__main__":
    main()
