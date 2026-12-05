#!/usr/bin/env bash
# One-step macOS install for the buylist scanner. Read-only: it downloads two public price files once a day and
# writes a local report. It never buys, sells, logs in or sends anything.
# Usage, from the buylist_scanner folder:   bash deploy/install_mac.sh
# Needs only Python 3.9 or newer (the macOS system python3 is fine). No packages to install.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="$(pwd -P)"   # the real path: a symlink into Documents would still be blocked
LDIR="$(printf '%s' "$DIR" | tr '[:upper:]' '[:lower:]')"
LHOME="$(cd "$HOME" && pwd -P | tr '[:upper:]' '[:lower:]')"
case "$LDIR" in   # macOS folders are case-insensitive, so compare in lower case
  "$LHOME/documents"*|"$LHOME/desktop"*|"$LHOME/downloads"*|"$LHOME/library/mobile documents"*)
    echo "This folder is inside Documents, Desktop, Downloads or iCloud Drive. macOS blocks scheduled background" >&2
    echo "jobs from reading those folders, so the daily scan would fail silently. Move the folder, e.g.:" >&2
    echo "  mv \"$DIR\" ~/buylist_scanner && cd ~/buylist_scanner && bash deploy/install_mac.sh" >&2
    exit 1;;
esac
PY="$(command -v python3 || true)"
[ -n "$PY" ] && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || { echo "python3 (3.9 or newer) not found. Run: xcode-select --install, then re-run." >&2; exit 1; }
echo "Using $PY ($("$PY" --version))"
[ -f config.json ] || cp config.example.json config.json
mkdir -p data
if "$PY" -c 'import pytest' 2>/dev/null; then "$PY" -m pytest -q tests; else echo "(pytest not installed; skipping tests)"; fi
TODAY="$(date +%F)"
if [ -f "data/reports/spreads_$TODAY.html" ]; then
  echo "Today's scan already exists; not downloading again."
else
  echo "First scan (downloads about 380 MB, takes a minute or two)..."
  "$PY" -m buylist scan
fi
PLIST="$HOME/Library/LaunchAgents/com.buylist.scanner.plist"
mkdir -p "$HOME/Library/LaunchAgents"
"$PY" - "$PLIST" "$DIR" "$PY" <<'PYEOF'
import plistlib, sys
plist, folder, py = sys.argv[1:4]
plistlib.dump({
    "Label": "com.buylist.scanner",
    "ProgramArguments": [py, "-m", "buylist", "scan", "--skip-if-done"],
    "WorkingDirectory": folder,
    # A second try in the afternoon covers a morning when the Mac was off or the download failed.
    "StartCalendarInterval": [{"Hour": 9, "Minute": 17}, {"Hour": 15, "Minute": 17}],
    "StandardOutPath": folder + "/data/scan.log",
    "StandardErrorPath": folder + "/data/scan.log",
    "RunAtLoad": False,
}, open(plist, "wb"))
PYEOF
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. A scan now runs every day at 09:17 (retried at 15:17 if the morning scan didn't happen). Open the report:  open \"$DIR/data/reports/latest.html\""
echo "Remove the schedule:  launchctl unload \"$PLIST\" && rm \"$PLIST\""
