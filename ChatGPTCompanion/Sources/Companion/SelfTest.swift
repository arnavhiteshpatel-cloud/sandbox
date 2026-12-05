import AppKit
import WebKit
import Darwin

/// Built-in behavioural test suite: `Companion --selftest <report.json>`.
/// Drives the real panel, web view, key events, clipboard and hotkey code paths against a
/// local fixture page that mimics ChatGPT's composer, then writes a JSON report and exits
/// with status 0 (all passed) or 1. `--probe-live <report.json>` instead loads the real
/// chatgpt.com and records what it finds (used to detect page changes).
final class SelfTest {
    private let app: AppDelegate
    private let reportPath: String
    private var results: [[String: Any]] = []
    private var steps: [(String, (@escaping () -> Void) -> Void)] = []
    private var panel: PanelController { app.panel }
    private var web: WebController { app.panel.web }
    private let started = Date()
    private let savedClipboard = PasteboardSnapshot(NSPasteboard.general)

    init(app: AppDelegate, reportPath: String) {
        self.app = app
        self.reportPath = reportPath
    }

    // MARK: Helpers

    private func check(_ name: String, _ ok: Bool, _ detail: String = "", info: Bool = false) {
        results.append(["name": name, "ok": ok, "detail": detail, "informational": info])
        let mark = ok ? "PASS" : (info ? "INFO" : "FAIL")
        print("[\(mark)] \(name)\(detail.isEmpty ? "" : " — \(detail)")")
        fflush(stdout)
    }

    private func wait(_ s: Double, _ then: @escaping () -> Void) {
        DispatchQueue.main.asyncAfter(deadline: .now() + s, execute: then)
    }

    private func js(_ code: String, _ cb: @escaping (Any?) -> Void) {
        web.view.evaluateJavaScript(code) { r, e in
            if let e { print("  js error: \(e.localizedDescription)") }
            cb(r)
        }
    }

    private func key(_ code: UInt16, _ chars: String, _ flags: NSEvent.ModifierFlags = []) {
        panel.sendKey(keyCode: code, chars: chars, flags: flags)
    }

    private func waitUntil(_ timeout: Double, _ cond: @escaping () -> Bool, _ done: @escaping (Bool) -> Void) {
        let deadline = Date().addingTimeInterval(timeout)
        func poll() {
            if cond() { done(true); return }
            if Date() > deadline { done(false); return }
            wait(0.1, poll)
        }
        poll()
    }

    private func step(_ name: String, _ body: @escaping (@escaping () -> Void) -> Void) { steps.append((name, body)) }

    private func next(_ i: Int) {
        guard i < steps.count else { finish(); return }
        print("— \(steps[i].0)"); fflush(stdout)
        steps[i].1 { DispatchQueue.main.async { self.next(i + 1) } }
    }

    private func composerText(_ cb: @escaping (String) -> Void) {
        js("document.getElementById('prompt-textarea').innerText.trim()") { cb(($0 as? String) ?? "<nil>") }
    }

