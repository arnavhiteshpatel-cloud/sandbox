// Conversation view: messages, streaming replies with honest stage + elapsed time, verified final text with
// citation chips, sources, the verification report, spoken playback and the crisis-support card.
import { h, iconButton, button, toast, fmtElapsed, fmtDuration, copyText, openSheet, confirmDialog, emptyState, $ } from './ui.js';
import { icon } from './icons.js';
import { get, post, patch, del } from './api.js';
import { state, forgetPrivate, rememberPrivate, voiceStatus } from './store.js';
import { go } from './router.js';
import { composer, stanceChooser } from './composer.js';
import { STANCES, findPractice, restNote, nextSession } from './wellbeing.js';
import { openUnderstanding } from './understanding.js';
import { getTurn, startTurn } from './turns.js';
import { renderText, wireCitations, sourcesList, verificationPanel, crisisCard, careNote, plainText, explainError } from './render.js';
import { STAGES } from './names.js';
import { player } from './audio.js';

// ------------------------------------------------------------------ support resources
const isCrisis = (x) => !!(x && (x.crisis || x.risk === 'crisis' || x.level === 'crisis'));

/**
 * Helplines that belong with a reply: whatever resources the server attached (crisis, abuse, violence), shown
 * again whenever the conversation is opened. With a risk flagged but no resources, a quiet "Show helplines" note.
 */
function careFor(meta) {
  const crisis = isCrisis(meta);
  const card = crisisCard(meta.resources || [], { crisis });
  if (card) return card;
  // 'unknown': the model could not assess the message; 'concern': deep distress, or harm to others, without danger
  // to the person. Either way a quiet link to helplines is offered rather than the full card.
  if (!crisis && !['elevated', 'unknown', 'concern'].includes(meta.risk)) return null;
  const slot = h('div.care-slot');
  slot.append(careNote(async () => {
    try {
      const c = crisisCard(await get('/api/resources'), { crisis });
      if (c) slot.replaceChildren(c);
    } catch (e) { toast(e.message); }
  }));
  return slot;
}

// ------------------------------------------------------------------ reply (final)
/** A finished assistant reply. meta: {citations, notes, verification, crisis, risk, resources, timing, model}. */
export function replyView(text, meta = {}, { onAsk = null, draftChanged = false, animate = false, isPrivate = false } = {}) {
  const data = { citations: meta.citations || [], notes: meta.notes || {},
    used: meta.verification && Array.isArray(meta.verification.used) ? meta.verification.used : undefined };
  const art = h('article.reply' + (animate ? '.fade-in' : ''), { 'aria-label': 'Ananta’s reply' });
  const care = careFor(meta);
  if (care) art.append(care);
  art.append(h('p.reply-voice', h('span', 'Ananta’s reflection'), h('span.reply-voice-note', ' — in its own words; scripture and commentary are in the sources')));
  const body = renderText(text, h('div.reply-text.serif'));
  art.append(body);
  const practice = meta.fallback ? null : findPractice(text, { crisis: isCrisis(meta) });
  if (practice) art.append(practiceCard(practice, { isPrivate }));
  wireCitations(art, () => data, { onAsk, isPrivate });

  const verify = h('div.reply-verify', { hidden: true }, verificationPanel(meta.verification, { draftChanged }),
    meta.fallback ? h('p.small.muted.reply-fallback', `This message was prepared in advance, because Ananta could not write a reply${meta.unavailable ? `: ${meta.unavailable}` : '.'}`) : null);
  const tools = h('div.reply-tools');
  const speakBtn = speakButton(text, art);
  const checkBtn = iconButton('shield', 'How this was checked', () => {
    verify.hidden = !verify.hidden;
    checkBtn.setAttribute('aria-expanded', String(!verify.hidden));
    checkBtn.classList.toggle('on', !verify.hidden);
  }, { attrs: { 'aria-expanded': 'false' } });
  const copyBtn = iconButton('copy', 'Copy reply', async () => {
    const src = data.citations.filter((c) => !data.used || data.used.map(String).includes(String(c.n)))
      .map((c) => `[${c.n}] ${c.label} — ${c.edition_title || ''}`).join('\n');
    const ok = await copyText(plainText(text) + (src ? `\n\nSources\n${src}` : ''));
    toast(ok ? 'Copied' : 'Could not copy');
  });
  tools.append(speakBtn, copyBtn, checkBtn);
  const t = meta.timing && meta.timing.total;
  if (t) tools.append(h('span.reply-timing', `${fmtDuration(t)}${meta.model && meta.model !== 'mock' ? ' · ' + (meta.model === 'external' ? 'external model' : meta.model) : ''}`));
  const foot = h('footer.reply-foot', tools, speechSlot(art), verify, sourcesList(data));
  art.append(foot);
  return art;
}

