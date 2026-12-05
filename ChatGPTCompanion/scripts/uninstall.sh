#!/bin/bash
# Removes the app, its settings and (optionally) its ChatGPT sign-in data.
set -uo pipefail
osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1
pkill -x Companion >/dev/null 2>&1
rm -rf "/Applications/ChatGPT Companion.app"
defaults delete local.companion.chatgpt >/dev/null 2>&1
if [ "${1:-}" = "--all" ]; then
  rm -rf ~/Library/WebKit/local.companion.chatgpt ~/Library/Caches/local.companion.chatgpt \
         ~/Library/HTTPStorages/local.companion.chatgpt ~/Library/HTTPStorages/local.companion.chatgpt.binarycookies
  echo "Removed app, settings and sign-in data."
else
  echo "Removed app and settings. (Run with --all to also delete ChatGPT sign-in data.)"
fi
