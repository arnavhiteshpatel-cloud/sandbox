import AppKit
import WebKit

/// Owns the WKWebView that hosts chatgpt.com.
/// - Uses the default persistent website data store, so you sign in once and stay signed in
///   (cookies live in ~/Library/WebKit/local.companion.chatgpt, managed by WebKit).
/// - Identifies as Safari (same engine) so sites serve the full desktop experience.
final class WebController: NSObject, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler, WKDownloadDelegate {
    static let home = URL(string: "https://chatgpt.com/")!

    let view: CompanionWebView
    let settings: Settings
    private(set) var bridgeReady = false
    private(set) var lastLoadFailed = false
    var onEscape: (() -> Void)?
    var onAssistantActivity: (() -> Void)?
    var onTitleChange: ((String) -> Void)?
    var onBridgeReady: (() -> Void)?
    var onNavigationFinished: (() -> Void)?
    /// Called right before a modal UI (file picker, alert) needs the app to be active.
    var willPresentModal: (() -> Void)?

    private var observations: [NSKeyValueObservation] = []
    private var popups: [PopupWindow] = []
    private var downloadDestinations: [ObjectIdentifier: URL] = [:]
    private var trustedDownloads: Set<ObjectIdentifier> = []
    private var crashTimes: [Date] = []

