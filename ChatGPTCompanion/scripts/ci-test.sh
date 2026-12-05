#!/bin/bash
# End-to-end behaviour tests on a real macOS GUI session (GitHub Actions macOS runner, or your Mac).
# Requires build/ChatGPT Companion.app (scripts/build.sh). Results: build/ci/summary.md + screenshots.
set -uo pipefail
cd "$(dirname "$0")/.."
APP="$PWD/build/ChatGPT Companion.app"
BIN="$APP/Contents/MacOS/Companion"
OUT="$PWD/build/ci"; rm -rf "$OUT"; mkdir -p "$OUT"
UI="$PWD/build/uitool"
swiftc -O Tests/ci/uitool.swift -o "$UI" || { echo "uitool build failed"; exit 1; }
FAILS=0
log()  { echo "$1" | tee -a "$OUT/summary.md"; }
pass() { log "- ✅ $1"; }
fail() { log "- ❌ $1"; FAILS=$((FAILS+1)); }
info() { log "- ℹ️ $1"; }
shot() { screencapture -x "$OUT/$1.png" 2>/dev/null || true; }
runfor() { perl -e 'alarm shift; exec @ARGV' "$@"; }
jget() { /usr/bin/python3 -c "import sys,json; d=json.loads(sys.argv[1]); print(d.get(sys.argv[2]))" "$1" "$2" 2>/dev/null; }
check_front() {  # $1 = label
  local r; r="$("$UI" windows "$PID")"; echo "$r" > "$OUT/windows-$2.json"
  if [ "$(jget "$r" inFront)" = "True" ] && [ "$(jget "$r" layer)" = "3" ]; then
    pass "$1 — window stays in front (layer 3, above: $(jget "$r" appsOnScreen))"
  else
    fail "$1 — $r"
  fi
}

log "## ChatGPT Companion — behaviour tests on $(sw_vers -productName) $(sw_vers -productVersion) ($(uname -m))"
log ""
log "### In-app self-test"
runfor 240 "$BIN" --selftest "$OUT/selftest.json" > "$OUT/selftest.log" 2>&1
RC=$?
grep -E "^\[(PASS|FAIL|INFO)\]" "$OUT/selftest.log" | sed -e 's/^\[PASS\]/- ✅/' -e 's/^\[FAIL\]/- ❌/' -e 's/^\[INFO\]/- ℹ️/' | tee -a "$OUT/summary.md"
[ $RC -eq 0 ] && pass "self-test exit code 0" || fail "self-test exit code $RC (see selftest.log)"

log ""
log "### Real app: floating over other apps"
defaults write local.companion.chatgpt hasLaunchedBefore -bool true
open -g "$APP"; sleep 6
PID="$(pgrep -x Companion | head -1)"
[ -n "$PID" ] && pass "app launches (pid $PID)" || { fail "app did not launch"; exit 1; }

open -g "chatgpt-companion://show"; sleep 4; shot 01-shown
check_front "shown over desktop" shown

open -g "chatgpt-companion://hide"; sleep 2
R="$("$UI" windows "$PID")"; [ "$(jget "$R" onScreen)" = "False" ] && pass "hide removes window from screen" || fail "hide: $R"

