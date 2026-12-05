import AppKit
import QuartzCore

/// The floating window.
///
/// Key design choices (see docs/ARCHITECTURE.md):
/// * `NSPanel` + `.nonactivatingPanel`: the panel takes keyboard focus *without* activating
///   this app, so the app you were using stays frontmost, no Space switch happens, and when
///   the panel hides, focus naturally returns to where you were.
/// * level `.floating` + `hidesOnDeactivate = false`: it stays above other apps' windows even
///   when you click into them.
/// * `.canJoinAllSpaces`/`.moveToActiveSpace` + `.fullScreenAuxiliary`: it appears on whatever
///   Space you are on, including over full-screen apps.
final class CompanionPanel: NSPanel {
    var onCancel: (() -> Void)?
    var onKeyEquivalent: ((NSEvent) -> Bool)?

    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { true }

    override func cancelOperation(_ sender: Any?) { onCancel?() }

    override func performKeyEquivalent(with event: NSEvent) -> Bool {
        if onKeyEquivalent?(event) == true { return true }
        if super.performKeyEquivalent(with: event) { return true }
        // Accessory apps are often inactive while the panel is key; make sure the Edit menu's
        // ⌘C/⌘V/⌘X/⌘A/⌘Z still work.
        if let menu = NSApp.mainMenu, menu.performKeyEquivalent(with: event) { return true }
        return false
    }

    // Double-clicking the (invisible) title bar must not zoom the window to full screen size.
    override func zoom(_ sender: Any?) {}
    override func performZoom(_ sender: Any?) {}
}

final class PanelController: NSObject, NSWindowDelegate {
    static let headerHeight: CGFloat = 34
    static let minWidth: CGFloat = 320
    static let minHeight: CGFloat = 120

    let settings: Settings
    let panel: CompanionPanel
    let web: WebController
    let header: HeaderBar
    private let background = NSVisualEffectView()

    private(set) var isShown = false
    private var generation = 0
    private var previousApp: NSRunningApplication?
    private var temporarilyExpanded = false
    private var programmaticResize = false
    private var saveWork: DispatchWorkItem?
    private var lastHiddenAt: Date?
    private var unfocusWork: DispatchWorkItem?
    private var shownTarget: NSRect?
    private var shownAt = Date.distantPast

    /// Set by the app delegate.
    var openSettings: (() -> Void)?
    var buildMoreMenu: (() -> NSMenu)?

    init(settings: Settings, web: WebController? = nil) {
        self.settings = settings
        self.web = web ?? WebController(settings: settings)
        let frame = NSRect(x: 0, y: 0, width: settings.width, height: settings.height)
        panel = CompanionPanel(contentRect: frame,
                               styleMask: [.titled, .closable, .resizable, .fullSizeContentView, .nonactivatingPanel],
                               backing: .buffered, defer: false)
        header = HeaderBar(frame: NSRect(x: 0, y: 0, width: frame.width, height: PanelController.headerHeight))
        super.init()
        configurePanel()
        layout()
        wire()
        applyWindowSettings()
    }

    // MARK: Setup

    private func configurePanel() {
        panel.title = "ChatGPT"
        panel.titleVisibility = .hidden
        panel.titlebarAppearsTransparent = true
        for b in [NSWindow.ButtonType.closeButton, .miniaturizeButton, .zoomButton] { panel.standardWindowButton(b)?.isHidden = true }
        panel.isMovableByWindowBackground = true
        panel.hidesOnDeactivate = false
        panel.isReleasedWhenClosed = false
        panel.becomesKeyOnlyIfNeeded = false
        panel.worksWhenModal = true
        panel.animationBehavior = .none
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = true
        panel.minSize = NSSize(width: PanelController.minWidth, height: PanelController.minHeight)
        panel.delegate = self
        panel.setAccessibilityLabel("ChatGPT Companion")
    }

