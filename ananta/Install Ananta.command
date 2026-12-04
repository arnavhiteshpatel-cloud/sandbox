#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
#  Ananta — install or update on this Mac.  Double-click this file. The first time, macOS blocks it: on macOS 15
#  or later allow it in System Settings › Privacy & Security › Open Anyway; on macOS 13–14 right-click › Open.
#
#  What it does, in order (nothing is sent anywhere except the downloads listed):
#   1. installs "uv" (a small, free Python manager from astral.sh) into ~/.local/bin, if missing
#   2. copies the program to ~/Library/Application Support/Ananta/app (so it keeps working wherever this
#      download folder is, and outside the privacy-protected Documents/Downloads/Desktop folders), creates a
#      private Python environment there (.venv) and installs Ananta's free libraries
#   3. installs/starts Ollama (free, local AI runtime from ollama.com) if it is not already running
#   4. installs the scripture library, builds its search index, downloads the language model chosen for this
#      Mac's memory, and the voice models (all stored in ~/Library/Application Support/Ananta)
#   5. makes Ananta start automatically when you log in, adds "Ananta" to your Applications, and opens it
#   6. downloads the texts licensed for personal use only (GRETIL, DCS, Project Madurai) from their publishers
#  Re-running it is safe: it only updates what changed.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
set -u
set -o pipefail
cd "$(dirname "$0")" || exit 1
SRC_DIR="$(pwd)"
# The program runs from Application Support, not from this folder: a login service started by launchd may not
# read Documents, Downloads or Desktop (macOS privacy protection), and the download folder may be moved or synced.
DATA_DIR="$HOME/Library/Application Support/Ananta"
APP_DIR="$DATA_DIR/app"
LOG="$HOME/Library/Logs/Ananta-install.log"
mkdir -p "$HOME/Library/Logs"
exec > >(tee -a "$LOG") 2>&1

bold() { printf "\n\033[1m%s\033[0m\n" "$*"; }
fail() { printf "\n\033[31mSomething went wrong:\033[0m %s\nA full log is in %s\nPress Return to close." "$*" "$LOG"; read -r _; exit 1; }

bold "Installing Ananta  ($(date))"
[ "$(uname)" = "Darwin" ] || fail "This installer is for macOS."
ARCH="$(uname -m)"
RAM_GB=$(( $(sysctl -n hw.memsize) / 1073741824 ))
echo "This Mac: $(sysctl -n machdep.cpu.brand_string), ${RAM_GB} GB memory, macOS $(sw_vers -productVersion)"
if [ "$ARCH" != "arm64" ]; then
  echo "Note: this is an Intel Mac. Ananta works, but local AI replies will be slow."
fi
FREE_GB=$(df -g "$HOME" | awk 'NR==2 {print $4}')
if [ "${FREE_GB:-99}" -lt 25 ]; then
  echo "Warning: only ${FREE_GB} GB free disk space. The language model alone needs 3–40 GB depending on the Mac."
fi

# 1. uv ────────────────────────────────────────────────────────────────────────────────────────────────────────
UV="$(command -v uv || true)"
[ -z "$UV" ] && [ -x "$HOME/.local/bin/uv" ] && UV="$HOME/.local/bin/uv"
if [ -z "$UV" ]; then
  bold "1/5  Installing uv (Python manager)…"
  curl -LsSf https://astral.sh/uv/install.sh | env UV_NO_MODIFY_PATH=1 sh || fail "could not install uv"
  UV="$HOME/.local/bin/uv"
else
  bold "1/5  uv is installed."
fi

# 2. Program files and Python environment ──────────────────────────────────────────────────────────────────────
bold "2/5  Copying Ananta to $APP_DIR and preparing its Python environment…"
[ -f "$SRC_DIR/ananta/cli.py" ] && [ -f "$SRC_DIR/pyproject.toml" ] || fail "run this installer from the unzipped Ananta folder"
mkdir -p "$APP_DIR"
if [ "$SRC_DIR" != "$APP_DIR" ]; then
  rsync -a --delete --exclude ".venv" --exclude ".git" --exclude "__pycache__" "$SRC_DIR/" "$APP_DIR/" \
    || fail "could not copy the program to $APP_DIR"
fi
if [ ! -x "$APP_DIR/.venv/bin/python" ]; then
  "$UV" venv --python 3.12 "$APP_DIR/.venv" || fail "could not create the Python environment"
fi
PY="$APP_DIR/.venv/bin/python"
EXTRAS="voice,ingest"
[ "$ARCH" = "arm64" ] && EXTRAS="voice-mac,ingest"
"$UV" pip install --python "$PY" -e "$APP_DIR[$EXTRAS]" || {
  echo "Voice libraries could not be installed; continuing without voice (text conversation still works)."
  "$UV" pip install --python "$PY" -e "$APP_DIR[ingest]" || fail "could not install Ananta's libraries"
}

