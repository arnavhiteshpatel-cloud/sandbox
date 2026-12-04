// Mock mode (?mock=1): simulates the guide's SSE stream and voice endpoints in the browser so the interface can be
// developed and reviewed without waiting minutes for a local model. Library, settings, study etc. still use the
// real local server. Variants: ?mock=crisis shows the crisis-resources card; ?mock=slow paces the stream slowly.
// Mock conversations live only in this tab (sessionStorage) and never touch the server's database.

const params = new URLSearchParams(location.search);
if (params.has('mock')) sessionStorage.setItem('ananta.mock', params.get('mock') || '1');
export const MOCK = sessionStorage.getItem('ananta.mock') || '';

const SANSKRIT_247 = 'कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\nमा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥';
const IAST_247 = "karmaṇyevādhikāraste mā phaleṣu kadācana|\nmā karmaphalaheturbhūrmā te saṅgo'stvakarmaṇi||";
const SANSKRIT_248 = 'योगस्थः कुरु कर्माणि सङ्गं त्यक्त्वा धनञ्जय।\nसिद्ध्यसिद्ध्योः समो भूत्वा समत्वं योग उच्यते॥';
const IAST_248 = 'yogasthaḥ kuru karmāṇi saṅgaṃ tyaktvā dhanañjaya|\nsiddhyasiddhyoḥ samo bhūtvā samatvaṃ yoga ucyate||';

// Public-domain texts only: Annie Besant's translation (1922) and Śaṅkara's commentary in A. Mahadeva Sastri's
// translation (1901), exactly as they are in library.db (the commentary is cut short, and one OCR page break is
// joined). This file is in the public repository, so it must never embed in-copyright translations.
const BESANT = {
  edition_id: 'bhagavad-gita.en.besant', edition_title: "The Bhagavad-Gita, or The Lord's Song — tr. Annie Besant (4th ed., 1922)",
  kind: 'translation', author: "Annie Besant", lang: 'en', rights_class: "redistributable",
  attribution: "Annie Besant (tr.), The Bhagavad-Gita, 4th ed., G. A. Natesan & Co., Madras, 1922; transcription: English Wikisource, https://en.wikisource.org/wiki/Bhagavad-Gita_(Besant_4th) (proofread)",
  ref_system: "chapter.verse (701-verse numbering; ch.13 offset +1 vs 700-verse)",
};

const CITATIONS = [
  {
    n: 1, pids: ['bhagavad-gita.en.besant:2.47'], work_id: 'bhagavad-gita', work_title: 'Bhagavadgītā', ref: '2.47',
    label: 'Bhagavad Gītā 2.47', ...BESANT, path: ['Chapter 2', 'Verse 47'],
    text: "Thy business is with the action only, never with its fruits; so let not the fruit of action be thy motive, nor be thou to inaction attached.",
    translit: null, speakers: [{ id: 'krishna', name: 'Kṛṣṇa', addressee: 'Arjuna', also: [], note: null }],
    original_text: SANSKRIT_247, original_translit: IAST_247, original_edition: 'Bhagavad Gītā — Sanskrit text',
  },
  {
    n: 2, pids: ['bhagavad-gita.en.besant:2.48'], work_id: 'bhagavad-gita', work_title: 'Bhagavadgītā', ref: '2.48',
    label: 'Bhagavad Gītā 2.48', ...BESANT, path: ['Chapter 2', 'Verse 48'],
    text: "Perform action, O Dhananjaya, dwelling in union with the divine, renouncing attachments and balanced evenly in success and failure: equilibrium is called yoga.",
    translit: null, speakers: [{ id: 'krishna', name: 'Kṛṣṇa', addressee: 'Arjuna', also: [], note: null }],
    original_text: SANSKRIT_248, original_translit: IAST_248, original_edition: 'Bhagavad Gītā — Sanskrit text',
  },
  {
    n: 3, pids: ['bhagavad-gita.cm.en.shankara-mahadeva-sastri:2.47'], work_id: 'bhagavad-gita', work_title: 'Bhagavadgītā', ref: '2.47',
    label: 'Bhagavad Gītā 2.47 (Śaṅkara, tr. Mahadeva Sastri)', edition_id: 'bhagavad-gita.cm.en.shankara-mahadeva-sastri',
    edition_title: "Śaṅkara's Gītā-bhāṣya — English translation by A. Mahadeva Sastri (2nd ed., 1901)", kind: 'commentary-translation',
    author: "Śaṅkarācārya; tr. A. Mahadeva Sastri", lang: 'en', path: ['Chapter 2', 'Verse 47'],
    text: "You are qualified for works alone, not for the path of knowledge. And then, while doing works, let there be no desire for the results of works under any circumstances whatever. If you should have a thirst for the results of works, you will have to reap those fruits. Therefore let not your motive be the fruits of your action. …",
    translit: null, rights_class: "redistributable",
    attribution: "A. Mahadeva Sastri (tr.) of Śaṅkarācārya's Bhagavadgītā-bhāṣya;, The Bhagavad-Gita with the commentary of Sri Sankaracharya, 2nd ed., G. T. A. Printing Works, Mysore, 1901; OCR text: Internet Archive, https://archive.org/download/bhagavadgitawith00maharich/bhagavadgitawith00maharich_djvu.txt",
    ref_system: BESANT.ref_system,
    verse_speakers: [{ id: 'krishna', name: 'Kṛṣṇa', addressee: 'Arjuna', also: [], note: null }],
  },
];