    private func layout() {
        background.material = .popover
        background.blendingMode = .behindWindow
        background.state = .active           // stay vibrant even though the app is usually inactive
        panel.contentView = background

        header.translatesAutoresizingMaskIntoConstraints = false
        web.view.translatesAutoresizingMaskIntoConstraints = false
        background.addSubview(web.view)
        background.addSubview(header)
        NSLayoutConstraint.activate([
            header.topAnchor.constraint(equalTo: background.topAnchor),
            header.leadingAnchor.constraint(equalTo: background.leadingAnchor),
            header.trailingAnchor.constraint(equalTo: background.trailingAnchor),
            header.heightAnchor.constraint(equalToConstant: PanelController.headerHeight),
            web.view.topAnchor.constraint(equalTo: header.bottomAnchor),
            web.view.leadingAnchor.constraint(equalTo: background.leadingAnchor),
            web.view.trailingAnchor.constraint(equalTo: background.trailingAnchor),
            web.view.bottomAnchor.constraint(equalTo: background.bottomAnchor),
        ])
    }

    private func wire() {
        panel.onCancel = { [weak self] in
            guard let self else { return }
            // When the page script is active it decides (so Escape can still close ChatGPT's menus).
            if !self.web.bridgeReady && self.settings.escapeHides { self.hide() }
        }
        web.onEscape = { [weak self] in if self?.settings.escapeHides == true { self?.hide() } }
        web.onAssistantActivity = { [weak self] in self?.assistantActivity() }
        web.onTitleChange = { [weak self] t in self?.header.setTitle(t) }
        web.willPresentModal = { activateApp() }
        web.onBridgeReady = { [weak self] in
            guard let self, self.isShown, self.panel.isKeyWindow else { return }
            self.web.focusComposer()
        }

        header.onNewChat = { [weak self] in self?.newChat() }
        header.onHistory = { [weak self] sender in self?.showHistoryMenu(from: sender) }
        header.onPin = { [weak self] in self?.settings.alwaysOnTop.toggle() }
        header.onCompact = { [weak self] in self?.toggleCompact() }
        header.onMore = { [weak self] sender in
            guard let self, let menu = self.buildMoreMenu?() else { return }
            menu.popUp(positioning: nil, at: NSPoint(x: 0, y: sender.bounds.height + 4), in: sender)
        }

        NotificationCenter.default.addObserver(self, selector: #selector(screensChanged),
                                               name: NSApplication.didChangeScreenParametersNotification, object: nil)
    }

    /// Applies level/Spaces/opacity/compact state from settings. Safe to call any time.
    func applyWindowSettings() {
        panel.level = settings.alwaysOnTop ? .floating : .normal
        panel.isFloatingPanel = settings.alwaysOnTop
        var behavior: NSWindow.CollectionBehavior = [.fullScreenAuxiliary, .ignoresCycle]
        behavior.insert(settings.allSpaces ? .canJoinAllSpaces : .moveToActiveSpace)
        panel.collectionBehavior = behavior
        if isShown { panel.alphaValue = CGFloat(settings.opacity) }
        header.setPinned(settings.alwaysOnTop)
        header.setCompact(settings.compactMode)
    }

    // MARK: Show / hide

    var isKey: Bool { panel.isKeyWindow }

    func toggle() {
        if isShown && panel.isVisible {
            if settings.shortcutFocusesFirst && !panel.isKeyWindow { focus() } else { hide() }
        } else {
            show()
        }
    }

    func focus() {
        panel.makeKeyAndOrderFront(nil)
        web.focusComposer()
    }

