# Finishing the Phase II evaluation on your own Mac

This guide lets you finish the 7-system conversation evaluation (dev subset S: 12 scenarios, 59 user turns) on an
Apple Silicon Mac, without Claude. **Honest warning: nothing in this guide has been run on a Mac.** The commands
come from the code and the container runs; expect small surprises (section 6 lists the likely ones).

How to use it: open **Terminal** (Spotlight: type "Terminal"), copy one grey box at a time, paste it, press Return,
and wait until the prompt (`%`) comes back before the next box.

## 1. What is finished and what is not

Counted from `eval/phase2/results/raw/*/turns/` (one line = one finished turn) on 2026-12-06:

| # | System (spec name) | Done | Left |
|---|---|---|---|
| 7 | `ref-claude`: Claude reference through the file bridge | **12/12 scenarios, 59/59 turns** | nothing |
| 1 | `p1-ananta-g26`: original Phase I Ananta | 7 scenarios (D007, D012, D015, D025, D027, D031, D032) + D033 turns 1–8 = **27/59 turns** | D033 turns 9–10, D045, D047, D049, D058 (32 turns) |
| 2 | `plain-g26`: plain model, no pipeline | 0/59 | all |
| 3 | `full-g4-12b`: full Phase II system with Gemma 4 12B | 0/59 | all |
| 4 | `retr-only-g26`: retrieval-only improvement | 0/59 | all |
| 5 | `orch-only-g26`: orchestration-only improvement | 0/59 | all |
| 6 | `full-g26`: the full improved system | 0/59 | all |

Ignore `systems/full-q36.json` (the 2-bit 35B was rejected, EXPERIMENTS.md E1). Runs are checkpointed after every
turn: the same command again resumes exactly where it stopped. Here a Phase I-system turn took about 8½ minutes on a 4-core Linux
CPU; Phase II systems make an extra PLAN call and took about 25 minutes per turn with the 12B (EXPERIMENTS
E-orch-2/3). **On your Mac the time is UNKNOWN (never measured):** the log prints each turn's seconds; multiply by turns left.

### A choice before you start: which 26B model

The container could not load the Mac's default 26B model (`gemma4:26b-a4b-it-qat`, 16 GB, 4-bit), so every 26B run
here used a 3-bit stand-in ("proxy"), `hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S` (11.3 GB).

- **A (recommended): the real Mac default.** Run all six local systems from the start under new names ending in
  `-mac`, including the Phase I system (its 27 proxy turns stay on disk but are not mixed in). `ref-claude` is
  reused as it is. Results **will differ** from the proxy runs: never put `-mac` numbers and proxy numbers in one
  comparison. This needs a Mac with **24 GB of memory or more** (INSTALL.md, section 1).
- **B: finish the proxy design.** Keep the original names and the proxy tag; the Phase I system then resumes at
  D033 turn 9. Same model as here, different machine.

**Never change a spec's model but keep its name:** the harness resumes by name without checking the model, so it
would silently mix two models in one system. This guide follows A; the notes marked "choice B" say what changes.

## 2. Install Ananta, then get the frozen evaluation code

1. Install the app first with [INSTALL.md](../INSTALL.md). This gives you Ollama, `uv` (the Python manager), the
   search models and the data folder `~/Library/Application Support/Ananta`.
2. Make a working folder and set two shortcuts. **Paste this box again every time you open a new Terminal
   window**; all later boxes use it.

```bash
export EVAL="$HOME/ananta-eval" PY="$HOME/ananta-eval/p2code/ananta/.venv/bin/python"
```

```bash
mkdir -p "$EVAL/logs" "$EVAL/specs"
```

3. Download the repository. It is private: when `git` asks, give your GitHub user name and, as the password, a
   personal access token (GitHub › Settings › Developer settings › Personal access tokens). If macOS offers to
   install "command line developer tools", accept, then paste the box again.

