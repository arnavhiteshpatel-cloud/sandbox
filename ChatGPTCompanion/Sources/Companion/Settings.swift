import AppKit
import Combine

extension Notification.Name {
    static let companionSettingsChanged = Notification.Name("CompanionSettingsChanged")
}

enum PositionPreset: String, CaseIterable, Identifiable {
    case remember, topCenter, center, topRight, bottomRight
    var id: String { rawValue }
    var title: String {
        switch self {
        case .remember: return "Where I last left it"
        case .topCenter: return "Top center"
        case .center: return "Center"
        case .topRight: return "Top right"
        case .bottomRight: return "Bottom right"
        }
    }
}

enum DictationMethod: String, CaseIterable, Identifiable {
    case chatgpt, system
    var id: String { rawValue }
    var title: String { self == .chatgpt ? "ChatGPT's dictation button" : "macOS Dictation" }
}

/// All user preferences. Every change is persisted immediately and broadcast with
/// `.companionSettingsChanged` (userInfo["key"]) so the app can re-apply it live.
final class Settings: ObservableObject {
    static var shared = Settings(defaults: .standard)

    let defaults: UserDefaults

    // Window
    @Published var alwaysOnTop: Bool { didSet { persist("alwaysOnTop", alwaysOnTop) } }
    @Published var allSpaces: Bool { didSet { persist("allSpaces", allSpaces) } }
    @Published var openOnMouseScreen: Bool { didSet { persist("openOnMouseScreen", openOnMouseScreen) } }
    @Published var positionPreset: PositionPreset { didSet { persist("positionPreset", positionPreset.rawValue) } }
    @Published var opacity: Double { didSet { persist("opacity", opacity) } }
    @Published var width: Double { didSet { persist("width", width) } }
    @Published var height: Double { didSet { persist("height", height) } }
    @Published var compactMode: Bool { didSet { persist("compactMode", compactMode) } }
    @Published var compactHeight: Double { didSet { persist("compactHeight", compactHeight) } }
    @Published var autoExpand: Bool { didSet { persist("autoExpand", autoExpand) } }
    @Published var hideWhenUnfocused: Bool { didSet { persist("hideWhenUnfocused", hideWhenUnfocused) } }
    @Published var animations: Bool { didSet { persist("animations", animations) } }
    @Published var pageZoom: Double { didSet { persist("pageZoom", pageZoom) } }

    // Behaviour
    @Published var escapeHides: Bool { didSet { persist("escapeHides", escapeHides) } }
    @Published var shortcutFocusesFirst: Bool { didSet { persist("shortcutFocusesFirst", shortcutFocusesFirst) } }
    @Published var restoreLastConversation: Bool { didSet { persist("restoreLastConversation", restoreLastConversation) } }
    @Published var newChatAfterMinutes: Int { didSet { persist("newChatAfterMinutes", newChatAfterMinutes) } }
    @Published var showMenuBarIcon: Bool { didSet { persist("showMenuBarIcon", showMenuBarIcon) } }
    @Published var dictationMethod: DictationMethod { didSet { persist("dictationMethod", dictationMethod.rawValue) } }
    @Published var hideWhileCapturing: Bool { didSet { persist("hideWhileCapturing", hideWhileCapturing) } }

    // Shortcuts (nil = disabled)
    @Published var shortcuts: [HotKeyAction: Shortcut?] = [:]

    // State
    var lastURL: String? {
        get { defaults.string(forKey: "lastURL") }
        set { defaults.set(newValue, forKey: "lastURL") }
    }
    var placement: [String: Any]? {
        get { defaults.dictionary(forKey: "placement") }
        set { defaults.set(newValue, forKey: "placement") }
    }
    var hasLaunchedBefore: Bool {
        get { defaults.bool(forKey: "hasLaunchedBefore") }
        set { defaults.set(newValue, forKey: "hasLaunchedBefore") }
    }
    /// Recently visited conversations: [["url": String, "title": String]] newest first.
    var recents: [[String: String]] {
        get { (defaults.array(forKey: "recents") as? [[String: String]]) ?? [] }
        set { defaults.set(Array(newValue.prefix(15)), forKey: "recents") }
    }

    static let defaultValues: [String: Any] = [
        "alwaysOnTop": true, "allSpaces": true, "openOnMouseScreen": true,
        "positionPreset": PositionPreset.remember.rawValue, "opacity": 1.0,
        "width": 440.0, "height": 560.0, "compactMode": false, "compactHeight": 190.0,
        "autoExpand": true, "hideWhenUnfocused": false, "animations": true, "pageZoom": 1.0,
        "escapeHides": true, "shortcutFocusesFirst": true, "restoreLastConversation": true,
        "newChatAfterMinutes": 0, "showMenuBarIcon": true,
        "dictationMethod": DictationMethod.chatgpt.rawValue, "hideWhileCapturing": true,
    ]