    func show(focus: Bool = true) {
        // A hidden app cannot show windows; un-hide without activating (keeps the previous app frontmost).
        if NSApp.isHidden { NSApp.unhideWithoutActivation() }
        if isShown && panel.isVisible {
            if focus { self.focus() }
            return
        }
        generation += 1
        let front = NSWorkspace.shared.frontmostApplication
        previousApp = (front?.processIdentifier == ProcessInfo.processInfo.processIdentifier) ? previousApp : front

        // "Start a new chat after N minutes" (the original companion window's reset setting).
        if settings.newChatAfterMinutes > 0, let t = lastHiddenAt,
           Date().timeIntervalSince(t) > Double(settings.newChatAfterMinutes) * 60 {
            web.newChat()
        }
        if web.lastLoadFailed || web.view.url?.scheme == "about" { web.reload() }
        temporarilyExpanded = false
        applyWindowSettings()

        let target = targetFrame()
        shownTarget = target
        shownAt = Date()
        let animate = settings.animations && !NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
        programmaticResize = true
        panel.setFrame(animate ? target.offsetBy(dx: 0, dy: -10) : target, display: false)
        programmaticResize = false
        panel.alphaValue = 0
        isShown = true
        panel.orderFrontRegardless()
        if focus { panel.makeKeyAndOrderFront(nil) }

        let opacity = CGFloat(settings.opacity)
        NSAnimationContext.runAnimationGroup { ctx in
            ctx.duration = animate ? 0.16 : 0.06
            ctx.timingFunction = CAMediaTimingFunction(name: .easeOut)
            panel.animator().alphaValue = opacity
            if animate { panel.animator().setFrame(target, display: true) }
        }
        if focus { web.focusComposer() }
    }

    func hide() {
        guard isShown else { return }
        isShown = false
        generation += 1
        let gen = generation
        saveFrameNow()
        lastHiddenAt = Date()
        let animate = settings.animations && !NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
        NSAnimationContext.runAnimationGroup({ ctx in
            ctx.duration = animate ? 0.12 : 0.0
            ctx.timingFunction = CAMediaTimingFunction(name: .easeIn)
            panel.animator().alphaValue = 0
        }, completionHandler: { [weak self] in
            guard let self, self.generation == gen, !self.isShown else { return }
            self.panel.orderOut(nil)
            self.panel.alphaValue = CGFloat(self.settings.opacity)
            self.restorePreviousApp()
        })
    }

    /// If this app became active (settings window, file picker…), hand focus back to the app
    /// you were using. Normally the panel never activates the app, so this is a no-op.
    private func restorePreviousApp() {
        guard NSApp.isActive else { return }
        let otherVisible = NSApp.windows.contains { $0 !== panel && $0.isVisible && $0.level.rawValue >= 0 && !($0 is NSPanel) && $0.className != "NSStatusBarWindow" }
        if otherVisible { return }
        if let p = previousApp, !p.isTerminated {
            p.activate(options: [])
        } else {
            // Never NSApp.hide(): a hidden accessory app could not show the panel again.
            NSApp.deactivate()
        }
    }

    // MARK: Actions

    func newChat() {
        if !isShown { show() }
        web.newChat { [weak self] in
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { self?.web.focusComposer() }
        }
    }

    func toggleCompact() {
        temporarilyExpanded = false
        settings.compactMode.toggle()   // the settings observer calls applySizeFromSettings()
    }

    /// Re-applies width / height / compact mode from settings to a visible window.
    func applySizeFromSettings() {
        header.setCompact(settings.compactMode)
        guard isShown else { return }
        let wantH = CGFloat(isCompactNow ? settings.compactHeight : settings.height)
        let wantW = CGFloat(max(settings.width, Double(PanelController.minWidth)))
        let f = panel.frame
        guard abs(f.height - wantH) > 1 || abs(f.width - wantW) > 1 else { return }
        if abs(f.width - wantW) > 1 {
            var nf = f; nf.size.width = wantW
            programmaticResize = true; panel.setFrame(nf, display: true); programmaticResize = false
        }
        resize(toHeight: Double(wantH), animate: true)
    }

    private func assistantActivity() {
        guard settings.compactMode, settings.autoExpand, !temporarilyExpanded, isShown else { return }
        temporarilyExpanded = true
        resize(toHeight: settings.height, animate: true)
    }

    private var isCompactNow: Bool { settings.compactMode && !temporarilyExpanded }