    init(settings: Settings, dataStore: WKWebsiteDataStore = .default()) {
        self.settings = settings
        let cfg = WKWebViewConfiguration()
        cfg.websiteDataStore = dataStore
        cfg.preferences.javaScriptCanOpenWindowsAutomatically = false   // popups only from a user click
        cfg.preferences.isElementFullscreenEnabled = true
        cfg.mediaTypesRequiringUserActionForPlayback = []
        cfg.applicationNameForUserAgent = "Version/\(WebController.safariVersion()) Safari/605.1.15"
        let ucc = WKUserContentController()
        ucc.addUserScript(WKUserScript(source: Bridge.script, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        cfg.userContentController = ucc
        view = CompanionWebView(frame: NSRect(x: 0, y: 0, width: 440, height: 520), configuration: cfg)
        super.init()
        ucc.add(WeakScriptHandler(self), name: "companion")
        view.navigationDelegate = self
        view.uiDelegate = self
        view.allowsBackForwardNavigationGestures = true
        view.allowsMagnification = true
        view.pageZoom = CGFloat(max(0.5, min(3, settings.pageZoom)))
        view.underPageBackgroundColor = .windowBackgroundColor
        // Web Inspector (Safari ▸ Develop) for maintenance; off unless enabled with
        //   defaults write local.companion.chatgpt developerMode -bool true
        if #available(macOS 13.3, *) { view.isInspectable = settings.defaults.bool(forKey: "developerMode") }

        observations.append(view.observe(\.url, options: [.new]) { [weak self] wv, _ in self?.urlChanged(wv.url) })
        observations.append(view.observe(\.title, options: [.new]) { [weak self] wv, _ in
            guard let self else { return }
            let t = wv.title ?? ""
            self.onTitleChange?(t)
            self.recordRecent(url: wv.url, title: t)
        })
    }

    /// Safari's version string on this Mac (keeps the user agent current automatically).
    static func safariVersion() -> String {
        if let b = Bundle(path: "/Applications/Safari.app"),
           let v = b.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String { return v }
        return "18.0"
    }

    // MARK: Loading

    func loadInitial(restore: Bool) {
        if restore, let s = settings.lastURL, let u = URL(string: s), WebController.isChatGPT(u) {
            view.load(URLRequest(url: u))
        } else {
            view.load(URLRequest(url: WebController.home))
        }
    }

    func loadHome() { view.load(URLRequest(url: WebController.home)) }

    func reload() {
        if lastLoadFailed || view.url == nil || view.url?.scheme == "about" { loadInitial(restore: true) } else { view.reload() }
    }

    func newChat(completion: (() -> Void)? = nil) {
        evaluate("window.__companion ? window.__companion.newChat() : false") { [weak self] result in
            if (result as? Bool) != true { self?.loadHome() }
            completion?()
        }
    }

    func focusComposer() {
        if let w = view.window {
            let fr = w.firstResponder as? NSView
            if fr == nil || !fr!.isDescendant(of: view) { w.makeFirstResponder(view) }
        }
        evaluate("window.__companion && window.__companion.focusComposer()")
    }

    func toggleSidebar(completion: ((Bool) -> Void)? = nil) {
        evaluate("window.__companion ? window.__companion.toggleSidebar() : false") { r in completion?((r as? Bool) == true) }
    }

    /// Clicks ChatGPT's dictation button. Returns false if it could not be found.
    func clickDictate(completion: @escaping (Bool) -> Void) {
        evaluate("window.__companion ? window.__companion.dictate() : false") { r in completion((r as? Bool) == true) }
    }

    func evaluate(_ js: String, completion: ((Any?) -> Void)? = nil) {
        view.evaluateJavaScript(js) { result, _ in completion?(result) }
    }

    func setZoom(_ z: Double) {
        let v = max(0.5, min(3, z))
        settings.pageZoom = v
        view.pageZoom = CGFloat(v)
    }

    /// Attach an image to the composer by pasting it (exactly what ⌘V does), then restore the
    /// user's clipboard. Pasting is independent of ChatGPT's page structure.
    func attachImage(pngData: Data, completion: (() -> Void)? = nil) {
        let pb = NSPasteboard.general
        let saved = PasteboardSnapshot(pb)
        pb.clearContents()
        let item = NSPasteboardItem()
        item.setData(pngData, forType: .png)
        if let img = NSImage(data: pngData), let tiff = img.tiffRepresentation { item.setData(tiff, forType: .tiff) }
        pb.writeObjects([item])
        let ours = pb.changeCount
        focusComposer()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { [weak self] in
            guard let self else { return }
            self.view.window?.makeFirstResponder(self.view)
            // Same path as ⌘V: the web view is first responder, so paste: goes to the page.
            NSApp.sendAction(#selector(NSText.paste(_:)), to: nil, from: self.view)
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) {
                // Restore only if nothing else was copied in the meantime.
                if pb.changeCount == ours { saved.restore(to: pb) }
                completion?()
            }
        }
    }

    // MARK: Recents / state

    static func isChatGPT(_ u: URL?) -> Bool {
        guard let h = u?.host else { return false }
        return isChatGPTHost(h)
    }

    static func isChatGPTHost(_ host: String) -> Bool {
        let h = host.lowercased()
        return h == "chatgpt.com" || h.hasSuffix(".chatgpt.com") || h == "chat.openai.com"
    }

    /// Hosts ChatGPT serves downloads from (generated files, images).
    static func isTrustedDownloadHost(_ u: URL?) -> Bool {
        guard let h = u?.host?.lowercased() else { return false }
        return isChatGPTHost(h) || h == "openai.com" || h.hasSuffix(".openai.com") || h.hasSuffix(".oaiusercontent.com")
    }

    private func urlChanged(_ u: URL?) {
        guard let u, WebController.isChatGPT(u) else { return }
        if u.path.contains("/c/") { settings.lastURL = u.absoluteString }
        else if u.path == "/" || u.path.isEmpty { settings.lastURL = nil }
    }

    private func recordRecent(url: URL?, title: String) {
        guard let u = url, WebController.isChatGPT(u), u.path.contains("/c/") else { return }
        let t = title.trimmingCharacters(in: .whitespaces)
        guard !t.isEmpty, !t.hasPrefix("ChatGPT") else { return }
        var r = settings.recents.filter { $0["url"] != u.absoluteString }
        r.insert(["url": u.absoluteString, "title": t], at: 0)
        settings.recents = r
    }

    // MARK: WKScriptMessageHandler

    func userContentController(_ ucc: WKUserContentController, didReceive message: WKScriptMessage) {
        // Only the main ChatGPT view (not sign-in popups) may drive the window.
        guard message.webView === view, message.frameInfo.isMainFrame, let body = message.body as? [String: Any], let type = body["type"] as? String else { return }
        switch type {
        case "escape": onEscape?()
        case "ready":
            bridgeReady = true
            onBridgeReady?()
        case "assistant":
            if WebController.isChatGPT(message.frameInfo.request.url) || WebController.isChatGPTHost(message.frameInfo.securityOrigin.host) {
                onAssistantActivity?()
            }
        default: break
        }
    }

    // MARK: WKNavigationDelegate

    private static let authHosts = ["chatgpt.com", "openai.com", "auth0.com", "google.com", "accounts.google.com",
                                    "gstatic.com", "apple.com", "icloud.com", "microsoftonline.com", "live.com",
                                    "microsoft.com", "cloudflare.com", "okta.com", "auth.openai.com"]

    static func isAllowedInApp(_ u: URL) -> Bool {
        guard let h = u.host?.lowercased() else { return true }
        return authHosts.contains { h == $0 || h.hasSuffix("." + $0) }
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        if action.shouldPerformDownload { decisionHandler(.download); return }
        guard let url = action.request.url, let scheme = url.scheme?.lowercased() else { decisionHandler(.allow); return }
        if !["http", "https", "about", "blob", "data"].contains(scheme) {
            // mailto:, tel:, app links: only when you click a link in ChatGPT itself, never our own scheme.
            if action.navigationType == .linkActivated, action.sourceFrame.isMainFrame, webView === view,
               scheme != "chatgpt-companion", scheme != "file" {
                NSWorkspace.shared.open(url)
            }
            decisionHandler(.cancel); return
        }
        // A link the user clicks that leads away from ChatGPT/sign-in opens in the default browser.
        if action.navigationType == .linkActivated, action.targetFrame?.isMainFrame ?? true,
           (scheme == "http" || scheme == "https"), !WebController.isAllowedInApp(url) {
            NSWorkspace.shared.open(url)
            decisionHandler(.cancel); return
        }
        decisionHandler(.allow)
    }

    func webView(_ webView: WKWebView, decidePolicyFor response: WKNavigationResponse, decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        if !response.canShowMIMEType { decisionHandler(.download); return }
        if let http = response.response as? HTTPURLResponse,
           let disp = http.value(forHTTPHeaderField: "Content-Disposition"), disp.lowercased().hasPrefix("attachment") {
            decisionHandler(.download); return
        }
        decisionHandler(.allow)
    }

    // Sign-in popups share this navigation delegate; only the main view's events count below.

    func webView(_ webView: WKWebView, didStartProvisionalNavigation navigation: WKNavigation!) {
        guard webView === view else { return }
        bridgeReady = false
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        guard webView === view else { return }
        if webView.url?.scheme != "about" { lastLoadFailed = false }   // the offline page keeps the flag
        onNavigationFinished?()
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        guard webView === view else { return }
        handleLoadError(error)
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        guard webView === view else { return }
        handleLoadError(error)
    }

    private func handleLoadError(_ error: Error) {
        let ns = error as NSError
        // Cancelled navigations (redirects, policy cancels, downloads) are not failures.
        if ns.domain == NSURLErrorDomain && ns.code == NSURLErrorCancelled { return }
        if ns.domain == "WebKitErrorDomain" && (ns.code == 102 || ns.code == 204) { return }
        lastLoadFailed = true
        let msg = ns.localizedDescription.replacingOccurrences(of: "<", with: "&lt;")
        let html = """
        <!doctype html><html><head><meta charset="utf-8"><style>
        :root{color-scheme:light dark} body{font:14px -apple-system,system-ui;display:flex;align-items:center;justify-content:center;
        height:100vh;margin:0;text-align:center;color:#888} a{color:#10a37f;text-decoration:none;font-weight:600}</style></head>
        <body><div><p>Can’t reach ChatGPT.</p><p style="font-size:12px">\(msg)</p><p><a href="https://chatgpt.com/">Try again</a></p></div></body></html>
        """
        view.loadHTMLString(html, baseURL: URL(string: "about:blank"))
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        guard webView === view else { return }
        // The page process crashed or was reclaimed under memory pressure: recover silently,
        // but stop after 3 crashes in a minute so a crashing page can't loop forever.
        bridgeReady = false
        let now = Date()
        crashTimes = crashTimes.filter { now.timeIntervalSince($0) < 60 } + [now]
        if crashTimes.count > 3 {
            handleLoadError(NSError(domain: "Companion", code: 1, userInfo: [NSLocalizedDescriptionKey: "The page stopped responding repeatedly."]))
        } else {
            loadInitial(restore: true)
        }
    }

    // Remember where each download came from (works on macOS 13+; WKDownload.originatingFrame needs 15.2).
    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
        download.delegate = self
        if webView === view, WebController.isChatGPTHost(navigationAction.sourceFrame.securityOrigin.host) {
            trustedDownloads.insert(ObjectIdentifier(download))
        }
    }
    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) {
        download.delegate = self
        if webView === view, WebController.isTrustedDownloadHost(navigationResponse.response.url) || WebController.isChatGPT(webView.url) {
            trustedDownloads.insert(ObjectIdentifier(download))
        }
    }