const NOTES = {
  N1: {
    type: 'narrative', title: 'Arjuna’s despondency at Kurukṣetra',
    note: 'Arjuna’s despondency — Kurukṣetra, before the battle\n' +
      'Situation: Facing his own teachers and kin across the field, Arjuna is overwhelmed by the consequences he foresees and sets down his bow.\n' +
      'Dilemma: Duty as a warrior against love and loyalty to family; fear of outcomes he cannot control.\n' +
      'Choices: He stops, admits confusion, and asks Krishna for guidance rather than acting from panic.\n' +
      'Limits of the analogy: Arjuna’s situation is a war; the parallel here is only the paralysis that comes from fixing the mind on consequences.\n' +
      'Text locations: Bhagavad Gītā 1.28–47; 2.1–10',
  },
};

NOTES.D1 = {
  type: 'doctrine', title: 'Should one act without desire for results — and who, then, is the doer?',
  note: 'Question on which traditions differ: Should one act without desire for results — and who, then, is the doer?',
  doctrine: { question_id: 'action-and-results', question: 'Should one act without desire for results — and who, then, is the doer?', positions: [
    { school: 'advaita', position: 'Action without attachment purifies the mind; ultimately the Self is not the doer at all, and knowledge, not action, liberates.', key_texts: ['Gītā 2.47', 'Gītā 5.8–9', 'Śaṅkara, Gītābhāṣya on 2.47'], practical_consequence: 'Do your work fully, and loosen the sense of “I am the one who must make this succeed.”' },
    { school: 'vishishtadvaita', position: 'Act as an offering to the Lord, who is the inner controller; giving up the fruit means giving it to Him.', key_texts: ['Gītā 3.30', 'Gītā 18.66', 'Rāmānuja, Gītābhāṣya on 2.47'], practical_consequence: 'Offer the work and its outcome in trust; anxiety is answered by surrender.' },
    { school: 'general-epic', position: 'The Gītā holds duty and detachment together; the epic itself shows how hard that balance is.', key_texts: ['Gītā 2.47–48', 'Mahābhārata 12 (Śānti-parvan)'], practical_consequence: 'Expect the balance to be a practice, not a once-for-all decision.' },
  ] },
};

const UNVERIFIED_QUOTE = 'when we act for the fruit, the fruit binds us to anxiety';
const FINAL_TEXT =
  'It sounds like the waiting itself has become heavy. You have put real effort into this work, and now so much seems to hang on an outcome you cannot fully control. That worry is very human, and it is worth being gentle with yourself about it.\n\n' +
  'The Gītā speaks to exactly this tension. Krishna tells Arjuna, “Thy business is with the action only, never with its fruits” [1]. This is not an instruction to stop caring. Read with the verse that follows, it asks you to act while “balanced evenly in success and failure” — “equilibrium is called yoga” [2]. The care goes into the work; the outcome is released.\n\n' +
  `Śaṅkara’s commentary puts it plainly: “let not your motive be the fruits of your action” [3]. It is sometimes summed up as ${UNVERIFIED_QUOTE} (wording not found in the sources). One way to practise this: before you begin each day’s work, name what is in your hands today — the preparation, the honesty, the attention — and set the rest down, even briefly.\n\n` +
  'Arjuna’s own crisis began with this same paralysis about consequences [N1]. What helped him was not certainty about the outcome, but clarity about what was his to do. The traditions read this teaching a little differently — some as offering the work to God, some as seeing that the Self was never the doer [D1].\n\n' +
  'What part of this outcome feels most out of your hands right now?';

const CRISIS_TEXT =
  'I’m really glad you told me this. What you are carrying sounds very heavy, and you deserve support from someone who can be with you right now.\n\n' +
  'Please reach out to one of the people listed above — you can call or text, and you don’t need the right words. If you are in immediate danger, call emergency services.\n\n' +
  'The Gītā reminds us that the self is not destroyed even when everything feels unbearable [1]. Would you be willing to tell me whether you are safe at this moment?';