    private func finish() {
        let failed = results.filter { ($0["ok"] as? Bool) == false && ($0["informational"] as? Bool) == false }.count
        let report: [String: Any] = [
            "macOS": ProcessInfo.processInfo.operatingSystemVersionString,
            "duration": Date().timeIntervalSince(started),
            "passed": results.filter { ($0["ok"] as? Bool) == true }.count,
            "failed": failed,
            "results": results,
        ]
        savedClipboard.restore(to: NSPasteboard.general)
        if let data = try? JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys]) {
            try? data.write(to: URL(fileURLWithPath: reportPath))
        }
        print("SELFTEST \(failed == 0 ? "PASSED" : "FAILED"): \(results.count - failed) ok, \(failed) failed")
        fflush(stdout)
        exit(failed == 0 ? 0 : 1)
    }

    static func residentMB() -> Double {
        var info = mach_task_basic_info()
        var count = mach_msg_type_number_t(MemoryLayout<mach_task_basic_info>.size / MemoryLayout<natural_t>.size)
        let kr = withUnsafeMutablePointer(to: &info) {
            $0.withMemoryRebound(to: integer_t.self, capacity: Int(count)) {
                task_info(mach_task_self_, task_flavor_t(MACH_TASK_BASIC_INFO), $0, &count)
            }
        }
        return kr == KERN_SUCCESS ? Double(info.resident_size) / 1_048_576 : -1
    }

    static func cpuSeconds() -> Double {
        var u = rusage()
        getrusage(RUSAGE_SELF, &u)
        return Double(u.ru_utime.tv_sec) + Double(u.ru_utime.tv_usec) / 1e6 + Double(u.ru_stime.tv_sec) + Double(u.ru_stime.tv_usec) / 1e6
    }

    static func pngData() -> Data {
        let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 40, pixelsHigh: 30, bitsPerSample: 8,
                                   samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                                   bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
        NSColor.systemTeal.setFill(); NSRect(x: 0, y: 0, width: 40, height: 30).fill()
        NSGraphicsContext.restoreGraphicsState()
        return rep.representation(using: .png, properties: [:]) ?? Data()
    }

    // MARK: Suite

    func run() {
        // Hard timeout so CI never hangs.
        DispatchQueue.main.asyncAfter(deadline: .now() + 150) {
            self.check("suite finished within time limit", false, "timed out")
            self.finish()
        }
        if CommandLine.arguments.contains("--probe-live") { runLiveProbe(); return }

        let s = app.settings!

        step("load fixture") { done in
            self.app.registerHotKeys()
            self.web.view.loadHTMLString(SelfTest.fixture, baseURL: URL(string: "https://chatgpt.com/")!)
            self.waitUntil(10, { self.web.bridgeReady }) { ok in
                self.check("page bridge injected and ready", ok)
                done()
            }
        }

        step("panel configuration") { done in
            let p = self.panel.panel
            self.check("non-activating panel style", p.styleMask.contains(.nonactivatingPanel))
            self.check("floating window level", p.level == .floating, "level \(p.level.rawValue)")
            self.check("joins all Spaces + full-screen auxiliary",
                       p.collectionBehavior.contains(.canJoinAllSpaces) && p.collectionBehavior.contains(.fullScreenAuxiliary))
            self.check("does not hide when app deactivates", p.hidesOnDeactivate == false)
            self.check("can become key", p.canBecomeKey)
            self.check("file upload handler implemented",
                       (self.web.view.uiDelegate as? NSObject)?.responds(to: #selector(WKUIDelegate.webView(_:runOpenPanelWith:initiatedByFrame:completionHandler:))) == true)
            let types = self.web.view.registeredDraggedTypes.map { $0.rawValue }
            self.check("accepts dropped files", types.contains(NSPasteboard.PasteboardType.fileURL.rawValue) || types.contains("NSFilenamesPboardType"),
                       "\(types.count) drag types")
            done()
        }

        step("make another app frontmost") { done in
            let finder = NSWorkspace.shared.runningApplications.first { $0.bundleIdentifier == "com.apple.finder" }
            finder?.activate(options: [])
            self.wait(1.0) {
                let front = NSWorkspace.shared.frontmostApplication?.bundleIdentifier ?? "?"
                self.check("Finder is frontmost before summoning", front == "com.apple.finder", front, info: true)
                done()
            }
        }

        step("show") { done in
            self.panel.show()
            self.wait(0.8) {
                let p = self.panel.panel
                self.check("window visible after show", p.isVisible && self.panel.isShown)
                self.check("window is key (receives typing)", p.isKeyWindow)
                self.check("window fully opaque after animation", abs(p.alphaValue - 1) < 0.01, "alpha \(p.alphaValue)")
                let front = NSWorkspace.shared.frontmostApplication?.processIdentifier
                self.check("previous app stays frontmost (no app switch)", front != ProcessInfo.processInfo.processIdentifier,
                           NSWorkspace.shared.frontmostApplication?.localizedName ?? "?")
                self.check("app not activated by showing", !NSApp.isActive, info: true)
                let ws = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]] ?? []
                let mine = ws.first { ($0[kCGWindowOwnerPID as String] as? Int32) == ProcessInfo.processInfo.processIdentifier && ($0[kCGWindowLayer as String] as? Int) == 3 }
                self.check("window server shows our window on screen at floating layer", mine != nil)
                done()
            }
        }

        step("composer auto-focus") { done in
            self.wait(0.3) {
                self.js("document.activeElement ? document.activeElement.id : ''") { r in
                    self.check("message composer focused on open", (r as? String) == "prompt-textarea", "active: \(r ?? "nil")")
                    done()
                }
            }
        }

        step("typing") { done in
            for (c, ch) in [(4, "h"), (14, "e"), (37, "l"), (37, "l"), (31, "o")] as [(UInt16, String)] { self.key(c, ch) }
            self.wait(0.6) {
                self.composerText { t in self.check("keystrokes reach the composer", t == "hello", "text: \(t)"); done() }
            }
        }

        step("clipboard shortcuts") { done in
            NSPasteboard.general.clearContents()
            self.key(0, "a", .command)
            self.key(8, "c", .command)
            self.wait(0.5) {
                let copied = NSPasteboard.general.string(forType: .string) ?? ""
                self.check("⌘A ⌘C copy from the web view", copied.trimmingCharacters(in: .whitespacesAndNewlines) == "hello", "clipboard: \(copied)")
                self.js("(() => { const e = document.getElementById('prompt-textarea'); e.textContent = ''; e.focus(); return true })()") { _ in
                    self.key(9, "v", .command)
                    self.wait(0.6) {
                        self.composerText { t in self.check("⌘V pastes into the composer", t == "hello", "text: \(t)"); done() }
                    }
                }
            }
        }

        step("escape with a menu open") { done in
            self.js("window.__openDialog(); true") { _ in
                self.key(53, "\u{1b}")
                self.wait(0.5) {
                    self.check("Escape closes ChatGPT's open menu instead of hiding", self.panel.isShown && self.panel.panel.isVisible)
                    self.js("window.__closeDialog(); window.__companion.focusComposer(); true") { _ in done() }
                }
            }
        }

        step("escape hides") { done in
            self.wait(0.2) {
                self.key(53, "\u{1b}")
                self.wait(0.6) {
                    self.check("Escape hides the window", !self.panel.isShown && !self.panel.panel.isVisible)
                    done()
                }
            }
        }

        step("reopen keeps conversation") { done in
            self.panel.show()
            self.wait(0.8) {
                self.composerText { t in
                    self.check("draft/conversation preserved after hide + show", t == "hello", "text: \(t)")
                    self.js("document.activeElement ? document.activeElement.id : ''") { r in
                        self.check("composer refocused on reopen", (r as? String) == "prompt-textarea")
                        done()
                    }
                }
            }
        }

        step("hotkey toggle") { done in
            let st = HotKeyCenter.shared.status[HotKeyAction.toggle.rawValue] ?? -1
            self.check("⌥Space registered system-wide", st == noErr, HotKeyCenter.describe(st))
            HotKeyCenter.shared.simulateFire(HotKeyAction.toggle.rawValue)
            self.wait(0.5) {
                self.check("shortcut hides the open window", !self.panel.panel.isVisible)
                HotKeyCenter.shared.simulateFire(HotKeyAction.toggle.rawValue)
                self.wait(0.8) {
                    self.check("shortcut shows it again", self.panel.panel.isVisible && self.panel.panel.isKeyWindow)
                    done()
                }
            }
        }

        step("position and size are remembered") { done in
            let vf = (self.panel.panel.screen ?? NSScreen.main!).visibleFrame
            let target = NSRect(x: vf.minX + 61, y: vf.maxY - 30 - 480, width: 400, height: 480)
            self.panel.panel.setFrame(target, display: true)
            s.width = 400; s.height = 480
            self.panel.hide()
            self.wait(0.5) {
                self.panel.show()
                self.wait(0.8) {
                    let f = self.panel.panel.frame
                    let ok = abs(f.minX - target.minX) < 2 && abs(f.maxY - target.maxY) < 2 && abs(f.width - 400) < 2 && abs(f.height - 480) < 2
                    self.check("window reopens at its last position and size", ok, "\(NSStringFromRect(f)) vs \(NSStringFromRect(target))")
                    self.check("placement persisted to preferences", s.placement?["x"] != nil)
                    done()
                }
            }
        }

        step("opacity / keep-on-top") { done in
            s.opacity = 0.8
            self.wait(0.2) {
                self.check("opacity setting applied", abs(self.panel.panel.alphaValue - 0.8) < 0.02, "alpha \(self.panel.panel.alphaValue)")
                s.opacity = 1.0
                s.alwaysOnTop = false
                self.check("keep-on-top off → normal level", self.panel.panel.level == .normal)
                s.alwaysOnTop = true
                self.check("keep-on-top on → floating level", self.panel.panel.level == .floating)
                done()
            }
        }

        step("compact mode + auto-expand") { done in
            self.panel.toggleCompact()
            self.wait(0.7) {
                let h = self.panel.panel.frame.height
                self.check("compact mode shrinks to composer height", abs(h - CGFloat(s.compactHeight)) < 2, "height \(h)")
                self.js("window.__startReply(); true") { _ in
                    self.wait(1.5) {
                        let h2 = self.panel.panel.frame.height
                        self.check("window expands automatically when ChatGPT responds", abs(h2 - CGFloat(s.height)) < 2, "height \(h2)")
                        self.panel.toggleCompact()
                        self.wait(0.6) {
                            self.check("leaving compact mode restores full height", abs(self.panel.panel.frame.height - CGFloat(s.height)) < 2)
                            done()
                        }
                    }
                }
            }
        }

        step("screenshot attachment path") { done in
            NSPasteboard.general.clearContents()
            NSPasteboard.general.setString("keep-my-clipboard", forType: .string)
            self.web.attachImage(pngData: SelfTest.pngData()) {
                self.js("JSON.stringify(window.__pasted)") { r in
                    let s = (r as? String) ?? "[]"
                    self.check("image is pasted into ChatGPT as a PNG file", s.contains("image/png"), s)
                    let clip = NSPasteboard.general.string(forType: .string) ?? ""
                    self.check("your clipboard is restored afterwards", clip == "keep-my-clipboard", clip)
                    done()
                }
            }
        }

        step("new chat") { done in
            self.web.newChat {
                self.js("window.__newChatClicked === true") { r in
                    self.check("New Chat uses ChatGPT's own button", (r as? Bool) == true)
                    done()
                }
            }
        }

        step("header buttons clickable") { done in
            guard let frameView = self.panel.panel.contentView?.superview else { self.check("header hit-test", false, "no frame view"); done(); return }
            for b in self.panel.header.buttons {
                let c = b.convert(NSPoint(x: b.bounds.midX, y: b.bounds.midY), to: nil)
                // The window's frame view has no superview, so hitTest takes window coordinates.
                let hit = frameView.hitTest(c)
                let ok = hit === b || (hit?.isDescendant(of: b) ?? false)
                self.check("header button '\(b.toolTip ?? "?")' receives clicks", ok, "hit: \(hit.map { String(describing: type(of: $0)) } ?? "nil")")
            }
            done()
        }

        step("never hides the app (hotkey keeps working after the app was active)") { done in
            activateApp()          // e.g. after signing in through a popup or using Settings
            self.panel.show()
            self.wait(0.6) {
                self.panel.hide()
                self.wait(0.6) {
                    self.check("app is not hidden after dismissing", !NSApp.isHidden)
                    HotKeyCenter.shared.simulateFire(HotKeyAction.toggle.rawValue)
                    self.wait(0.8) {
                        self.check("shortcut still shows the window afterwards", self.panel.panel.isVisible)
                        done()
                    }
                }
            }
        }

        step("web content cannot launch other apps") { done in
            let before = NSWorkspace.shared.runningApplications.count
            self.js("try { window.open('x-apple.systempreferences:com.apple.preference.security'); location.href = 'chatgpt-companion://hide'; } catch (e) {} ; true") { _ in
                self.wait(1.5) {
                    self.check("script-opened custom URL schemes are blocked", self.panel.panel.isVisible
                               && NSWorkspace.shared.frontmostApplication?.bundleIdentifier != "com.apple.systempreferences",
                               "apps \(before) → \(NSWorkspace.shared.runningApplications.count)")
                    done()
                }
            }
        }

        step("automation URL scheme") { done in
            self.app.application(NSApp, open: [URL(string: "chatgpt-companion://hide")!])
            self.wait(0.5) {
                self.check("chatgpt-companion://hide", !self.panel.panel.isVisible)
                self.app.application(NSApp, open: [URL(string: "chatgpt-companion://show")!])
                self.wait(0.8) {
                    self.check("chatgpt-companion://show", self.panel.panel.isVisible)
                    done()
                }
            }
        }

        step("idle cost") { done in
            self.panel.hide()
            self.wait(1.0) {
                let c0 = SelfTest.cpuSeconds()
                self.wait(5.0) {
                    let cpu = (SelfTest.cpuSeconds() - c0) / 5.0 * 100
                    self.check("idle CPU while hidden < 0.5%", cpu < 0.5, String(format: "%.3f%%", cpu))
                    let mb = SelfTest.residentMB()
                    self.check("app process memory", mb > 0 && mb < 200, String(format: "%.0f MB (excludes WebKit page process)", mb), info: mb >= 200)
                    done()
                }
            }
        }

        next(0)
    }

    // MARK: Live probe of chatgpt.com (informational; detects page-structure changes)

    private func runLiveProbe() {
        step("load chatgpt.com") { done in
            self.panel.show()
            self.web.loadHome()
            self.waitUntil(30, { self.web.bridgeReady && !(self.web.view.isLoading) }) { ok in
                self.check("chatgpt.com loaded and bridge ready", ok, self.web.view.url?.absoluteString ?? "", info: !ok)
                self.wait(4) { done() }
            }
        }
        step("inspect page") { done in
            self.js("""
            JSON.stringify({title: document.title, composer: !!(window.__companion && window.__companion.composer()),
              focused: (window.__companion && window.__companion.focusComposer(), !!document.activeElement && document.activeElement !== document.body),
              challenge: /just a moment|verify you are human|cloudflare/i.test(document.body ? document.body.innerText.slice(0, 2000) : ''),
              login: !!document.querySelector('[data-testid="login-button"], a[href*="auth/login"], button[data-testid*="login"]')})
            """) { r in
                let s = (r as? String) ?? "{}"
                self.check("page state", true, s, info: true)
                self.check("composer found on live chatgpt.com", s.contains("\"composer\":true"), s, info: true)
                let snapPath = (self.reportPath as NSString).deletingLastPathComponent + "/live-window.png"
                self.web.view.takeSnapshot(with: nil) { img, _ in
                    if let img, let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
                       let png = rep.representation(using: .png, properties: [:]) {
                        try? png.write(to: URL(fileURLWithPath: snapPath))
                    }
                    done()
                }
            }
        }
        next(0)
    }

    static let fixture = """
    <!doctype html><html><head><meta charset="utf-8"><title>Fixture | ChatGPT</title>
    <style>:root{color-scheme:light dark} body{font:14px -apple-system;margin:0;padding:10px}
    #prompt-textarea{min-height:40px;border:1px solid #888;border-radius:12px;padding:8px}</style></head>
    <body><main><a data-testid="create-new-chat-button" href="/new">New chat</a><div id="thread"></div>
    <form><div id="prompt-textarea" contenteditable="true" class="ProseMirror"></div></form></main>
    <script>
    window.__pasted = [];
    document.addEventListener('paste', (e) => {
      const files = Array.from((e.clipboardData && e.clipboardData.files) || []);
      const items = Array.from((e.clipboardData && e.clipboardData.items) || []).filter(i => i.kind === 'file').map(i => i.getAsFile());
      for (const f of (files.length ? files : items)) if (f) window.__pasted.push({type: f.type, size: f.size});
      if (files.length || items.length) e.preventDefault();
    }, true);
    document.querySelector('[data-testid="create-new-chat-button"]').addEventListener('click', (e) => { e.preventDefault(); window.__newChatClicked = true; });
    window.__startReply = () => {
      const b = document.createElement('button'); b.setAttribute('data-testid', 'stop-button'); b.textContent = 'Stop';
      document.body.appendChild(b);
      const d = document.createElement('div'); d.setAttribute('data-message-author-role', 'assistant'); d.textContent = 'Reply';
      document.getElementById('thread').appendChild(d);
    };
    window.__openDialog = () => { const d = document.createElement('div'); d.setAttribute('role', 'menu'); d.id = 'dlg'; d.textContent = 'menu';
      d.addEventListener('keydown', () => {}); document.body.appendChild(d);
      document.addEventListener('keydown', function h(e) { if (e.key === 'Escape') { const x = document.getElementById('dlg'); if (x) x.remove(); document.removeEventListener('keydown', h); } }); };
    window.__closeDialog = () => { const d = document.getElementById('dlg'); if (d) d.remove(); };
    </script></body></html>
    """
}
