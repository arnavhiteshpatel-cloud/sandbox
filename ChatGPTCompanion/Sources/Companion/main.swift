import AppKit

// Entry point. The app is an "accessory" (LSUIElement) app: no Dock icon, no app
// switcher entry, so summoning the panel never switches Spaces or steals the menu bar.
let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.accessory)
app.run()
