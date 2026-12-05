import AppKit
import Carbon.HIToolbox

/// A global keyboard shortcut: a virtual key code plus device-independent modifier flags.
struct Shortcut: Equatable {
    var keyCode: UInt32
    var modifiers: UInt  // NSEvent.ModifierFlags raw value (command/option/control/shift only)

    static let toggleDefault = Shortcut(keyCode: UInt32(kVK_Space), modifiers: NSEvent.ModifierFlags.option.rawValue)
    // ⌃⌥ combinations: they never type a character, so they don't steal letters in other apps.
    static let screenshotDefault = Shortcut(keyCode: UInt32(kVK_ANSI_S), modifiers: NSEvent.ModifierFlags([.control, .option]).rawValue)
    static let dictationDefault = Shortcut(keyCode: UInt32(kVK_ANSI_D), modifiers: NSEvent.ModifierFlags([.control, .option]).rawValue)
    static let newChatDefault = Shortcut(keyCode: UInt32(kVK_ANSI_N), modifiers: NSEvent.ModifierFlags([.control, .option]).rawValue)

    var flags: NSEvent.ModifierFlags { NSEvent.ModifierFlags(rawValue: modifiers) }

    var carbonModifiers: UInt32 {
        var m: UInt32 = 0
        if flags.contains(.command) { m |= UInt32(cmdKey) }
        if flags.contains(.option) { m |= UInt32(optionKey) }
        if flags.contains(.control) { m |= UInt32(controlKey) }
        if flags.contains(.shift) { m |= UInt32(shiftKey) }
        return m
    }

    var displayString: String {
        var s = ""
        if flags.contains(.control) { s += "⌃" }
        if flags.contains(.option) { s += "⌥" }
        if flags.contains(.shift) { s += "⇧" }
        if flags.contains(.command) { s += "⌘" }
        return s + Shortcut.keyName(keyCode)
    }

    // MARK: Persistence (stored as a small dictionary in UserDefaults)
    var dictionary: [String: Int] { ["key": Int(keyCode), "mods": Int(modifiers)] }
    init(keyCode: UInt32, modifiers: UInt) { self.keyCode = keyCode; self.modifiers = modifiers }
    init?(dictionary: Any?) {
        guard let d = dictionary as? [String: Int], let k = d["key"], let m = d["mods"] else { return nil }
        self.keyCode = UInt32(k); self.modifiers = UInt(m)
    }

    static func isFunctionKey(_ code: UInt16) -> Bool {
        [122, 120, 99, 118, 96, 97, 98, 100, 101, 109, 103, 111, 105, 107, 113, 106, 64, 79, 80, 90].contains(code)
    }

    static func keyName(_ code: UInt32) -> String {
        if let n = names[Int(code)] { return n }
        return "Key\(code)"
    }

    private static let names: [Int: String] = [
        kVK_Space: "Space", kVK_Return: "↩", kVK_Tab: "⇥", kVK_Escape: "⎋", kVK_Delete: "⌫",
        kVK_ForwardDelete: "⌦", kVK_LeftArrow: "←", kVK_RightArrow: "→", kVK_DownArrow: "↓", kVK_UpArrow: "↑",
        kVK_Home: "↖", kVK_End: "↘", kVK_PageUp: "⇞", kVK_PageDown: "⇟",
        kVK_F1: "F1", kVK_F2: "F2", kVK_F3: "F3", kVK_F4: "F4", kVK_F5: "F5", kVK_F6: "F6",
        kVK_F7: "F7", kVK_F8: "F8", kVK_F9: "F9", kVK_F10: "F10", kVK_F11: "F11", kVK_F12: "F12",
        kVK_F13: "F13", kVK_F14: "F14", kVK_F15: "F15", kVK_F16: "F16", kVK_F17: "F17", kVK_F18: "F18",
        kVK_F19: "F19", kVK_F20: "F20",
        kVK_ANSI_A: "A", kVK_ANSI_B: "B", kVK_ANSI_C: "C", kVK_ANSI_D: "D", kVK_ANSI_E: "E", kVK_ANSI_F: "F",
        kVK_ANSI_G: "G", kVK_ANSI_H: "H", kVK_ANSI_I: "I", kVK_ANSI_J: "J", kVK_ANSI_K: "K", kVK_ANSI_L: "L",
        kVK_ANSI_M: "M", kVK_ANSI_N: "N", kVK_ANSI_O: "O", kVK_ANSI_P: "P", kVK_ANSI_Q: "Q", kVK_ANSI_R: "R",
        kVK_ANSI_S: "S", kVK_ANSI_T: "T", kVK_ANSI_U: "U", kVK_ANSI_V: "V", kVK_ANSI_W: "W", kVK_ANSI_X: "X",
        kVK_ANSI_Y: "Y", kVK_ANSI_Z: "Z",
        kVK_ANSI_0: "0", kVK_ANSI_1: "1", kVK_ANSI_2: "2", kVK_ANSI_3: "3", kVK_ANSI_4: "4",
        kVK_ANSI_5: "5", kVK_ANSI_6: "6", kVK_ANSI_7: "7", kVK_ANSI_8: "8", kVK_ANSI_9: "9",
        kVK_ANSI_Equal: "=", kVK_ANSI_Minus: "-", kVK_ANSI_LeftBracket: "[", kVK_ANSI_RightBracket: "]",
        kVK_ANSI_Quote: "'", kVK_ANSI_Semicolon: ";", kVK_ANSI_Backslash: "\\", kVK_ANSI_Comma: ",",
        kVK_ANSI_Slash: "/", kVK_ANSI_Period: ".", kVK_ANSI_Grave: "`",
    ]
}

/// The global actions that can have a shortcut.
enum HotKeyAction: UInt32, CaseIterable {
    case toggle = 1, screenshot = 2, dictation = 3, newChat = 4

    var title: String {
        switch self {
        case .toggle: return "Show / hide window"
        case .screenshot: return "Screenshot to chat"
        case .dictation: return "Dictate"
        case .newChat: return "New chat"
        }
    }
    var defaultsKey: String { "shortcut.\(self)" }
    var defaultShortcut: Shortcut {
        switch self {
        case .toggle: return .toggleDefault
        case .screenshot: return .screenshotDefault
        case .dictation: return .dictationDefault
        case .newChat: return .newChatDefault
        }
    }
}