// ------------------------------------------------------------------ one practice, surfaced
/** The one concrete step the reply suggests, set apart so it is easy to find again. Only the reply's own words. */
function practiceCard(textOfPractice, { isPrivate }) {
  const save = isPrivate ? null : button('Keep in my journal', async (e) => {
    const b = e.currentTarget;
    b.disabled = true;
    try {
      await post('/api/journal', { title: 'A practice to try', text: textOfPractice });
      b.replaceChildren(icon('check', { size: 16 }), h('span', 'Kept in your journal'));
    } catch (err) { b.disabled = false; toast('Could not save: ' + err.message); }
  }, { cls: 'btn btn-small btn-quiet', icon: 'journal' });
  return h('aside.practice-card', { 'aria-label': 'One thing you could try' },
    h('p.practice-head', icon('flame', { size: 16 }), h('span', 'One thing you could try')),
    h('p.practice-text.serif', textOfPractice),
    h('div.row.tight', save, h('span.small.muted', 'Only if it feels right. There is no schedule to keep.')));
}

// ------------------------------------------------------------------ speech
let speechOwnerSeq = 0;
function speakButton(text, art) {
  const owner = 'r' + (++speechOwnerSeq);
  art.dataset.speechOwner = owner;
  const b = iconButton('speaker', 'Listen to this reply', async () => {
    const p = player();
    if (p.owner === owner && p.state !== 'idle' && p.state !== 'ended') { p.stop(); return; }
    const vs = await voiceStatus();
    if (!(vs.tts && vs.tts.ok)) { toast('Spoken replies aren’t set up on your Mac yet.', { action: { label: 'Settings', run: () => go('/settings?s=voice') } }); return; }
    p.unlock();
    p.speak(plainText(text), { owner });
  });
  b.classList.add('speak-btn');
  return b;
}

/** Inline speech controls that appear under a reply while it is being spoken. */
function speechSlot(art) {
  const slot = h('div.speech-slot', { hidden: true });
  const p = player();
  const stateText = h('span.speech-state');
  const pauseBtn = iconButton('pause', 'Pause', () => p.toggle());
  const speed = h('select.speed-select', { 'aria-label': 'Speaking speed' },
    [0.8, 0.9, 1, 1.1, 1.2, 1.3].map((s) => h('option', { value: String(s) }, `${s}×`)));
  speed.addEventListener('change', () => p.setSpeed(Number(speed.value)));
  slot.append(pauseBtn, iconButton('replay', 'Replay from the start', () => p.replay()), iconButton('stop', 'Stop', () => p.stop()), speed, stateText);
  const off = p.on((ev) => {
    if (!art.isConnected) { off(); return; }
    const mine = ev.owner === art.dataset.speechOwner;
    const btn = art.querySelector('.speak-btn');
    if (!mine || ev.state === 'idle') { slot.hidden = true; btn && btn.classList.remove('on'); return; }
    slot.hidden = false;
    btn && btn.classList.add('on');
    speed.value = String(p.speed());
    pauseBtn.replaceChildren(icon(ev.state === 'playing' ? 'pause' : 'play', { size: 20 }));
    pauseBtn.setAttribute('aria-label', ev.state === 'playing' ? 'Pause' : 'Resume');
    stateText.textContent = ev.state === 'preparing' ? 'Preparing speech…'
      : ev.state === 'playing' ? `Speaking ${ev.idx + 1} of ${ev.total}`
        : ev.state === 'paused' ? (ev.blocked ? 'Tap play to listen' : 'Paused')
          : ev.state === 'ended' ? 'Finished' : ev.state === 'error' ? (ev.message || 'Speech failed') : '';
  });
  return slot;
}

