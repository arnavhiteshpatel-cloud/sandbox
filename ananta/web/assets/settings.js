// Settings: conversation, memory, voice, appearance, model, iPhone, privacy, and the optional external model.
import { h, toggle, segmented, button, iconButton, toast, confirmDialog, spinner, copyText } from './ui.js';
import { icon } from './icons.js';
import { get, post, patch, del } from './api.js';
import { state, saveSettings, loadStatus, voiceStatus, prefs, setPref, applyTextSize } from './store.js';
import { REGIONS, TRADITIONS, langName, STT_LANGUAGE_HINT } from './names.js';
import { player, micSupport, languageSelect } from './audio.js';

const SECTIONS = [
  ['conversation', 'Conversation'], ['memory', 'Memory'], ['voice', 'Voice'], ['appearance', 'Appearance'],
  ['model', 'Model'], ['iphone', 'Use on iPhone'], ['privacy', 'Privacy & data'], ['external', 'External model'],
];

async function save(values, msg = 'Saved') {
  try {
    await saveSettings(values);
    toast(msg, { timeout: 1600 });
  } catch (e) { toast('Could not save: ' + e.message); }
}

const section = (id, title, intro, ...body) => h('section.settings-section', { id: 's-' + id, 'aria-labelledby': 'sh-' + id },
  h('h2.settings-title.serif#sh-' + id, title), intro ? h('p.settings-intro', intro) : null, ...body);
const field = (label, control, hint = '') => h('div.field', h('span.field-label', label), control, hint ? h('span.field-hint', hint) : null);

export async function settingsView(ctx) {
  const s = state.settings;
  const nav = h('nav.settings-nav', { 'aria-label': 'Settings sections' }, SECTIONS.map(([id, t]) =>
    h('a', { href: `#/settings?s=${id}`, onclick: (e) => { e.preventDefault(); document.getElementById('s-' + id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }); history.replaceState(null, '', `#/settings?s=${id}`); } }, t)));

  const el = h('div.page.settings-page',
    h('div.page-head', h('div', h('h1.page-title', 'Settings'), h('p.page-sub', 'Everything is stored on your Mac.'))),
    h('div.settings-layout', nav, h('div.settings-main',
      conversationSection(s), memorySection(s), voiceSection(s), appearanceSection(s), modelSection(s),
      iphoneSection(), privacySection(), externalSection(s))));

  const target = ctx.query.get('s');
  if (target) requestAnimationFrame(() => document.getElementById('s-' + target)?.scrollIntoView({ block: 'start' }));
  return { el, title: 'Settings', topbar: { title: 'Settings' } };
}

// ------------------------------------------------------------------ conversation
function conversationSection(s) {
  const depth = segmented('depth', [{ value: 'standard', label: 'Standard' }, { value: 'deep', label: 'Deeper reflection' }], s.depth || 'standard',
    (v) => save({ depth: v }), { label: 'Depth' });
  const region = h('select.select', { 'aria-label': 'Region' }, REGIONS.map((r) => h('option', { value: r.value, selected: (s.region || '') === r.value }, r.label)));
  region.addEventListener('change', () => save({ region: region.value }));
  const known = TRADITIONS.includes(s.tradition || '');
  const trad = h('select.select', { 'aria-label': 'Tradition' },
    TRADITIONS.map((t) => h('option', { value: t, selected: (s.tradition || '') === t }, t || 'No preference')),
    h('option', { value: '__other', selected: !known }, 'Other…'));
  const other = h('input.text-input', { value: known ? '' : s.tradition, placeholder: 'Your tradition, in your words', 'aria-label': 'Your tradition', hidden: known });
  trad.addEventListener('change', () => {
    other.hidden = trad.value !== '__other';
    if (trad.value === '__other') other.focus();
    else save({ tradition: trad.value });
  });
  other.addEventListener('change', () => save({ tradition: other.value.trim() }));
  return section('conversation', 'Conversation', null,
    field('Depth', depth, 'Deeper reflection drafts a reply, critiques it against your situation, and revises it. It makes two extra model calls per reply, so expect it to be several times slower (not measured).'),
    field('Region for support resources', region, 'If a conversation suggests you may be in danger, Ananta shows helplines for this region first.'),
    field('Tradition (optional)', h('div.form-stack', trad, other), 'When readings differ between traditions, Ananta will lean towards yours while staying fair to others.'));
}

