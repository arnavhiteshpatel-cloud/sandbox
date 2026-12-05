#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
#  Ananta — install or update on this Mac.  Double-click this file. The first time, macOS blocks it: on macOS 15
#  or later allow it in System Settings › Privacy & Security › Open Anyway; on macOS 13–14 right-click › Open.
#
#  What it does, in order (nothing is sent anywhere except the downloads listed):
#   1. downloads "uv" (a small, free Python manager from astral.sh), a fixed version whose SHA-256 checksum is
#      written below, into ~/Library/Application Support/Ananta/tools
#   2. copies the program to ~/Library/Application Support/Ananta/app (so it keeps working wherever this
#      download folder is, and outside the privacy-protected Documents/Downloads/Desktop folders), creates a
#      private Python environment there (.venv) and installs Ananta's free libraries at the exact versions and
#      checksums recorded in uv.lock
#   3. installs/starts Ollama (free, local AI runtime from ollama.com) if it is not already running: a fixed
#      version, checked against its SHA-256 checksum, Apple's notarization and Ollama's developer ID (Team ID)
#   4. installs the scripture library, builds its search index, downloads the language model chosen for this
#      Mac (chip, memory and free disk are checked first, and a model that would not fit is never downloaded;
#      see config/model_tiers.json and docs/INSTALL.md), and the voice models (all stored in
#      ~/Library/Application Support/Ananta)
#   5. makes Ananta start automatically when you log in, adds "Ananta" to your Applications, and opens it (the
#      Ananta app signs your browser in with a secret only your account can read, so other accounts on this Mac
#      cannot open your conversations)
#   6. downloads the texts licensed for personal use only (GRETIL, DCS, Project Madurai) from their publishers
#  Re-running it is safe: it only updates what changed. To update Ananta, run the installer of the new version
#  (see docs/MAINTENANCE.md › Updating); your conversations and settings are kept.
#  After installation Ananta works with no internet connection; only installing and updating need one.
#  NOTE: this installer was written and checked (bash -n, shellcheck, unit tests of the hardware logic) on Linux.
#  It has not yet been run on a Mac. Please report any problem, with ~/Library/Logs/Ananta-install.log.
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
MACOS_VERSION="$(sw_vers -productVersion)"
echo "This Mac: $(sysctl -n machdep.cpu.brand_string), ${RAM_GB} GB memory, macOS ${MACOS_VERSION}"
# Ollama (the local AI runtime) needs macOS 14 Sonoma or newer (docs.ollama.com/macos)
[ "${MACOS_VERSION%%.*}" -ge 14 ] 2>/dev/null \
  || fail "macOS ${MACOS_VERSION} is too old: Ananta's AI runtime needs macOS 14 Sonoma or newer. Update macOS in System Settings › General › Software Update, then run this installer again."