    // MARK: WKDownloadDelegate — files ChatGPT generates are saved to ~/Downloads

    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String, completionHandler: @escaping (URL?) -> Void) {
        let dir = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask).first
            ?? URL(fileURLWithPath: NSHomeDirectory()).appendingPathComponent("Downloads")
        // Only save files that ChatGPT itself offers (no drive-by downloads from other pages).
        guard trustedDownloads.remove(ObjectIdentifier(download)) != nil else { completionHandler(nil); return }
        let clean = (suggestedFilename as NSString).lastPathComponent
        let name = clean.isEmpty || clean.hasPrefix(".") ? "download" : clean
        var dest = dir.appendingPathComponent(name)
        let base = dest.deletingPathExtension().lastPathComponent, ext = dest.pathExtension
        var i = 2
        while FileManager.default.fileExists(atPath: dest.path) {
            dest = dir.appendingPathComponent(ext.isEmpty ? "\(base) \(i)" : "\(base) \(i).\(ext)"); i += 1
        }
        downloadDestinations[ObjectIdentifier(download)] = dest
        completionHandler(dest)
    }

    func downloadDidFinish(_ download: WKDownload) {
        if let dest = downloadDestinations.removeValue(forKey: ObjectIdentifier(download)) {
            // Bounces the Downloads stack in the Dock; doesn't steal focus or switch Spaces.
            DistributedNotificationCenter.default().post(name: Notification.Name("com.apple.DownloadFileFinished"), object: dest.path)
        }
    }

    func download(_ download: WKDownload, didFailWithError error: Error, resumeData: Data?) {
        downloadDestinations[ObjectIdentifier(download)] = nil
    }

    // MARK: WKUIDelegate

    /// `<input type=file>` (ChatGPT's attach button). Without this, uploads silently do nothing.
    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        willPresentModal?()
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        panel.canChooseDirectories = parameters.allowsDirectories
        panel.canChooseFiles = true
        panel.resolvesAliases = true
        if let w = webView.window {
            panel.beginSheetModal(for: w) { r in completionHandler(r == .OK ? panel.urls : nil) }
        } else {
            completionHandler(panel.runModal() == .OK ? panel.urls : nil)
        }
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        willPresentModal?()
        let a = NSAlert(); a.messageText = message; a.addButton(withTitle: "OK")
        if let w = webView.window { a.beginSheetModal(for: w) { _ in completionHandler() } } else { a.runModal(); completionHandler() }
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        willPresentModal?()
        let a = NSAlert(); a.messageText = message; a.addButton(withTitle: "OK"); a.addButton(withTitle: "Cancel")
        if let w = webView.window { a.beginSheetModal(for: w) { r in completionHandler(r == .alertFirstButtonReturn) } }
        else { completionHandler(a.runModal() == .alertFirstButtonReturn) }
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        willPresentModal?()
        let a = NSAlert(); a.messageText = prompt; a.addButton(withTitle: "OK"); a.addButton(withTitle: "Cancel")
        let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 260, height: 24)); field.stringValue = defaultText ?? ""
        a.accessoryView = field
        completionHandler(a.runModal() == .alertFirstButtonReturn ? field.stringValue : nil)
    }

    /// Microphone / camera for ChatGPT's dictation and voice features (macOS still asks you once).
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        let trusted = webView === view && frame.isMainFrame && origin.protocol == "https" && origin.host.lowercased() == "chatgpt.com"
        decisionHandler(trusted ? .grant : .prompt)
    }

    /// window.open / target=_blank. Sign-in popups stay in the app (sharing the session);
    /// everything else (sources, citations, links) opens in your default browser.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        let url = action.request.url
        let scheme = url?.scheme?.lowercased() ?? ""
        let isBlank = url == nil || url?.absoluteString == "" || url?.absoluteString == "about:blank"
        if let url, !isBlank {
            if scheme != "http" && scheme != "https" { return nil }               // never hand odd schemes to other apps
            if WebController.isChatGPT(url) && action.navigationType == .linkActivated {
                view.load(URLRequest(url: url)); return nil                        // ChatGPT link → same window
            }
            // Clicked links and any non-sign-in page → your default browser.
            if action.navigationType == .linkActivated || !WebController.isAllowedInApp(url) {
                NSWorkspace.shared.open(url); return nil
            }
        }
        let popup = PopupWindow(configuration: configuration, parent: webView.window, controller: self)
        popups.append(popup)
        return popup.webView
    }

    func webViewDidClose(_ webView: WKWebView) {
        if let i = popups.firstIndex(where: { $0.webView === webView }) {
            popups[i].close(); popups.remove(at: i)
        }
    }

    fileprivate func popupClosed(_ p: PopupWindow) {
        // Release on the next turn: we may be inside the popup's own close callback.
        DispatchQueue.main.async { self.popups.removeAll { $0 === p } }
    }
}

