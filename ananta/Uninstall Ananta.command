#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
#  Ananta — uninstall from this Mac.  Double-click this file.
#  Stops Ananta and removes it from login items and Applications. Your conversations, notes and journal are
#  deleted only if you say so below. Ollama and its models are left in place (they may be used by other apps).
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
set -u
cd "$(dirname "$0")" || exit 1
APP_DIR="$(pwd)"
DATA="$HOME/Library/Application Support/Ananta"
bold() { printf "\n\033[1m%s\033[0m\n" "$*"; }

bold "Uninstalling Ananta"
launchctl bootout "gui/$(id -u)/org.ananta.server" >/dev/null 2>&1
rm -f "$HOME/Library/LaunchAgents/org.ananta.server.plist"
rm -rf "$HOME/Applications/Ananta.app"
echo "Ananta no longer starts at login and has been removed from Applications."

if [ -d "$DATA" ]; then
  echo
  echo "Your data folder is: $DATA"
  echo "It holds the library and your conversations, notes, journal and settings."
  echo "To keep a copy of your own writing, first use Settings › Export in Ananta (then run this again)."
  printf "Delete the data folder, including your conversations? Type DELETE to confirm, or press Return to keep it: "
  read -r ans
  if [ "$ans" = "DELETE" ]; then
    rm -rf "$DATA" && echo "Data folder deleted."
  else
    echo "Kept. You can delete it later in Finder."
  fi
fi
printf "Delete the program folder (%s) too? Type DELETE to confirm, or press Return to keep it: " "$APP_DIR"
read -r ans2
if [ "$ans2" = "DELETE" ]; then
  cd "$HOME" && rm -rf "$APP_DIR" && echo "Program folder deleted."
fi
echo
echo "If you also want to remove the AI runtime: quit Ollama, delete Ollama from Applications, and delete the"
echo "folder ~/.ollama (its downloaded models)."
printf "\nDone. You can close this window.\n"
