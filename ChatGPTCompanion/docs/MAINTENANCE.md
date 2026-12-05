# Maintenance guide (no paid tools needed)

Everything here uses Apple's free Command Line Tools (`xcode-select --install`) and a text
editor. You don't need Xcode, an Apple Developer account, or any AI service.

## Rebuild and reinstall after any change

```bash
cd ChatGPTCompanion
scripts/build.sh --install
```

Then run the built-in tests:

```bash
"/Applications/ChatGPT Companion.app/Contents/MacOS/Companion" --selftest /tmp/report.json
```

Every line should read `PASS`. The self-test uses a separate settings area, so it won't touch
your real settings, but it will move the window around for about 30 seconds. If you have a
GitHub account, pushing a change also runs the full test suite on Apple Silicon machines
(Actions tab ▸ *ChatGPT Companion*) and publishes a new downloadable build.

> Rebuilding changes the app's ad-hoc signature, so macOS may ask once more for Screen
> Recording or Microphone permission, or for Login Items approval.

## If something breaks after a ChatGPT website update

Symptoms and where to look. All page selectors are in `Sources/Companion/Bridge.swift`.

| Symptom | Fix |
|---|---|
| Composer is not focused on open | Update the `COMPOSER` list |
| Compact mode doesn't expand when ChatGPT replies | Update `ASSISTANT` or the `streaming()` selectors |
| Esc hides the window instead of closing a ChatGPT menu | Add the menu's selector to `OVERLAY` |
| New-chat / sidebar / dictate buttons do nothing | Update the selectors in `newChat` / `toggleSidebar` / `dictate`. New chat and dictation already have fallbacks. |

To find the new selector:

1. Turn on the app's developer mode (it's off by default, so nothing can inspect your signed-in
   session). Run this in Terminal, then quit and reopen the app:
   ```bash
   defaults write local.companion.chatgpt developerMode -bool true
   ```
2. In Safari: *Settings ▸ Advanced ▸ Show features for web developers*.
3. With the Companion window open, choose *Develop ▸ [your Mac] ▸ ChatGPT Companion*. That's
   a full Web Inspector for the window.
4. Right-click the element ▸ *Inspect Element*, and copy an attribute that looks stable
   (`data-testid`, `aria-label`, `id`).
5. Add it **at the top** of the relevant list, keeping the old ones as fallbacks. Rebuild.

You can also run `Companion --selftest /tmp/live.json --probe-live`. It loads the real
chatgpt.com and reports whether the composer is found, and saves a screenshot next to the
report.

## If something breaks after a macOS update

- **Hotkey stops working.** Check *Settings ▸ Shortcuts* for a warning. Another app may have
  taken the key, so pick a different one. (macOS 15.0–15.1 rejected Option-only shortcuts;
  this was fixed in 15.2.)
- **Window no longer floats over full-screen apps.** Check the `collectionBehavior` line in
  `PanelController.applyWindowSettings()`.
- **Diagnostics:** `scripts/doctor.sh` prints versions, conflicting ChatGPT apps, settings,
  and the self-test results.

## Where things are stored

| What | Where |
|---|---|
| Settings | `~/Library/Preferences/local.companion.chatgpt.plist` (`defaults read local.companion.chatgpt`) |
| ChatGPT sign-in and site data | `~/Library/WebKit/local.companion.chatgpt/` (delete it, or use *Settings ▸ Account*, to sign out) |
| Login item | *System Settings ▸ General ▸ Login Items* |

## Changing defaults

Default shortcuts are in `Shortcut.swift`. Default settings (size, opacity and so on) are in
`Settings.defaultValues`. The window/header look is in `PanelController.layout()` and
`HeaderBar.swift`. The app icon is drawn by `scripts/make-icon.swift`.

## Releasing a new version

Bump `VERSION`, commit and push. The GitHub workflow builds and tests on macOS 15 and 26. If
all required checks pass, it replaces the `companion-latest` release, which `install.sh`
downloads.
