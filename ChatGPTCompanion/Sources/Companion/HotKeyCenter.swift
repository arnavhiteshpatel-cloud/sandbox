import AppKit
import Carbon.HIToolbox

/// System-wide hotkeys through Carbon's RegisterEventHotKey.
/// This needs no Accessibility or Input Monitoring permission and costs nothing while idle
/// (no event taps, no polling). Hotkeys are registered *exclusively* so that a conflict with
/// another app (for example the ChatGPT app, which also wants ⌥Space) is reported instead of
/// silently failing.
final class HotKeyCenter {
    static let shared = HotKeyCenter()

    private struct Entry { var shortcut: Shortcut; var handler: () -> Void; var ref: EventHotKeyRef? }
    private var entries: [UInt32: Entry] = [:]
    private var handlerRef: EventHandlerRef?
    private(set) var suspended = false
    private var lastFire: [UInt32: TimeInterval] = [:]

    /// Status of the last registration attempt per id (noErr == OK).
    private(set) var status: [UInt32: OSStatus] = [:]
    var onStatusChange: (() -> Void)?

    private static let signature: OSType = 0x43_50_4E_57  // 'CPNW'

    @discardableResult
    func register(id: UInt32, shortcut: Shortcut?, handler: @escaping () -> Void) -> OSStatus {
        unregister(id: id)
        guard let shortcut else { status[id] = noErr; onStatusChange?(); return noErr }
        installHandlerIfNeeded()
        entries[id] = Entry(shortcut: shortcut, handler: handler, ref: nil)
        let st = suspended ? noErr : activate(id)
        onStatusChange?()
        return st
    }

    func unregister(id: UInt32) {
        if let ref = entries[id]?.ref { UnregisterEventHotKey(ref) }
        entries[id] = nil
        status[id] = nil
    }

    /// Temporarily release all hotkeys (used while recording a new shortcut).
    func suspend() {
        guard !suspended else { return }
        suspended = true
        for (id, e) in entries { if let ref = e.ref { UnregisterEventHotKey(ref); entries[id]?.ref = nil } }
    }

    func resume() {
        guard suspended else { return }
        suspended = false
        for id in entries.keys { activate(id) }
        onStatusChange?()
    }

    @discardableResult
    private func activate(_ id: UInt32) -> OSStatus {
        guard let e = entries[id] else { return noErr }
        var ref: EventHotKeyRef?
        let hkID = EventHotKeyID(signature: HotKeyCenter.signature, id: id)
        let st = RegisterEventHotKey(e.shortcut.keyCode, e.shortcut.carbonModifiers, hkID,
                                     GetApplicationEventTarget(), OptionBits(kEventHotKeyExclusive), &ref)
        if st == noErr { entries[id]?.ref = ref }
        status[id] = st
        return st
    }

    private func installHandlerIfNeeded() {
        guard handlerRef == nil else { return }
        var spec = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed))
        InstallEventHandler(GetApplicationEventTarget(), { _, event, _ -> OSStatus in
            var hk = EventHotKeyID()
            let err = GetEventParameter(event, EventParamName(kEventParamDirectObject), EventParamType(typeEventHotKeyID),
                                        nil, MemoryLayout<EventHotKeyID>.size, nil, &hk)
            if err == noErr, hk.signature == HotKeyCenter.signature {
                HotKeyCenter.shared.fire(hk.id)
            }
            return noErr
        }, 1, &spec, nil, &handlerRef)
    }

    fileprivate func fire(_ id: UInt32) {
        // Debounce auto-repeat / double delivery.
        let now = ProcessInfo.processInfo.systemUptime
        if let last = lastFire[id], now - last < 0.12 { return }
        lastFire[id] = now
        entries[id]?.handler()
    }

    /// Exposed for the self-test: invoke an action exactly as the hotkey would.
    func simulateFire(_ id: UInt32) { lastFire[id] = nil; fire(id) }

    static func describe(_ st: OSStatus) -> String {
        switch st {
        case noErr: return "OK"
        case OSStatus(eventHotKeyExistsErr): return "in use by another app"
        case OSStatus(eventHotKeyInvalidErr): return "invalid shortcut"
        case -9868: return "rejected by macOS (Option-only shortcuts fail on macOS 15.0–15.1; update macOS or add ⌃/⌘)"
        default: return "unavailable (error \(st))"
        }
    }
}
