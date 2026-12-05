#!/usr/bin/env bash
# macOS install for the cashflow ledger. Local only: no network access, no accounts.
# Usage, from the cashflow_ledger folder:   bash deploy/install_mac.sh
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="$(pwd)"
PY="$(command -v python3 || true)"
[ -n "$PY" ] && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || { echo "python3 (3.9 or newer) not found. Run: xcode-select --install, then re-run." >&2; exit 1; }
[ -f config.json ] || cp config.example.json config.json
mkdir -p data
if "$PY" -c 'import pytest' 2>/dev/null; then "$PY" -m pytest -q tests; else echo "(pytest not installed; skipping tests)"; fi
"$PY" -m ledger report
PLIST="$HOME/Library/LaunchAgents/com.cashflow.ledger.plist"
mkdir -p "$HOME/Library/LaunchAgents"
sed -e "s#/Users/YOU/cashflow_ledger#$DIR#g" -e "s#<string>/usr/bin/python3</string>#<string>$PY</string>#" \
  deploy/com.cashflow.ledger.plist > "$PLIST"
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. The dashboard rebuilds nightly: open \"$DIR/data/reports/dashboard.html\""
echo "Add this to your shell for short commands:  alias ledger='cd \"$DIR\" && $PY -m ledger'"
