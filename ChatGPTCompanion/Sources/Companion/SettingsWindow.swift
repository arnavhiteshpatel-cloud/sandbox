import AppKit
import SwiftUI
import WebKit
import Carbon.HIToolbox

final class SettingsModel: ObservableObject {
    @Published var hotKeyStatus: [HotKeyAction: String] = [:]
    @Published var launchAtLogin = false
    @Published var loginMessage: String?
    weak var app: AppDelegate?

    func refreshHotKeyStatus() {
        var r: [HotKeyAction: String] = [:]
        for a in HotKeyAction.allCases {
            let st = HotKeyCenter.shared.status[a.rawValue] ?? noErr
            if st != noErr { r[a] = HotKeyCenter.describe(st) }
        }
        hotKeyStatus = r
    }
}

final class SettingsWindowController: NSObject, NSWindowDelegate {
    let model = SettingsModel()
    private let window: NSWindow
    private weak var app: AppDelegate?

    init(app: AppDelegate) {
        self.app = app
        model.app = app
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 520, height: 560),
                          styleMask: [.titled, .closable], backing: .buffered, defer: false)
        super.init()
        window.title = "ChatGPT Companion Settings"
        window.isReleasedWhenClosed = false
        window.level = .floating
        window.collectionBehavior = [.moveToActiveSpace, .fullScreenAuxiliary]
        window.delegate = self
        window.contentView = NSHostingView(rootView: SettingsView(settings: app.settings, model: model))
        window.center()
    }

    func show() {
        model.refreshHotKeyStatus()
        model.launchAtLogin = app?.launchAtLoginEnabled ?? false
        activateApp()
        window.makeKeyAndOrderFront(nil)
    }

    func windowWillClose(_ notification: Notification) {
        HotKeyCenter.shared.resume()
    }
}

struct SettingsView: View {
    @ObservedObject var settings: Settings
    @ObservedObject var model: SettingsModel

    var body: some View {
        TabView {
            general.tabItem { Label("General", systemImage: "gearshape") }
            window.tabItem { Label("Window", systemImage: "macwindow") }
            shortcuts.tabItem { Label("Shortcuts", systemImage: "keyboard") }
            account.tabItem { Label("Account", systemImage: "person.crop.circle") }
        }
        .padding(12)
        .frame(width: 520, height: 560)
    }

    private var general: some View {
        Form {
            Section {
                Toggle("Launch at login", isOn: Binding(
                    get: { model.launchAtLogin },
                    set: { on in
                        model.loginMessage = model.app?.setLaunchAtLogin(on)
                        model.launchAtLogin = model.app?.launchAtLoginEnabled ?? false
                    }))
                if let m = model.loginMessage { Text(m).font(.caption).foregroundColor(.secondary) }
                Toggle("Show menu bar icon", isOn: $settings.showMenuBarIcon)
                if !settings.showMenuBarIcon {
                    Text("Open ChatGPT Companion from Spotlight or Finder to reach these settings, or use ••• in the window.")
                        .font(.caption).foregroundColor(.secondary)
                }
            }
            Section("Conversations") {
                Toggle("Reopen my most recent conversation at launch", isOn: $settings.restoreLastConversation)
                Picker("Start a new chat after", selection: $settings.newChatAfterMinutes) {
                    Text("Never").tag(0)
                    Text("5 minutes").tag(5)
                    Text("15 minutes").tag(15)
                    Text("1 hour").tag(60)
                    Text("8 hours").tag(480)
                }
            }
            Section("Keyboard") {
                Toggle("Escape hides the window", isOn: $settings.escapeHides)
                Toggle("Shortcut focuses the window first if it is open but not focused", isOn: $settings.shortcutFocusesFirst)
            }
            Section("Dictation & screenshots") {
                Picker("Dictation uses", selection: $settings.dictationMethod) {
                    ForEach(DictationMethod.allCases) { Text($0.title).tag($0) }
                }
                Toggle("Hide the window while taking a screenshot", isOn: $settings.hideWhileCapturing)
            }
        }
        .formStyle(.grouped)
    }