const RESOURCES = [
  { label: 'India', region: 'IN', items: [
    { name: 'Emergency services', contact: '112' },
    { name: 'Tele-MANAS (Govt. of India, 24×7 mental-health support)', contact: '14416 or 1-800-891-4416' },
    { name: 'Women’s helpline', contact: '181' },
    { name: 'Childline (children in danger)', contact: '1098' }] },
  { label: 'United States', region: 'US', items: [
    { name: 'Emergency services', contact: '911' },
    { name: '988 Suicide & Crisis Lifeline', contact: 'call or text 988' }] },
  { label: 'United Kingdom', region: 'UK', items: [
    { name: 'Emergency services', contact: '999' }, { name: 'Samaritans (24×7)', contact: '116 123' }] },
  { label: 'Elsewhere', region: 'INTL', items: [{ name: 'Find a helpline in your country', contact: 'findahelpline.com' }] },
];

function finalEvent(crisis) {
  const citations = crisis ? [CITATIONS[0]] : CITATIONS;
  return {
    type: 'final', text: crisis ? CRISIS_TEXT : FINAL_TEXT, draft: null, citations,
    notes: crisis ? {} : NOTES,
    verification: crisis
      ? { markers_removed: [], quotes_checked: 0, quotes_unverified: [], quotes_repointed: [], refs_checked: 0, refs_not_found: [], refs_unchecked: [], refs_attached: [], used: ['1'] }
      : { markers_removed: ['4', '3 (quotation not in that source)'], quotes_checked: 5, quotes_unverified: [UNVERIFIED_QUOTE], quotes_repointed: [],
        refs_checked: 1, refs_not_found: [], refs_unchecked: [], refs_attached: [], used: ['1', '2', '3', 'N1', 'D1'] },
    crisis, risk: crisis ? 'crisis' : 'none', resources: crisis ? RESOURCES : [],
    timing: { understand: 38.4, retrieve: 1.2, compose: 97.9, total: 141.6 },
  };
}

// ------------------------------------------------------------------ conversation store (this tab only)
const KEY = 'ananta.mock.convs';
function load() {
  try { return JSON.parse(sessionStorage.getItem(KEY)) || seed(); } catch { return seed(); }
}
function save(c) { sessionStorage.setItem(KEY, JSON.stringify(c)); }
function seed() {
  const now = Date.now() / 1000;
  const f = finalEvent(false);
  const meta = { citations: f.citations, notes: f.notes, verification: f.verification, crisis: false, risk: 'none', resources: [], timing: f.timing, model: 'qwen3:8b' };
  const c = {
    m_seed1: { id: 'm_seed1', title: 'Worried whether my work will succeed', created: now - 7200, updated: now - 7000, messages: [
      { role: 'user', content: 'I feel anxious about whether my work will succeed. How do I stop worrying about results?', created: now - 7200, meta: {} },
      { role: 'assistant', content: f.text, created: now - 7000, meta }] },
    m_seed2: { id: 'm_seed2', title: 'Is it wrong to feel angry at my father?', created: now - 86400 * 1.2, updated: now - 86400 * 1.2, messages: [] },
    m_seed3: { id: 'm_seed3', title: 'What does the Kaṭha Upaniṣad say about death?', created: now - 86400 * 9, updated: now - 86400 * 9, messages: [] },
  };
  save(c);
  return c;
}

const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json' } });
const sleep = (ms, signal) => new Promise((res, rej) => {
  const t = setTimeout(res, ms);
  signal && signal.addEventListener('abort', () => { clearTimeout(t); rej(new DOMException('aborted', 'AbortError')); });
});

