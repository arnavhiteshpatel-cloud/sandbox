#!/usr/bin/env bash
# One-step macOS install for the buylist scanner. Read-only: it downloads two public price files once a day and
# writes a local report. It never buys, sells, logs in or sends anything.
# Usage, from the buylist_scanner folder:   bash deploy/install_mac.sh
# Needs only Python 3.9+ (the macOS system python3 is fine). No packages to install.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="$(pwd)"
PY="$(command -v python3 || true)"
[ -n "$PY" ] && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || { echo "python3 (3.9 or newer) not found. Run: xcode-select --install, then re-run." >&2; exit 1; }
echo "Using $PY ($("$PY" --version))"
[ -f config.json ] || cp config.example.json config.json
mkdir -p data
if "$PY" -c 'import pytest' 2>/dev/null; then "$PY" -m pytest -q tests; else echo "(pytest not installed; skipping tests)"; fi
echo "First scan (downloads about 140 MB, takes a minute or two)..."
"$PY" -m buylist scan
PLIST="$HOME/Library/LaunchAgents/com.buylist.scanner.plist"
mkdir -p "$HOME/Library/LaunchAgents"
sed -e "s#/Users/YOU/buylist_scanner#$DIR#g" -e "s#<string>/usr/bin/python3</string>#<string>$PY</string>#" \
  deploy/com.buylist.scanner.plist > "$PLIST"
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. A scan now runs every day at 09:17. Open the report:  open \"$DIR/data/reports/latest.html\""
echo "Remove the schedule:  launchctl unload \"$PLIST\" && rm \"$PLIST\""
