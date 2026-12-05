#!/bin/bash
# Builds "ChatGPT Companion.app" from source with Apple's free Command Line Tools.
#   scripts/build.sh            → build/ChatGPT Companion.app
#   scripts/build.sh --install  → also installs to /Applications and launches it
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
APP_NAME="ChatGPT Companion"
APP="$ROOT/build/$APP_NAME.app"
VERSION="$(cat VERSION 2>/dev/null || echo 1.0.0)"
BUILD_NUMBER="${BUILD_NUMBER:-$(date +%Y%m%d%H%M)}"

if ! xcrun --find swift >/dev/null 2>&1; then
  echo "Swift is missing. Install Apple's free Command Line Tools first:  xcode-select --install" >&2
  exit 1
fi

echo "› Compiling (release)…"
swift build -c release --product Companion
BIN="$(swift build -c release --product Companion --show-bin-path)/Companion"

echo "› Assembling app bundle…"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$BIN" "$APP/Contents/MacOS/Companion"
cp Resources/Info.plist "$APP/Contents/Info.plist"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$APP/Contents/Info.plist"
plutil -replace CFBundleVersion -string "$BUILD_NUMBER" "$APP/Contents/Info.plist"

ICONSET="$ROOT/build/AppIcon.iconset"
if [ ! -f "$ROOT/build/AppIcon.icns" ] || [ scripts/make-icon.swift -nt "$ROOT/build/AppIcon.icns" ]; then
  echo "› Drawing icon…"
  rm -rf "$ICONSET"; mkdir -p "$ICONSET"
  swift scripts/make-icon.swift "$ICONSET"
  iconutil -c icns "$ICONSET" -o "$ROOT/build/AppIcon.icns"
fi
cp "$ROOT/build/AppIcon.icns" "$APP/Contents/Resources/AppIcon.icns"

echo "› Signing (ad-hoc, local use)…"
codesign --force --sign - --timestamp=none "$APP"
codesign --verify --strict "$APP"
echo "✓ Built $APP"

if [ "${1:-}" = "--install" ]; then
  DEST="/Applications/$APP_NAME.app"
  echo "› Installing to $DEST…"
  osascript -e 'tell application id "local.companion.chatgpt" to quit' >/dev/null 2>&1 || true
  pkill -x Companion >/dev/null 2>&1 || true
  sleep 0.5
  rm -rf "$DEST"
  ditto "$APP" "$DEST"
  xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true
  open "$DEST"
  echo "✓ Installed and launched. Press ⌥Space to open it."
fi