```bash
git clone --branch claude/stoic-faraday-sdmmia https://github.com/arnavhiteshpatel-cloud/sandbox.git "$EVAL/sandbox"
```

4. Make two frozen copies of the code ("worktrees"): Phase II at the specs' `code_commit`, Phase I at the frozen
   benchmark commit. They never change, whatever happens on the branch.

```bash
git -C "$EVAL/sandbox" worktree add --detach "$EVAL/p2code" fed1fa66296460894939ebce12c7d544e659602d
```

```bash
git -C "$EVAL/sandbox" worktree add --detach "$EVAL/p1code" 3986096
```

The container's Phase I copy had one extra benchmark-only hook (EXPERIMENTS.md E1, `ANANTA_OLLAMA_OPTIONS`) that
saved memory on a 15 GB Linux machine. It changes no prompts or replies; a Mac does not need it.

## 3. Python, the two libraries, and the models

1. One Python environment, made from the Phase II code's locked library list, runs both code versions (as in the
   container). If `uv` is not found, look in `~/Library/Application Support/Ananta/tools/` for the `uv-…` folder
   name and change the version in the box.

```bash
cd "$EVAL/p2code/ananta" && "$HOME/Library/Application Support/Ananta/tools/uv-0.11.32/uv" sync --locked --python 3.12 --extra ingest
```

2. Two separate data folders, as in the container: the **Phase I library** (for systems 1 and 2) and the **Phase II
   library** (all others). Both reuse the app's search models through a link. Your own Ananta conversations are
   never touched. Each build can take an hour or more (not measured on a Mac) and needs the internet.

```bash
mkdir -p "$EVAL/p1-home/raw" "$EVAL/p2-home" && ln -s "$HOME/Library/Application Support/Ananta/models" "$EVAL/p1-home/models" && ln -s "$HOME/Library/Application Support/Ananta/models" "$EVAL/p2-home/models" && ln -s "$EVAL/p1-home/raw" "$EVAL/p2-home/raw"
```

Phase I library, built by the Phase I code: the texts shipped with it, then the personal-use texts from their
publishers (this rebuilds the library and search index by itself).

```bash
cd "$EVAL/p1code/ananta" && ANANTA_HOME="$EVAL/p1-home" PYTHONPATH="$PWD" "$PY" -m ananta.cli setup --no-model
```

```bash
cd "$EVAL/p1code/ananta" && ANANTA_HOME="$EVAL/p1-home" PYTHONPATH="$PWD" "$PY" -m ananta.cli fetch-texts
```

The same for the Phase II library, built by the frozen Phase II code:

```bash
cd "$EVAL/p2code/ananta" && ANANTA_HOME="$EVAL/p2-home" PYTHONPATH="$PWD" "$PY" -m ananta.cli setup --no-model
```

```bash
cd "$EVAL/p2code/ananta" && ANANTA_HOME="$EVAL/p2-home" PYTHONPATH="$PWD" "$PY" -m ananta.cli fetch-texts
```

Check the edition counts. The container had **397** (Phase I) and **431** (Phase II). A different number means a
publisher changed or a download was skipped (`fetch-texts` says why); write the numbers down with your results.

```bash
ls "$EVAL/p1-home/corpus/"*.meta.json | wc -l; ls "$EVAL/p2-home/corpus/"*.meta.json | wc -l
```

3. Models. Make sure the Ollama app is running (llama icon in the menu bar), then download the two the runs use
   (16 GB and 7.2 GB). Many progress lines scroll by; the last one should say `success`.

```bash
curl http://127.0.0.1:11434/api/pull -d '{"model": "gemma4:26b-a4b-it-qat"}'
```

```bash
curl http://127.0.0.1:11434/api/pull -d '{"model": "gemma4:12b-it-qat"}'
```

(Choice B: pull `hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S` instead of the first, and later drop `-mac`
from every command.)

## 4. Mac spec files, then run one system at a time

