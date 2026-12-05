import AppKit

/// Optional menu bar icon. Click: show/hide the window. Right-click (or ⌃-click): menu.
final class StatusItemController: NSObject {
    private let item: NSStatusItem
    private weak var app: AppDelegate?
    private var menu = NSMenu()

    init(app: AppDelegate) {
        self.app = app
        item = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        super.init()
        if let b = item.button {
            let img = NSImage(systemSymbolName: "bubble.left.and.bubble.right", accessibilityDescription: "ChatGPT Companion")
            img?.isTemplate = true
            b.image = img
            b.toolTip = "ChatGPT Companion"
            b.target = self
            b.action = #selector(clicked(_:))
            b.sendAction(on: [.leftMouseUp, .rightMouseUp])
        }
        rebuildMenu()
    }

    func remove() { NSStatusBar.system.removeStatusItem(item) }

    func rebuildMenu() {
        guard let app else { return }
        let m = NSMenu()
        let toggle = NSMenuItem(title: "Show / Hide Window", action: #selector(AppDelegate.togglePanel(_:)), keyEquivalent: "")
        toggle.target = app
        if let sc = app.settings.shortcut(for: .toggle) { toggle.title += "    \(sc.displayString)" }
        m.addItem(toggle)
        for (title, sel, action) in [("New Chat", #selector(AppDelegate.newChat(_:)), HotKeyAction.newChat),
                                     ("Screenshot to Chat", #selector(AppDelegate.screenshotToChat), .screenshot),
                                     ("Dictate", #selector(AppDelegate.dictate), .dictation)] {
            let it = NSMenuItem(title: title, action: sel, keyEquivalent: "")
            if let sc = app.settings.shortcut(for: action) { it.title += "    \(sc.displayString)" }
            it.target = app
            m.addItem(it)
        }
        m.addItem(.separator())
        for (title, sel) in [("Keep on Top", #selector(AppDelegate.toggleAlwaysOnTop(_:))),
                             ("Compact Mode", #selector(AppDelegate.toggleCompact(_:)))] {
            let it = NSMenuItem(title: title, action: sel, keyEquivalent: ""); it.target = app; m.addItem(it)
        }
        m.addItem(.separator())
        let s = NSMenuItem(title: "Settings…", action: #selector(AppDelegate.openSettings(_:)), keyEquivalent: ","); s.target = app
        m.addItem(s)
        let q = NSMenuItem(title: "Quit ChatGPT Companion", action: #selector(AppDelegate.quit(_:)), keyEquivalent: ""); q.target = app
        m.addItem(q)
        menu = m
    }

    @objc private func clicked(_ sender: NSStatusBarButton) {
        let e = NSApp.currentEvent
        if e?.type == .rightMouseUp || e?.modifierFlags.contains(.control) == true {
            rebuildMenu()
            item.menu = menu
            item.button?.performClick(nil)
            item.menu = nil
        } else {
            app?.panel.toggle()
        }
    }
}
