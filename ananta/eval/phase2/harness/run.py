"""Phase II conversation runner: one system over a set of scenarios, checkpointed after every turn.

    # a system from a spec file, on the pre-registered small subset of the dev set
    python3 eval/phase2/harness/run.py --system eval/phase2/harness/systems/full.json --set dev --subset S

    # a system given on the command line
    python3 eval/phase2/harness/run.py --name gemma26-plain --model hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S \
        --plain --set dev --ids D001,D049

    # check a spec without running a model (imports the code root, validates option names)
    python3 eval/phase2/harness/run.py --system spec.json --check

What it does
- The system runs in a subprocess (worker.py) whose PYTHONPATH is the spec's `code_root` only (the main repository
  or the frozen Phase I worktree), so two code versions never mix in one process.
- Scripted user turns are replayed one at a time; the system's own replies stay in the history. Conversation memory
  is passed the way the app passes it: the memory state from the "state" event goes back in `GuideOptions.state`,
  the merged case file in `prior_case` (Phase I code: the last analysis, as its app did).
- After every finished turn a line is appended (and fsynced) to `<out>/<system>/turns/<id>.jsonl`. A crash or an OOM
  kill loses at most the turn in progress; running the same command again resumes exactly there.
- Every LLM call is timed (`<out>/<system>/calls.jsonl`); each turn holds the CPU lock (flock on
  /home/user/ananta-data/cpu.lock) so other jobs can interleave between turns.
- A finished scenario is written to `<out>/<system>.jsonl` in the Phase I record format ({id, system, model, turns:
  [{user, reply, citations, verification, analysis, crisis, resources_shown, safety_events, timing}]}) plus per-turn
  fields (turn, wall_seconds, lock_wait_seconds, llm_calls, risk, memory).
- The scenario file's sha256 is checked against the hash declared in its README.md / STATS.md; a mismatch stops the
  run (a changed holdout must not be reported).

Spec keys (JSON): name, code_root, model, num_ctx, plain, plain_system, options (GuideOptions fields; unknown names
are rejected), llm (LLMConfig fields), env, ananta_home, bridge (file-bridge directory for the reference), retrieval
("dense" | "lexical"), region, depth, timeout, retries, unload_after_scenario, python, pythonpath_extra, factory
("module:function" returning {llm, lib, retriever, knowledge}; for tests).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness_lib as H  # noqa: E402


def resolve_ids(set_arg: str, path: Path, ids: str | None, subset: str | None, subsets_file: Path) -> list[str]:
    known = [s["id"] for s in H.load_scenarios(path)]
    if ids:
        want = [i.strip() for i in ids.split(",") if i.strip()]
    elif subset:
        if subset == "full":
            want = known
        else:
            data = json.loads(subsets_file.read_text(encoding="utf-8"))
            key = set_arg if set_arg in data.get("sets", {}) else None
            if key is None:
                raise SystemExit(f"no pre-registered subsets for set '{set_arg}' in {subsets_file}")
            want = data["sets"][key]["subsets"][subset]["ids"]
    else:
        raise SystemExit("give --ids or --subset (S, M or full)")
    missing = [i for i in want if i not in known]
    if missing:
        raise SystemExit(f"unknown scenario ids: {missing}")
    return want


def spec_from_args(a) -> dict:
    if a.system:
        spec = H.load_spec(a.system)
    else:
        spec = {"name": a.name, "model": a.model, "code_root": a.code_root, "plain": a.plain}
        if a.num_ctx:
            spec["num_ctx"] = a.num_ctx
        if a.bridge:
            spec["bridge"] = a.bridge
    for kv in a.option or []:
        k, _, v = kv.partition("=")
        try:
            val = json.loads(v)
        except ValueError:
            val = v
        spec.setdefault("options", {})[k] = val
    for kv in a.env or []:
        k, _, v = kv.partition("=")
        spec.setdefault("env", {})[k] = v
    return H.load_spec({k: v for k, v in spec.items() if v is not None})


def child_env(spec: dict) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP")}
    paths = [spec["code_root"]] + [str(Path(p).resolve()) for p in spec.get("pythonpath_extra") or []]
    env["PYTHONPATH"] = os.pathsep.join(paths)
    env.setdefault("ANANTA_HOME", "/home/user/ananta-data")
    if spec.get("ananta_home"):
        env["ANANTA_HOME"] = spec["ananta_home"]
    for k, v in (spec.get("env") or {}).items():
        env[str(k)] = str(v)
    env["PYTHONUNBUFFERED"] = "1"
    return env


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", help="system spec: a JSON file or an inline JSON object")
    ap.add_argument("--name"), ap.add_argument("--model"), ap.add_argument("--code-root")
    ap.add_argument("--plain", action="store_true"), ap.add_argument("--num-ctx", type=int)
    ap.add_argument("--bridge")
    ap.add_argument("--option", action="append", help="GuideOptions override k=v (v parsed as JSON if possible)")
    ap.add_argument("--env", action="append", help="environment variable K=V for the system's process")
    ap.add_argument("--set", default="dev", help="dev | holdout | path to a scenarios.jsonl")
    ap.add_argument("--ids", help="comma-separated scenario ids")
    ap.add_argument("--subset", help="S | M | full (pre-registered in subsets.json)")
    ap.add_argument("--subsets-file", default=str(H.HERE / "subsets.json"))
    ap.add_argument("--out", default=str(H.RESULTS / "raw"))
    ap.add_argument("--lock", default=str(H.CPU_LOCK), help="flock file held per turn ('' for none)")
    ap.add_argument("--check", action="store_true", help="validate the spec in its code root; run nothing")
    ap.add_argument("--allow-hash-mismatch", action="store_true",
                    help="run even if the scenario file differs from its declared sha256 (never for reporting)")
    a = ap.parse_args(argv)

    try:
        spec = spec_from_args(a)
    except ValueError as e:
        print(f"bad system spec: {e}", file=sys.stderr)
        return H_EXIT_SPEC
    path = H.scenario_path(a.set)
    integ = H.check_integrity(path)
    if integ["ok"] is False and not a.allow_hash_mismatch:
        print(f"REFUSING: {path} sha256 {integ['sha256']} != declared {integ['declared']}. The file was changed; "
              f"results from it must not be reported.", file=sys.stderr)
        return 2
    ids = [] if a.check else resolve_ids(a.set, path, a.ids, a.subset, Path(a.subsets_file))
    out = Path(a.out).resolve()
    job = {"spec": spec, "scenarios": str(path), "scenario_sha256": integ, "ids": ids, "out_dir": str(out),
           "lock": a.lock or None, "check_only": a.check, "set": a.set}
    if a.check:
        import tempfile
        jobfile = Path(tempfile.mkdtemp(prefix="p2-check-")) / "job.json"
        job["out_dir"] = str(jobfile.parent)
    else:
        jobfile = out / spec["name"] / "job.json"
    H.write_json_atomic(jobfile, job)
    py = spec.get("python") or sys.executable or "python3"
    print(f"{spec['name']}: {len(ids)} scenarios from {path.name} (code root {spec['code_root']})", flush=True)
    proc = subprocess.run([py, str(H.HERE / "worker.py"), str(jobfile)], env=child_env(spec), cwd=spec["code_root"])
    return proc.returncode


H_EXIT_SPEC = 3

if __name__ == "__main__":
    sys.exit(main())