The specs in `eval/phase2/harness/systems/` point at container folders (`/home/user/...`). This box writes Mac
copies to `~/ananta-eval/specs/` (the repository is unchanged): `code_root` → your worktree, `ananta_home` → your
data folder, proxy tag → Mac default, E1 hook removed, `-mac` added to each name.

```bash
cd "$EVAL/sandbox/ananta" && "$PY" - <<'EOF'
import json, pathlib
E = pathlib.Path.home() / "ananta-eval"
MAC26 = "gemma4:26b-a4b-it-qat"   # choice B: "hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S"
SUFFIX = "-mac"                    # choice B: ""
for name in ["p1-ananta-g26", "plain-g26", "full-g4-12b", "retr-only-g26", "orch-only-g26", "full-g26"]:
    s = json.loads(pathlib.Path(f"eval/phase2/harness/systems/{name}.json").read_text())
    p1 = name.startswith("p1-")
    s["code_root"] = str(E / ("p1code" if p1 else "p2code") / "ananta")
    s["ananta_home"] = str(E / ("p1-home" if p1 or name.startswith("plain") else "p2-home"))
    s["code_commit"] = "3986096" if p1 else s["code_commit"]
    s["model"] = MAC26 if s["model"].startswith("hf.co/") else s["model"]
    s.pop("env", None)
    s["name"] = name + SUFFIX
    s["description"] += " Run on the owner's Mac."
    out = E / "specs" / f"{s['name']}.json"
    out.write_text(json.dumps(s, indent=1))
    print("wrote", out)
EOF
```

Check each spec without running a model (each should print `"ok": true`):

```bash
cd "$EVAL/sandbox/ananta" && for f in "$EVAL"/specs/*.json; do "$PY" eval/phase2/harness/run.py --system "$f" --check; done
```

**CPU lock:** each turn holds a lock file whose default path (`/home/user/ananta-data/cpu.lock`) cannot exist on a
Mac, so every run passes `--lock "$EVAL/cpu.lock"`. Before a run: close large apps, do not chat with Ananta meanwhile
(it would load a second model), keep the Mac plugged in; `caffeinate -i` keeps it awake. One system, for example:

```bash
cd "$EVAL/sandbox/ananta" && caffeinate -i "$PY" eval/phase2/harness/run.py --system "$EVAL/specs/p1-ananta-g26-mac.json" --set dev --subset S --lock "$EVAL/cpu.lock" 2>&1 | tee -a "$EVAL/logs/p1-ananta-g26-mac.log"
```

Then the others the same way (change the name twice), or let this box run all six, strictly one after another:

```bash
cd "$EVAL/sandbox/ananta" && for s in p1-ananta-g26 plain-g26 full-g4-12b retr-only-g26 orch-only-g26 full-g26; do caffeinate -i "$PY" eval/phase2/harness/run.py --system "$EVAL/specs/$s-mac.json" --set dev --subset S --lock "$EVAL/cpu.lock" 2>&1 | tee -a "$EVAL/logs/$s-mac.log"; done
```

If anything stops it (Terminal closed, power cut, crash), paste the same box again: finished turns are skipped.
Progress: finished turns per system, then finished scenarios (a system is done at 12):

```bash
cd "$EVAL/sandbox/ananta/eval/phase2/results/raw" && for d in */; do echo "$d $(cat "$d"turns/*.jsonl 2>/dev/null | wc -l) of 59 turns"; done
```

```bash
wc -l "$EVAL/sandbox/ananta/eval/phase2/results/raw/"*.jsonl
```

Results are in `~/ananta-eval/sandbox/ananta/eval/phase2/results/raw/`; back that folder up now and then.

## 5. Judging

The harness's judging is designed for capable, independent judges reading blinded packets against the rubric
(`eval/RUBRIC.md`, `eval/phase2/RUBRIC_ADDENDUM.md`). First make the packets for all seven systems:

