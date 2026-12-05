#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
#  Ananta — measure how this Mac runs Ananta, and write a report you can send back.
#
#  Run it in Terminal after installing Ananta:
#      bash ~/Library/Application\ Support/Ananta/app/scripts/validate_mac.sh            (full run, 5–15 minutes)
#      bash ~/Library/Application\ Support/Ananta/app/scripts/validate_mac.sh --quick    (2–5 minutes)
#  Other options: --model TAG (measure another installed model), --no-turn, --no-voice, --out FOLDER.
#
#  What it measures (all on this Mac): chip, memory, GPU cores, macOS, free disk, Ollama version; the language
#  model's load time, prompt-processing and generation speed (tokens per second) at several prompt sizes, whether
#  it is fully on the GPU, and whether its JSON output is valid; peak memory (ps, vm_stat, memory_pressure); the
#  time to the first word of one standard guide turn (a private conversation, never saved); word and meaning search
#  latency; speech synthesis and recognition latency if voice is installed.
#
#  Privacy: it only talks to Ollama and Ananta on this Mac (127.0.0.1). It sends nothing anywhere. The report
#  holds hardware facts and timings only (no conversation text, no names; your home folder is written as ~). It is
#  saved in ~/Library/Application Support/Ananta/reports/ as .md and .json. You decide whether to share it.
#
#  NOTE: written and tested (bash -n; the Python parts by unit tests with illustrative command output) on Linux.
#  It has not yet been run on a Mac.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
set -u
set -o pipefail

DATA_DIR="${ANANTA_HOME:-$HOME/Library/Application Support/Ananta}"
APP_DIR="$DATA_DIR/app"
HERE="$(cd "$(dirname "$0")/.." && pwd)"

# Use the installed program's Python environment; fall back to this checkout's (developers).
PY=""
for cand in "$APP_DIR/.venv/bin/python" "$HERE/.venv/bin/python"; do
  if [ -x "$cand" ]; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "Ananta is not installed yet: double-click “Install Ananta.command” first (see docs/INSTALL.md)." >&2
  exit 1
fi
ROOT="$(cd "$(dirname "$PY")/../.." && pwd)"

if [ "$(uname)" != "Darwin" ]; then
  echo "Note: this is not a Mac. The report will lack the Mac-specific measurements (GPU cores, vm_stat, memory_pressure)."
fi
if ! curl -s --max-time 2 http://127.0.0.1:11434/api/version >/dev/null 2>&1; then
  echo "Ollama is not running, so the language model cannot be measured. Open the Ollama app, then run this again."
  echo "(Continuing: search and speech are still measured.)"
fi
if ! curl -s --fail --max-time 2 http://127.0.0.1:8765/api/health >/dev/null 2>&1; then
  echo "Ananta is not running, so the guide turn and speech cannot be timed. Start it with:"
  echo "  \"$PY\" -m ananta.cli service install"
  echo "(Continuing with what can be measured.)"
fi

cd "$ROOT" || exit 1
exec env PYTHONPATH="$ROOT" ANANTA_HOME="$DATA_DIR" "$PY" -m ananta.cli validate-hardware "$@"