/// The web view subclass: accepts the first mouse click even when the panel isn't key,
/// so a single click lands in ChatGPT immediately.
final class CompanionWebView: WKWebView {
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
}

/// Avoids a retain cycle between WKUserContentController and its handler.
final class WeakScriptHandler: NSObject, WKScriptMessageHandler {
    weak var target: WKScriptMessageHandler?
    init(_ t: WKScriptMessageHandler) { target = t }
    func userContentController(_ ucc: WKUserContentController, didReceive message: WKScriptMessage) {
        target?.userContentController(ucc, didReceive: message)
    }
}

/// Window for sign-in popups (e.g. "Continue with Apple/Microsoft").
final class PopupWindow: NSObject, NSWindowDelegate, WKUIDelegate {
    let window: NSWindow
    let webView: WKWebView
    weak var controller: WebController?

    init(configuration: WKWebViewConfiguration, parent: NSWindow?, controller: WebController) {
        self.controller = controller
        webView = WKWebView(frame: NSRect(x: 0, y: 0, width: 500, height: 640), configuration: configuration)
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 500, height: 640),
                          styleMask: [.titled, .closable, .resizable], backing: .buffered, defer: false)
        super.init()
        webView.uiDelegate = self
        webView.navigationDelegate = controller
        window.contentView = webView
        window.isReleasedWhenClosed = false
        window.delegate = self
        window.title = "Sign in"
        window.level = NSWindow.Level(rawValue: (parent?.level.rawValue ?? NSWindow.Level.floating.rawValue) + 1)
        window.collectionBehavior = [.moveToActiveSpace, .fullScreenAuxiliary]
        if let p = parent { window.setFrameOrigin(NSPoint(x: p.frame.midX - 250, y: p.frame.midY - 320)) } else { window.center() }
        if #available(macOS 14.0, *) { NSApp.activate() } else { NSApp.activate(ignoringOtherApps: true) }
        window.makeKeyAndOrderFront(nil)
    }

    func close() { window.orderOut(nil) }
    func webViewDidClose(_ webView: WKWebView) { window.close() }
    func windowWillClose(_ notification: Notification) { controller?.popupClosed(self) }
}

/// Saves and restores the general pasteboard around a programmatic paste.
struct PasteboardSnapshot {
    private var items: [[NSPasteboard.PasteboardType: Data]] = []
    init(_ pb: NSPasteboard) {
        for item in pb.pasteboardItems ?? [] {
            var d: [NSPasteboard.PasteboardType: Data] = [:]
            for t in item.types { if let data = item.data(forType: t) { d[t] = data } }
            items.append(d)
        }
    }
    func restore(to pb: NSPasteboard) {
        pb.clearContents()
        guard !items.isEmpty else { return }
        let objs: [NSPasteboardItem] = items.map { d in
            let it = NSPasteboardItem()
            for (t, data) in d { it.setData(data, forType: t) }
            return it
        }
        pb.writeObjects(objs)
    }
}
