import AppKit

/// Minimal native header: drag area + a few SF Symbol buttons. No branding.
final class HeaderBar: NSView {
    var onNewChat: (() -> Void)?
    var onHistory: ((NSView) -> Void)?
    var onPin: (() -> Void)?
    var onCompact: (() -> Void)?
    var onMore: ((NSView) -> Void)?

    private(set) var historyButton: HeaderButton!
    private(set) var newChatButton: HeaderButton!
    private(set) var pinButton: HeaderButton!
    private(set) var compactButton: HeaderButton!
    private(set) var moreButton: HeaderButton!
    private let titleLabel = NSTextField(labelWithString: "")

    override init(frame: NSRect) {
        super.init(frame: frame)
        historyButton = HeaderButton(symbol: "sidebar.left", tip: "Chats") { [weak self] b in self?.onHistory?(b) }
        newChatButton = HeaderButton(symbol: "square.and.pencil", tip: "New chat (⌘N)") { [weak self] _ in self?.onNewChat?() }
        compactButton = HeaderButton(symbol: "rectangle.compress.vertical", tip: "Compact mode") { [weak self] _ in self?.onCompact?() }
        pinButton = HeaderButton(symbol: "pin.fill", tip: "Keep on top") { [weak self] _ in self?.onPin?() }
        moreButton = HeaderButton(symbol: "ellipsis.circle", tip: "More") { [weak self] b in self?.onMore?(b) }

        titleLabel.font = .systemFont(ofSize: 12, weight: .medium)
        titleLabel.textColor = .secondaryLabelColor
        titleLabel.lineBreakMode = .byTruncatingTail
        titleLabel.alignment = .center
        titleLabel.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)

        let left = NSStackView(views: [historyButton, newChatButton])
        let right = NSStackView(views: [compactButton, pinButton, moreButton])
        for s in [left, right] { s.spacing = 2; s.orientation = .horizontal; s.translatesAutoresizingMaskIntoConstraints = false; addSubview(s) }
        titleLabel.translatesAutoresizingMaskIntoConstraints = false
        addSubview(titleLabel)

        let sep = NSBox(); sep.boxType = .separator; sep.translatesAutoresizingMaskIntoConstraints = false
        addSubview(sep)

        NSLayoutConstraint.activate([
            left.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 8),
            left.centerYAnchor.constraint(equalTo: centerYAnchor),
            right.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -8),
            right.centerYAnchor.constraint(equalTo: centerYAnchor),
            titleLabel.centerXAnchor.constraint(equalTo: centerXAnchor),
            titleLabel.centerYAnchor.constraint(equalTo: centerYAnchor),
            titleLabel.leadingAnchor.constraint(greaterThanOrEqualTo: left.trailingAnchor, constant: 8),
            titleLabel.trailingAnchor.constraint(lessThanOrEqualTo: right.leadingAnchor, constant: -8),
            sep.leadingAnchor.constraint(equalTo: leadingAnchor),
            sep.trailingAnchor.constraint(equalTo: trailingAnchor),
            sep.bottomAnchor.constraint(equalTo: bottomAnchor),
            sep.heightAnchor.constraint(equalToConstant: 1),
        ])
    }

    required init?(coder: NSCoder) { fatalError() }

    override var mouseDownCanMoveWindow: Bool { true }

    // Double-click on the empty header area toggles compact mode.
    override func mouseDown(with event: NSEvent) {
        if event.clickCount == 2 { onCompact?(); return }
        window?.performDrag(with: event)
    }

    func setTitle(_ t: String) {
        var s = t
        // Only show real conversation titles, not ChatGPT's own page/marketing title.
        if s.isEmpty || s.hasPrefix("ChatGPT") { s = "" }
        if s.hasSuffix(" | ChatGPT") { s = String(s.dropLast(10)) }
        if s.hasSuffix(" - ChatGPT") { s = String(s.dropLast(10)) }
        titleLabel.stringValue = s
    }

    func setPinned(_ on: Bool) {
        pinButton.setSymbol(on ? "pin.fill" : "pin.slash")
        pinButton.toolTip = on ? "Keep on top: On" : "Keep on top: Off"
        pinButton.contentTintColor = on ? .controlAccentColor : .secondaryLabelColor
    }

    func setCompact(_ on: Bool) {
        compactButton.setSymbol(on ? "rectangle.expand.vertical" : "rectangle.compress.vertical")
        compactButton.toolTip = on ? "Leave compact mode" : "Compact mode"
    }

    var buttons: [HeaderButton] { [historyButton, newChatButton, compactButton, pinButton, moreButton] }
}

final class HeaderButton: NSButton {
    private let handler: (HeaderButton) -> Void

    init(symbol: String, tip: String, handler: @escaping (HeaderButton) -> Void) {
        self.handler = handler
        super.init(frame: NSRect(x: 0, y: 0, width: 26, height: 24))
        isBordered = false
        bezelStyle = .regularSquare
        setButtonType(.momentaryChange)
        imagePosition = .imageOnly
        refusesFirstResponder = true          // never steal focus from the composer
        contentTintColor = .secondaryLabelColor
        toolTip = tip
        setAccessibilityLabel(tip)
        setSymbol(symbol)
        target = self
        action = #selector(clicked)
        translatesAutoresizingMaskIntoConstraints = false
        widthAnchor.constraint(equalToConstant: 26).isActive = true
        heightAnchor.constraint(equalToConstant: 24).isActive = true
    }

    required init?(coder: NSCoder) { fatalError() }

    override var mouseDownCanMoveWindow: Bool { false }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    func setSymbol(_ name: String) {
        let cfg = NSImage.SymbolConfiguration(pointSize: 13, weight: .regular)
        image = (NSImage(systemSymbolName: name, accessibilityDescription: toolTip)
                 ?? NSImage(systemSymbolName: "circle", accessibilityDescription: nil))?.withSymbolConfiguration(cfg)
    }

    @objc private func clicked() { handler(self) }
}