// ------------------------------------------------------------------ memory
function memorySection(s) {
  const list = h('ul.memory-list');
  const addInput = h('input.text-input', { placeholder: 'Something Ananta should keep in mind…', 'aria-label': 'New memory item' });
  async function draw() {
    list.replaceChildren(spinner());
    let r;
    try { r = await get('/api/memory'); } catch (e) { list.replaceChildren(h('li.muted', e.message)); return; }
    list.replaceChildren(...r.items.map(itemRow));
    if (!r.items.length) list.replaceChildren(h('li.memory-empty', 'Nothing is remembered.'));
  }
  function itemRow(m) {
    const text = h('span.memory-text', m.text);
    const use = h('input', { type: 'checkbox', checked: !!m.enabled, 'aria-label': 'Use this item' });
    use.addEventListener('change', () => patch(`/api/memory/${m.id}`, { enabled: use.checked }).catch((e) => toast(e.message)));
    const li = h('li.memory-item', h('label.memory-use', use), text,
      h('span.row.tight',
        iconButton('edit', 'Edit', () => {
          const inp = h('input.text-input', { value: m.text, 'aria-label': 'Edit memory item' });
          const done = async () => { const v = inp.value.trim(); if (v && v !== m.text) { await patch(`/api/memory/${m.id}`, { text: v }); m.text = v; } inp.replaceWith(text); text.textContent = m.text; };
          inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') done(); if (e.key === 'Escape') { inp.replaceWith(text); } });
          inp.addEventListener('blur', done);
          text.replaceWith(inp); inp.focus();
        }),
        iconButton('trash', 'Delete', async () => { await del(`/api/memory/${m.id}`); li.remove(); if (!list.children.length) draw(); })));
    return li;
  }
  const add = async () => {
    const t = addInput.value.trim();
    if (!t) return;
    await post('/api/memory', { text: t, kind: 'note' });
    addInput.value = '';
    draw();
  };
  addInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') add(); });
  const body = h('div.form-stack', list, h('div.row.nowrap', addInput, button('Add', add, { cls: 'btn' })));
  body.hidden = !s.memory_enabled;
  const tg = toggle('Remember across conversations', s.memory_enabled, async (on) => { await save({ memory_enabled: on }); body.hidden = !on; if (on) draw(); },
    { hint: 'Off by default. When on, the items below are shared with Ananta at the start of each conversation (never in private sessions).' });
  if (s.memory_enabled) draw();
  return section('memory', 'Memory', 'Ananta forgets each conversation unless you choose otherwise. Remembered items are short notes you approve, stored only on your Mac; you can edit or delete them at any time.', tg, body,
    h('p', h('a.btn.btn-small', { href: '#/memory' }, icon('note', { size: 16 }), h('span', 'Open the Memory page')), ' ', h('span.small.muted', 'What is kept, notes on each conversation, export and forgetting.')));
}

