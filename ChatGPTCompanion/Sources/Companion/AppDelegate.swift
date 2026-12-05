import AppKit
import Carbon.HIToolbox
import ServiceManagement

final class AppDelegate: NSObject, NSApplicationDelegate, NSMenuItemValidation {
    private(set) var settings: Settings!
    private(set) var panel: PanelController!
    private var statusItem: StatusItemController?
    private var settingsWindow: SettingsWindowController?
    private var selfTest: SelfTest?
    private var warnedHotKeyConflict = false
    private var capturing = false
    private var pendingURLs: [URL] = []
    let isSelfTest = CommandLine.arguments.contains("--selftest")

    func applicationDidFinishLaunching(_ notification: Notification) {
        if isSelfTest {
            let d = UserDefaults(suiteName: "local.companion.chatgpt.selftest")!
            d.removePersistentDomain(forName: "local.companion.chatgpt.selftest")
            Settings.shared = Settings(defaults: d)
        }
        settings = Settings.shared
        MainMenu.install(target: self)
        // The self-test uses a throw-away website data store so it never touches your sign-in.
        panel = isSelfTest ? PanelController(settings: settings, web: WebController(settings: settings, dataStore: .nonPersistent()))
                           : PanelController(settings: settings)
        panel.openSettings = { [weak self] in self?.openSettings(nil) }
        panel.buildMoreMenu = { [weak self] in self?.buildMoreMenu() ?? NSMenu() }

        NotificationCenter.default.addObserver(self, selector: #selector(settingsChanged(_:)), name: .companionSettingsChanged, object: nil)
        HotKeyCenter.shared.onStatusChange = { [weak self] in self?.settingsWindow?.model.refreshHotKeyStatus() }

        if isSelfTest {
            let args = CommandLine.arguments
            let i = args.firstIndex(of: "--selftest")!
            let out = i + 1 < args.count ? args[i + 1] : NSTemporaryDirectory() + "companion-selftest.json"
            selfTest = SelfTest(app: self, reportPath: out)
            selfTest?.run()
            return
        }

        panel.web.loadInitial(restore: settings.restoreLastConversation)
        registerHotKeys()
        updateStatusItem()

        let first = !settings.hasLaunchedBefore
        settings.hasLaunchedBefore = true
        if first || CommandLine.arguments.contains("--show") {
            // First launch: show the window so you can sign in to ChatGPT.
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { self.panel.show() }
        }
        // URLs that arrived before launch finished (e.g. a script opened chatgpt-companion://toggle).
        if !pendingURLs.isEmpty { let u = pendingURLs; pendingURLs = []; application(NSApp, open: u) }
    }

    // Launching the app again (Finder, Spotlight, Dock) shows the window.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        panel.show()
        return false
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }

    // chatgpt-companion://toggle | show | hide | new | screenshot | dictate | settings
    func application(_ application: NSApplication, open urls: [URL]) {
        guard panel != nil else { pendingURLs += urls; return }
        for u in urls where u.scheme == "chatgpt-companion" {
            switch (u.host ?? u.path).lowercased() {
            case "toggle": panel.toggle()
            case "show": panel.show()
            case "hide": panel.hide()
            case "new", "newchat": panel.newChat()
            case "screenshot": screenshotToChat()
            case "dictate": dictate()
            case "settings": openSettings(nil)
            default: break
            }
        }
    }

    // MARK: Hotkeys