# Idle cost while hidden (before other WebKit apps start)
sleep 5
WK_PIDS="$(pgrep -f 'com.apple.WebKit' | tr '\n' ',' | sed 's/,$//')"
cpu() { ps -o cputime= -p "$1" 2>/dev/null | awk -F'[:.]' '{ if (NF==3) print $1*60+$2+$3/100; else print $1*3600+$2*60+$3+$4/100 }' | awk '{s+=$1} END {print s+0}'; }
A0=$(cpu "$PID"); W0=0; for p in ${WK_PIDS//,/ }; do W0=$(echo "$W0 + $(cpu $p)" | bc); done
sleep 20
A1=$(cpu "$PID"); W1=0; for p in ${WK_PIDS//,/ }; do W1=$(echo "$W1 + $(cpu $p)" | bc); done
APP_CPU=$(echo "scale=3; ($A1 - $A0) * 100 / 20" | bc); WK_CPU=$(echo "scale=3; ($W1 - $W0) * 100 / 20" | bc)
RSS=$(ps -o rss= -p "$PID" | awk '{print int($1/1024)}')
WK_RSS=0; for p in ${WK_PIDS//,/ }; do WK_RSS=$((WK_RSS + $(ps -o rss= -p $p 2>/dev/null | awk '{print int($1/1024)}' || echo 0))); done
log "- ℹ️ idle while hidden (20 s): app CPU ${APP_CPU}%, WebKit CPU ${WK_CPU}% · memory: app ${RSS} MB, WebKit processes ${WK_RSS} MB"
[ "$(echo "$APP_CPU < 0.5" | bc)" = "1" ] && pass "idle CPU of the app < 0.5%" || fail "idle CPU ${APP_CPU}%"

open -g "chatgpt-companion://show"; sleep 2

open -a Safari "https://example.com"; sleep 6; shot 02-safari
check_front "Safari activated" safari
CLICK="$("$UI" click Safari)"; sleep 1.5; shot 03-safari-clicked
if [ "$(jget "$CLICK" trusted)" = "True" ]; then check_front "after clicking into Safari" safari-click
else info "click into Safari skipped (runner lacks Accessibility permission): $CLICK"; check_front "after Safari click attempt" safari-click; fi

open -a Finder "$HOME"; sleep 3; shot 04-finder
check_front "Finder activated" finder
"$UI" click Finder >/dev/null; sleep 1.5
check_front "after clicking into Finder" finder-click

echo "note" > "$OUT/note.txt"; open -a TextEdit "$OUT/note.txt"; sleep 4; shot 05-textedit
check_front "TextEdit activated" textedit
open -a Calculator; sleep 3; shot 06-calculator
check_front "Calculator activated" calculator

# Hotkey through the real HID event path
TR="$("$UI" trusted)"
if [ "$(jget "$TR" trusted)" = "True" ]; then
  "$UI" optspace >/dev/null; sleep 1.2
  R="$("$UI" windows "$PID")"; S1="$(jget "$R" onScreen)"
  "$UI" optspace >/dev/null; sleep 1.2
  R2="$("$UI" windows "$PID")"; S2="$(jget "$R2" onScreen)"
  info "⌥Space via real key events: first press → onScreen=$S1, second press → onScreen=$S2"
  if [ "$S1" != "$S2" ]; then pass "⌥Space toggles the window (real key events)"; else fail "⌥Space did not toggle"; fi
  open -g "chatgpt-companion://show"; sleep 1.5
else
  info "real ⌥Space test skipped: runner process lacks Accessibility permission (in-app hotkey path is tested in the self-test)"
fi

# Full-screen app (needs Accessibility for System Events)
open -a Safari; sleep 2
if osascript -e 'tell application "System Events" to tell process "Safari" to set value of attribute "AXFullScreen" of window 1 to true' >/dev/null 2>&1; then
  sleep 5
  open -g "chatgpt-companion://hide"; sleep 1; open -g "chatgpt-companion://show"; sleep 3; shot 07-fullscreen-safari
  check_front "over full-screen Safari" fullscreen
  osascript -e 'tell application "System Events" to tell process "Safari" to set value of attribute "AXFullScreen" of window 1 to false' >/dev/null 2>&1; sleep 3
else
  info "full-screen test skipped: cannot script full screen on this runner"
fi

# Persistence across restart
osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1 || kill "$PID"; sleep 2
if defaults read local.companion.chatgpt placement >/dev/null 2>&1; then pass "window placement saved across quit"; else fail "no saved placement"; fi
open -g "$APP"; sleep 5; PID="$(pgrep -x Companion | head -1)"
open -g "chatgpt-companion://show"; sleep 3; shot 08-relaunched
check_front "after relaunch" relaunch
osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1; sleep 1; pkill -x Companion

# Cold launch straight from a URL (Raycast/Shortcuts case): must not crash, must show.
sleep 1
open -g "chatgpt-companion://show"; sleep 7
PID="$(pgrep -x Companion | head -1)"
if [ -n "$PID" ]; then check_front "cold launch from chatgpt-companion://show" coldurl; else fail "cold launch from URL: app not running (crash?)"; fi
osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1; sleep 1; pkill -x Companion

log ""
log "### Live chatgpt.com probe (informational)"
runfor 120 "$BIN" --selftest "$OUT/live.json" --probe-live > "$OUT/live.log" 2>&1
grep -E "^\[(PASS|FAIL|INFO)\]" "$OUT/live.log" | sed -e 's/^\[PASS\]/- ✅/' -e 's/^\[FAIL\]/- ℹ️/' -e 's/^\[INFO\]/- ℹ️/' | tee -a "$OUT/summary.md"

log ""
[ $FAILS -eq 0 ] && log "**All required checks passed.**" || log "**$FAILS required check(s) failed.**"
[ -n "${GITHUB_STEP_SUMMARY:-}" ] && cat "$OUT/summary.md" >> "$GITHUB_STEP_SUMMARY"
exit $FAILS