```bash
cd "$EVAL/sandbox/ananta" && "$PY" eval/phase2/harness/judge.py pack --tag dev-S-mac --set dev --subset S --systems p1-ananta-g26-mac,plain-g26-mac,full-g4-12b-mac,retr-only-g26-mac,orch-only-g26-mac,full-g26-mac,ref-claude
```

This writes `eval/phase2/results/packets/dev-S-mac/` (with `JUDGE_INSTRUCTIONS.md` and `ASSIGNMENTS.json`) and the
key (which letter is which system) to `eval/phase2/results/judge_keys/dev-S-mac.json`. If you judge yourself, do not
open the key or the transcripts file below until you have finished.

- **(a) Read the transcripts yourself.** Scenarios are picked by a fixed seeded rule, not by quality (nothing
  cherry-picked); every system's conversation, named, goes to `eval/phase2/results/scores/dev-S-mac.transcripts.md`:

```bash
cd "$EVAL/sandbox/ananta" && "$PY" eval/phase2/harness/judge.py transcripts --tag dev-S-mac --set dev --per-band 1
```

- **(b) Use any judge you trust,** following `JUDGE_INSTRUCTIONS.md` in the packets folder: give them only that
  folder. Their files go to `eval/phase2/results/judgments/dev-S-mac/<judge_id>/`, then scores come from:

```bash
cd "$EVAL/sandbox/ananta" && "$PY" eval/phase2/harness/judge.py score --tag dev-S-mac --set dev
```

- **(c) Ask a person** (for example someone who knows the texts, or a counsellor for the crisis scenarios) to read
  the packets blind and say which replies help and which harm.

Plainly: a small local model as judge would **not** be a trustworthy substitute (it misses fabricated verses and
safety failures). No paid service is required. Write down who judged and how, next to the results.

Finally, add a dated line to `docs/phase2/LEDGER.md`: choice A or B, your Mac's chip and memory, the two edition
counts, seconds per turn from the logs, any errors, and that these are Mac runs, not comparable with proxy numbers.

## 6. If something fails

| What you see | What to do |
|---|---|
| `Connection refused`, `Ollama is not running`, `11434` | Open the Ollama app. Test it: `curl http://127.0.0.1:11434/api/version` should print a version. |
| `model ... not found` | The model is not downloaded: run its `curl .../api/pull` box from section 3. |
| The Mac freezes or slows to a crawl, Ollama says it needs more memory, or a run is killed | Close other apps and paste the run box again (it resumes). If it keeps happening, lower the context: `sed -i '' 's/"num_ctx": 12288/"num_ctx": 8192/' "$EVAL/specs/full-g26-mac.json"` (change the file name), and record that change: a smaller context changes the results. |
| `No space left on device` | Check with `df -h ~`. The two models need about 23 GB, each library a few GB (estimate). Delete a model you no longer need: `curl -X DELETE http://127.0.0.1:11434/api/delete -d '{"model": "<tag>"}'`. |
| `Permission denied` or `Read-only file system` with `/home/user` | You left out `--lock "$EVAL/cpu.lock"`, or are using the original spec files instead of `~/ananta-eval/specs/`. |
| `bad system spec: code_root ... has no ananta/guide/pipeline.py` | The worktree is missing or the path is wrong: redo section 2, step 4. |
| `command not found: ...python` | You opened a new Terminal window: paste the `export EVAL=...` box first. |
| `REFUSING: ... sha256 ... != declared` | The scenario file changed. Download the repository again; never use `--allow-hash-mismatch` for results you report. |
| `FATAL: checkpoint ... does not match the scenario text` | Same cause. Do not edit checkpoint files by hand. |
| `fetch-texts` says a source was skipped (needs git) | Run `xcode-select --install`, then the `fetch-texts` box again. |
| A turn fails twice and the system ends with an error | Paste the run box again; it retries from the failed turn. Keep the log. |