    private var window: some View {
        Form {
            Section {
                Toggle("Keep on top of other apps", isOn: $settings.alwaysOnTop)
                Toggle("Hide when I click another app (only when not kept on top)", isOn: $settings.hideWhenUnfocused)
                    .disabled(settings.alwaysOnTop)
                Toggle("Show on every Space and over full-screen apps", isOn: $settings.allSpaces)
                Toggle("Open on the display with the mouse pointer", isOn: $settings.openOnMouseScreen)
                Picker("Position", selection: $settings.positionPreset) {
                    ForEach(PositionPreset.allCases) { Text($0.title).tag($0) }
                }
                Toggle("Animations", isOn: $settings.animations)
            }
            Section("Size") {
                HStack {
                    Text("Width")
                    TextField("", value: $settings.width, format: .number.precision(.fractionLength(0))).frame(width: 70)
                    Text("Height")
                    TextField("", value: $settings.height, format: .number.precision(.fractionLength(0))).frame(width: 70)
                    Spacer()
                    Button("Reset Position") { settings.placement = nil; settings.width = 440; settings.height = 560 }
                }
                HStack {
                    Text("Opacity")
                    Slider(value: $settings.opacity, in: 0.3...1.0)
                    Text("\(Int(settings.opacity * 100))%").monospacedDigit().frame(width: 44, alignment: .trailing)
                }
            }
            Section("Compact mode") {
                Toggle("Compact (composer-only) mode", isOn: $settings.compactMode)
                HStack {
                    Text("Compact height")
                    TextField("", value: $settings.compactHeight, format: .number.precision(.fractionLength(0))).frame(width: 70)
                }
                Toggle("Expand automatically when ChatGPT responds", isOn: $settings.autoExpand)
            }
        }
        .formStyle(.grouped)
    }

    private var shortcuts: some View {
        Form {
            Section {
                ForEach(HotKeyAction.allCases, id: \.rawValue) { a in
                    HStack {
                        Text(a.title)
                        Spacer()
                        if let err = model.hotKeyStatus[a] {
                            Image(systemName: "exclamationmark.triangle.fill").foregroundColor(.orange).help(err)
                        }
                        ShortcutField(shortcut: Binding(
                            get: { settings.shortcut(for: a) },
                            set: { settings.setShortcut($0, for: a) }))
                            .frame(width: 150, height: 24)
                        Button {
                            settings.setShortcut(a.defaultShortcut, for: a)
                        } label: { Image(systemName: "arrow.counterclockwise") }
                        .buttonStyle(.borderless).help("Restore default")
                    }
                    if let err = model.hotKeyStatus[a] {
                        Text("Unavailable: \(err)").font(.caption).foregroundColor(.orange)
                    }
                }
            } footer: {
                Text("Click a field and press the new shortcut (must include ⌘ or ⌃, except ⌥Space). ⌫ clears it, ⎋ cancels. The ChatGPT app also uses ⌥Space by default: quit it or change its shortcut to avoid a clash.").font(.caption)
            }
            Section("In the window") {
                Text("⌘N new chat · ⌘R reload · ⌘[ ⌘] back/forward · ⌘= ⌘- text size · ⌘W or ⎋ hide · ⌘, settings")
                    .font(.caption).foregroundColor(.secondary)
            }
            Section("Automation") {
                Text("Shortcuts, Raycast or scripts can open chatgpt-companion://toggle, show, hide, new, screenshot, dictate or settings.")
                    .font(.caption).foregroundColor(.secondary)
            }
        }
        .formStyle(.grouped)
    }

    private var account: some View {
        Form {
            Section {
                Button("Open ChatGPT window") { model.app?.panel.show() }
                Button("Reload ChatGPT") { model.app?.panel.web.reload() }
                Button("Sign out and clear website data…") { clearData() }
            } footer: {
                Text("You sign in to ChatGPT inside the window, exactly as on chatgpt.com. Your session is stored by macOS WebKit for this app only. Email + password (or email code) sign-in is the most reliable; “Continue with Google/Apple” may be refused by those providers inside apps, and passkeys are not available to apps like this one.").font(.caption)
            }
            Section {
                Button("Reset all settings") { settings.resetAll() }
                Button("Quit ChatGPT Companion") { NSApp.terminate(nil) }
            }
        }
        .formStyle(.grouped)
    }

    private func clearData() {
        let a = NSAlert()
        a.messageText = "Sign out and clear all ChatGPT website data stored by this app?"
        a.addButton(withTitle: "Clear"); a.addButton(withTitle: "Cancel")
        guard a.runModal() == .alertFirstButtonReturn else { return }
        let store = WKWebsiteDataStoreAccessor.defaultStore()
        store.removeData(ofTypes: WKWebsiteDataStoreAccessor.allTypes(), modifiedSince: .distantPast) {
            settings.lastURL = nil
            settings.recents = []
            model.app?.panel.web.loadHome()
        }
    }
}

