// Voice mode: a quiet full-screen space to speak and listen.
// States: idle → listening → transcribing → (review) → thinking → speaking → idle.
// The microphone is opened only after the person taps. Tap-to-talk releases it the moment listening ends.
// Hands-free conversation keeps it open (with a visible "Microphone on" pill) until the person ends the
// conversation, leaves voice mode or the page is hidden: Ananta then listens again after each reply, ends a turn
// at a pause, and stops speaking when the person starts talking (barge-in).
// Replies start speaking before they are complete: plain sentences in Ananta's own words are spoken from the
// streamed draft; anything quoting or citing scripture waits for the verified reply (see SpeechPlayer).
import { h, button, iconButton, toast, fmtElapsed, escapeHtml, $ } from './ui.js';
import { icon, mark } from './icons.js';
import { get, post } from './api.js';
import { state, prefs, setPref, rememberPrivate } from './store.js';
import { go } from './router.js';
import { Recorder, MicSession, BargeIn, transcribe, voiceAvailability, lowConfidenceWords, player, INSECURE_NOTE, micSupport, languageSelect } from './audio.js';
import { startTurn, getTurn } from './turns.js';
import { STAGES, STT_LANGUAGES, langName } from './names.js';
import { renderText, wireCitations, crisisCard, sourcesList, explainError } from './render.js';

