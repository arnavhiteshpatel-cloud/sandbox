// CI helper. Inspects the real window server and posts real input events.
//   uitool windows <pid>              → JSON: is our window on screen, its layer, and is it in front of all app windows
//   uitool click <app name>           → clicks the centre of that app's frontmost window (needs Accessibility)
//   uitool optspace                   → presses ⌥Space (needs Accessibility)
//   uitool trusted                    → prints whether this process may post events
import AppKit
import ApplicationServices

let args = CommandLine.arguments
func out(_ d: [String: Any]) {
    let data = try! JSONSerialization.data(withJSONObject: d, options: [.sortedKeys])
    print(String(data: data, encoding: .utf8)!)
}

func windows() -> [[String: Any]] {
    (CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]]) ?? []
}

func bounds(_ w: [String: Any]) -> CGRect {
    guard let b = w[kCGWindowBounds as String] as? NSDictionary, let r = CGRect(dictionaryRepresentation: b) else { return .zero }
    return r
}

switch args.count > 1 ? args[1] : "" {
case "windows":
    let pid = Int32(args[2])!
    let ws = windows()
    var ours: (Int, Int, CGRect)?
    var appWindows: [(Int, String, CGRect)] = []
    for (i, w) in ws.enumerated() {
        let owner = w[kCGWindowOwnerPID as String] as? Int32 ?? -1
        let layer = w[kCGWindowLayer as String] as? Int ?? -1
        let name = w[kCGWindowOwnerName as String] as? String ?? "?"
        let r = bounds(w)
        guard r.width > 150 && r.height > 100 else { continue }
        if owner == pid { if ours == nil { ours = (i, layer, r) } }
        else if layer == 0 { appWindows.append((i, name, r)) }
    }
    // Anything from another app, at our layer or above, listed before us and overlapping us, covers us.
    let ignore: Set<String> = ["Window Server", "Dock", "Control Center", "SystemUIServer", "Notification Center", "Spotlight", "screencaptureui"]
    var behind: [String] = []
    if let o = ours {
        for (i, w) in ws.enumerated() where i < o.0 {
            let owner = w[kCGWindowOwnerPID as String] as? Int32 ?? -1
            let layer = w[kCGWindowLayer as String] as? Int ?? -1
            let name = w[kCGWindowOwnerName as String] as? String ?? "?"
            if owner != pid, layer >= o.1, layer < 20, !ignore.contains(name), bounds(w).intersects(o.2) { behind.append(name) }
        }
    }
    out(["onScreen": ours != nil, "layer": ours?.1 ?? -1, "frame": ours.map { NSStringFromRect($0.2) } ?? "",
         "appsOnScreen": Array(Set(appWindows.map { $0.1 })).sorted(),
         "appsInFrontOfUs": behind, "inFront": ours != nil && behind.isEmpty])
case "click":
    let name = args[2]
    guard let w = windows().first(where: { ($0[kCGWindowOwnerName as String] as? String) == name && ($0[kCGWindowLayer as String] as? Int) == 0 && bounds($0).width > 150 }) else {
        out(["clicked": false, "reason": "no window for \(name)"]); exit(0)
    }
    let r = bounds(w)
    // Click near the bottom-left of the app's window (away from where our panel sits).
    let p = CGPoint(x: r.minX + 60, y: r.maxY - 60)
    let src = CGEventSource(stateID: .hidSystemState)
    for t in [CGEventType.leftMouseDown, .leftMouseUp] {
        CGEvent(mouseEventSource: src, mouseType: t, mouseCursorPosition: p, mouseButton: .left)?.post(tap: .cghidEventTap)
        usleep(60_000)
    }
    out(["clicked": true, "trusted": AXIsProcessTrusted(), "point": NSStringFromPoint(NSPointFromCGPoint(p))])
case "optspace":
    let src = CGEventSource(stateID: .hidSystemState)
    let down = CGEvent(keyboardEventSource: src, virtualKey: 49, keyDown: true)
    down?.flags = .maskAlternate
    let up = CGEvent(keyboardEventSource: src, virtualKey: 49, keyDown: false)
    up?.flags = .maskAlternate
    down?.post(tap: .cghidEventTap); usleep(40_000); up?.post(tap: .cghidEventTap)
    out(["pressed": true, "trusted": AXIsProcessTrusted()])
case "trusted":
    out(["trusted": AXIsProcessTrusted()])
default:
    print("usage: uitool windows <pid> | click <app> | optspace | trusted"); exit(2)
}
