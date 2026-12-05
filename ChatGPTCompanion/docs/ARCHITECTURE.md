# Architecture

## Options considered

| Approach | Verdict |
|---|---|
| **1. Control the official ChatGPT app's window** (Accessibility API) | **Not feasible.** No public macOS API can change another app's window *level*. AXUIElement can move, resize and raise a window, but cannot make it float. Tools that pin other apps' windows (e.g. yabai) inject code into the Dock and need System Integrity Protection disabled, which was ruled out. The new ChatGPT app also no longer has a chat-only companion window to control: OpenAI replaced it in 2026 and gave ⌥Space to Codex. |
| **2. Native Swift app with an `NSPanel`** | **Chosen, as the shell.** `NSPanel` with `.nonactivatingPanel` is the only public mechanism that gives the exact companion behavior: keyboard focus without activating the app, floating level, all Spaces, and over full-screen apps. |
| **3. Official chatgpt.com inside a persistent `WKWebView`** | **Chosen, as the content.** You get every ChatGPT feature (models, files, images, voice, Markdown, LaTeX, code, history, projects, GPTs) on your Plus plan, with no API fees. WebKit's persistent store keeps you signed in. OpenAI updates the page itself, so there are no feature gaps to maintain. |
| **4. Reuse the browser's signed-in session** | **Rejected.** It would mean reading another app's cookies or tokens, which is credential extraction. You sign in once inside the app instead. |
| **5. ChatGPT Classic app** | **Rejected.** It still has a companion-style chat bar, but OpenAI is retiring Classic on 30 Jan 2027, so it can't be the foundation. |

So the app is **2 + 3**: a native floating panel (AppKit) hosting the official web app
(WebKit). It has no third-party dependencies, about 2,000 lines of Swift, and is built with
Apple's free Command Line Tools.

## Components (`Sources/Companion`)

| File | Responsibility |
|---|---|
| `main.swift` | Starts as an *accessory* app (no Dock icon, never steals the menu bar). |
| `AppDelegate.swift` | Wiring: hotkeys, URL scheme, screenshot, dictation, login item, menus, hotkey-conflict alert. |
| `PanelController.swift` | The floating `NSPanel`: show/hide animation, focus, per-display placement, compact/auto-expand, keep-on-top, Spaces. |
| `WebController.swift` | `WKWebView`: persistent session, Safari user agent, uploads (open panel), downloads, sign-in popups, mic permission, crash recovery, image paste. |
| `Bridge.swift` | Small read-only page script: focus composer, Escape, detect replies, new chat, sidebar, dictate. **All ChatGPT page selectors live here.** |
| `HeaderBar.swift` | Native minimal header (drag area + 5 buttons). |
| `HotKeyCenter.swift` | Carbon `RegisterEventHotKey` (exclusive, so conflicts are reported). No permissions, zero idle cost. |
| `Settings.swift`, `SettingsWindow.swift` | Preferences (UserDefaults) and the SwiftUI settings window with a shortcut recorder. |
| `StatusItemController.swift` | Optional menu bar icon. |
| `SelfTest.swift` | Built-in test suite (`--selftest`) and live page probe (`--probe-live`). |

## Key behaviors and how they're achieved

- **No app switch, focus returns to where you were.** The panel is non-activating, so the app
  you were in stays active. Hiding the panel hands the keyboard straight back to it.
- **Floats when you click elsewhere.** `level = .floating`, `hidesOnDeactivate = false`.
- **Spaces and full screen.** `collectionBehavior` = `.canJoinAllSpaces` (or
  `.moveToActiveSpace`) + `.fullScreenAuxiliary`.
- **Instant.** The web view stays alive while hidden, so showing the window is just ordering
  it in plus a 160 ms fade. There's no page reload.
- **Idle cost.** No timers, polling or event taps. While hidden, WebKit throttles the page.
  The page script's mutation observer only does work when the page changes.
- **Resilience.**
  - If the page process crashes or is reclaimed, the app reloads it automatically.
  - Network errors show a retry page.
  - Every page-dependent feature has a fallback: *New chat* loads chatgpt.com, the sidebar
    falls back to ChatGPT's ⌘⇧S, and dictation falls back to macOS Dictation.
  - Screenshots are attached by a real paste, which doesn't depend on the page's markup.

## Security

- No credentials are read, stored or transmitted by the app. Sign-in data lives in WebKit's
  per-app store.
- The page script only reads the page and posts three message types: `escape`, `ready` and
  `assistant`. Nothing in it can run native code or read files.
- Links to other sites open in your default browser. Only ChatGPT, OpenAI and sign-in
  provider pages load inside the app.
- Downloads go to ~/Downloads with unique names.
- Ad-hoc code signature and no special entitlements. App Sandbox is off because global
  hotkeys and `screencapture` need it off. Hardened runtime isn't applied, since the build is
  ad-hoc signed and never notarized.