# 3. Ollama ────────────────────────────────────────────────────────────────────────────────────────────────────
bold "3/5  Local AI runtime (Ollama)…"
ollama_up() { curl -s --max-time 2 http://127.0.0.1:11434/api/version >/dev/null 2>&1; }
if ! ollama_up; then
  OLLAMA_APP=""
  for d in "/Applications/Ollama.app" "$HOME/Applications/Ollama.app"; do [ -d "$d" ] && OLLAMA_APP="$d"; done
  if [ -z "$OLLAMA_APP" ]; then
    echo "Downloading Ollama (free) from ollama.com…"
    mkdir -p "$HOME/Applications"
    TMPD="$(mktemp -d)"
    TMPZ="$TMPD/Ollama.zip"
    curl -L --fail -o "$TMPZ" "https://ollama.com/download/Ollama-darwin.zip" || fail "could not download Ollama"
    ditto -x -k "$TMPZ" "$TMPD/x" || fail "could not unpack Ollama"
    # install it only if it carries a valid Apple Developer ID signature and passes Gatekeeper's notarization check
    if ! codesign --verify --deep --strict "$TMPD/x/Ollama.app" >/dev/null 2>&1 \
       || ! spctl --assess --type execute "$TMPD/x/Ollama.app" >/dev/null 2>&1; then
      fail "the downloaded Ollama app is not signed and notarized as expected, so it was not installed. Install Ollama from ollama.com by hand, then run this installer again."
    fi
    echo "Ollama signature: $(codesign -dv --verbose=2 "$TMPD/x/Ollama.app" 2>&1 | grep '^Authority=' | head -1 | cut -d= -f2-)"
    rm -rf "$HOME/Applications/Ollama.app"
    mv "$TMPD/x/Ollama.app" "$HOME/Applications/" || fail "could not install Ollama"
    rm -rf "$TMPD"
    OLLAMA_APP="$HOME/Applications/Ollama.app"
  fi
  open -g "$OLLAMA_APP"
  printf "Waiting for Ollama to start"
  for _ in $(seq 1 60); do ollama_up && break; printf "."; sleep 2; done; echo
  ollama_up || fail "Ollama did not start. Open the Ollama app once by hand, then run this installer again."
fi
echo "Ollama is running."

# 4. Library, search index, model, voice ───────────────────────────────────────────────────────────────────────
bold "4/5  Scripture library, search index and language model…"
"$PY" -m ananta.cli setup || fail "setup did not finish (see messages above)"
"$PY" -m ananta.cli voice-setup || echo "Voice models could not be prepared now; run Install Ananta.command again to retry."

# 5. Start at login + app icon ─────────────────────────────────────────────────────────────────────────────────
bold "5/5  Making Ananta start automatically…"
"$PY" -m ananta.cli service install || fail "could not register the background service"
mkdir -p "$HOME/Applications"
osacompile -o "$HOME/Applications/Ananta.app" -e 'open location "http://127.0.0.1:8765"' >/dev/null 2>&1 \
  && echo "Added Ananta to ~/Applications (find it with Spotlight: “Ananta”)."
UP=""
for _ in $(seq 1 60); do curl -s --max-time 2 http://127.0.0.1:8765/api/status >/dev/null && { UP=1; break; }; sleep 1; done
"$PY" -m ananta.cli doctor || echo "Some checks reported problems (see above)."
[ -n "$UP" ] || fail "Ananta's background service did not start. Its log is ~/Library/Application Support/Ananta/logs/server.log"
bold "Ananta is ready."
echo "It runs privately on this Mac at http://127.0.0.1:8765 — opening it now."
echo "The program now lives in $APP_DIR; you may delete or move the downloaded folder."
echo "Tip: in Safari choose File › Add to Dock to use it like an app."
open "http://127.0.0.1:8765"

# 6. Texts licensed for personal use only ─────────────────────────────────────────────────────────────────────
# GRETIL, the Digital Corpus of Sanskrit, Project Madurai and parts of the Gītā dataset allow personal use but not public
# redistribution, so they are not bundled; they are downloaded here, from their publishers, for your own use.
bold "Adding Sanskrit originals, classical commentaries and Tamil texts (personal-use licences)…"
echo "You can already use Ananta. Keep this window open until this step finishes (10–40 minutes)."
if "$PY" -m ananta.cli fetch-texts; then
  launchctl kickstart -k "gui/$(id -u)/org.ananta.server" >/dev/null 2>&1 || true
  echo "Additional texts added."
else
  echo "Some additional texts could not be downloaded now; run Install Ananta.command again later to retry."
fi
printf "\nYou can close this window.\n"
