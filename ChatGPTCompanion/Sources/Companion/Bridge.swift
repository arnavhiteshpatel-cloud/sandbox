/// JavaScript injected into chatgpt.com (main frame, document start).
/// It only *reads* the page and forwards a few UI events to the native app; it never
/// touches credentials, cookies, storage or network requests.
///
/// MAINTENANCE: if ChatGPT changes its page structure, the selector lists below are the
/// only things that may need updating. Every feature degrades gracefully when a selector
/// stops matching (e.g. "new chat" falls back to loading https://chatgpt.com/).
enum Bridge {
    static let script = #"""
(() => {
  if (window.__companion) return;
  const post = (m) => { try { window.webkit.messageHandlers.companion.postMessage(m); } catch (e) {} };
  const onChatGPT = () => /(^|\.)chatgpt\.com$|(^|\.)openai\.com$/.test(location.hostname);

  const COMPOSER = [
    '#prompt-textarea',
    'div[contenteditable="true"][data-composer-input]',
    '[data-composer-input][contenteditable="true"]',
    'form[data-chatgpt-composer] div[contenteditable="true"]',
    'div.ProseMirror[contenteditable="true"]',
    'div[contenteditable="true"][role="textbox"]',
    'form textarea:not([disabled])',
    'main textarea:not([disabled])'
  ];
  const ASSISTANT = [
    '[data-message-author-role="assistant"]',
    '[data-response-body]',
    'h4[data-conversation-role="assistant"]',
    '[data-content-search-unit-key*=":assistant"]'
  ];
  const OVERLAY = [
    '[role="dialog"]:not([aria-hidden="true"])', '[role="alertdialog"]', '[role="menu"]',
    '[role="listbox"]', '[data-radix-popper-content-wrapper]', '[data-state="open"][role="tooltip"] ~ [role="menu"]'
  ].join(',');

  const visible = (el) => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  function composer() {
    for (const s of COMPOSER) {
      for (const el of document.querySelectorAll(s)) { if (visible(el)) return el; }
    }
    return null;
  }
  function caretToEnd(el) {
    try {
      if (el.isContentEditable) {
        const r = document.createRange(); r.selectNodeContents(el); r.collapse(false);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r);
      } else if (typeof el.setSelectionRange === 'function') {
        const n = el.value.length; el.setSelectionRange(n, n);
      }
    } catch (e) {}
  }
  let focusTimer = null;
  function focusComposer(attempt) {
    attempt = attempt || 0;
    clearTimeout(focusTimer);
    const el = composer();
    if (el) {
      if (document.activeElement !== el && !el.contains(document.activeElement)) {
        el.focus({ preventScroll: true });
        caretToEnd(el);
      }
      return true;
    }
    if (attempt < 50) focusTimer = setTimeout(() => focusComposer(attempt + 1), 100);
    return false;
  }
  function overlayOpen() {
    for (const el of document.querySelectorAll(OVERLAY)) { if (visible(el)) return true; }
    return false;
  }
  function clickFirst(selectors, re) {
    for (const s of selectors) {
      for (const el of document.querySelectorAll(s)) {
        if (!visible(el)) continue;
        if (re && !re.test((el.getAttribute('aria-label') || '') + ' ' + (el.textContent || ''))) continue;
        el.click(); return true;
      }
    }
    return false;
  }
  function newChat() {
    return clickFirst(['a[data-testid="create-new-chat-button"]', '[data-testid="create-new-chat-button"]',
                       'a[aria-label="New chat"]', 'button[aria-label="New chat"]']);
  }
  function toggleSidebar() {
    return clickFirst(['[data-testid="open-sidebar-button"]', '[data-testid="close-sidebar-button"]',
                       'button[aria-label="Open sidebar"]', 'button[aria-label="Close sidebar"]',
                       'button[aria-label*="sidebar" i]']);
  }
  function dictate() {
    return clickFirst(['button[aria-label="Dictate"]', 'button[aria-label="Dictate button"]',
                       'button[aria-label*="dictat" i]', 'button[aria-label="Submit dictation"]',
                       'button[aria-label="Stop dictation"]']);
  }
  function assistantCount() {
    for (const s of ASSISTANT) { const n = document.querySelectorAll(s).length; if (n) return n; }
    return 0;
  }
  function streaming() {
    if (document.querySelector('[data-talvt-turn-state="in_progress"]')) return true;
    for (const el of document.querySelectorAll('[data-testid="stop-button"], button[aria-label="Stop"], button[aria-label="Stop generating"], button[aria-label="Stop streaming"]')) {
      if (visible(el)) return true;
    }
    return false;
  }

  // Escape: hide the window unless the page has a menu/dialog open or another field is being edited.
  window.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || e.isComposing || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
    if (overlayOpen()) return;
    const ae = document.activeElement, c = composer();
    if (ae && c && ae !== c && !c.contains(ae) && ae !== document.body &&
        (ae.tagName === 'TEXTAREA' || ae.tagName === 'INPUT' || ae.isContentEditable)) return;
    e.preventDefault(); e.stopPropagation();
    post({ type: 'escape' });
  }, true);

  // Assistant activity (used for "expand when ChatGPT responds"). Throttled; zero cost when idle.
  function watch() {
    if (!onChatGPT()) return;
    let last = assistantCount(), href = location.href, since = Date.now(), pending = false, wasStreaming = false;
    const check = () => {
      pending = false;
      if (location.href !== href) { href = location.href; since = Date.now(); last = assistantCount(); wasStreaming = false; return; }
      const n = assistantCount(), s = streaming();
      if ((s && !wasStreaming) || (n > last && Date.now() - since > 2000)) post({ type: 'assistant' });
      last = n; wasStreaming = s;
    };
    new MutationObserver(() => { if (!pending) { pending = true; setTimeout(check, 400); } })
      .observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-talvt-turn-state', 'aria-label'] });
  }

  window.__companion = { focusComposer, newChat, toggleSidebar, dictate, overlayOpen, composer, streaming, version: 1 };
  const ready = () => { post({ type: 'ready', host: location.hostname }); watch(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready, { once: true }); else ready();
})();
"""#
}
