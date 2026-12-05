#!/usr/bin/env bash
# macOS install for the cashflow ledger. Local only: no network access, no accounts.
# Usage, from the cashflow_ledger folder:   bash deploy/install_mac.sh
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="$(pwd -P)"   # the real path: a symlink into Documents would still be blocked
LDIR="$(printf '%s' "$DIR" | tr '[:upper:]' '[:lower:]')"
LHOME="$(cd "$HOME" && pwd -P | tr '[:upper:]' '[:lower:]')"
case "$LDIR" in   # macOS folders are case-insensitive, so compare in lower case
  "$LHOME/documents"*|"$LHOME/desktop"*|"$LHOME/downloads"*|"$LHOME/library/mobile documents"*)
    echo "This folder is inside Documents, Desktop, Downloads or iCloud Drive. macOS blocks scheduled background" >&2
    echo "jobs from reading those folders, so the nightly dashboard would fail silently. Move the folder, e.g.:" >&2
    echo "  mv \"$DIR\" ~/cashflow_ledger && cd ~/cashflow_ledger && bash deploy/install_mac.sh" >&2
    exit 1;;
esac
PY="$(command -v python3 || true)"
[ -n "$PY" ] && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || { echo "python3 (3.9 or newer) not found. Run: xcode-select --install, then re-run." >&2; exit 1; }
[ -f config.json ] || cp config.example.json config.json
mkdir -p data
if "$PY" -c 'import pytest' 2>/dev/null; then "$PY" -m pytest -q tests; else echo "(pytest not installed; skipping tests)"; fi
"$PY" -m ledger report
PLIST="$HOME/Library/LaunchAgents/com.cashflow.ledger.plist"
mkdir -p "$HOME/Library/LaunchAgents"
"$PY" - "$PLIST" "$DIR" "$PY" <<'PYEOF'
import plistlib, sys
plist, folder, py = sys.argv[1:4]
plistlib.dump({
    "Label": "com.cashflow.ledger",
    "ProgramArguments": [py, "-m", "ledger", "report"],
    "WorkingDirectory": folder,
    "StartCalendarInterval": {"Hour": 20, "Minute": 7},
    "StandardOutPath": folder + "/data/ledger.log",
    "StandardErrorPath": folder + "/data/ledger.log",
}, open(plist, "wb"))
PYEOF
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. The dashboard rebuilds nightly: open \"$DIR/data/reports/dashboard.html\""
echo "For short commands from any folder, add this line to ~/.zshrc:"
echo "  ledger() { (cd \"$DIR\" && \"$PY\" -m ledger \"\$@\"); }"