// ------------------------------------------------------------------ voice
function voiceSection(s) {
  const p = prefs();
  const status = h('div.voice-status', spinner());
  const voiceSel = h('select.select', { 'aria-label': 'Voice', disabled: true }, h('option', { value: '' }, 'Default voice'));
  voiceSel.addEventListener('change', () => save({ tts_voice: voiceSel.value }));
  // quoted scripture can be read in a second voice, so it is heard as a quotation (saved with the UI preferences)
  const verseSel = h('select.select', { 'aria-label': 'Voice for quoted scripture', disabled: true }, h('option', { value: '' }, 'Same voice, a little slower'));
  verseSel.addEventListener('change', () => setPref('verseVoice', verseSel.value));
  const speedOut = h('output.range-out', `${Number(s.tts_speed || 1).toFixed(2)}×`);
  const speed = h('input', { type: 'range', min: '0.8', max: '1.3', step: '0.05', value: String(s.tts_speed || 1), 'aria-label': 'Speaking speed' });
  speed.addEventListener('input', () => { speedOut.textContent = `${Number(speed.value).toFixed(2)}×`; });
  speed.addEventListener('change', () => save({ tts_speed: Number(speed.value) }));
  const preview = button('Preview', () => {
    const pl = player();
    pl.unlock();
    pl.speak('What is on your mind? Take your time — I am listening.', { owner: 'preview', speed: Number(speed.value), voice: voiceSel.value || null });
  }, { cls: 'btn btn-small', icon: 'play' });

  const thrOut = h('output.range-out', `${Number(p.silenceSec).toFixed(1)} s`);
  const thr = h('input', { type: 'range', min: '1.5', max: '6', step: '0.5', value: String(p.silenceSec), 'aria-label': 'Silence before finishing' });
  thr.addEventListener('input', () => { thrOut.textContent = `${Number(thr.value).toFixed(1)} s`; setPref('silenceSec', Number(thr.value)); });
  const thrField = field('Silence before finishing', h('div.range-row', thr, thrOut), 'How long a pause ends your turn. Generous by default — people need time to think.');
  thrField.hidden = !p.autoEnd;

  const lang = languageSelect(p.sttLanguage, (v) => setPref('sttLanguage', v), 'Language you speak');

  voiceStatus(true).then((vs) => {
    const mic = micSupport();
    const line = (ok, label, detail) => h('li', h('span.status-dot' + (ok ? '.ok' : '')), h('span', h('strong', label), detail ? h('span.muted', ' — ' + detail) : null));
    status.replaceChildren(h('ul.status-lines',
      line(vs.stt && vs.stt.ok, 'Speech recognition', vs.stt && vs.stt.ok ? `${vs.stt.backend || ''} ${vs.stt.model || ''}`.trim() : (vs.stt && (vs.stt.error || vs.stt.reason)) || 'not set up'),
      line(vs.tts && vs.tts.ok, 'Spoken replies', vs.tts && vs.tts.ok ? `${vs.tts.backend || ''}`.trim() : (vs.tts && (vs.tts.error || vs.tts.reason)) || 'not set up'),
      line(mic.ok, 'Microphone in this browser', mic.ok ? 'available when you start listening' : mic.reason === 'insecure' ? 'needs the secure (https) address — see Use on iPhone below' : 'not supported here')));
    const vs2 = vs.voices || [];
    if (vs2.length) {
      voiceSel.disabled = false;
      const groups = {};
      for (const v of vs2) { const l = (v.lang || '').split('-')[0]; (groups[l] = groups[l] || []).push(v); }
      const label = (v) => `${v.name || v.id}${v.gender ? ` · ${v.gender}` : ''}${v.lang ? ` · ${v.lang}` : ''}`;
      const recommended = vs2.filter((v) => v.recommended);
      const options = (sel, current) => [
        recommended.length ? h('optgroup', { label: 'Recommended' }, recommended.map((v) => h('option', { value: v.id, selected: current === v.id, title: v.notes || '' }, `${v.name || v.id} — ${v.summary || label(v)}`))) : null,
        ...Object.entries(groups).map(([l, list]) => h('optgroup', { label: langName(l) || l },
          list.filter((v) => !v.recommended).map((v) => h('option', { value: v.id, selected: current === v.id, title: v.notes || '' }, label(v)))))].filter(Boolean);
      voiceSel.replaceChildren(h('option', { value: '' }, 'Default voice'), ...options(voiceSel, s.tts_voice));
      verseSel.disabled = false;
      verseSel.replaceChildren(h('option', { value: '' }, 'Same voice, a little slower'), ...options(verseSel, p.verseVoice || ''));
    }
    preview.disabled = !(vs.tts && vs.tts.ok);
  });

  return section('voice', 'Voice', 'Speech is recognised and spoken on your Mac. The microphone is used only while you have asked Ananta to listen.',
    status,
    field('Voice', h('div.row.nowrap', voiceSel, preview)),
    field('Speaking speed', h('div.range-row', speed, speedOut)),
    field('Voice for quoted scripture', verseSel, 'Verses Ananta quotes are read a little slower, with a pause before and after. Sanskrit is recited by a Hindi voice.'),
    toggle('Speak replies automatically', s.auto_speak, (on) => save({ auto_speak: on }), { hint: 'In conversations, read each reply aloud when it is ready. Voice mode always speaks.' }),
    toggle('Review the transcript before sending', p.reviewTranscript, (on) => setPref('reviewTranscript', on), { hint: 'Recommended: lets you correct misheard names and Sanskrit terms.' }),
    toggle('Finish listening when I stop speaking', p.autoEnd, (on) => { setPref('autoEnd', on); thrField.hidden = !on; }, { hint: 'Off by default: tap once to start and once to finish, however long you pause.' }),
    thrField,
    toggle('Let me interrupt by speaking', p.bargeIn !== false, (on) => setPref('bargeIn', on), { hint: 'In a hands-free conversation, Ananta stops talking when you start. Turn off if Ananta’s own voice keeps interrupting it (no headphones, a loud room).' }),
    field('Language you speak', lang, STT_LANGUAGE_HINT));
}

