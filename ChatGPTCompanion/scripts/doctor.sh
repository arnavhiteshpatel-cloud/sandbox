#!/bin/bash
# Prints diagnostics useful when something stops working.
echo "== macOS";  sw_vers; uname -m
echo; echo "== ChatGPT Companion"
APP="/Applications/ChatGPT Companion.app"
if [ -d "$APP" ]; then
  defaults read "$APP/Contents/Info.plist" CFBundleShortVersionString
  codesign -dv "$APP" 2>&1 | grep -E "Signature|CDHash" ; pgrep -lx Companion || echo "(not running)"
else echo "not installed"; fi
echo; echo "== Other ChatGPT apps (may also claim ⌥Space)"
for a in /Applications/ChatGPT*.app ~/Applications/ChatGPT*.app; do
  [ -d "$a" ] && echo "$a  $(defaults read "$a/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)  $(pgrep -f "$a/Contents/MacOS" >/dev/null && echo running)"
done
echo; echo "== Settings"; defaults read local.companion.chatgpt 2>/dev/null | grep -vE "recents|lastURL" | head -40
echo; echo "== Self-test (runs in a sandboxed settings domain; your real settings are untouched)"
if [ -d "$APP" ]; then
  if pgrep -x Companion >/dev/null; then
    echo "Skipped: quit ChatGPT Companion first (menu bar icon ▸ Quit), then run this again."
  else
    "$APP/Contents/MacOS/Companion" --selftest /tmp/companion-selftest.json | grep -E "PASS|FAIL|INFO|SELFTEST"
  fi
fi