// ------------------------------------------------------------------ reply (in progress)
const UNVERIFIED = 'Unverified draft: not checked against sources';

function pendingReply(t, { onAsk, onDone, isPrivate = false }) {
  const art = h('article.reply.pending', { 'aria-busy': 'true', 'aria-label': 'Ananta is replying' });
  const careSlot = h('div.care-slot');
  const stageText = h('span.stage-text', STAGES[t.stage] || t.stage);
  const elapsed = h('span.stage-elapsed', fmtElapsed((Date.now() - t.startedAt) / 1000));
  const stage = h('div.stage-line', h('span.breath', { 'aria-hidden': 'true' }), stageText, elapsed);
  const slowNote = h('p.slow-note', { hidden: true },
    'Local models can take a few minutes on your Mac. You can keep reading in the ',
    h('a', { href: '#/library' }, 'Library'), ' — the reply will be waiting here.');
  // The text streams in before it is checked: say so while it is written (H7).
  const draftLabel = h('p.draft-label', { hidden: true }, icon('info', { size: 14 }),
    h('span', 'Draft — quotations and references are checked when it is finished'));
  const body = h('div.reply-text.serif.streaming');
  art.append(careSlot, stage, draftLabel, body, slowNote);
  const data = { citations: t.sources, notes: t.notes };
  wireCitations(art, () => data, { onAsk, isPrivate });

  const live = $('#chat-live');
  const announce = (s) => { if (live) live.textContent = s; };
  let raf = 0;
  let unfinished = false;      // ended without a checked final: the draft is no longer drawn
  // An error or Stop before the checked reply arrived: the draft is never shown as if it were a reply. It is folded
  // away under a clear label, without citation markers.
  const markUnverified = () => {
    if (unfinished) return;
    unfinished = true;
    cancelAnimationFrame(raf);
    raf = 0;
    draftLabel.remove();
    if (!t.draft || !t.draft.trim()) { body.remove(); return; }
    body.replaceWith(h('details.unverified-draft',
      h('summary', icon('info', { size: 16 }), h('span', UNVERIFIED)),
      h('p.small.muted', 'The reply stopped before its quotations and references were checked against the texts. Do not rely on it as a quotation of scripture.'),
      renderText(plainText(t.draft), h('div.reply-text.serif'))));
  };
  const drawDraft = () => {
    raf = 0;
    if (unfinished) return;
    draftLabel.hidden = false;
    renderText(t.draft, body);
    // the caret sits at the end of the last line, not on a line of its own
    let last = body.lastElementChild;
    while (last && last.lastElementChild && /^(UL|OL|LI)$/.test(last.tagName)) last = last.lastElementChild;
    (last || body).append(h('span.caret', { 'aria-hidden': 'true' }));
    if (!holdScroll) stickToBottom();
  };
  // Once a care card is shown, keep it in view rather than following the streaming text past it.
  let holdScroll = false;
  const showSafety = () => {
    if (!t.safety || careSlot.childElementCount) return;
    const card = crisisCard(t.safety.resources || [], { crisis: isCrisis(t.safety) });
    if (card) {
      careSlot.append(card);
      holdScroll = true;
      // after the view has mounted and made its own initial scroll
      setTimeout(() => {
        if (!careSlot.isConnected) return;
        const top = careSlot.getBoundingClientRect().top + window.scrollY - 76;
        window.scrollTo({ top: Math.max(0, top), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      }, 200);
    } else if (['elevated', 'unknown', 'concern'].includes(t.safety.level)) careSlot.append(careNote(async () => {
      try {
        const c = crisisCard(await get('/api/resources'), { crisis: false });
        if (c) careSlot.replaceChildren(c);
      } catch (e) { toast(e.message); }
    }));
  };
  // When no reply could be produced, nothing has read the message for risk: offer helplines quietly (final review F5).
  const offerHelp = () => {
    if (careSlot.childElementCount) return;
    careSlot.append(careNote(async () => {
      try {
        const c = crisisCard(await get('/api/resources'), { crisis: false });
        if (c) careSlot.replaceChildren(c);
      } catch (e) { toast(e.message); }
    }));
  };
  const timer = setInterval(() => {
    const s = (Date.now() - t.startedAt) / 1000;
    elapsed.textContent = fmtElapsed(s);
    slowNote.hidden = s < 45 || !!t.draft;
  }, 1000);

  showSafety();
  if (t.draft) drawDraft();

  const off = t.listen((ev) => {
    switch (ev.type) {
      case 'stage':
        stageText.textContent = STAGES[ev.stage] || ev.stage;
        announce(STAGES[ev.stage] || ev.stage);
        break;
      case 'safety': showSafety(); break;
      case 'sources': data.citations = t.sources; data.notes = t.notes; break;
      case 'delta': if (!raf) raf = requestAnimationFrame(drawDraft); break;
      case 'final': {
        cancelAnimationFrame(raf);
        const f = ev;
        const meta = { citations: f.citations, notes: f.notes, verification: f.verification, crisis: f.crisis, risk: f.risk,
          resources: f.resources && f.resources.length ? f.resources : (t.safety && t.safety.resources) || [], timing: f.timing,
          fallback: f.fallback, unavailable: f.unavailable, model: f.fallback ? null : modelName() };
        const finalEl = replyView(f.text, meta, { onAsk, draftChanged: !!(f.draft && f.draft !== f.text), animate: true, isPrivate });
        art.replaceWith(finalEl);
        announce('Reply ready.');
        if (state.settings && state.settings.auto_speak) voiceStatus().then((vs) => { if (vs.tts && vs.tts.ok) finalEl.querySelector('.speak-btn')?.click(); });
        break;
      }
      case 'error':
        stage.replaceWith(errorBox(ev.message, () => { art.remove(); onDone && onDone({ retry: t.content }); }, ev.status));
        offerHelp();
        markUnverified();
        announce('The reply could not be completed.');
        break;
      case 'done':
        clearInterval(timer);
        art.removeAttribute('aria-busy');
        if (ev.aborted && !t.final) {
          if (stage.isConnected) stage.replaceWith(h('div.reply-error', h('p.muted', 'Stopped.'),
            button('Ask again', () => { art.remove(); onDone && onDone({ retry: t.content }); }, { cls: 'btn btn-small' })));
          markUnverified();
        } else if (!t.final) {
          offerHelp();
          // the stream ended without its checked reply (and without an error event)
          if (!t.error && stage.isConnected) stage.replaceWith(h('div.reply-error', h('p.muted', 'The reply ended before it was finished.'),
            button('Ask again', () => { art.remove(); onDone && onDone({ retry: t.content }); }, { cls: 'btn btn-small' })));
          markUnverified();
        }
        onDone && onDone({});
        off();
        break;
      default: break;
    }
  });
  return { el: art, destroy() { clearInterval(timer); cancelAnimationFrame(raf); off(); } };
}

// keep the newest text in view while streaming, but only if the person hasn't scrolled up to read
let userScrolledUp = false;
function trackScroll() {
  const near = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 160;
  userScrolledUp = !near;
}
function stickToBottom() { if (!userScrolledUp) window.scrollTo({ top: document.documentElement.scrollHeight }); }

// The model writing replies right now (the server also records it with each saved reply)
function modelName() {
  const st = state.settings || {};
  return st.llm_provider === 'anthropic' ? (st.external_model || st.effective_external_model || 'external model') : st.effective_model;
}

// A failed reply, explained in plain words, with the raw message kept small for anyone who needs it.
function errorBox(message, retry, status) {
  const e = explainError(message);
  return h('div.reply-error', icon('info', { size: 18 }), h('div',
    h('p', e.text),
    status === 503 ? h('p.small.muted', 'The scripture library needs to be installed before Ananta can reply.') : null,
    e.detail ? h('p.small.faint.error-detail', e.detail) : null,
    h('div.row.tight',
      button('Try again', retry, { cls: 'btn btn-small' }),
      e.settings ? h('a.btn.btn-quiet.btn-small', { href: '#/settings?s=model' }, 'Open Settings') : null)));
}

function userMessage(m) {
  const stance = m.meta && STANCES.find((x) => x.id === m.meta.stance);
  return h('div.msg-user', h('div.msg-user-text', m.content),
    (m.meta && m.meta.via === 'voice') || stance ? h('span.msg-via',
      m.meta.via === 'voice' ? [icon('mic', { size: 13 }), 'spoken'] : null,
      m.meta.via === 'voice' && stance ? ' · ' : null,
      stance ? `asked: ${stance.label.toLowerCase()}` : null) : null);
}

// ------------------------------------------------------------------ healthy use
// A quiet note after a very long (or late) session — once per session, never a count, never a nudge to return.
const SESSION_KEY = 'ananta.session';
function noteSessionTurn() {
  let prev = null;
  try { prev = JSON.parse(sessionStorage.getItem(SESSION_KEY) || 'null'); } catch { /* ignore */ }
  const now = Date.now();
  const s = nextSession(prev, now);
  const text = s.noted ? null : restNote({ startedAt: s.startedAt, now, turns: s.turns, hour: new Date(now).getHours() });
  if (text) s.noted = true;
  try { sessionStorage.setItem(SESSION_KEY, JSON.stringify(s)); } catch { /* ignore */ }
  return text;
}
function restNoteEl(text) {
  return h('aside.rest-note', { role: 'note' }, icon('moon', { size: 16 }), h('p', text));
}

// ------------------------------------------------------------------ "remember that …" proposals
function proposalCard(items, cid) {
  const card = h('aside.proposal-card', { 'aria-label': 'Something you asked me to remember' },
    h('p.practice-head', icon('note', { size: 16 }), h('span', 'You asked me to remember')));
  for (const it of items) {
    const row = h('div.proposal-row', h('p.serif', it.text),
      h('div.row.tight',
        button('Remember this', async () => {
          try {
            await post('/api/memory', { text: it.text, kind: 'note', source_conversation: cid });
            row.replaceChildren(h('p.small.muted', 'Remembered. You can see and change it on the Memory page.'));
          } catch (e) {
            if (e.status === 422) row.replaceChildren(h('p.small.muted', e.message + ' You can add it yourself on the Memory page.'));
            else toast(e.message);
          }
        }, { cls: 'btn btn-small' }),
        button('Not now', () => row.remove(), { cls: 'btn btn-small btn-quiet' })));
    card.append(row);
  }
  card.append(h('p.small.muted', 'Nothing is kept unless you choose it. ', h('a', { href: '#/memory' }, 'Memory')));
  return card;
}

// ------------------------------------------------------------------ the view
export async function chatView(ctx) {
  const cid = ctx.params[0];
  let conv;
  try {
    conv = await get(`/api/conversations/${encodeURIComponent(cid)}`);
  } catch (e) {
    if (e.status === 404) {
      forgetPrivate(cid);
      return { el: h('div.page.narrow', emptyState('This conversation isn’t here',
        cid.startsWith('p_') ? 'Private conversations are held only in memory and disappear when Ananta restarts.' : 'It may have been deleted.',
        h('a.btn.btn-quiet', { href: '#/' }, 'Start a new conversation'))), title: 'Conversation' };
    }
    throw e;
  }
  const isPrivate = !!conv.private;
  if (isPrivate) rememberPrivate(conv);

  const live = h('div.sr-only#chat-live', { 'aria-live': 'polite' });
  const thread = h('div.thread');
  const pending = new Set();
  const onAsk = (text) => { comp.setText(text); comp.focus(); };

  const comp = composer({
    placeholder: isPrivate ? 'Reply privately…' : 'Reply…',
    label: 'Your reply',
    onSend: (text, via) => send(text, via, stance.value()),
  });
  const stance = stanceChooser({ stances: STANCES });

  // "What I understood": a quiet way in, under the newest reply
  function placeUnderstoodHint() {
    thread.querySelectorAll('.understood-hint').forEach((x) => x.remove());
    const last = [...thread.querySelectorAll('article.reply:not(.pending)')].pop();
    if (!last) return;
    last.append(h('p.understood-hint', h('button.link-btn', { type: 'button', onclick: () => openUnderstanding(cid, { isPrivate }) },
      'What I understood so far'), h('span.small.muted', ' — check it, and correct anything I got wrong')));
  }

  function attach(t) {
    const p = pendingReply(t, {
      onAsk,
      isPrivate,
      onDone: ({ retry }) => {
        comp.setBusy(false);
        if (retry) { comp.setText(retry); comp.focus(); return; }
        if (t.final) {
          placeUnderstoodHint();
          if (t.proposals && t.proposals.length && !isPrivate) thread.append(proposalCard(t.proposals, cid));
          const note = noteSessionTurn();
          if (note) thread.append(restNoteEl(note));
        }
      },
    });
    pending.add(p);
    thread.append(p.el);
    comp.setBusy(true, () => t.abort());
  }

  function send(text, via, chosen = null) {
    thread.querySelector('.empty')?.remove();
    thread.append(userMessage({ content: text, meta: { via, stance: chosen } }));
    userScrolledUp = false;
    stance.reset();
    const t = startTurn(cid, text, { via, title: conv.title, stance: chosen });
    attach(t);
    requestAnimationFrame(() => stickToBottom());
  }

  const msgs = conv.messages || [];
  for (const m of msgs) {
    if (m.role === 'user') thread.append(userMessage(m));
    else thread.append(replyView(m.content, m.meta || {}, { onAsk, isPrivate }));
  }
  const t = getTurn(cid);
  if (t && !t.done) attach(t);
  else if (t && t.done && t.error && msgs.length && msgs[msgs.length - 1].role === 'user') {
    thread.append(errorBox(t.error, () => { comp.setText(t.content); comp.focus(); }, t.errorStatus));
  } else if (msgs.length && msgs[msgs.length - 1].role === 'user' && !(state.pending && state.pending.cid === cid)) {
    thread.append(h('div.reply-error', h('p.muted', 'No reply was saved for this message.'),
      button('Ask again', () => { comp.setText(msgs[msgs.length - 1].content); comp.focus(); }, { cls: 'btn btn-small' })));
  }

  if (state.pending && state.pending.cid === cid) {
    const p = state.pending;
    state.pending = null;
    send(p.text, p.via, p.stance || null);
  } else if (!msgs.length && !t) {
    thread.append(emptyState('What is on your mind?', isPrivate ? 'This conversation is private: nothing is saved, and it is forgotten when Ananta restarts.' : null));
  }
  if (state.prefill) { comp.setText(state.prefill); state.prefill = null; }

  const page = h('div.chat-page',
    isPrivate ? h('div.private-banner', icon('lock', { size: 15 }), h('span', 'Private conversation — nothing is saved to disk, and memory is not used.')) : null,
    h('div.thread-wrap', thread),
    h('div.composer-dock', stance.el, comp.el),
    live);

  window.addEventListener('scroll', trackScroll, { passive: true });
  requestAnimationFrame(() => {
    window.scrollTo({ top: document.documentElement.scrollHeight });
    if (!msgs.length || ctx.query.get('focus')) comp.focus();
  });

  // ---------------------------------------------------------------- top bar actions
  placeUnderstoodHint();
  const understoodBtn = iconButton('note', 'What I understood', () => openUnderstanding(cid, { isPrivate }));
  const voiceBtn = iconButton('wave', 'Voice mode', () => { player().unlock(); go(`/voice?c=${encodeURIComponent(cid)}`); });
  const moreBtn = iconButton('more', 'Conversation options', () => openMenu());
  function openMenu() {
    const items = h('div.menu-list',
      button('What I understood', () => { s.close(); openUnderstanding(cid, { isPrivate }); }, { cls: 'menu-item', icon: 'note' }),
      isPrivate ? null : button('Memory and privacy', () => { s.close(); go(`/memory?c=${encodeURIComponent(cid)}`); }, { cls: 'menu-item', icon: 'lock' }),
      isPrivate ? null : button('Rename', () => { s.close(); rename(); }, { cls: 'menu-item', icon: 'edit' }),
      (!isPrivate && state.settings && state.settings.memory_enabled) ? button('Suggest things to remember…', () => { s.close(); suggestMemory(); }, { cls: 'menu-item', icon: 'note' }) : null,
      button('New conversation', () => { s.close(); go('/'); }, { cls: 'menu-item', icon: 'plus' }),
      button(isPrivate ? 'End and forget this conversation' : 'Delete conversation', () => { s.close(); remove(); }, { cls: 'menu-item danger', icon: 'trash' }));
    const s = openSheet(items, { title: conv.title || 'Conversation' });
  }
  async function rename() {
    const input = h('input.text-input', { value: conv.title || '', 'aria-label': 'Title', maxlength: 120 });
    const save = async () => {
      const title = input.value.trim();
      if (!title) return;
      await patch(`/api/conversations/${encodeURIComponent(cid)}`, { title });
      conv.title = title;
      document.querySelector('.topbar-title')?.replaceChildren(title);
      s.close();
    };
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') save(); });
    const s = openSheet(h('div.form-stack', input, h('div.row.end', button('Save', save, { cls: 'btn btn-primary' }))), { title: 'Rename conversation' });
  }
  async function remove() {
    const ok = await confirmDialog(isPrivate ? 'End and forget this private conversation?' : 'Delete this conversation?', {
      confirmLabel: isPrivate ? 'Forget it' : 'Delete', danger: true,
      detail: isPrivate ? 'Its messages will be forgotten. This cannot be undone.'
        : 'Its messages will be removed from your Mac. This cannot be undone. Things you chose to remember from it stay in Memory until you delete them there.' });
    if (!ok) return;
    await del(`/api/conversations/${encodeURIComponent(cid)}`);
    forgetPrivate(cid);
    toast(isPrivate ? 'Forgotten' : 'Deleted');
    go('/conversations', { replace: true });
  }
  async function suggestMemory() {
    const box = h('div.form-stack', h('div.loading-line', h('span.breath'), h('span', 'Reading the conversation… this uses the language model and can take a minute.')));
    const s = openSheet(box, { title: 'Things Ananta could remember' });
    try {
      const r = await post(`/api/conversations/${encodeURIComponent(cid)}/suggest-memory`, {});
      const items = r.suggestions || [];
      if (!items.length) { box.replaceChildren(h('p.muted', 'Nothing in particular stood out to remember.')); return; }
      const checks = items.map((text) => {
        const cb = h('input', { type: 'checkbox', checked: false });
        return { cb, text, el: h('label.check-row', cb, h('span', text)) };
      });
      box.replaceChildren(h('p.small.muted', 'Nothing is saved unless you choose it. Remembered items are stored only on your Mac, and you can edit or delete them in Settings.'),
        ...checks.map((c) => c.el),
        h('div.row.end', button('Remember selected', async () => {
          const chosen = checks.filter((c) => c.cb.checked);
          for (const c of chosen) await post('/api/memory', { text: c.text, kind: 'note', source_conversation: cid });
          s.close();
          toast(chosen.length ? `Remembered ${chosen.length} item${chosen.length > 1 ? 's' : ''}` : 'Nothing saved');
        }, { cls: 'btn btn-primary' })));
    } catch (e) { box.replaceChildren(h('p', 'Could not suggest anything: ' + e.message)); }
  }

  return {
    el: page,
    title: conv.title || 'Conversation',
    topbar: { title: conv.title || 'Conversation', back: '/conversations', private: isPrivate, actions: [understoodBtn, voiceBtn, moreBtn] },
    bodyClass: 'is-chat',
    destroy() {
      window.removeEventListener('scroll', trackScroll);
      pending.forEach((p) => p.destroy());
      comp.destroy();
    },
  };
}