enum WKWebsiteDataStoreAccessor {
    static func defaultStore() -> WKWebsiteDataStore { .default() }
    static func allTypes() -> Set<String> { WKWebsiteDataStore.allWebsiteDataTypes() }
}

/// SwiftUI wrapper around a native shortcut recorder.
struct ShortcutField: NSViewRepresentable {
    @Binding var shortcut: Shortcut?
    func makeNSView(context: Context) -> ShortcutRecorderView {
        let v = ShortcutRecorderView()
        v.onChange = { shortcut = $0 }
        return v
    }
    func updateNSView(_ v: ShortcutRecorderView, context: Context) {
        v.onChange = { shortcut = $0 }
        v.shortcut = shortcut
    }
}

final class ShortcutRecorderView: NSView {
    var shortcut: Shortcut? { didSet { needsDisplay = true } }
    var onChange: ((Shortcut?) -> Void)?
    private var recording = false {
        didSet {
            needsDisplay = true
            if recording { HotKeyCenter.shared.suspend() } else { HotKeyCenter.shared.resume() }
        }
    }

    override var acceptsFirstResponder: Bool { true }
    override var intrinsicContentSize: NSSize { NSSize(width: 150, height: 24) }

    override func mouseDown(with event: NSEvent) {
        window?.makeFirstResponder(self)
        recording = true
    }

    // Never leave global hotkeys suspended: stop recording when the window loses focus or goes away.
    override func viewDidMoveToWindow() {
        super.viewDidMoveToWindow()
        NotificationCenter.default.removeObserver(self)
        if let w = window {
            NotificationCenter.default.addObserver(self, selector: #selector(stopRecording), name: NSWindow.didResignKeyNotification, object: w)
        }
    }
    override func viewWillMove(toWindow newWindow: NSWindow?) {
        if newWindow == nil, recording { recording = false }
        super.viewWillMove(toWindow: newWindow)
    }
    @objc private func stopRecording() { if recording { recording = false } }

    override func resignFirstResponder() -> Bool {
        if recording { recording = false }
        return true
    }

    override func performKeyEquivalent(with event: NSEvent) -> Bool {
        if recording { keyDown(with: event); return true }
        return super.performKeyEquivalent(with: event)
    }

    override func keyDown(with e: NSEvent) {
        guard recording else { super.keyDown(with: e); return }
        let mods = e.modifierFlags.intersection([.command, .option, .control, .shift])
        if e.keyCode == UInt16(kVK_Escape) && mods.isEmpty { recording = false; return }
        if (e.keyCode == UInt16(kVK_Delete) || e.keyCode == UInt16(kVK_ForwardDelete)) && mods.isEmpty {
            recording = false
            shortcut = nil; onChange?(nil); return
        }
        // Require ⌘ or ⌃ (or a Space/function key) so the shortcut can't swallow typed characters.
        let strong = mods.contains(.command) || mods.contains(.control)
        let special = (e.keyCode == UInt16(kVK_Space) && !mods.isEmpty) || Shortcut.isFunctionKey(e.keyCode)
        if !strong && !special { NSSound.beep(); return }
        let s = Shortcut(keyCode: UInt32(e.keyCode), modifiers: mods.rawValue)
        recording = false          // re-registers hotkeys first …
        shortcut = s
        onChange?(s)               // … then the new one is applied
    }

    override func draw(_ dirtyRect: NSRect) {
        let r = bounds.insetBy(dx: 0.5, dy: 0.5)
        let path = NSBezierPath(roundedRect: r, xRadius: 6, yRadius: 6)
        (recording ? NSColor.controlAccentColor.withAlphaComponent(0.15) : NSColor.controlBackgroundColor).setFill()
        path.fill()
        (recording ? NSColor.controlAccentColor : NSColor.separatorColor).setStroke()
        path.stroke()
        let text = recording ? "Type shortcut…" : (shortcut?.displayString ?? "None")
        let attrs: [NSAttributedString.Key: Any] = [
            .font: NSFont.systemFont(ofSize: 12, weight: recording ? .regular : .medium),
            .foregroundColor: shortcut == nil && !recording ? NSColor.tertiaryLabelColor : NSColor.labelColor,
        ]
        let size = (text as NSString).size(withAttributes: attrs)
        (text as NSString).draw(at: NSPoint(x: bounds.midX - size.width / 2, y: bounds.midY - size.height / 2), withAttributes: attrs)
    }
}
