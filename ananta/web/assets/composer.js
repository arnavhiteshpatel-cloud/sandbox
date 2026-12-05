// The message composer: a growing text field, a microphone for dictation (or for opening voice mode), and send.
// Enter sends and Shift+Enter adds a line on devices with a keyboard; on touch devices Return adds a line.
import { h, autogrow, finePointer, toast, fmtElapsed } from './ui.js';
import { icon } from './icons.js';
import { Recorder, transcribe, voiceAvailability, lowConfidenceWords, player } from './audio.js';
import { prefs } from './store.js';
import { go } from './router.js';

/**
 * opts: {placeholder, onSend(text, via), micMode: 'dictate'|'voice-mode', voiceHref, big, label, initial}
 * Returns {el, textarea, focus(), setText(t), setBusy(busy, onStop)}
 */
export function composer(opts) {
  const { placeholder = 'Write what is on your mind…', onSend, micMode = 'dictate', voiceHref = '/voice', big = false, label = 'Your message' } = opts;
  const ta = h('textarea.composer-input', { rows: big ? 3 : 1, placeholder, 'aria-label': label, enterkeyhint: 'send', autocomplete: 'off', spellcheck: 'true' });
  if (opts.initial) ta.value = opts.initial;
  const fit = autogrow(ta);
  let via = 'text';
  let busy = false, stopFn = null;

  const status = h('div.composer-status', { 'aria-live': 'polite' });
  const meter = h('span.mic-meter', { 'aria-hidden': 'true' });
  const mic = h('button.mic-btn' + (big ? '.mic-big' : ''), { type: 'button', 'aria-label': micMode === 'voice-mode' ? 'Speak — open voice mode' : 'Dictate', title: micMode === 'voice-mode' ? 'Speak' : 'Dictate' },
    meter, icon('mic', { size: big ? 26 : 20 }));
  const send = h('button.send-btn', { type: 'button', 'aria-label': 'Send', title: 'Send (Enter)', disabled: true }, icon('send', { size: 20 }));

  const sync = () => {
    send.disabled = busy ? false : !ta.value.trim();
    send.classList.toggle('is-stop', busy);
    send.setAttribute('aria-label', busy ? 'Stop the reply' : 'Send');
    send.title = busy ? 'Stop' : 'Send (Enter)';
    send.replaceChildren(icon(busy ? 'stop' : 'send', { size: 20 }));
  };
  ta.addEventListener('input', sync);

  function submit() {
    if (busy) return;
    const text = ta.value.trim();
    if (!text) return;
    player().unlock();   // allow a spoken reply later (iOS needs a tap)
    onSend(text, via);
    ta.value = '';
    via = 'text';
    status.replaceChildren();
    fit();
    sync();
  }
  send.addEventListener('click', () => { if (busy) { stopFn && stopFn(); } else submit(); });
  ta.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && finePointer()) { e.preventDefault(); submit(); }
  });

  // ---------------------------------------------------------------- microphone
  let rec = null;
  let avail = null;
  voiceAvailability().then((a) => {
    avail = a;
    mic.classList.toggle('unavailable', !a.input);
    if (!a.input) mic.title = a.inputNote;
  });

  async function startDictation() {
    rec = new Recorder({
      autoEnd: prefs().autoEnd, silenceSec: prefs().silenceSec,
      onTick: ({ level, elapsed }) => {
        meter.style.setProperty('--level', level.toFixed(3));
        const t = status.querySelector('.rec-time');
        if (t) t.textContent = fmtElapsed(elapsed);
      },
      onAutoStop: () => finishDictation(),
    });
    try {
      await rec.start();
    } catch (e) {
      rec = null;
      toast(e.name === 'NotAllowedError' ? 'Microphone permission was not given. You can allow it in the browser’s site settings.' : 'Could not start the microphone: ' + e.message, { timeout: 6000 });
      return;
    }
    player().unlock();
    mic.classList.add('recording');
    mic.setAttribute('aria-label', 'Finish dictation');
    mic.setAttribute('aria-pressed', 'true');
    status.replaceChildren(h('span.rec-dot', { 'aria-hidden': 'true' }), h('span', 'Microphone on — listening '), h('span.rec-time', '0:00'),
      h('span.muted', ' · tap the microphone when you’re done'));
  }

  async function finishDictation() {
    if (!rec) return;
    const r = rec; rec = null;
    mic.classList.remove('recording');
    mic.setAttribute('aria-pressed', 'false');
    mic.setAttribute('aria-label', 'Dictate');
    meter.style.setProperty('--level', '0');
    const blob = await r.stop();
    if (!blob || blob.size < 1200) { status.replaceChildren(h('span.muted', 'Nothing was recorded.')); return; }
    status.replaceChildren(h('span.breath.small-breath', { 'aria-hidden': 'true' }), h('span', 'Transcribing…'));
    mic.disabled = true;
    try {
      const res = await transcribe(blob);
      const text = (res.text || '').trim();
      if (!text) { status.replaceChildren(h('span.muted', 'No words were recognised. Try again a little closer to the microphone.')); return; }
      const before = ta.value && !/\s$/.test(ta.value) ? ta.value + ' ' : ta.value;
      ta.value = before + text;
      via = 'voice';
      fit(); sync();
      ta.focus();
      const unsure = lowConfidenceWords(res);
      status.replaceChildren(unsure.length
        ? h('span', 'Please check: ', unsure.map((w, i) => [i ? ', ' : '', h('mark.unsure', w)]), h('span.muted', ' — these words may have been misheard.'))
        : (res.low_confidence === true ? h('span.muted', 'Some words may have been misheard — please check before sending.') : h('span.muted', 'Transcribed. Edit if needed, then send.')));
    } catch (e) {
      status.replaceChildren(h('span', 'Transcription failed: ' + e.message));
    } finally {
      mic.disabled = false;
    }
  }

  mic.addEventListener('click', async () => {
    if (micMode === 'voice-mode') { player().unlock(); go(voiceHref); return; }
    if (avail && !avail.input) { toast(avail.inputNote, { timeout: 7000, action: { label: 'Settings', run: () => go('/settings?s=voice') } }); return; }
    if (rec) finishDictation(); else startDictation();
  });

  const el = h('div.composer' + (big ? '.composer-big' : ''),
    h('div.composer-box', ta, h('div.composer-actions', mic, send)),
    status);

  return {
    el, textarea: ta,
    focus: () => ta.focus({ preventScroll: true }),
    setText(t) { ta.value = t; fit(); sync(); },
    setBusy(b, onStop = null) { busy = b; stopFn = onStop; sync(); },
    destroy() { if (rec) rec.cancel(); rec = null; },
  };
}

/**
 * "What would help right now?" — an optional choice for one turn (listen / think / scripture / practical). Nothing
 * is chosen by default: then Ananta judges. Returns {el, value(), reset()}.
 */
export function stanceChooser({ stances }) {
  let value = null;
  const label = h('span.stance-label', { id: 'stance-' + Math.random().toString(36).slice(2, 7) }, 'What would help right now?');
  const buttons = stances.map((s) => h('button.stance-chip', { type: 'button', 'aria-pressed': 'false', title: s.hint, 'data-stance': s.id,
    onclick: () => set(value === s.id ? null : s.id) }, s.label));
  function set(v) {
    value = v;
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.stance === v)));
  }
  const el = h('div.stance', { role: 'group', 'aria-labelledby': label.id }, label, h('div.stance-chips', buttons),
    h('span.sr-only', 'Optional. Leave unselected and Ananta will judge.'));
  return { el, value: () => value, reset: () => set(null) };
}