// ------------------------------------------------------------------ appearance
function appearanceSection(s) {
  return section('appearance', 'Appearance', null,
    field('Theme', segmented('theme', [{ value: 'light', label: 'Light', icon: 'sun' }, { value: 'dark', label: 'Dark', icon: 'moon' }, { value: 'auto', label: 'Automatic' }],
      s.theme || 'auto', (v) => save({ theme: v }, 'Theme changed'), { label: 'Theme' }), 'Automatic follows your device’s light or dark setting.'),
    field('Text size', segmented('textsize', [{ value: 'normal', label: 'Standard' }, { value: 'large', label: 'Large' }, { value: 'larger', label: 'Larger' }],
      prefs().textSize || 'normal', (v) => { setPref('textSize', v); applyTextSize(v); }, { label: 'Text size' }), 'Makes all of Ananta’s text larger on this and your other devices. Your browser’s own zoom works as well.'));
}

// ------------------------------------------------------------------ model
// Say plainly why the model can't be used: not installed is far more common than "unreachable".
function llmProblem(llm) {
  if (llm.error) return llm.error;
  if (llm.provider !== 'anthropic' && llm.models && llm.models.length && llm.model && !llm.models.some((m) => m === llm.model || m === `${llm.model}:latest`)) {
    return 'not installed — pick an installed model below, or use the recommendation';
  }
  return llm.provider === 'anthropic' ? 'not reachable' : 'not reachable — is Ollama running?';
}

function modelSection(s) {
  const box = h('div.model-box', spinner());
  loadStatus(true).then((st) => {
    const rec = st.recommended_llm || {};
    const llm = st.llm || {};
    const installed = llm.models || [];
    const input = h('input.text-input', { value: s.llm_model || '', placeholder: rec.ollama_tag ? `Recommended: ${rec.ollama_tag}` : 'Model tag', list: 'model-options', 'aria-label': 'Model override', spellcheck: 'false', autocapitalize: 'off' });
    const dl = h('datalist#model-options', [...new Set([...installed, rec.ollama_tag, ...(rec.alternates || [])].filter(Boolean))].map((m) => h('option', { value: m })));
    box.replaceChildren(
      h('dl.facts',
        h('div', h('dt', 'In use'), h('dd', h('strong', llm.model || '—'), llm.provider === 'anthropic' ? ' (external)' : '', ' ',
          h('span.status-dot' + (llm.ok ? '.ok' : ''), { title: llm.ok ? 'ready' : 'not available' }), h('span.muted', llm.ok ? ' ready' : ` ${llmProblem(llm)}`))),
        h('div', h('dt', 'This computer'), h('dd', `${st.ram_gb} GB memory${st.chip ? ' · ' + st.chip : ''}`)),
        h('div', h('dt', 'Recommended'), h('dd', rec.ollama_tag ? [h('strong', rec.ollama_tag), rec.params ? ` · ${rec.params}` : '', rec.approx_ram_gb ? ` · about ${rec.approx_ram_gb} GB` : ''] : '—')),
        installed.length ? h('div', h('dt', 'Installed'), h('dd', installed.join(', '))) : null,
        st.library ? h('div', h('dt', 'Library'), h('dd', `${(st.library.works || 0).toLocaleString()} works · ${(st.library.passages || 0).toLocaleString()} passages${st.embeddings ? (st.embeddings.dense ? ' · meaning index ready' : ' · meaning index not built') : ''}`)) : null),
      !ON_MAC ? h('p.small.muted', 'The model can be changed on the Mac itself.') : field('Use a different local model', h('div.row.nowrap.model-override', input, dl, button('Save', () => save({ llm_model: input.value.trim() }, 'Model saved — used from the next reply'), { cls: 'btn' })),
        'Leave empty to use the recommendation for your Mac. A larger model is not guaranteed to give better replies here, and it is slower and needs more memory. Ollama “cloud” models are refused: they run on ollama.com, not on your Mac.'),
      s.llm_model && ON_MAC ? button('Use the recommended model', async () => { input.value = ''; await save({ llm_model: '' }); }, { cls: 'btn btn-quiet btn-small' }) : null);
  }).catch((e) => box.replaceChildren(h('p.muted', e.message)));
  const external = !!(s.external_destination && s.external_consent);
  return section('model', 'Model', external
    ? 'An external model is turned on (see External model below), so what you write is sent to it. Turn it off to use the language model on your Mac again.'
    : 'Ananta thinks with a language model that runs on your Mac. Nothing you write is sent anywhere.', box);
}

