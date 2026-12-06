// First run: three gentle screens — what Ananta is (and is not), privacy, and optional preferences.
import { h, button, pushOverlay, removeOverlay } from './ui.js';
import { mark, icon } from './icons.js';
import { state, saveSettings } from './store.js';
import { REGIONS, TRADITIONS } from './names.js';

export function showOnboarding() {
  const root = document.getElementById('sheet-root');
  const prevFocus = document.activeElement;
  let step = 0;
  const region = h('select.select', { 'aria-label': 'Region' }, REGIONS.map((r) => h('option', { value: r.value, selected: (state.settings.region || '') === r.value }, r.label)));
  const trad = h('select.select', { 'aria-label': 'Tradition' }, TRADITIONS.map((t) => h('option', { value: t, selected: (state.settings.tradition || '') === t }, t || 'No preference')));

  const screens = [
    () => h('div.onb-screen',
      h('div.onb-mark', mark({ size: 56 })),
      h('h1.onb-title.serif', 'Welcome to Ananta'),
      h('p.onb-lead', 'A quiet companion for reflection, grounded in the sacred texts of the Hindu traditions.'),
      h('ul.onb-points',
        h('li', icon('book', { size: 20 }), h('span', h('strong', 'Grounded in the texts. '), 'Every reply shows its sources. While a reply is being written you see a draft; when it is finished, its quotations and verse references are checked against the texts by the program, and words that are not in the texts are labelled. Paraphrases are checked only roughly, so open the sources.')),
        h('li', icon('flame', { size: 20 }), h('span', h('strong', 'A companion, not Bhagwan. '), 'Ananta is a computer program. It is told never to speak for God, and it is not a guru; if it ever seems to, it is wrong.')),
        h('li', icon('chat', { size: 20 }), h('span', h('strong', 'Not a replacement for people. '), 'Your family, friends, teachers — and doctors or counsellors when you need them — matter more. If it sees signs that you may be in danger, Ananta shows helplines, but it can miss them. If you are in danger, call your local emergency number.')))),
    () => h('div.onb-screen',
      h('div.onb-mark', icon('lock', { size: 44 })),
      h('h1.onb-title.serif', 'Everything stays here'),
      h('p.onb-lead', 'Ananta runs on your own Mac, not in the cloud. Your words are not sent over the internet.'),
      h('ul.onb-points',
        h('li', icon('check', { size: 20 }), h('span', 'Conversations, notes and your journal are stored only on your Mac. You can export or erase them at any time in Settings.')),
        h('li', icon('check', { size: 20 }), h('span', h('strong', 'Private sessions '), 'save nothing at all.')),
        h('li', icon('check', { size: 20 }), h('span', 'Memory across conversations is off unless you turn it on, and you approve each thing it keeps.')))),
    () => h('div.onb-screen',
      h('div.onb-mark', mark({ size: 56 })),
      h('h1.onb-title.serif', 'A little about you'),
      h('p.onb-lead', 'Both are optional and can be changed later in Settings.'),
      h('label.field', h('span.field-label', 'Where are you?'), region, h('span.field-hint', 'So that, if you ever need it, Ananta shows helplines that work where you live.')),
      h('label.field', h('span.field-label', 'Do you follow a particular tradition?'), trad, h('span.field-hint', 'Ananta will lean towards your tradition’s readings, while staying fair to others.'))),
  ];

  const body = h('div.onb-body');
  const dots = h('div.onb-dots', { 'aria-hidden': 'true' }, screens.map(() => h('span')));
  const backBtn = button('Back', () => show(step - 1), { cls: 'btn btn-quiet' });
  const nextBtn = button('Continue', () => (step < screens.length - 1 ? show(step + 1) : finish()), { cls: 'btn btn-primary' });
  const panel = h('div.onb-panel', { role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Welcome to Ananta', tabindex: '-1' }, body, h('div.onb-foot', backBtn, dots, nextBtn));
  const wrap = h('div.onb-wrap', panel);
  // Keep Tab inside the dialog while it is open
  wrap.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const items = [...panel.querySelectorAll('button, select, a[href], input')].filter((x) => !x.disabled && x.offsetParent && getComputedStyle(x).visibility !== 'hidden');
    if (!items.length) return;
    const first = items[0], last = items[items.length - 1];
    if (e.shiftKey && (document.activeElement === first || document.activeElement === panel)) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  root.append(wrap);
  document.body.classList.add('has-sheet');
  requestAnimationFrame(() => wrap.classList.add('open'));

  function show(i) {
    step = Math.max(0, Math.min(screens.length - 1, i));
    body.replaceChildren(screens[step]());
    backBtn.style.visibility = step ? 'visible' : 'hidden';
    nextBtn.querySelector('span').textContent = step === screens.length - 1 ? 'Begin' : 'Continue';
    [...dots.children].forEach((d, j) => d.classList.toggle('on', j === step));
    // Start with the dialog itself focused (no ring on a button nobody has touched yet);
    // after that keep focus on a visible control so keyboard users never lose their place.
    if (!panel.contains(document.activeElement)) panel.focus({ preventScroll: true });
    else if (document.activeElement === backBtn && !step) nextBtn.focus({ preventScroll: true });
  }
  async function finish() {
    nextBtn.disabled = true;
    try { await saveSettings({ onboarded: true, region: region.value, tradition: trad.value }); } catch { /* try again next time */ }
    close();
  }
  function close() {
    removeOverlay(skip);
    wrap.classList.remove('open');
    setTimeout(() => { wrap.remove(); if (!root.children.length) document.body.classList.remove('has-sheet'); }, 300);
    prevFocus && prevFocus.focus && prevFocus.focus();
  }
  // Esc moves on gently rather than dismissing for good: onboarding is shown again next time until finished.
  const skip = () => close();
  skip.persistent = true;
  pushOverlay(skip);
  show(0);
}
