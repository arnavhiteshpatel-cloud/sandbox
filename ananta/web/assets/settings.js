// Settings: conversation, memory, voice, appearance, model, iPhone, privacy, and the optional external model.
import { h, toggle, segmented, button, iconButton, toast, confirmDialog, spinner, copyText } from './ui.js';
import { icon } from './icons.js';
import { get, post, patch, del } from './api.js';
import { state, saveSettings, loadStatus, voiceStatus, prefs, setPref } from './store.js';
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
    field('Depth', depth, 'Deeper reflection drafts a reply, critiques it against your situation, and revises it. It is usually two to three times slower on a local model.'),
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
  return section('memory', 'Memory', 'Ananta forgets each conversation unless you choose otherwise. Remembered items are short notes you approve, stored only on your Mac; you can edit or delete them at any time.', tg, body);
}

// ------------------------------------------------------------------ voice
function voiceSection(s) {
  const p = prefs();
  const status = h('div.voice-status', spinner());
  const voiceSel = h('select.select', { 'aria-label': 'Voice', disabled: true }, h('option', { value: '' }, 'Default voice'));
  voiceSel.addEventListener('change', () => save({ tts_voice: voiceSel.value }));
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
      voiceSel.replaceChildren(h('option', { value: '' }, 'Default voice'), ...Object.entries(groups).map(([l, list]) => h('optgroup', { label: langName(l) || l },
        list.map((v) => h('option', { value: v.id, selected: s.tts_voice === v.id }, `${v.name || v.id}${v.gender ? ` · ${v.gender}` : ''}${v.lang ? ` · ${v.lang}` : ''}`)))));
    }
    preview.disabled = !(vs.tts && vs.tts.ok);
  });

  return section('voice', 'Voice', 'Speech is recognised and spoken on your Mac. The microphone is used only while you have asked Ananta to listen.',
    status,
    field('Voice', h('div.row.nowrap', voiceSel, preview)),
    field('Speaking speed', h('div.range-row', speed, speedOut)),
    toggle('Speak replies automatically', s.auto_speak, (on) => save({ auto_speak: on }), { hint: 'In conversations, read each reply aloud when it is ready. Voice mode always speaks.' }),
    toggle('Review the transcript before sending', p.reviewTranscript, (on) => setPref('reviewTranscript', on), { hint: 'Recommended: lets you correct misheard names and Sanskrit terms.' }),
    toggle('Finish listening when I stop speaking', p.autoEnd, (on) => { setPref('autoEnd', on); thrField.hidden = !on; }, { hint: 'Off by default: tap once to start and once to finish, however long you pause.' }),
    thrField,
    field('Language you speak', lang, STT_LANGUAGE_HINT));
}

// ------------------------------------------------------------------ appearance
function appearanceSection(s) {
  return section('appearance', 'Appearance', null,
    field('Theme', segmented('theme', [{ value: 'light', label: 'Light', icon: 'sun' }, { value: 'dark', label: 'Dark', icon: 'moon' }, { value: 'auto', label: 'Automatic' }],
      s.theme || 'auto', (v) => save({ theme: v }, 'Theme changed'), { label: 'Theme' }), 'Automatic follows your device’s light or dark setting.'));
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
      field('Use a different local model', h('div.row.nowrap.model-override', input, dl, button('Save', () => save({ llm_model: input.value.trim() }, 'Model saved — used from the next reply'), { cls: 'btn' })),
        'Leave empty to use the recommendation for your Mac. Larger models reply more thoughtfully but more slowly.'),
      s.llm_model ? button('Use the recommended model', async () => { input.value = ''; await save({ llm_model: '' }); }, { cls: 'btn btn-quiet btn-small' }) : null);
  }).catch((e) => box.replaceChildren(h('p.muted', e.message)));
  return section('model', 'Model', 'Ananta thinks with a language model that runs on your Mac. Nothing you write is sent anywhere.', box);
}

// ------------------------------------------------------------------ iPhone
const ON_MAC = ['127.0.0.1', 'localhost', '[::1]', '::1'].includes(location.hostname);

