#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
#  Ananta — uninstall from this Mac.  Double-click this file.
#  Stops Ananta and removes it from login items and Applications. Your conversations, notes and journal (and a
#  saved external-model API key, kept in your keychain, and hardware reports) are deleted only if you say so below.
#  Ollama and its models are left in place (they may be used by other apps).
#  NOTE: written on Linux and checked with bash -n; not yet run on a Mac.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
set -u
cd "$(dirname "$0")" || exit 1
SRC_DIR="$(pwd)"
DATA="$HOME/Library/Application Support/Ananta"
APP_DIR="$DATA/app"
# a folder is deleted only if it is recognisably Ananta's own (never the home folder, Desktop, Documents, …)
is_ananta() { [ -f "$1/ananta/cli.py" ] && grep -q '^name = "ananta"' "$1/pyproject.toml" 2>/dev/null \
              && [ "$1" != "$HOME" ] && [ "$1" != "/" ]; }
bold() { printf "\n\033[1m%s\033[0m\n" "$*"; }

bold "Uninstalling Ananta"
launchctl bootout "gui/$(id -u)/org.ananta.server" >/dev/null 2>&1
rm -f "$HOME/Library/LaunchAgents/org.ananta.server.plist"
rm -rf "$HOME/Applications/Ananta.app"
if is_ananta "$APP_DIR"; then rm -rf "$APP_DIR"; fi
echo "Ananta no longer starts at login, and the program has been removed from Applications and from $APP_DIR."

if [ -d "$DATA" ]; then
  echo
  echo "Your data folder is: $DATA"
  echo "It holds the library and your conversations, notes, journal and settings."
  echo "To keep a copy of your own writing, first use Settings › Export in Ananta (then run this again)."
  printf "Delete the data folder, including your conversations? Type DELETE to confirm, or press Return to keep it: "
  read -r ans
  if [ "$ans" = "DELETE" ]; then
    rm -rf "$DATA" && echo "Data folder deleted."
    # the installer's own log (machine details and paths, no conversation text)
    rm -f "$HOME/Library/Logs/Ananta-install.log" && echo "The installation log was removed."
    # the external model's API key, if one was saved, lives in the login keychain rather than the data folder
    security delete-generic-password -a ananta -s org.ananta.external-api-key >/dev/null 2>&1 \
      && echo "The saved API key was removed from your keychain."
  else
    echo "Kept. You can delete it later in Finder."
  fi
fi
if [ "$SRC_DIR" != "$APP_DIR" ] && is_ananta "$SRC_DIR"; then
  printf "Delete the downloaded Ananta folder (%s) too? Type DELETE to confirm, or press Return to keep it: " "$SRC_DIR"
  read -r ans2
  if [ "$ans2" = "DELETE" ]; then
    cd "$HOME" && rm -rf "$SRC_DIR" && echo "Downloaded folder deleted."
  fi
fi
echo
echo "The language model Ananta downloaded stays in Ollama (3–19 GB, depending on the Mac). To remove only that"
echo "model, run in Terminal:  ollama list   then   ollama rm <name>   (for example: ollama rm gemma4:26b-a4b-it-qat)."
echo "If you also want to remove the AI runtime: quit Ollama, delete Ollama from Applications, and delete the"
echo "folder ~/.ollama (its downloaded models)."
echo "If you installed Tailscale for Ananta, remove it like any other app; Ananta did not install it."
printf "\nDone. You can close this window.\n"