    func registerHotKeys() {
        for action in HotKeyAction.allCases {
            HotKeyCenter.shared.register(id: action.rawValue, shortcut: settings.shortcut(for: action)) { [weak self] in
                self?.perform(action)
            }
        }
        let st = HotKeyCenter.shared.status[HotKeyAction.toggle.rawValue] ?? noErr
        if st != noErr && !warnedHotKeyConflict && !isSelfTest && !settings.defaults.bool(forKey: "hotKeyWarningSuppressed") {
            warnedHotKeyConflict = true
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.showHotKeyConflict(st) }
        }
        statusItem?.rebuildMenu()
    }

    func perform(_ action: HotKeyAction) {
        switch action {
        case .toggle: panel.toggle()
        case .screenshot: screenshotToChat()
        case .dictation: dictate()
        case .newChat: panel.newChat()
        }
    }

    private func showHotKeyConflict(_ st: OSStatus) {
        let sc = settings.shortcut(for: .toggle)?.displayString ?? "the shortcut"
        let a = NSAlert()
        a.messageText = "\(sc) is already used by another app"
        a.informativeText = """
        macOS reports: \(HotKeyCenter.describe(st)).

        The ChatGPT app also uses \(sc). To use it here, quit ChatGPT or change its shortcut \
        (ChatGPT ▸ Settings ▸ keyboard shortcut / Chat bar), then click Try Again. \
        Or choose a different shortcut for ChatGPT Companion.
        """
        a.addButton(withTitle: "Try Again")
        a.addButton(withTitle: "Choose Shortcut…")
        a.addButton(withTitle: "Later")
        a.showsSuppressionButton = true
        a.suppressionButton?.title = "Don’t warn me again at launch"
        activateApp()
        let response = a.runModal()
        if a.suppressionButton?.state == .on { settings.defaults.set(true, forKey: "hotKeyWarningSuppressed") }
        switch response {
        case .alertFirstButtonReturn:
            warnedHotKeyConflict = false
            registerHotKeys()
            if HotKeyCenter.shared.status[HotKeyAction.toggle.rawValue] == noErr { panel.show() }
        case .alertSecondButtonReturn: openSettings(nil)
        default: break
        }
    }

    // MARK: Settings changes

    @objc private func settingsChanged(_ n: Notification) {
        let key = n.userInfo?["key"] as? String ?? ""
        switch key {
        case "shortcuts": registerHotKeys()
        case "showMenuBarIcon": updateStatusItem()
        case "pageZoom": break
        case "compactMode", "width", "height", "compactHeight":
            panel.applySizeFromSettings()
            panel.applyWindowSettings()
            statusItem?.rebuildMenu()
        default:
            panel.applyWindowSettings()
            statusItem?.rebuildMenu()
        }
    }

    func updateStatusItem() {
        if settings.showMenuBarIcon {
            if statusItem == nil { statusItem = StatusItemController(app: self) }
        } else {
            statusItem?.remove()
            statusItem = nil
        }
    }

    // MARK: Screenshot → chat

    /// Interactive region screenshot (Space toggles window capture, Esc cancels) attached to
    /// the composer. Uses Apple's built-in `screencapture`; macOS asks once for
    /// Screen Recording permission.
    @objc func screenshotToChat() {
        guard !capturing else { return }
        capturing = true
        let wasShown = panel.isShown
        if wasShown && settings.hideWhileCapturing { panel.hide() }
        let url = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("companion-shot-\(UUID().uuidString).png")
        let delay = wasShown && settings.hideWhileCapturing ? 0.2 : 0.0
        DispatchQueue.main.asyncAfter(deadline: .now() + delay) {
            let p = Process()
            p.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
            p.arguments = ["-i", "-x", "-t", "png", url.path]
            p.terminationHandler = { _ in
                DispatchQueue.main.async {
                    self.capturing = false
                    guard let data = try? Data(contentsOf: url), !data.isEmpty else {
                        if wasShown { self.panel.show() }
                        return
                    }
                    try? FileManager.default.removeItem(at: url)
                    self.panel.show()
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) { self.panel.web.attachImage(pngData: data) }
                }
            }
            do { try p.run() } catch { self.capturing = false }
        }
    }

    // MARK: Dictation

    @objc func dictate() {
        panel.show()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) {
            let system = {
                activateApp()
                self.panel.web.focusComposer()
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) {
                    NSApp.sendAction(Selector(("startDictation:")), to: nil, from: nil)
                }
            }
            if self.settings.dictationMethod == .chatgpt {
                self.panel.web.clickDictate { ok in if !ok { system() } }
            } else {
                system()
            }
        }
    }

    // MARK: Menu actions (also used by the Edit/View menus and the status item)

    @objc func openSettings(_ sender: Any?) {
        if settingsWindow == nil { settingsWindow = SettingsWindowController(app: self) }
        settingsWindow?.show()
    }

    @objc func togglePanel(_ sender: Any?) { panel.toggle() }
    @objc func showPanel(_ sender: Any?) { panel.show() }
    @objc func hidePanel(_ sender: Any?) { panel.hide() }
    /// ⌘W: hide the companion window, or close whichever other window (Settings, sign-in) is in front.
    @objc func closeKeyWindow(_ sender: Any?) {
        if let w = NSApp.keyWindow, w !== panel.panel { w.performClose(sender) } else { panel.hide() }
    }
    @objc func newChat(_ sender: Any?) { panel.newChat() }
    @objc func reloadPage(_ sender: Any?) { panel.web.reload() }
    @objc func goBack(_ sender: Any?) { panel.web.view.goBack() }
    @objc func goForward(_ sender: Any?) { panel.web.view.goForward() }
    @objc func zoomInPage(_ sender: Any?) { panel.web.setZoom(settings.pageZoom + 0.1) }
    @objc func zoomOutPage(_ sender: Any?) { panel.web.setZoom(settings.pageZoom - 0.1) }
    @objc func actualSizePage(_ sender: Any?) { panel.web.setZoom(1.0) }
    @objc func toggleAlwaysOnTop(_ sender: Any?) { settings.alwaysOnTop.toggle() }
    @objc func toggleCompact(_ sender: Any?) { panel.toggleCompact() }
    @objc func openInBrowser(_ sender: Any?) { NSWorkspace.shared.open(panel.web.view.url ?? WebController.home) }
    @objc func setOpacity(_ sender: NSMenuItem) { settings.opacity = Double(sender.tag) / 100 }
    @objc func quit(_ sender: Any?) { NSApp.terminate(nil) }

    func validateMenuItem(_ item: NSMenuItem) -> Bool {
        switch item.action {
        case #selector(toggleAlwaysOnTop(_:)): item.state = settings.alwaysOnTop ? .on : .off
        case #selector(toggleCompact(_:)): item.state = settings.compactMode ? .on : .off
        case #selector(setOpacity(_:)): item.state = Int((settings.opacity * 100).rounded()) == item.tag ? .on : .off
        case #selector(goBack(_:)): return panel.web.view.canGoBack
        case #selector(goForward(_:)): return panel.web.view.canGoForward
        default: break
        }
        return true
    }

    func buildMoreMenu() -> NSMenu {
        let m = NSMenu()
        func add(_ title: String, _ sel: Selector, _ key: String = "", _ mods: NSEvent.ModifierFlags = .command) {
            let it = NSMenuItem(title: title, action: sel, keyEquivalent: key)
            it.keyEquivalentModifierMask = mods
            it.target = self
            m.addItem(it)
        }
        add("New Chat", #selector(newChat(_:)), "n")
        add("Screenshot to Chat", #selector(screenshotToChat))
        add("Dictate", #selector(dictate))
        m.addItem(.separator())
        add("Back", #selector(goBack(_:)), "[")
        add("Forward", #selector(goForward(_:)), "]")
        add("Reload", #selector(reloadPage(_:)), "r")
        add("Open in Browser", #selector(openInBrowser(_:)))
        m.addItem(.separator())
        add("Keep on Top", #selector(toggleAlwaysOnTop(_:)))
        add("Compact Mode", #selector(toggleCompact(_:)))
        let op = NSMenuItem(title: "Opacity", action: nil, keyEquivalent: "")
        let sub = NSMenu()
        for v in [100, 90, 80, 70, 60, 50] {
            let it = NSMenuItem(title: "\(v)%", action: #selector(setOpacity(_:)), keyEquivalent: "")
            it.tag = v; it.target = self; sub.addItem(it)
        }
        op.submenu = sub
        m.addItem(op)
        let zoom = NSMenuItem(title: "Text Size", action: nil, keyEquivalent: "")
        let zsub = NSMenu()
        for (t, s, k) in [("Bigger", #selector(zoomInPage(_:)), "="), ("Smaller", #selector(zoomOutPage(_:)), "-"), ("Actual Size", #selector(actualSizePage(_:)), "0")] {
            let it = NSMenuItem(title: t, action: s, keyEquivalent: k); it.target = self; zsub.addItem(it)
        }
        zoom.submenu = zsub
        m.addItem(zoom)
        m.addItem(.separator())
        add("Settings…", #selector(openSettings(_:)), ",")
        add("Quit ChatGPT Companion", #selector(quit(_:)))
        return m
    }

    // MARK: Launch at login

    var launchAtLoginEnabled: Bool { SMAppService.mainApp.status == .enabled }

    /// Returns an error message, or nil on success.
    func setLaunchAtLogin(_ on: Bool) -> String? {
        do {
            if on { try SMAppService.mainApp.register() } else { try SMAppService.mainApp.unregister() }
        } catch {
            if SMAppService.mainApp.status == .requiresApproval {
                SMAppService.openSystemSettingsLoginItems()
                return "Approve ChatGPT Companion in System Settings ▸ General ▸ Login Items."
            }
            return error.localizedDescription
        }
        if on && SMAppService.mainApp.status == .requiresApproval {
            SMAppService.openSystemSettingsLoginItems()
            return "Approve ChatGPT Companion in System Settings ▸ General ▸ Login Items."
        }
        return nil
    }
}

/// The (invisible) main menu. It exists so that standard editing shortcuts (⌘C, ⌘V, ⌘X,
/// ⌘A, ⌘Z) and the app's own shortcuts work inside the web view.
enum MainMenu {
    static func install(target: AppDelegate) {
        let main = NSMenu()

        let appItem = NSMenuItem(); main.addItem(appItem)
        let appMenu = NSMenu()
        appMenu.addItem(item("Settings…", #selector(AppDelegate.openSettings(_:)), ",", target: target))
        appMenu.addItem(.separator())
        appMenu.addItem(item("Quit ChatGPT Companion", #selector(AppDelegate.quit(_:)), "", target: target))
        appItem.submenu = appMenu

        let editItem = NSMenuItem(); main.addItem(editItem)
        let edit = NSMenu(title: "Edit")
        edit.addItem(item("Undo", Selector(("undo:")), "z"))
        let redo = item("Redo", Selector(("redo:")), "z"); redo.keyEquivalentModifierMask = [.command, .shift]; edit.addItem(redo)
        edit.addItem(.separator())
        edit.addItem(item("Cut", #selector(NSText.cut(_:)), "x"))
        edit.addItem(item("Copy", #selector(NSText.copy(_:)), "c"))
        edit.addItem(item("Paste", #selector(NSText.paste(_:)), "v"))
        let pastePlain = item("Paste and Match Style", #selector(NSTextView.pasteAsPlainText(_:)), "v")
        pastePlain.keyEquivalentModifierMask = [.command, .option, .shift]; edit.addItem(pastePlain)
        edit.addItem(item("Select All", #selector(NSText.selectAll(_:)), "a"))
        editItem.submenu = edit

        let viewItem = NSMenuItem(); main.addItem(viewItem)
        let view = NSMenu(title: "View")
        view.addItem(item("New Chat", #selector(AppDelegate.newChat(_:)), "n", target: target))
        view.addItem(item("Reload", #selector(AppDelegate.reloadPage(_:)), "r", target: target))
        view.addItem(item("Back", #selector(AppDelegate.goBack(_:)), "[", target: target))
        view.addItem(item("Forward", #selector(AppDelegate.goForward(_:)), "]", target: target))
        view.addItem(item("Bigger", #selector(AppDelegate.zoomInPage(_:)), "=", target: target))
        view.addItem(item("Bigger", #selector(AppDelegate.zoomInPage(_:)), "+", target: target))
        view.addItem(item("Smaller", #selector(AppDelegate.zoomOutPage(_:)), "-", target: target))
        view.addItem(item("Actual Size", #selector(AppDelegate.actualSizePage(_:)), "0", target: target))
        view.addItem(item("Close Window", #selector(AppDelegate.closeKeyWindow(_:)), "w", target: target))
        viewItem.submenu = view

        NSApp.mainMenu = main
    }

    private static func item(_ title: String, _ sel: Selector, _ key: String, target: AnyObject? = nil) -> NSMenuItem {
        let it = NSMenuItem(title: title, action: sel, keyEquivalent: key)
        it.target = target
        return it
    }
}