export async function voiceView(ctx) {
  let cid = ctx.query.get('c') || null;
  let convTitle = '';
  if (cid) {
    try { const c = await get(`/api/conversations/${encodeURIComponent(cid)}`); convTitle = c.title; }
    catch { cid = null; }
  }
  const avail = await voiceAvailability(true);
  const p = player();

  let mode = 'idle';
  let rec = null;
  let lastBlob = null;
  let turn = null, offTurn = null;
  let tick = null;
  let replyData = { citations: [], notes: {} };
  let session = null;          // the open microphone of a hands-free conversation
  let offBarge = null;         // barge-in watcher while Ananta speaks
  let interrupted = null;      // the turn whose speech the person cut short
  let relisten = 0;
  const handsFree = () => !!prefs().handsFree;

  // ---------------------------------------------------------------- elements
  const ring = h('span.orb-ring', { 'aria-hidden': 'true' });
  const core = h('span.orb-core', icon('mic', { size: 40 }));
  const orb = h('button.orb', { type: 'button', 'aria-label': 'Start listening' }, h('span.orb-halo', { 'aria-hidden': 'true' }), ring, core);
  const label = h('p.voice-label.serif', { 'aria-live': 'polite' });
  const sub = h('p.voice-sub');
  const controls = h('div.voice-controls');
  const panel = h('div.voice-panel');
  const careSlot = h('div.voice-care');
  const micText = h('span', 'Microphone on');
  const micPill = h('div.mic-pill', { hidden: true, role: 'status' }, h('span.rec-dot', { 'aria-hidden': 'true' }), micText);
  const convLink = h('a.btn.btn-quiet.btn-small.voice-conv', { href: cid ? `#/c/${encodeURIComponent(cid)}` : '#/conversations', hidden: !cid }, icon('text', { size: 16 }), h('span', 'Show conversation'));
  const closeBtn = iconButton('close', 'Leave voice mode', () => go(cid ? `/c/${encodeURIComponent(cid)}` : '/'));

  const page = h('div.voice-page',
    h('header.voice-head', closeBtn, micPill, convLink),
    h('div.voice-center', h('div.voice-brand', mark({ size: 22 }), h('span', convTitle && convTitle !== 'New conversation' ? convTitle : 'Voice')),
      orb, label, sub, controls),
    careSlot, panel);

  // ---------------------------------------------------------------- state rendering
  function set(m, opts = {}) {
    mode = m;
    page.dataset.state = m;
    controls.replaceChildren();
    clearInterval(tick);
    const live = !!(session && session.open);
    micPill.hidden = !(m === 'listening' || live);
    micText.textContent = live ? 'Microphone on · hands-free' : 'Microphone on';
    page.dataset.handsfree = live ? 'on' : 'off';
    orb.disabled = ['transcribing'].includes(m);
    let ic = 'mic';
    switch (m) {
      case 'unavailable':
        label.textContent = 'Voice input isn’t available here';
        sub.textContent = avail.inputNote;
        orb.disabled = true;
        controls.append(h('a.btn.btn-quiet', { href: cid ? `#/c/${encodeURIComponent(cid)}` : '#/' }, icon('text', { size: 18 }), h('span', 'Type instead')),
          micSupport().reason === 'insecure' ? h('a.btn.btn-quiet', { href: '#/settings?s=iphone' }, 'Use on iPhone') : h('a.btn.btn-quiet', { href: '#/settings?s=voice' }, 'Voice settings'));
        orb.setAttribute('aria-label', 'Voice input unavailable');
        break;
      case 'idle':
        if (handsFree()) {
          label.textContent = opts.after ? 'Tap to continue the conversation' : 'Tap to start a conversation';
          sub.textContent = opts.note || `Hands-free: Ananta replies when you pause for ${prefs().silenceSec} seconds, and listens again after speaking. Speak at any time to interrupt.`;
        } else {
          label.textContent = opts.after ? 'Tap to reply' : 'Tap to speak';
          sub.textContent = opts.note || (prefs().autoEnd
            ? `Ananta will finish listening after ${prefs().silenceSec} seconds of quiet.`
            : 'Take your time. Pause as long as you like — tap again when you are done.');
        }
        orb.setAttribute('aria-label', 'Start listening');
        controls.append(langPicker(), handsFreeSwitch());
        break;
      case 'listening': {
        ic = 'stop';
        label.textContent = live ? 'I’m listening' : 'Listening…';
        const t0 = Date.now();
        const drawT = () => {
          sub.textContent = `${fmtElapsed((Date.now() - t0) / 1000)} · ` + (live ? 'take your time; I’ll answer when you pause' : 'tap when you’re done');
        };
        drawT();
        tick = setInterval(drawT, 500);
        controls.append(button('Cancel', () => cancelListening(), { cls: 'btn btn-quiet btn-small' }));
        if (live) controls.append(endButton());
        orb.setAttribute('aria-label', 'Finish speaking');
        break;
      }
      case 'transcribing':
        ic = 'wave';
        label.textContent = 'Transcribing…';
        sub.textContent = 'Turning your words into text, on your Mac.';
        break;
      case 'review':
        ic = 'mic';
        label.textContent = 'Is this what you said?';
        sub.textContent = 'Edit anything that was misheard, then send.';
        orb.setAttribute('aria-label', 'Re-record');
        break;
      case 'thinking': {
        ic = 'wave';
        const draw = () => {
          const t = turn;
          if (!t) return;
          label.textContent = (STAGES[t.stage] || t.stage).replace(/^./, (c) => c.toUpperCase());
          const s = (Date.now() - t.startedAt) / 1000;
          sub.textContent = fmtElapsed(s) + (s > 40 ? ' · local models can take a few minutes' : '');
        };
        draw();
        tick = setInterval(draw, 1000);
        controls.append(button('Stop', () => { turn && turn.abort(); p.stop(); }, { cls: 'btn btn-quiet btn-small', icon: 'stop' }));
        if (live) controls.append(endButton());
        orb.setAttribute('aria-label', 'Ananta is thinking');
        break;
      }
      case 'speaking': case 'paused': {
        ic = m === 'speaking' ? 'pause' : 'play';
        label.textContent = m === 'speaking' ? 'Speaking' : (opts.blocked ? 'Ready to speak' : 'Paused');
        sub.textContent = opts.blocked ? 'Tap the circle to listen.'
          : m === 'speaking' && offBarge ? 'Speak at any time to interrupt.'
            : (p.chunks.length && !p.stream ? `Part ${Math.min(p.idx + 1, p.chunks.length)} of ${p.chunks.length}` : '');
        const speed = h('select.speed-select', { 'aria-label': 'Speaking speed' }, [0.8, 0.9, 1, 1.1, 1.2, 1.3].map((v) => h('option', { value: String(v), selected: Math.abs(p.speed() - v) < 0.01 }, `${v}×`)));
        speed.addEventListener('change', () => p.setSpeed(Number(speed.value)));
        controls.append(
          button(m === 'speaking' ? 'Pause' : 'Resume', () => p.toggle(), { cls: 'btn btn-small', icon: m === 'speaking' ? 'pause' : 'play' }),
          button('Stop', () => { interrupted = turn; p.stop(); afterSpeech(); }, { cls: 'btn btn-quiet btn-small', icon: 'stop' }),
          iconButton('replay', 'Replay from the start', () => p.replay()), speed);
        if (live) controls.append(endButton());
        orb.setAttribute('aria-label', m === 'speaking' ? 'Pause' : 'Resume');
        break;
      }
      case 'preparing':
        ic = 'wave';
        label.textContent = 'Preparing to speak…';
        sub.textContent = '';
        controls.append(button('Stop', () => { interrupted = turn; p.stop(); afterSpeech(); }, { cls: 'btn btn-quiet btn-small', icon: 'stop' }));
        if (live) controls.append(endButton());
        break;
      case 'error':
        ic = 'mic';
        label.textContent = opts.title || 'Something went wrong';
        sub.textContent = opts.message || '';
        if (opts.retry) controls.append(button('Try again', opts.retry, { cls: 'btn btn-small' }));
        controls.append(button('Start over', () => { panel.replaceChildren(); endConversation(); set('idle'); }, { cls: 'btn btn-quiet btn-small' }));
        break;
      default: break;
    }
    core.replaceChildren(icon(ic, { size: 40 }));
  }

  // The language the person will speak. Saved with the settings (extra.ui.sttLanguage), so it applies to
  // dictation in the composer and on their other devices too.
  function langPicker(onChange) {
    const sel = languageSelect(prefs().sttLanguage, (v) => { setPref('sttLanguage', v); onChange && onChange(v); }, 'Language you speak', { short: true });
    return h('label.voice-lang', h('span.muted', 'Language'), sel);
  }

  // ---------------------------------------------------------------- hands-free conversation
  function handsFreeSwitch() {
    const on = handsFree();
    return button(on ? 'Hands-free: on' : 'Hands-free: off', () => {
      setPref('handsFree', !on);
      if (on) endConversation();
      if (mode === 'idle') set('idle');
    }, { cls: 'btn btn-quiet btn-small', icon: 'wave', attrs: { 'aria-pressed': String(on), title: 'Hands-free conversation: Ananta listens again after each reply, and you can interrupt by speaking' } });
  }
  function endButton() {
    return button('End conversation', () => { endConversation(); p.stop(); if (rec) { rec.cancel(); rec = null; } set('idle', { after: true, note: 'The microphone is off.' }); },
      { cls: 'btn btn-quiet btn-small', icon: 'close' });
  }
  /** Closes the hands-free microphone (the conversation itself is kept). */
  function endConversation() {
    clearTimeout(relisten);
    stopBargeWatch();
    if (session) { const s = session; session = null; s.close(); }
    page.dataset.handsfree = 'off';
  }
  async function openSession() {
    if (session && session.open) return session;
    session = new MicSession();
    try {
      await session.start();
    } catch (e) {
      session = null;
      throw e;
    }
    session.on((f) => {
      if (f.closed && f.closed !== 'closed') {   // the microphone went away underneath us
        session = null;
        stopBargeWatch();
        if (rec) { rec.cancel(); rec = null; }
        if (mode === 'listening') set('idle', { note: 'The microphone stopped. Tap to start again.' });
      }
    });
    return session;
  }

  // Barge-in: while Ananta speaks in a hands-free conversation, the person's voice stops it. Recording starts
  // at the first loud moment so the first words are kept; if it was only a cough (or echo), it is dropped.
  function startBargeWatch() {
    if (offBarge || !session || !session.open || prefs().bargeIn === false) return;
    const b = new BargeIn();
    let pre = null;
    session.boost = 2;     // Ananta's own voice can leak back past echo cancellation: a higher bar while it speaks
    const off = session.on((f) => {
      if (f.closed) return;
      const r = b.frame(f.speaking, f.ms);
      if (r === 'onset') {
        pre = new Recorder({ session, autoEnd: true, silenceSec: prefs().silenceSec, onAutoStop: () => finishListening() });
        pre.start().catch(() => { pre = null; });
      } else if (r === 'cancel') {
        if (pre) pre.cancel();
        pre = null;
      } else if (r === 'confirm') {
        const keep = pre;
        pre = null;
        stopBargeWatch();
        interrupted = turn;
        p.stop();
        if (turn && !turn.done) toast('Stopped speaking — I’m listening.');
        if (keep) {
          rec = keep;
          rec.onTick = ({ level }) => page.style.setProperty('--level', level.toFixed(3));
          set('listening');
        } else startListening();
      }
    });
    offBarge = () => { off(); session && (session.boost = 1); if (pre) { pre.cancel(); pre = null; } };
  }
  function stopBargeWatch() { if (offBarge) { const o = offBarge; offBarge = null; o(); } }

  /** After a reply has been spoken (or stopped): listen again in a hands-free conversation, else wait for a tap. */
  function afterSpeech() {
    stopBargeWatch();
    if (session && session.open && handsFree()) {
      set('idle', { after: true, note: 'Listening again in a moment…' });
      clearTimeout(relisten);
      relisten = setTimeout(() => { if (mode === 'idle' && session && session.open) startListening(); }, 700);
    } else set('idle', { after: true });
  }

  // ---------------------------------------------------------------- listening
  async function startListening() {
    clearTimeout(relisten);
    stopBargeWatch();
    p.stop();
    p.unlock();
    panel.replaceChildren();
    const hf = handsFree();
    try {
      if (hf) await openSession();        // inside the tap on first use: iOS needs the gesture
      else endConversation();
    } catch (e) {
      set('error', { title: 'The microphone could not start', message: e.name === 'NotAllowedError' ? 'Permission was not given. Allow the microphone for this site in your browser settings, then try again.' : e.message });
      return;
    }
    rec = new Recorder({
      session: hf ? session : null,
      autoEnd: hf || prefs().autoEnd, silenceSec: prefs().silenceSec,
      idleSec: hf ? 45 : 0,               // nobody spoke for 45 s: pause the conversation and close the microphone
      onTick: ({ level }) => page.style.setProperty('--level', level.toFixed(3)),
      onAutoStop: () => finishListening(),
      onIdle: () => { cancelListening(); endConversation(); set('idle', { after: true, note: 'Paused, and the microphone is off. Tap when you want to continue.' }); },
    });
    try {
      await rec.start();
    } catch (e) {
      rec = null;
      set('error', { title: 'The microphone could not start', message: e.name === 'NotAllowedError' ? 'Permission was not given. Allow the microphone for this site in your browser settings, then try again.' : e.message });
      return;
    }
    set('listening');
  }
  function cancelListening() {
    if (rec) rec.cancel();
    rec = null;
    page.style.setProperty('--level', '0');
    set('idle');
  }
  async function finishListening() {
    if (!rec) return;
    const r = rec; rec = null;
    page.style.setProperty('--level', '0');
    set('transcribing');
    const blob = await r.stop();
    if (!blob || blob.size < 1200) {
      if (session && session.open) { startListening(); return; }   // hands-free: just listen again
      set('idle'); toast('Nothing was recorded.'); return;
    }
    lastBlob = blob;
    await runTranscription(blob);
  }
  async function runTranscription(blob) {
    set('transcribing');
    try {
      const res = await transcribe(blob);
      const text = (res.text || '').trim();
      if (!text && session && session.open) { startListening(); return; }   // hands-free: just listen again
      if (!text) { set('error', { title: 'No words were heard', message: res.note === 'no speech detected' ? 'The recording was silent. Check the microphone and try again.' : 'Try again, a little closer to the microphone.' }); return; }
      if (prefs().reviewTranscript && !(session && session.open)) review(text, res);
      else send(text);
    } catch (e) {
      set('error', { title: 'Transcription failed', message: e.message, retry: () => runTranscription(blob) });
    }
  }

  // ---------------------------------------------------------------- transcript review
  function review(text, res) {
    set('review');
    const unsure = lowConfidenceWords(res).filter((w) => w.split(/\s+/).length <= 4);
    const details = (res.low_confidence_detail || []).filter((d) => d.suggestion);
    const box = h('div.transcript', { contenteditable: 'true', role: 'textbox', 'aria-multiline': 'true', 'aria-label': 'Transcript — edit before sending', spellcheck: 'true' });
    let html = escapeHtml(text);
    for (const w of [...new Set(unsure)].sort((a, b) => b.length - a.length)) {
      const re = new RegExp(`(^|[^\\p{L}\\p{M}])(${escapeHtml(w).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})(?=$|[^\\p{L}\\p{M}])`, 'giu');
      html = html.replace(re, '$1<mark class="unsure" title="This may have been misheard">$2</mark>');
    }
    box.innerHTML = html;
    const sugg = details.length ? h('div.suggestions', h('span.small.muted', 'Did you mean: '),
      details.map((d) => h('button.chip-btn', { type: 'button', onclick: (e) => {
        const marks = [...box.querySelectorAll('mark')].filter((m) => m.textContent.toLowerCase() === d.text.toLowerCase());
        if (marks.length) marks.forEach((m) => m.replaceWith(document.createTextNode(d.suggestion)));
        else box.textContent = box.textContent.replace(d.text, d.suggestion);
        e.currentTarget.remove();
      } }, `${d.suggestion}`, h('span.faint', ` for “${d.text}”`)))) : null;
    const sendBtn = button('Send', () => { const t = box.innerText.replace(/\s+\n/g, '\n').trim(); if (t) send(t); }, { cls: 'btn btn-primary', icon: 'send' });
    // Heard in the wrong language (Gujarati transcribed as Hindi, say)? Choose the language and the same recording
    // is transcribed again — no need to speak twice.
    const chosen = prefs().sttLanguage;
    const heard = !chosen && res.language ? (STT_LANGUAGES.find((l) => l.value === res.language) || {}).short || langName(res.language) || res.language : '';
    const langRow = h('div.review-lang',
      heard ? h('span.small.muted', `Heard as ${heard}. Not right?`) : h('span.small.muted', 'Wrong language?'),
      langPicker(() => { if (lastBlob) runTranscription(lastBlob); }));
    panel.replaceChildren(h('div.review-card',
      unsure.length ? h('p.small.review-hint', h('mark.unsure', 'Highlighted'), ' words may have been misheard — tap to correct them.') : null,
      box, sugg, langRow,
      h('div.row.end', button('Re-record', () => { panel.replaceChildren(); startListening(); }, { cls: 'btn btn-quiet', icon: 'replay' }), sendBtn)));
    box.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && window.matchMedia('(pointer: fine)').matches) { e.preventDefault(); sendBtn.click(); } });
    setTimeout(() => sendBtn.focus({ preventScroll: true }), 50);
  }

  // ---------------------------------------------------------------- sending + reply
  async function send(text) {
    panel.replaceChildren(h('div.voice-said', h('span.caps', 'You said'), h('p.serif', text)));
    careSlot.replaceChildren();
    if (!cid) {
      try {
        const conv = await post('/api/conversations', prefs().privateDefault ? { private: true } : {});
        if (conv.private) rememberPrivate(conv);
        cid = conv.id;
        history.replaceState(null, '', `#/voice?c=${encodeURIComponent(cid)}`);
        convLink.href = `#/c/${encodeURIComponent(cid)}`;
        convLink.hidden = false;
      } catch (e) {
        set('error', { title: 'Could not start a conversation', message: e.message, retry: () => send(text) });
        return;
      }
    }
    turn = startTurn(cid, text, { via: 'voice' });
    attach(turn);
  }

  function attach(t) {
    turn = t;
    interrupted = null;
    offTurn && offTurn();
    set('thinking');
    // speak the reply as it is written (plain sentences first; scripture waits for the verified text)
    const streaming = avail.output && !t.final;
    if (streaming) {
      p.startStream({ owner: 'voice' });
      if (t.safety && t.safety.level === 'crisis') p.closeGate();
      if (t.draft) p.streamDraft(t.draft);
    }
    const showCare = () => {
      if (!t.safety || careSlot.childElementCount) return;
      const card = crisisCard(t.safety.resources || [], { crisis: t.safety.level === 'crisis' });
      if (card) careSlot.append(card);
    };
    showCare();
    offTurn = t.listen((ev) => {
      if (ev.type === 'safety') { showCare(); if (ev.level === 'crisis' && p.stream) p.closeGate(); }
      if (ev.type === 'stage' && mode === 'thinking') set('thinking');
      if (ev.type === 'delta' && streaming && interrupted !== t) p.streamDraft(t.draft);
      if (ev.type === 'final') onFinal(ev);
      if (ev.type === 'error') {
        if (p.owner === 'voice') p.stop();
        if (interrupted !== t) set('error', { title: 'The reply could not be completed', message: explainError(ev.message).text, retry: () => send(t.content) });
      }
      if (ev.type === 'done' && ev.aborted && !t.final && interrupted !== t) { if (p.owner === 'voice') p.stop(); afterSpeech(); toast('Stopped.'); }
    });
  }

  function onFinal(f) {
    replyData = { citations: f.citations || [], notes: f.notes || {},
      used: f.verification && Array.isArray(f.verification.used) ? f.verification.used : undefined };
    // helplines come with the reply for a crisis and for abuse or violence alike
    if (!careSlot.childElementCount) {
      const card = crisisCard(f.resources || [], { crisis: !!f.crisis || f.risk === 'crisis' });
      if (card) careSlot.append(card);
    }
    const text = renderText(f.text, h('div.reply-text.serif'));
    const details = h('details.voice-reply', { open: !avail.output },
      h('summary', icon('chevronRight', { size: 16, cls: 'disclose' }), h('span', 'Read the reply')),
      h('div.inline-host', text), sourcesList(replyData));
    const said = panel.querySelector('.voice-said');
    if (interrupted && interrupted === turn) {       // the person cut this reply short: show it, don't speak it
      if (mode === 'listening' || mode === 'transcribing' || mode === 'review') return;
      panel.replaceChildren(...[said, details].filter(Boolean));
      return;
    }
    panel.replaceChildren(...[said, details].filter(Boolean));
    if (avail.output) {
      // the raw reply (with its citation markers) lets the server tell quoted scripture from Ananta's own words
      if (p.owner === 'voice' && p.stream) p.streamFinal(f.text);
      else p.speak(f.text, { owner: 'voice' });
    } else {
      set('idle', { after: true });
      sub.textContent = 'Spoken replies aren’t set up on your Mac yet — the reply is shown below.';
    }
  }
  wireCitations(panel, () => replyData, { onAsk: (t) => { state.prefill = t; go(cid ? `/c/${encodeURIComponent(cid)}` : '/'); },
    isPrivate: () => !!cid && cid.startsWith('p_') });

  const offPlayer = p.on((ev) => {
    if (ev.owner !== 'voice') return;
    const composing = turn && !turn.final && !turn.done;
    if (ev.state === 'preparing') { if (!composing) set('preparing'); }
    else if (ev.state === 'waiting') { if (composing) set('thinking'); }
    else if (ev.state === 'playing') { if (mode !== 'speaking') set('speaking'); startBargeWatch(); if (offBarge && mode === 'speaking') sub.textContent = 'Speak at any time to interrupt.'; }
    else if (ev.state === 'paused') { stopBargeWatch(); set('paused', { blocked: ev.blocked }); }
    else if (ev.state === 'ended') afterSpeech();
    else if (ev.state === 'error') { stopBargeWatch(); set('idle', { after: true }); sub.textContent = ev.message || 'Speech failed — the reply is shown below.'; panel.querySelector('details.voice-reply')?.setAttribute('open', ''); }
  });
  // A hidden page (screen locked, another app) ends a hands-free conversation: the microphone is not left open.
  const onHide = () => { if (document.hidden && session) { endConversation(); if (rec) { rec.cancel(); rec = null; } if (mode === 'listening') set('idle', { after: true, note: 'Paused while the page was hidden. Tap to continue.' }); } };
  document.addEventListener('visibilitychange', onHide);

  // ---------------------------------------------------------------- the circle
  orb.addEventListener('click', () => {
    if (mode === 'idle' || mode === 'error' || mode === 'review') { p.unlock(); startListening(); }
    else if (mode === 'listening') finishListening();
    else if (mode === 'speaking' || mode === 'paused') p.toggle();
  });
  const onKey = (e) => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
    if (typing || e.repeat) return;
    if (e.key === ' ' && document.activeElement?.tagName !== 'BUTTON') { e.preventDefault(); orb.click(); }
  };
  document.addEventListener('keydown', onKey);

  // initial state
  if (!avail.input) set('unavailable');
  else set('idle');
  const existing = cid && getTurn(cid);
  if (existing && !existing.done) attach(existing);

  return {
    el: page, title: 'Voice', topbar: false, bodyClass: 'is-voice',
    destroy() {
      if (rec) rec.cancel();
      rec = null;
      endConversation();
      document.removeEventListener('visibilitychange', onHide);
      clearInterval(tick);
      offTurn && offTurn();
      offPlayer();
      document.removeEventListener('keydown', onKey);
      if (p.owner === 'voice') p.stop();
    },
  };
}