    init(defaults: UserDefaults) {
        self.defaults = defaults
        defaults.register(defaults: Settings.defaultValues)
        alwaysOnTop = defaults.bool(forKey: "alwaysOnTop")
        allSpaces = defaults.bool(forKey: "allSpaces")
        openOnMouseScreen = defaults.bool(forKey: "openOnMouseScreen")
        positionPreset = PositionPreset(rawValue: defaults.string(forKey: "positionPreset") ?? "") ?? .remember
        opacity = min(1, max(0.3, defaults.double(forKey: "opacity")))
        width = defaults.double(forKey: "width")
        height = defaults.double(forKey: "height")
        compactMode = defaults.bool(forKey: "compactMode")
        compactHeight = defaults.double(forKey: "compactHeight")
        autoExpand = defaults.bool(forKey: "autoExpand")
        hideWhenUnfocused = defaults.bool(forKey: "hideWhenUnfocused")
        animations = defaults.bool(forKey: "animations")
        pageZoom = defaults.double(forKey: "pageZoom")
        escapeHides = defaults.bool(forKey: "escapeHides")
        shortcutFocusesFirst = defaults.bool(forKey: "shortcutFocusesFirst")
        restoreLastConversation = defaults.bool(forKey: "restoreLastConversation")
        newChatAfterMinutes = defaults.integer(forKey: "newChatAfterMinutes")
        showMenuBarIcon = defaults.bool(forKey: "showMenuBarIcon")
        dictationMethod = DictationMethod(rawValue: defaults.string(forKey: "dictationMethod") ?? "") ?? .chatgpt
        hideWhileCapturing = defaults.bool(forKey: "hideWhileCapturing")
        var sc: [HotKeyAction: Shortcut?] = [:]
        for a in HotKeyAction.allCases {
            if defaults.object(forKey: a.defaultsKey) == nil {
                sc[a] = a.defaultShortcut
            } else if let s = Shortcut(dictionary: defaults.object(forKey: a.defaultsKey)) {
                sc[a] = s
            } else {
                sc[a] = .some(nil)  // explicitly disabled
            }
        }
        shortcuts = sc
    }

    func shortcut(for a: HotKeyAction) -> Shortcut? { shortcuts[a] ?? nil }

    func setShortcut(_ s: Shortcut?, for a: HotKeyAction) {
        // Stored as a dictionary; an empty dictionary means "disabled".
        defaults.set(s?.dictionary ?? [String: Int](), forKey: a.defaultsKey)
        shortcuts[a] = .some(s)
        NotificationCenter.default.post(name: .companionSettingsChanged, object: self, userInfo: ["key": "shortcuts"])
    }

    func resetAll() {
        for k in Settings.defaultValues.keys { defaults.removeObject(forKey: k) }
        for a in HotKeyAction.allCases { defaults.removeObject(forKey: a.defaultsKey) }
        defaults.removeObject(forKey: "placement")
        let fresh = Settings(defaults: defaults)
        alwaysOnTop = fresh.alwaysOnTop; allSpaces = fresh.allSpaces; openOnMouseScreen = fresh.openOnMouseScreen
        positionPreset = fresh.positionPreset; opacity = fresh.opacity; width = fresh.width; height = fresh.height
        compactMode = fresh.compactMode; compactHeight = fresh.compactHeight; autoExpand = fresh.autoExpand
        hideWhenUnfocused = fresh.hideWhenUnfocused; animations = fresh.animations; pageZoom = fresh.pageZoom
        escapeHides = fresh.escapeHides; shortcutFocusesFirst = fresh.shortcutFocusesFirst
        restoreLastConversation = fresh.restoreLastConversation; newChatAfterMinutes = fresh.newChatAfterMinutes
        showMenuBarIcon = fresh.showMenuBarIcon; dictationMethod = fresh.dictationMethod
        hideWhileCapturing = fresh.hideWhileCapturing
        shortcuts = fresh.shortcuts
        NotificationCenter.default.post(name: .companionSettingsChanged, object: self, userInfo: ["key": "shortcuts"])
    }

    private func persist(_ key: String, _ value: Any) {
        defaults.set(value, forKey: key)
        NotificationCenter.default.post(name: .companionSettingsChanged, object: self, userInfo: ["key": key])
    }
}
