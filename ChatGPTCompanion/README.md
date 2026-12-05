# ChatGPT Companion

A small native macOS app that brings back the floating ChatGPT **Companion Window**:
press **⌥Space** anywhere and ChatGPT appears on top of whatever you're doing, without
switching apps or Spaces. Press ⌥Space or **Esc** again and it's gone, with your conversation
still there next time.

It shows the real chatgpt.com inside a native floating window, signed in with **your own
ChatGPT account** (Plus works as-is). There's no API key, no extra subscription and no server.

## Install (about 1 minute)

Open **Terminal** and paste:

```bash
curl -fsSL https://raw.githubusercontent.com/arnavhiteshpatel-cloud/sandbox/claude/charming-davinci-03qzh9/ChatGPTCompanion/scripts/install.sh | bash
```

This downloads the build that GitHub Actions compiled and tested on Apple Silicon, puts
**ChatGPT Companion** in `/Applications` and opens it.

**First run:**
1. A window opens. **Sign in to ChatGPT** in it (email + password or email code is the most
   reliable; see *Sign-in notes* below).
2. Press **⌥Space** to hide it and ⌥Space to bring it back.
3. If you get an alert saying ⌥Space is in use, the ChatGPT app has it. Quit that app or
   change its shortcut there, then click **Try Again**. Or pick another shortcut in
   *Settings ▸ Shortcuts*.

To build it yourself instead (needs only Apple's free Command Line Tools: `xcode-select --install`):

```bash
cd ChatGPTCompanion && scripts/build.sh --install
```

## What it does

| | |
|---|---|
| ⌥Space | Show / focus / hide the window (configurable) |
| Esc, ⌘W | Hide (Esc still closes ChatGPT's own menus and dialogs first) |
| ⌥⇧S | Screenshot to chat: drag over an area (Space = pick a window) and it's attached |
| ⌥⇧D | Dictate (ChatGPT's dictation button; falls back to macOS Dictation) |
| ⌥⇧N | New chat |
| ⌘N, ⌘R, ⌘[ ⌘], ⌘= ⌘- ⌘0 | New chat, reload, back/forward, text size (inside the window) |

- **Window behavior:**
  - Floats above other apps, even after you click into them.
  - Appears on the current Space and over full-screen apps.
  - Opens on the display under your mouse pointer.
  - Remembers its position and size for each display.
- **Composer:** focused automatically. Typing, ⌘C/⌘V, drag-and-drop files, the 📎 attach button, pasted images, Markdown, LaTeX and code blocks all work, because this is ChatGPT itself.
- **Chats:** the header has a **Chats** button (ChatGPT's own sidebar plus a list of your recent chats) and a **New chat** button. ChatGPT's own search and history work as usual.
- **Compact mode:** the header's ↕ button, or double-click the header. The window shrinks to just the composer and grows back automatically when ChatGPT answers.
- **Pin:** the 📌 button toggles keep-on-top.
- **••• menu:** opacity, text size, reload, open in browser, settings.
- **Settings:** launch at login, menu bar icon on/off, shortcuts, position preset, size, opacity, all-Spaces, "start a new chat after N minutes" (as in the original), restore the last chat at launch, Escape behavior, dictation method.
- **Automation:** `open chatgpt-companion://toggle` (also `show`, `hide`, `new`, `screenshot`, `dictate`, `settings`) works from Shortcuts, Raycast, Alfred or scripts.

## Permissions macOS may ask for

- **Microphone:** only when you use dictation or voice in ChatGPT.
- **Screen Recording:** only the first time you use *Screenshot to chat*.
  *System Settings ▸ Privacy & Security ▸ Screen & System Audio Recording*.

The global shortcuts need **no** Accessibility or Input Monitoring permission.

## Sign-in notes

Sign-in happens on chatgpt.com's own page inside the app. The session is stored by macOS
WebKit for this app only. The app never reads, copies or sends your cookies or tokens.

- **Email + password / email code:** works.
- **Continue with Microsoft:** usually works.
- **Continue with Google / Apple:** these providers sometimes refuse sign-in inside apps. If
  that happens, sign in with email instead. For a Google-created account, use
  *Log in ▸ Continue with email*, which sends a code to the same address.
- **Passkeys:** not available to apps that aren't Apple-approved web browsers.

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/arnavhiteshpatel-cloud/sandbox/claude/charming-davinci-03qzh9/ChatGPTCompanion/scripts/uninstall.sh | bash -s -- --all
```

## More

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how it works and why this design was chosen
  over the alternatives.
- [docs/MAINTENANCE.md](docs/MAINTENANCE.md): fixing it yourself if ChatGPT or macOS changes,
  without any paid tools.