function iphoneSection() {
  const box = h('div.form-stack', spinner());

  async function draw(force = true) {
    let st;
    try { st = await loadStatus(force); } catch (e) { box.replaceChildren(h('p.muted', e.message)); return; }
    const lu = st.lan_urls;
    const parts = [];
    if (ON_MAC) {
      parts.push(toggle('Allow my iPhone on this Wi-Fi', !!st.lan, (on) => setLan(on), {
        hint: 'Opens a secure (https) address on your home network. Each device must be paired once with a private link. Nothing goes over the internet.' }));
    } else {
      parts.push(h('p.row.tight', icon('check', { size: 16 }), h('span', 'This device is paired with your Mac.')));
    }
    if (!st.lan) {
      if (ON_MAC) parts.push(h('p.small.muted', 'Off: Ananta can only be opened on this Mac.'));
      box.replaceChildren(...parts);
      return;
    }
    if (ON_MAC) {
      const pair = lu ? lu.pair_url : null;
      parts.push(h('p.small.muted', 'Your Mac must be awake and on the same Wi-Fi network as your iPhone.'),
        h('ol.steps',
          lu && lu.ca_url ? h('li', h('strong', 'Trust this Mac (once). '), 'Scan this code with the iPhone camera (it opens in Safari), or type the address into Safari, then install the certificate profile:',
            h('div.pair-qr', h('img', { src: '/api/ca-qr.svg', alt: 'QR code for the certificate address', width: 176, height: 176, onerror: (e) => e.target.parentElement.remove() })),
            h('p.big-url.mono', lu.ca_url),
            'Then go to Settings › General › About › Certificate Trust Settings and turn on “Ananta local CA”.') : null,
          h('li', h('strong', 'Pair. '), 'Scan this code with the iPhone camera, or open the link on the phone.',
            pair ? h('div.pair-qr', h('img', { src: '/api/pair-qr.svg', alt: 'QR code for the pairing link', width: 196, height: 196, onerror: (e) => e.target.parentElement.remove() })) : null,
            pair ? h('div.row.nowrap', h('input.text-input.mono', { value: pair, readonly: true, 'aria-label': 'Pairing link' }),
              button('Copy', async () => toast((await copyText(pair)) ? 'Link copied' : 'Could not copy'), { cls: 'btn' }))
              : (st.pair_url_path ? h('p', 'Open ', h('code', st.pair_url_path), ' at this Mac’s local https address.') : null)),
          h('li', h('strong', 'Add to Home Screen '), '(Share › Add to Home Screen) for a full-screen Ananta.')),
        h('p.small.muted', 'Keep the pairing link private: anyone on your Wi-Fi with it could open your Ananta.'));
    }
    box.replaceChildren(...parts);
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
    const ok = await confirmDialog('Erase all your conversations, memory, bookmarks, notes, journal and reading history?', { confirmLabel: 'Erase', danger: true, detail: 'The scripture library and your settings stay. This cannot be undone.' });
    if (!ok) return;
    try {
      await post('/api/erase', { confirm: 'ERASE' });
      sessionStorage.removeItem('ananta.private');
      confirmInput.value = '';
      eraseBtn.disabled = true;
      toast('Everything has been erased.');
    } catch (e) { toast(e.message); }
  }, { cls: 'btn btn-danger', icon: 'trash', attrs: { disabled: true } });
  confirmInput.addEventListener('input', () => { eraseBtn.disabled = confirmInput.value.trim() !== 'ERASE'; });
  return section('privacy', 'Privacy & data', 'Your conversations, memory, notes and journal are stored only on your Mac, in Ananta’s own folder. Nothing is sent over the internet unless you turn on an external model below.',
    field('Export', h('div', h('a.btn', { href: '/api/export', download: 'ananta-export.json' }, icon('download', { size: 18 }), h('span', 'Export all my data'))), 'A single JSON file with your conversations, memory, bookmarks, notes, journal and settings.'),
    field('Erase', h('div.row.nowrap', confirmInput, eraseBtn), 'Type ERASE to enable the button.'));
}

// ------------------------------------------------------------------ external model
// `external_model` is its own setting (empty = the server's default); `llm_model` is only ever the local model.
const externalModel = (cur) => cur.external_model || cur.effective_external_model || 'claude-sonnet-5-5';

function externalSection(s) {
  const on = s.llm_provider === 'anthropic' && s.external_consent;
  const wrap = h('div.form-stack');
  const draw = () => {
    const cur = state.settings;
    const active = cur.llm_provider === 'anthropic' && cur.external_consent;
    if (active) {
      wrap.replaceChildren(
        h('div.note-card.warn', icon('external', { size: 18 }), h('p', h('strong', 'On. '), `Replies are currently written by Anthropic’s ${externalModel(cur)} model. Your messages and the retrieved passages leave your Mac with each reply — including in private sessions.`)),
        button('Turn off — use the local model again', async () => {
          // the local model (llm_model) was never touched, so there is nothing to restore
          await save({ llm_provider: 'ollama', external_consent: false }, 'External model turned off');
          draw();
        }, { cls: 'btn btn-primary' }));
      return;
    }
    const key = h('input.text-input.mono', { type: 'password', placeholder: cur.external_api_key === 'set' ? 'A key is saved (enter a new one to replace it)' : 'API key', 'aria-label': 'API key', autocomplete: 'off', spellcheck: 'false' });
    const model = h('input.text-input.mono', { value: externalModel(cur), 'aria-label': 'Model name', spellcheck: 'false' });
    const consent = h('input', { type: 'checkbox', id: 'ext-consent' });
    const enable = button('Turn on external model', async () => {
      const values = { llm_provider: 'anthropic', external_consent: true, external_model: model.value.trim() };
      if (key.value.trim()) values.external_api_key = key.value.trim();
      await save(values, 'External model turned on');
      draw();
    }, { cls: 'btn btn-primary', attrs: { disabled: true } });
    const sync = () => { enable.disabled = !(consent.checked && (key.value.trim() || cur.external_api_key === 'set')); };
    key.addEventListener('input', sync); consent.addEventListener('change', sync);
    wrap.replaceChildren(
      h('div.disclosure',
        h('p', h('strong', 'What would be sent. '), 'Each time you send a message: the conversation so far (up to the last ten exchanges), Ananta’s private summary of your situation, the scripture passages retrieved from your library, your tradition if set, and your remembered items if memory is on.'),
        h('p', h('strong', 'To whom. '), 'Anthropic (the Claude models), over the internet, using your own API key. Their data and retention policies apply, not Ananta’s.'),
        h('p', h('strong', 'Cost. '), 'Anthropic bills your account for every reply; “Deeper reflection” uses several requests per reply.'),
        h('p', h('strong', 'Privacy. '), 'Private sessions are sent too while this is on. Your library, journal, notes and bookmarks are never sent.')),
      field('API key', key, 'Stored only in Ananta’s settings on your Mac.'),
      field('Model', model),
      h('label.check-row', consent, h('span', 'I understand what will be sent and to whom, and I agree.')),
      h('div.row', enable));
  };
  draw();
  return section('external', 'External model', on ? null : 'Off by default. Ananta works fully on your Mac; an external model may write better replies, at the cost of privacy and money.', wrap);
}