    /// Resizes keeping the top edge fixed, constrained to the current screen.
    func resize(toHeight h: Double, animate: Bool) {
        let vf = (panel.screen ?? NSScreen.main)?.visibleFrame ?? panel.frame
        var f = panel.frame
        let newH = min(max(CGFloat(h), PanelController.minHeight), vf.height)
        let top = f.maxY
        f.size.height = newH
        f.origin.y = top - newH
        if f.minY < vf.minY { f.origin.y = vf.minY }
        if f.maxY > vf.maxY { f.origin.y = vf.maxY - newH }
        programmaticResize = true
        panel.setFrame(f, display: true, animate: animate && settings.animations && panel.isVisible)
        programmaticResize = false
    }

    private func showHistoryMenu(from sender: NSView) {
        let menu = NSMenu()
        let all = NSMenuItem(title: "Show All Chats (ChatGPT sidebar)", action: #selector(menuToggleSidebar), keyEquivalent: "")
        all.target = self
        menu.addItem(all)
        let recents = settings.recents
        if !recents.isEmpty {
            menu.addItem(.separator())
            let h = NSMenuItem(title: "Recent", action: nil, keyEquivalent: ""); h.isEnabled = false
            menu.addItem(h)
            for r in recents {
                let title = r["title"] ?? "Chat"
                let it = NSMenuItem(title: title.count > 60 ? String(title.prefix(57)) + "…" : title,
                                    action: #selector(menuOpenRecent(_:)), keyEquivalent: "")
                it.target = self
                it.representedObject = r["url"]
                menu.addItem(it)
            }
        }
        menu.popUp(positioning: nil, at: NSPoint(x: 0, y: sender.bounds.height + 4), in: sender)
    }

    @objc private func menuToggleSidebar() {
        // Opening the sidebar needs room: leave compact mode temporarily.
        if isCompactNow { temporarilyExpanded = true; resize(toHeight: settings.height, animate: true) }
        web.toggleSidebar { [weak self] ok in
            guard let self, !ok else { return }
            // Fallback: ChatGPT's own ⌘⇧S "toggle sidebar" shortcut, sent as a real key event.
            self.sendKey(keyCode: 1, chars: "s", flags: [.command, .shift])
        }
    }

    @objc private func menuOpenRecent(_ item: NSMenuItem) {
        guard let s = item.representedObject as? String, let u = URL(string: s) else { return }
        web.view.load(URLRequest(url: u))
        web.focusComposer()
    }

    func sendKey(keyCode: UInt16, chars: String, flags: NSEvent.ModifierFlags) {
        for type in [NSEvent.EventType.keyDown, .keyUp] {
            if let e = NSEvent.keyEvent(with: type, location: .zero, modifierFlags: flags,
                                        timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: panel.windowNumber,
                                        context: nil, characters: chars, charactersIgnoringModifiers: chars,
                                        isARepeat: false, keyCode: keyCode) {
                NSApp.sendEvent(e)
            }
        }
    }

    // MARK: Placement (multi-monitor aware)

    static func displayUUID(_ screen: NSScreen) -> String {
        guard let n = screen.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? NSNumber else { return "" }
        let id = CGDirectDisplayID(n.uint32Value)
        guard let uuid = CGDisplayCreateUUIDFromDisplayID(id)?.takeRetainedValue() else { return "\(id)" }
        return (CFUUIDCreateString(nil, uuid) as String?) ?? "\(id)"
    }

    private func screenWithMouse() -> NSScreen? {
        let p = NSEvent.mouseLocation
        // insetBy(dy: -1) so the very top pixel row (menu bar edge) counts as on that screen.
        return NSScreen.screens.first { $0.frame.insetBy(dx: 0, dy: -1).contains(p) }
    }

    func targetFrame() -> NSRect {
        let saved = settings.placement
        let savedScreen = NSScreen.screens.first { PanelController.displayUUID($0) == (saved?["screen"] as? String) }
        guard let screen = (settings.openOnMouseScreen ? screenWithMouse() : savedScreen) ?? savedScreen ?? NSScreen.main ?? NSScreen.screens.first else {
            return panel.frame
        }
        let vf = screen.visibleFrame
        let w = min(max(CGFloat(settings.width), PanelController.minWidth), vf.width)
        let h = min(max(CGFloat(isCompactNow ? settings.compactHeight : settings.height), PanelController.minHeight), vf.height)
        var x = vf.midX - w / 2
        var top = vf.maxY - vf.height * 0.12
        switch settings.positionPreset {
        case .remember:
            if let saved, let sx = saved["x"] as? Double, let st = saved["top"] as? Double {
                if savedScreen === screen {
                    x = CGFloat(sx); top = CGFloat(st)
                } else if let rx = saved["rx"] as? Double, let rt = saved["rtop"] as? Double {
                    x = vf.minX + CGFloat(rx) * max(0, vf.width - w)
                    top = vf.maxY - CGFloat(rt) * max(0, vf.height - h)
                }
            }
        case .topCenter: break
        case .center: top = vf.midY + h / 2
        case .topRight: x = vf.maxX - w - 16; top = vf.maxY - 16
        case .bottomRight: x = vf.maxX - w - 16; top = vf.minY + h + 16
        }
        var r = NSRect(x: x, y: top - h, width: w, height: h)
        r.origin.x = min(max(r.minX, vf.minX), vf.maxX - w)
        r.origin.y = min(max(r.minY, vf.minY), vf.maxY - h)
        return r.integral
    }

    private func saveFrameNow() {
        saveWork?.cancel()
        guard let screen = panel.screen ?? NSScreen.main ?? NSScreen.screens.first else { return }
        // While the opening animation is still running, panel.frame is not the real position.
        let f = (Date().timeIntervalSince(shownAt) < 0.3 ? shownTarget : nil) ?? panel.frame
        let vf = screen.visibleFrame
        settings.placement = [
            "screen": PanelController.displayUUID(screen),
            "x": Double(f.minX), "top": Double(f.maxY),
            "rx": vf.width > f.width ? Double((f.minX - vf.minX) / (vf.width - f.width)) : 0,
            "rtop": vf.height > f.height ? Double((vf.maxY - f.maxY) / (vf.height - f.height)) : 0,
        ]
    }

    private func scheduleSave() {
        saveWork?.cancel()
        let w = DispatchWorkItem { [weak self] in self?.saveFrameNow() }
        saveWork = w
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.4, execute: w)
    }

    @objc private func screensChanged() {
        guard isShown else { return }
        let f = panel.frame
        if !NSScreen.screens.isEmpty, !NSScreen.screens.contains(where: { $0.visibleFrame.intersects(f) }) {
            panel.setFrame(targetFrame(), display: true)
        }
    }

    // MARK: NSWindowDelegate

    func windowDidMove(_ notification: Notification) {
        if isShown && !programmaticResize && Date().timeIntervalSince(shownAt) > 0.3 { shownTarget = nil; scheduleSave() }
    }

    func windowDidEndLiveResize(_ notification: Notification) {
        shownTarget = nil
        let f = panel.frame
        settings.width = Double(f.width)
        if isCompactNow { settings.compactHeight = Double(f.height) } else { settings.height = Double(f.height) }
        scheduleSave()
    }

    func windowShouldClose(_ sender: NSWindow) -> Bool {
        hide()
        return false
    }

    func windowDidResignKey(_ notification: Notification) {
        guard settings.hideWhenUnfocused, !settings.alwaysOnTop, isShown else { return }
        unfocusWork?.cancel()
        let w = DispatchWorkItem { [weak self] in
            guard let self, self.isShown, !self.panel.isKeyWindow, self.panel.attachedSheet == nil else { return }
            // Only hide when focus went to another app (not to our own settings/popup windows).
            if NSApp.keyWindow == nil { self.hide() }
        }
        unfocusWork = w
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.2, execute: w)
    }

    func windowDidBecomeKey(_ notification: Notification) { unfocusWork?.cancel() }
}

func activateApp() {
    if #available(macOS 14.0, *) { NSApp.activate() } else { NSApp.activate(ignoringOtherApps: true) }
}