/** Returns a Response for endpoints the mock handles, or undefined to fall through to the real server. */
export async function mockFetch(path, { method = 'GET', body = null } = {}) {
  if (!MOCK) return undefined;
  const url = new URL(path, location.origin);
  const p = url.pathname;
  const convs = load();
  if (p === '/api/conversations' && method === 'GET') {
    return json(Object.values(convs).filter((c) => !c.private).sort((a, b) => b.updated - a.updated)
      .map(({ id, title, created, updated, messages }) => ({ id, title, created, updated, n: messages.length })));
  }
  if (p === '/api/conversations' && method === 'POST') {
    const now = Date.now() / 1000;
    const id = 'm_' + Math.random().toString(36).slice(2, 10);
    const priv = !!(body && body.private);
    convs[id] = { id, title: priv ? 'Private conversation' : 'New conversation', created: now, updated: now, messages: [], private: priv };
    save(convs);
    return json({ id, title: convs[id].title, private: priv });
  }
  const m = p.match(/^\/api\/conversations\/(m_[\w]+)$/);
  if (m) {
    const c = convs[m[1]];
    if (method === 'GET') return c ? json(c) : json({ detail: 'conversation not found' }, 404);
    if (method === 'DELETE') { delete convs[m[1]]; save(convs); return json({ ok: true }); }
    if (method === 'PATCH') { if (c) c.title = body.title; save(convs); return json({ ok: true }); }
  }
  if (p === '/api/voice/status') {
    return json({ stt: { ok: true, backend: 'mock' }, tts: { ok: true, backend: 'mock' },
      voices: [{ id: 'mock-warm', name: 'Warm (mock)', lang: 'en' }, { id: 'mock-clear', name: 'Clear (mock)', lang: 'en' }] });
  }
  if (p === '/api/stt') {
    await sleep(1400);
    return json({ text: 'I keep coming back to the verse about karma yoga, the one about not being attached to the fruits of action. How do I actually live that at work?',
      low_confidence: ['karma', 'fruits'], language: 'en', duration: 7.2 });
  }
  if (p === '/api/tts/split') {
    const t = (body && body.text || '').replace(/\[(?:N|C|D)?\d+\]/g, '');
    return json({ chunks: t.split(/(?<=[.!?।])\s+/).map((s) => s.trim()).filter(Boolean) });
  }
  if (p === '/api/tts') {
    const words = ((body && body.text) || '').split(/\s+/).length;
    return new Response(toneWav(Math.min(4, 0.6 + words * 0.12)), { headers: { 'content-type': 'audio/wav' } });
  }
  return undefined;
}

/** Simulates the guide's event stream for a mock conversation. */
export async function mockStream(cid, payload, onEvent, signal) {
  const convs = load();
  const conv = convs[cid];
  const crisis = MOCK === 'crisis' || /\b(suicid|end it all|kill myself|want to die)/i.test(payload.content);
  const pace = MOCK === 'slow' ? 3 : 1;
  if (conv) {
    conv.messages.push({ role: 'user', content: payload.content, created: Date.now() / 1000, meta: {} });
    if (conv.messages.length === 1 && !conv.private) conv.title = payload.content.slice(0, 60) + (payload.content.length > 60 ? '…' : '');
    save(convs);
  }
  const fe = finalEvent(crisis);
  if (crisis) onEvent({ type: 'safety', level: 'crisis', signals: ['suicide'], resources: RESOURCES });
  onEvent({ type: 'stage', stage: 'listening' });
  await sleep(1500 * pace, signal);
  onEvent({ type: 'stage', stage: 'searching' });
  await sleep(900 * pace, signal);
  onEvent({ type: 'sources', items: fe.citations, notes: Object.fromEntries(Object.entries(fe.notes).map(([k, v]) => [k, { type: v.type, title: v.title }])) });
  if (payload.depth === 'deep') {
    onEvent({ type: 'stage', stage: 'reflecting' });
    await sleep(1600 * pace, signal);
  }
  onEvent({ type: 'stage', stage: 'writing' });
  // stream a slightly different draft: a made-up quotation that verification later unquotes and labels
  const draft = fe.text.replace(`${UNVERIFIED_QUOTE} (wording not found in the sources)`, `“${UNVERIFIED_QUOTE}” [3]`);
  const pieces = draft.match(/\S+\s*|\s+/g) || [];
  for (const piece of pieces) {
    onEvent({ type: 'delta', text: piece });
    await sleep((18 + Math.random() * 30) * pace, signal);
  }
  onEvent({ type: 'stage', stage: 'checking' });
  await sleep(700 * pace, signal);
  onEvent({ ...fe, draft });
  if (conv) {
    conv.messages.push({ role: 'assistant', content: fe.text, created: Date.now() / 1000,
      meta: { citations: fe.citations, notes: fe.notes, verification: fe.verification, crisis: fe.crisis, risk: fe.risk, resources: fe.resources, timing: fe.timing, model: 'mock' } });
    conv.updated = Date.now() / 1000;
    save(convs);
  }
  onEvent({ type: 'done' });
}

/** A soft, quiet sine tone as a WAV blob — stands in for synthesized speech in mock mode. */
function toneWav(seconds) {
  const rate = 16000, n = Math.floor(rate * seconds);
  const buf = new ArrayBuffer(44 + n * 2);
  const v = new DataView(buf);
  const w = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  w(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  w(36, 'data'); v.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) {
    const env = Math.min(1, i / 800, (n - i) / 800);
    v.setInt16(44 + i * 2, Math.sin(2 * Math.PI * 196 * i / rate) * 1800 * env, true);
  }
  return new Blob([buf], { type: 'audio/wav' });
}