// ------------------------------------------------------------------ iPhone
const ON_MAC = ['127.0.0.1', 'localhost', '[::1]', '::1'].includes(location.hostname);

function iphoneSection() {
  const box = h('div.form-stack', spinner());
  let expiryTimer = 0;

  // Paired devices: each has its own cookie; unpairing all of them takes effect at once.
  const fmtDay = (t) => t ? new Date(t * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : '—';
  function devicesBlock(n) {
    if (!ON_MAC || !n) return null;
    const list = h('ul.device-list.small');
    get('/api/devices').then((r) => list.replaceChildren(...(r.devices || []).map((d) => h('li.row.between',
      h('span', `${d.label || 'Device'} · paired ${fmtDay(d.created)} · last used ${fmtDay(d.last_used || d.created)}`),
      button('Unpair', async () => {
        try { await del(`/api/devices/${encodeURIComponent(d.id)}`); toast('Unpaired'); } catch (e) { toast('Could not unpair: ' + e.message); }
        draw();
      }, { cls: 'btn btn-quiet btn-small' }))))).catch(() => {});
    return h('div.form-stack', list, h('div.row.between',
      h('span.small', `${n} paired device${n === 1 ? '' : 's'} can open Ananta over Wi-Fi. A device unused for 90 days is unpaired by itself.`),
      button('Unpair all devices', async () => {
        const ok = await confirmDialog('Unpair every device?', { confirmLabel: 'Unpair all', danger: true,
          detail: 'Phones and tablets paired with this Mac lose access at once. To use one again, pair it with a new link.' });
        if (!ok) return;
        try {
          const r = await del('/api/devices');
          toast(r.removed ? `Unpaired ${r.removed} device${r.removed === 1 ? '' : 's'}` : 'No devices were paired');
        } catch (e) { toast('Could not unpair: ' + e.message); }
        draw();
      }, { cls: 'btn btn-danger btn-small', icon: 'trash' })));
  }

  async function draw(force = true) {
    let st;
    try { st = await loadStatus(force); } catch (e) { box.replaceChildren(h('p.muted', e.message)); return; }
    const lu = st.lan_urls;
    const parts = [];
    if (ON_MAC) {
      parts.push(toggle('Allow my iPhone on this Wi-Fi', !!st.lan, (on) => setLan(on), {
        hint: 'Opens a secure (https) address on the Wi-Fi or Ethernet network this Mac is on — whichever network that is while this stays on, so turn it off before joining public or work Wi-Fi. Only devices on that network can reach it, and each must be paired once with a private link. Nothing goes over the internet; VPN and Tailscale connections are not opened (unless you turned on the Tailscale option).' }));
    } else {
      parts.push(h('p.row.tight', icon('check', { size: 16 }), h('span', 'This device is paired with your Mac.')));
    }
    if (!st.lan) {
      if (ON_MAC) parts.push(h('p.small.muted', 'Off: Ananta can only be opened on this Mac.'), devicesBlock(st.paired_devices));
      box.replaceChildren(...parts.filter(Boolean));
      return;
    }
    if (ON_MAC && !lu) {
      parts.push(h('p.small.muted', 'On, but this Mac is not connected to a Wi-Fi or Ethernet network right now, so no other device can reach it. It opens again by itself when the Mac joins one.'));
    }
    if (ON_MAC && lu) {
      const pair = lu ? lu.pair_url : null;
      const expires = (lu && lu.pair_expires) || st.pair_expires;
      const mins = expires ? Math.max(0, Math.round((expires * 1000 - Date.now()) / 60000)) : null;
      const ifs = (lu.interfaces || []).map((i) => `${i.name} (${i.ip})`).join(', ');
      parts.push(h('p.small.muted', 'Your Mac must be awake and on the same Wi-Fi network as your iPhone.' + (ifs ? ` Listening only on: ${ifs}.` : '')),
        st.failed_pairing_attempts ? h('p.small', h('strong', 'Note: '), `${st.failed_pairing_attempts} failed pairing attempt${st.failed_pairing_attempts === 1 ? '' : 's'} since Ananta started. If that was not you, keep the pairing link private and consider turning this off.`) : null,
        h('ol.steps',
          lu && lu.ca_url ? h('li', h('strong', 'Trust this Mac (once). '), 'Scan this code with the iPhone camera (it opens in Safari), or type the address into Safari, then install the certificate profile. The address works while this page is open, and for 15 minutes after:',
            h('div.pair-qr', h('img', { src: '/api/ca-qr.svg', alt: 'QR code for the certificate address', width: 176, height: 176, onerror: (e) => e.target.parentElement.remove() })),
            h('p.big-url.mono', lu.ca_url),
            lu.ca_fingerprint ? h('p.small', 'Before you turn on trust, tap the certificate on the iPhone, then More Details, and check that its SHA-256 fingerprint is exactly: ', h('code.mono', lu.ca_fingerprint), '. If it differs, do not trust it.') : null,
            'Then go to Settings › General › About › Certificate Trust Settings and turn on “Ananta local CA”.') : null,
          h('li', h('strong', 'Pair. '), 'Scan this code with the iPhone camera, or open the link on the phone. Each link pairs one device, once, and stops working after 15 minutes.',
            pair ? h('div.pair-qr', h('img', { src: `/api/pair-qr.svg?v=${encodeURIComponent(String(expires || Date.now()))}`, alt: 'QR code for the pairing link', width: 196, height: 196, onerror: (e) => e.target.parentElement.remove() })) : null,
            pair ? h('div.row.nowrap', h('input.text-input.mono', { value: pair, readonly: true, 'aria-label': 'Pairing link' }),
              button('Copy', async () => toast((await copyText(pair)) ? 'Link copied' : 'Could not copy'), { cls: 'btn' }))
              : (st.pair_url_path ? h('p', 'Open ', h('code', st.pair_url_path), ' at this Mac’s local https address.') : null),
            h('div.row.tight',
              mins !== null ? h('span.small.muted', mins > 0 ? `This link expires in about ${mins} minute${mins === 1 ? '' : 's'}.` : 'This link has expired.') : null,
              button('Make a new link', async () => {
                try { await post('/api/pair/new', {}); draw(); } catch (e) { toast('Could not make a new link: ' + e.message); }
              }, { cls: 'btn btn-quiet btn-small' }))),
          h('li', h('strong', 'Add to Home Screen '), '(Share › Add to Home Screen) for a full-screen Ananta.')),
        h('p.small.muted', 'Keep the pairing link private until it is used: anyone on your Wi-Fi with it could pair their device.'));
      // show a fresh link when this one expires
      if (expires) {
        clearTimeout(expiryTimer);
        expiryTimer = setTimeout(() => { if (box.isConnected) draw(); }, Math.max(5000, expires * 1000 - Date.now() + 1000));
      }
    }
    parts.push(devicesBlock(st.paired_devices));
    box.replaceChildren(...parts.filter(Boolean));
  }

  async function setLan(on) {
    let r;
    try { r = await post('/api/lan', { enabled: on }); }
    catch (e) { toast('Could not change this: ' + e.message); draw(); return; }
    if (!r.restarting) { draw(); return; }
    const msg = h('span', on ? 'Restarting Ananta to open the secure network address…' : 'Restarting Ananta to close network access…');
    box.replaceChildren(h('div.loading-line', h('span.breath'), msg));
    // the server exits and the login service starts it again; wait until it answers
    const t0 = Date.now();
    await new Promise((res) => setTimeout(res, 1500));
    for (;;) {
      try {
        const ctl = new AbortController();
        const t = setTimeout(() => ctl.abort(), 1800);
        const res = await fetch('/api/status', { signal: ctl.signal, cache: 'no-store' });
        clearTimeout(t);
        if (res.ok) break;
      } catch { /* still restarting */ }
      if (Date.now() - t0 > 45000) msg.textContent = 'Ananta hasn’t come back yet. If it doesn’t run as a login service on this Mac, start it again (ananta serve) — this page will notice.';
      await new Promise((res) => setTimeout(res, 2000));
    }
    toast(on ? 'iPhone access is on' : 'iPhone access is off');
    draw();
  }

  draw();
  return section('iphone', 'Use on iPhone', null, box,
    h('div.note-card', icon('mic', { size: 18 }), h('p', h('strong', 'Microphone on iPhone. '), 'Safari only allows the microphone on secure (https) pages, so use the paired https address. On a plain http address you can still type, read and listen.')));
}

// ------------------------------------------------------------------ privacy
function privacySection() {
  const confirmInput = h('input.text-input.mono', { placeholder: 'Type ERASE', 'aria-label': 'Type ERASE to confirm', autocapitalize: 'characters', spellcheck: 'false' });
  const eraseBtn = button('Erase everything', async () => {
    const ok = await confirmDialog('Erase all your conversations, memory, bookmarks, notes, journal and reading history?', { confirmLabel: 'Erase', danger: true, detail: 'Your settings, a saved API key and every paired iPhone are removed too. The scripture library stays. This cannot be undone.' });
    if (!ok) return;
    try {
      await post('/api/erase', { confirm: 'ERASE', scope: 'everything' });
      sessionStorage.removeItem('ananta.private');
      confirmInput.value = '';
      eraseBtn.disabled = true;
      toast('Everything has been erased.');
    } catch (e) { toast(e.message); }
  }, { cls: 'btn btn-danger', icon: 'trash', attrs: { disabled: true } });
  confirmInput.addEventListener('input', () => { eraseBtn.disabled = confirmInput.value.trim() !== 'ERASE'; });
  return section('privacy', 'Privacy & data', 'Your conversations, memory, notes and journal are stored only on your Mac, in Ananta’s own folder. Nothing is sent over the internet unless you turn on an external model below.',
    field('Export', h('div', h('a.btn', { href: '/api/export', download: 'ananta-export.json' }, icon('download', { size: 18 }), h('span', 'Export all my data'))), 'A single JSON file with your conversations, memory, bookmarks, notes, journal, reading history and settings. A saved API key is not included.'),
    field('Erase', h('div.row.nowrap', confirmInput, eraseBtn), 'Type ERASE to enable the button. Export and erase work only on the Mac itself, not from a paired iPhone.'));
}

// ------------------------------------------------------------------ external model
// `external_model` is its own setting (empty = the server's default); `llm_model` is only ever the local model.
const externalModel = (cur) => cur.external_model || cur.effective_external_model || 'claude-sonnet-5-5';

function externalSection(s) {
  const on = s.llm_provider === 'anthropic' && s.external_consent;
  const wrap = h('div.form-stack');
  // the local model (llm_model) was never touched, so there is nothing to restore; a server elsewhere is replaced
  // by the Ollama on this Mac
  const useLocal = (label = 'Turn off — use the local model again', resetHost = false) => button(label, async () => {
    await save({ llm_provider: 'ollama', external_consent: false, ...(resetHost ? { llm_host: 'http://127.0.0.1:11434' } : {}) }, 'Using the model on your Mac');
    draw();
  }, { cls: 'btn btn-primary' });
  const draw = async () => {
    const cur = state.settings;
    const dest = cur.external_destination;
    const active = cur.llm_provider === 'anthropic' && cur.external_consent;
    // Where conversations go is decided on the Mac only, never from a paired phone.
    if (!ON_MAC) {
      wrap.replaceChildren(
        dest && cur.external_consent ? h('div.note-card.warn', icon('external', { size: 18 }), h('p', h('strong', 'On. '), `Replies are written by an external model (${dest.host}). Your messages leave your Mac with each reply — including in private sessions.`)) : null,
        h('p.small.muted', 'The external model can only be turned on or off on the Mac itself, not from a paired device.'));
      return;
    }
    if (active) {
      wrap.replaceChildren(
        h('div.note-card.warn', icon('external', { size: 18 }), h('p', h('strong', 'On. '), `Replies are currently written by Anthropic’s ${externalModel(cur)} model. Your messages and the retrieved passages leave your Mac with each reply — including in private sessions.`)),
        useLocal());
      return;
    }
    // Another destination (an OpenAI-compatible server, or Ollama on another computer), set up outside this page.
    if (dest && dest.provider !== 'anthropic') {
      wrap.replaceChildren(
        h('div.note-card.warn', icon('external', { size: 18 }), h('p', h('strong', cur.external_consent ? 'On. ' : 'Paused. '),
          cur.external_consent ? `Replies are written by the model server at ${dest.host}; your messages are sent there with each reply.`
            : `Ananta is set to use the model server at ${dest.host}, which is not on this Mac. Nothing is sent there until you agree to it, so Ananta can’t reply.`)),
        h('div.row', useLocal('Use the model on this Mac', true)));
      return;
    }
    let disc;
    try { disc = await get('/api/external/disclosure?provider=anthropic'); }
    catch (e) { wrap.replaceChildren(h('p.muted', 'Could not load what would be sent: ' + e.message)); return; }
    const key = h('input.text-input.mono', { type: 'password', placeholder: cur.external_api_key === 'set' ? 'A key is saved (enter a new one to replace it)' : 'API key', 'aria-label': 'API key', autocomplete: 'off', spellcheck: 'false' });
    const model = h('input.text-input.mono', { value: externalModel(cur), 'aria-label': 'Model name', spellcheck: 'false' });
    const consent = h('input', { type: 'checkbox', id: 'ext-consent' });
    const enable = button('Turn on external model', async () => {
      // the consent is stored with the disclosure shown here (its digest); the server refuses consent without it
      // … and with the one-time confirmation this page received with it: the digest alone is not enough
      const values = { llm_provider: 'anthropic', external_consent: true, external_disclosure: disc.digest, external_confirmation: disc.confirmation, external_model: model.value.trim() };
      if (key.value.trim()) values.external_api_key = key.value.trim();
      await save(values, 'External model turned on');
      draw();
    }, { cls: 'btn btn-primary', attrs: { disabled: true } });
    const sync = () => { enable.disabled = !(consent.checked && (key.value.trim() || cur.external_api_key === 'set')); };
    key.addEventListener('input', sync); consent.addEventListener('change', sync);
    wrap.replaceChildren(
      cur.llm_provider === 'anthropic' ? h('div.note-card.warn', icon('info', { size: 18 }), h('p', h('strong', 'Paused. '), 'The external model is selected, but nothing is sent until you agree to what is described below. Until then Ananta can’t reply.')) : null,
      cur.llm_provider === 'anthropic' ? h('div.row', useLocal('Use the model on this Mac instead')) : null,
      h('div.disclosure', (disc.items || []).map((it) => h('p', h('strong', it.title + ' '), it.text))),
      field('API key', key, 'Stored only in Ananta’s settings on your Mac. It is never included in an export.'),
      field('Model', model),
      h('label.check-row', consent, h('span', 'I understand what will be sent and to whom, and I agree.')),
      h('div.row', enable));
  };
  draw();
  return section('external', 'External model', on ? null : 'Off by default. Ananta works fully on your Mac; an external model may write better replies, at the cost of privacy and money.', wrap);
}
