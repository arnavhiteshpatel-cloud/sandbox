#!/bin/bash
# One-line installer: downloads the latest prebuilt app (built and tested by GitHub Actions on
# Apple Silicon) and installs it to /Applications. No developer tools needed.
#   curl -fsSL https://raw.githubusercontent.com/arnavhiteshpatel-cloud/sandbox/claude/charming-davinci-03qzh9/ChatGPTCompanion/scripts/install.sh | bash
set -euo pipefail
REPO="${COMPANION_REPO:-arnavhiteshpatel-cloud/sandbox}"
URL="https://github.com/$REPO/releases/download/companion-latest/ChatGPT-Companion.zip"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "› Downloading ChatGPT Companion…"
curl -fL --progress-bar "$URL" -o "$TMP/app.zip"
ditto -x -k "$TMP/app.zip" "$TMP"
DEST="/Applications/ChatGPT Companion.app"
osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1 || true
pkill -x Companion >/dev/null 2>&1 || true
sleep 0.5
rm -rf "$DEST"
ditto "$TMP/ChatGPT Companion.app" "$DEST"
xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true
codesign --verify "$DEST" && echo "› Signature OK"
open "$DEST"
echo "✓ Installed to $DEST and launched."
echo "  Sign in to ChatGPT in the window that appears, then press ⌥Space (Option-Space) any time."
