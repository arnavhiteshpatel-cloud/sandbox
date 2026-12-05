// Draws the app icon (an original design: two speech bubbles on a deep-green squircle)
// into an .iconset folder. Usage: swift scripts/make-icon.swift <out.iconset>
import AppKit

let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "AppIcon.iconset"

func draw(_ px: Int) -> Data {
    let s = CGFloat(px)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px, bitsPerSample: 8,
                               samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                               bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let inset = s * 0.1
    let rect = NSRect(x: inset, y: inset, width: s - 2 * inset, height: s - 2 * inset)
    let squircle = NSBezierPath(roundedRect: rect, xRadius: rect.width * 0.225, yRadius: rect.width * 0.225)
    NSGradient(colors: [NSColor(calibratedRed: 0.10, green: 0.55, blue: 0.47, alpha: 1),
                        NSColor(calibratedRed: 0.04, green: 0.25, blue: 0.24, alpha: 1)])!.draw(in: squircle, angle: -90)
    // back bubble
    let u = rect.width
    let b1 = NSBezierPath(roundedRect: NSRect(x: rect.minX + u * 0.36, y: rect.minY + u * 0.40, width: u * 0.46, height: u * 0.34),
                          xRadius: u * 0.12, yRadius: u * 0.12)
    NSColor(white: 1, alpha: 0.45).setFill(); b1.fill()
    // front bubble with tail
    let fr = NSRect(x: rect.minX + u * 0.16, y: rect.minY + u * 0.24, width: u * 0.52, height: u * 0.38)
    let b2 = NSBezierPath(roundedRect: fr, xRadius: u * 0.13, yRadius: u * 0.13)
    let tail = NSBezierPath()
    tail.move(to: NSPoint(x: fr.minX + u * 0.10, y: fr.minY + u * 0.04))
    tail.line(to: NSPoint(x: fr.minX + u * 0.04, y: fr.minY - u * 0.08))
    tail.line(to: NSPoint(x: fr.minX + u * 0.22, y: fr.minY + u * 0.02))
    tail.close()
    NSColor.white.setFill(); b2.fill(); tail.fill()
    // three dots
    NSColor(calibratedRed: 0.06, green: 0.36, blue: 0.32, alpha: 1).setFill()
    for i in 0..<3 {
        let d = u * 0.065
        NSBezierPath(ovalIn: NSRect(x: fr.minX + u * 0.115 + CGFloat(i) * u * 0.11, y: fr.midY - d / 2, width: d, height: d)).fill()
    }
    NSGraphicsContext.restoreGraphicsState()
    return rep.representation(using: .png, properties: [:])!
}

try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)
for base in [16, 32, 128, 256, 512] {
    try! draw(base).write(to: URL(fileURLWithPath: "\(out)/icon_\(base)x\(base).png"))
    try! draw(base * 2).write(to: URL(fileURLWithPath: "\(out)/icon_\(base)x\(base)@2x.png"))
}