[ "$RAM_GB" -ge 8 ] || fail "this Mac has ${RAM_GB} GB of memory; Ananta needs at least 8 GB."
if [ "$ARCH" != "arm64" ] && [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" != "1" ]; then
  echo "Note: this is an Intel Mac. Ananta works, but the AI model runs on the processor only, so replies are slow."
fi
FREE_GB=$(df -g "$HOME" | awk 'NR==2 {print $4}')
if [ "${FREE_GB:-99}" -lt 12 ] && [ ! -d "$APP_DIR/.venv" ]; then     # first install (an update needs less)
  fail "only ${FREE_GB} GB of disk space is free. Ananta needs at least about 15 GB on an 8 GB Mac and about 27 GB on a 24–36 GB Mac (program, library, speech and language models). Free up space, then run this installer again."
fi

# Pinned downloads (D13). To update one: download the new file, check it, and replace the version and checksum here.
UV_VERSION="0.11.32"
UV_SHA256_ARM64="ed336d0ba49db8ef89b2b41fffa372ce63bd032f22a56f001c265891aec32829"   # uv-aarch64-apple-darwin.tar.gz
UV_SHA256_X86_64="77f5ca26c0de20e992a3677a174fe1121ee25c36f9b1434a863f75bf077a05eb"  # uv-x86_64-apple-darwin.tar.gz
OLLAMA_VERSION="v0.40.21"
OLLAMA_SHA256="b5e12ce96e2d391271a1561d03a486b91691e96fd32d232c20d638fcdb509077"     # Ollama-darwin.zip
OLLAMA_TEAM_ID="3MU9H2V9Y9"                     # Developer ID Application: Infra Technologies, Inc (Ollama)
sha256_of() { shasum -a 256 "$1" | awk '{print $1}'; }

# 1. uv ────────────────────────────────────────────────────────────────────────────────────────────────────────
UV_DIR="$DATA_DIR/tools/uv-$UV_VERSION"
UV="$UV_DIR/uv"
if [ -x "$UV" ] && [ "$("$UV" --version 2>/dev/null | awk '{print $2}')" = "$UV_VERSION" ]; then
  bold "1/5  uv $UV_VERSION is installed."
else
  bold "1/5  Installing uv $UV_VERSION (Python manager)…"
  if [ "$ARCH" = "arm64" ]; then UV_TRIPLE="aarch64-apple-darwin"; UV_SHA="$UV_SHA256_ARM64"
  else UV_TRIPLE="x86_64-apple-darwin"; UV_SHA="$UV_SHA256_X86_64"; fi
  TMPU="$(mktemp -d)"
  curl -L --fail --proto '=https' --tlsv1.2 -o "$TMPU/uv.tar.gz" \
    "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/uv-$UV_TRIPLE.tar.gz" || fail "could not download uv"
  [ "$(sha256_of "$TMPU/uv.tar.gz")" = "$UV_SHA" ] || fail "the downloaded uv does not match its expected checksum, so it was not installed"
  tar -xzf "$TMPU/uv.tar.gz" -C "$TMPU" || fail "could not unpack uv"
  mkdir -p "$UV_DIR"
  mv "$TMPU/uv-$UV_TRIPLE/uv" "$UV" && chmod 755 "$UV" || fail "could not install uv"
  rm -rf "$TMPU"
fi

# 2. Program files and Python environment ──────────────────────────────────────────────────────────────────────
bold "2/5  Copying Ananta to $APP_DIR and preparing its Python environment…"
[ -f "$SRC_DIR/ananta/cli.py" ] && [ -f "$SRC_DIR/pyproject.toml" ] || fail "run this installer from the unzipped Ananta folder"
mkdir -p "$APP_DIR"
if [ "$SRC_DIR" != "$APP_DIR" ]; then
  rsync -a --delete --exclude ".venv" --exclude ".git" --exclude "__pycache__" "$SRC_DIR/" "$APP_DIR/" \
    || fail "could not copy the program to $APP_DIR"
fi
[ -f "$APP_DIR/uv.lock" ] || fail "uv.lock is missing from the program folder; re-download Ananta"
PY="$APP_DIR/.venv/bin/python"
VOICE_EXTRA="voice"
[ "$ARCH" = "arm64" ] && VOICE_EXTRA="voice-mac"
# --locked: install exactly the versions in uv.lock, each checked against its recorded SHA-256, and stop if uv.lock
# does not match pyproject.toml. Python itself is fetched by uv, which checks it against checksums built into uv.
uv_sync() { ( cd "$APP_DIR" && UV_PROJECT_ENVIRONMENT="$APP_DIR/.venv" "$UV" sync --locked --python 3.12 "$@" ); }
uv_sync --extra "$VOICE_EXTRA" --extra ingest || {
  echo "Voice libraries could not be installed; continuing without voice (text conversation still works)."
  uv_sync --extra ingest || fail "could not install Ananta's libraries"
}
"$PY" -m ananta.cli verify-install --record >/dev/null || echo "Note: could not record the installed program files."
# Hardware check before any large download: chip, memory, GPU cores, macOS, free disk, and the model that fits.
# It stops here (exit code 2) when this Mac cannot run Ananta, with the reason above.
"$PY" -m ananta.cli hardware --preflight || fail "this Mac cannot run Ananta as it is (see the “Problem” lines above)"

# 3. Ollama ────────────────────────────────────────────────────────────────────────────────────────────────────
bold "3/5  Local AI runtime (Ollama)…"
ollama_up() { curl -s --max-time 2 http://127.0.0.1:11434/api/version >/dev/null 2>&1; }
team_id() { codesign -dv --verbose=2 "$1" 2>&1 | awk -F= '/^TeamIdentifier=/{print $2}'; }
if ! ollama_up; then
  OLLAMA_APP=""
  for d in "/Applications/Ollama.app" "$HOME/Applications/Ollama.app"; do [ -d "$d" ] && OLLAMA_APP="$d"; done
  if [ -n "$OLLAMA_APP" ] && [ "$(team_id "$OLLAMA_APP")" != "$OLLAMA_TEAM_ID" ]; then
    echo "Warning: $OLLAMA_APP is not signed by Ollama's developer ID ($OLLAMA_TEAM_ID). Ananta will use it, but"
    echo "consider deleting it and running this installer again to get the official app."
  fi
  if [ -z "$OLLAMA_APP" ]; then
    echo "Downloading Ollama $OLLAMA_VERSION (free) from github.com/ollama…"
    mkdir -p "$HOME/Applications"
    TMPD="$(mktemp -d)"
    TMPZ="$TMPD/Ollama.zip"
    curl -L --fail --proto '=https' --tlsv1.2 -o "$TMPZ" \
      "https://github.com/ollama/ollama/releases/download/$OLLAMA_VERSION/Ollama-darwin.zip" || fail "could not download Ollama"
    [ "$(sha256_of "$TMPZ")" = "$OLLAMA_SHA256" ] || fail "the downloaded Ollama does not match its expected checksum, so it was not installed. Install Ollama from ollama.com by hand, then run this installer again."
    ditto -x -k "$TMPZ" "$TMPD/x" || fail "could not unpack Ollama"
    # install it only if it carries a valid Apple Developer ID signature from Ollama's own developer account (Team
    # ID) and passes Gatekeeper's notarization check
    if ! codesign --verify --deep --strict "$TMPD/x/Ollama.app" >/dev/null 2>&1 \
       || ! spctl --assess --type execute "$TMPD/x/Ollama.app" >/dev/null 2>&1 \
       || [ "$(team_id "$TMPD/x/Ollama.app")" != "$OLLAMA_TEAM_ID" ]; then
      fail "the downloaded Ollama app is not signed and notarized by Ollama as expected, so it was not installed. Install Ollama from ollama.com by hand, then run this installer again."
    fi
    echo "Ollama signature: $(codesign -dv --verbose=2 "$TMPD/x/Ollama.app" 2>&1 | grep '^Authority=' | head -1 | cut -d= -f2-) (Team ID $OLLAMA_TEAM_ID)"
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
# Gemma 4 needs a recent Ollama (config/model_tiers.json › runtime_default.min_version). An Ollama that was already
# installed may be older: stop with instructions rather than download a model it cannot run.
"$PY" -m ananta.cli hardware --check-ollama || fail "the installed Ollama is too old for Ananta's language models (see above)"

# 4. Library, search index, model, voice ───────────────────────────────────────────────────────────────────────
bold "4/5  Scripture library, search index and language model…"
"$PY" -m ananta.cli setup || fail "setup did not finish (see messages above)"
"$PY" -m ananta.cli voice-setup || echo "Voice models could not be prepared now; run Install Ananta.command again to retry."
"$PY" -m ananta.cli verify-models || echo "Warning: some downloaded model files do not match their pinned checksums (see above)."

# 5. Start at login + app icon ─────────────────────────────────────────────────────────────────────────────────
bold "5/5  Making Ananta start automatically…"
"$PY" -m ananta.cli service install || fail "could not register the background service"
mkdir -p "$HOME/Applications"
# The app runs `ananta open`: it signs a one-time link with the owner secret (a 0600 file in the data folder) and
# opens it in the browser, which then gets a private session cookie. Another account on this Mac cannot read the
# secret, so it cannot open your conversations even though the server listens on 127.0.0.1 (audit PS1).
AS_APP_DIR=$(printf '%s' "$APP_DIR" | sed 's/[\\"]/\\&/g')       # escaped for an AppleScript string
rm -rf "$HOME/Applications/Ananta.app"
osacompile -o "$HOME/Applications/Ananta.app" \
  -e 'try' \
  -e "do shell script \"cd \" & quoted form of \"$AS_APP_DIR\" & \" && ./.venv/bin/python -m ananta.cli open\"" \
  -e 'on error errMsg' \
  -e 'display dialog "Ananta could not be opened: " & errMsg buttons {"OK"} default button 1 with icon caution' \
  -e 'end try' >/dev/null 2>&1 \
  && echo "Added Ananta to ~/Applications (find it with Spotlight: “Ananta”)."
UP=""
for _ in $(seq 1 60); do curl -s --fail --max-time 2 http://127.0.0.1:8765/api/health >/dev/null && { UP=1; break; }; sleep 1; done
"$PY" -m ananta.cli doctor || echo "Some checks reported problems (see above)."
[ -n "$UP" ] || fail "Ananta's background service did not start. Its log is ~/Library/Application Support/Ananta/logs/server.log"
bold "Ananta is ready."
echo "It runs privately on this Mac at http://127.0.0.1:8765 — opening it now."
echo "Always open it with the Ananta app (Applications, or Spotlight: “Ananta”): it signs your browser in."
echo "The program now lives in $APP_DIR; you may delete or move the downloaded folder."
echo "Tip: drag Ananta from Applications to the Dock to keep it at hand."
echo "To measure how fast Ananta runs on this Mac (nothing is sent anywhere), run in Terminal:"
echo "  bash \"$APP_DIR/scripts/validate_mac.sh\""
( cd "$APP_DIR" && "$PY" -m ananta.cli open ) || open "http://127.0.0.1:8765"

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
