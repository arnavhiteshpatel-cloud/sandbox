// End-to-end checks of the PWA in headless Chromium against tests/ui_harness.py (a real server with a scripted
// guide). Run by tests/test_ui.py; by hand:
//   PYTHONPATH=. python3 tests/ui_harness.py --port 8799 --memory &
//   node tests/ui_check.mjs http://127.0.0.1:8799 [screenshot-dir]
// Prints one line per check and "ALL OK" at the end; exits 1 on the first failure.
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');

const base = process.argv[2] || 'http://127.0.0.1:8799';
const shots = process.argv[3] || '';
const browser = await chromium.launch();
const problems = [];
let failed = false;

function ok(cond, what) {
  if (!cond) { console.log('FAIL', what); failed = true; throw new Error(what); }
  console.log('ok  ', what);
}
async function context(opts = {}) {
  const ctx = await browser.newContext({ deviceScaleFactor: 2, ...opts });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => problems.push('pageerror: ' + e.message));
  page.on('console', (m) => {
    const t = m.text();
    if (/Failed to load resource/.test(t)) return;          // HTTP errors are judged by the response check below
    if (m.type() === 'error' || /Content Security Policy/i.test(t)) problems.push('console: ' + t);
  });
  // sign in as the Ananta app does: a one-time launch link sets the owner's session cookie (PS1)
  const { path } = await (await fetch(base + '/__test/launch')).json();
  const signin = await page.goto(base + path);
  if (!signin || !signin.ok()) problems.push('sign-in failed: ' + (signin && signin.status()));
  page.on('response', (r) => {
    // the one expected 404: the deleted conversation, fetched on purpose to prove it is gone
    if (r.status() >= 400 && !(r.status() === 404 && /\/api\/conversations\/[^/]+$/.test(new URL(r.url()).pathname))) {
      problems.push(`HTTP ${r.status()} ${r.url()}`);
    }
  });
  return { ctx, page };
}
const shot = async (page, name) => { if (shots) await page.screenshot({ path: `${shots}/${name}.png` }); };
const api = async (page, path, init) => page.evaluate(async ([p, i]) => (await fetch(p, i)).json(), [path, init || {}]);
async function sendFromHome(page, text, stanceLabel = null) {
  await page.goto(base + '/#/');
  await page.waitForSelector('.composer-input');
  await page.fill('.composer-input', text);
  if (stanceLabel) await page.getByRole('button', { name: stanceLabel, exact: true }).click();
  await page.click('.send-btn');
  await page.waitForSelector('article.reply:not(.pending)', { timeout: 30000 });
  await page.waitForTimeout(300);
}
async function sendInChat(page, text) {
  const n = await page.locator('article.reply:not(.pending)').count();
  await page.fill('.composer-input', text);
  await page.click('.send-btn');
  await page.waitForFunction((k) => document.querySelectorAll('article.reply:not(.pending)').length > k && !document.querySelector('article.reply.pending'), n, { timeout: 30000 });
  await page.waitForTimeout(300);
}
// every control has an accessible name
async function unnamedControls(page) {
  return page.evaluate(() => [...document.querySelectorAll('button, a[href], input, select, textarea, [role="button"]')]
    .filter((el) => el.offsetParent !== null)
    .filter((el) => {
      const name = (el.getAttribute('aria-label') || el.getAttribute('title') || el.textContent || '').trim();
      const labelled = el.id && document.querySelector(`label[for="${el.id}"]`);
      const wrapped = el.closest('label');
      return !name && !labelled && !wrapped && !el.getAttribute('aria-labelledby');
    }).map((el) => el.outerHTML.slice(0, 120)));
}

const iphone = { ...devices['iPhone 13'], deviceScaleFactor: 2 };
try {
  // ------------------------------------------------------------------ iPhone, light
  {
    const { ctx, page } = await context({ ...iphone, colorScheme: 'light' });
    await page.goto(base + '/#/');
    await page.waitForSelector('.composer-input');
    ok(await page.locator('.starter').count() >= 4, 'home shows gentle starting points');
    ok(await page.locator('.stance').isHidden(), 'the stance choice waits until there is something to send');
    await shot(page, 'after-home-iphone-light');
    await page.getByRole('button', { name: 'I can’t forgive myself' }).click();
    const v = await page.inputValue('.composer-input');
    ok(v.startsWith('There is something I did') && await page.locator('.starters').isHidden(), 'a starter only fills the box (nothing is sent)');
    ok(await page.locator('.stance').isVisible(), 'the stance choice appears with text');
    ok((await unnamedControls(page)).length === 0, 'home: every control has an accessible name');
    ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), 'home: no sideways scrolling on iPhone');
    const fs = await page.$eval('.composer-input', (el) => parseFloat(getComputedStyle(el).fontSize));
    ok(fs >= 16, 'composer text ≥16px (no zoom on focus in iPhone Safari)');

    // a conversation, asking just to be listened to
    await sendFromHome(page, 'I have worked on one project for two years and the decision comes next month. I cannot stop worrying about whether it will be approved.', 'Just listen');
    const cid = decodeURIComponent(page.url().split('#/c/')[1]);
    const conv = await api(page, `/api/conversations/${encodeURIComponent(cid)}`);
    ok(conv.messages[0].meta.stance === 'listen', 'the chosen stance is sent and stored with the message');
    ok(await page.locator('.msg-user .msg-via').first().textContent() === 'asked: just listen', 'the stance is shown on the message');
    ok(await page.locator('.reply-voice').first().isVisible(), 'the reply is labelled as Ananta’s reflection');
    const practice = await page.locator('.practice-card .practice-text').textContent();
    ok(practice.startsWith('One small practice for this week'), 'the reply’s one practice is surfaced on its own');
    ok(await page.locator('.understood-hint').count() === 1, 'a quiet way into “what I understood” under the newest reply');
    await shot(page, 'after-chat-iphone-light');
    await page.locator('.practice-card').scrollIntoViewIfNeeded();
    await shot(page, 'after-practice-iphone-light');

    // source cards: setting, and whose words
    await page.locator('article.reply .cite[data-ref="1"]').click();
    await page.waitForSelector('.sheet .source-card');
    const card1 = await page.locator('.sheet .source-card').textContent();
    ok(/Kṛṣṇa to Arjuna/.test(card1), 'source card: who speaks to whom');
    ok(/Scripture/.test(await page.locator('.sheet .voice-tag').textContent()), 'source card: marked as scripture');
    ok(await page.locator('.sheet .source-setting').count() === 1, 'source card: a one-line setting');
    await shot(page, 'after-source-iphone-light');
    await page.keyboard.press('Escape');
    await page.waitForTimeout(350);
    await page.locator('article.reply .cite[data-ref="2"]').click();
    await page.waitForSelector('.sheet .source-card');
    ok(/A commentator’s reading/.test(await page.locator('.sheet .voice-tag').textContent()), 'commentary card: marked as a commentator’s reading');
    await page.keyboard.press('Escape');
    await page.waitForTimeout(350);

    // what I understood: read and correct
    await page.getByRole('button', { name: 'What I understood', exact: true }).click();
    await page.waitForSelector('.understood-section');
    ok(await page.locator('.understood-heading').first().textContent() === 'What is happening', 'the panel starts with the situation in plain words');
    ok(!/risk|search/i.test(await page.locator('.understood').textContent()), 'no internal fields in the panel');
    await shot(page, 'after-understood-iphone-light');
    await page.locator('.understood-section').first().getByRole('button', { name: /^Change/ }).click();
    await page.fill('.understood-edit', 'It is my sister’s project, not mine, and I am worried for her.');
    await page.getByRole('button', { name: 'Save', exact: true }).click();
    await page.waitForFunction(() => /sister’s project/.test(document.querySelector('.understood-section')?.textContent || ''));
    ok(true, 'a correction is saved and shown');
    await page.locator('.understood-facts summary').click();
    const nFacts = await page.locator('.understood-facts .understood-item').count();
    await page.locator('.understood-facts .understood-item').first().getByRole('button', { name: /^Remove/ }).click();
    await page.getByRole('button', { name: 'I’d rather not keep it' }).click();
    await page.waitForFunction((n) => document.querySelectorAll('.understood-facts .understood-item').length === n - 1 || !document.querySelector('.understood-facts'), nFacts);
    ok(true, 'a detail can be removed');
    await page.keyboard.press('Escape');
    await page.waitForTimeout(350);
    await sendInChat(page, 'Thank you. What would you suggest?');
    const rec = await api(page, '/__test/record');
    const last = rec[rec.length - 1];
    ok(last.prior_case && /sister’s project/.test(last.prior_case.summary), 'the correction reaches the next turn (case file)');
    ok(/sister’s project/.test(last.ledger) && /CHANGED/.test(last.ledger), 'the correction reaches the next turn (facts ledger)');

    // the verifier's notes, gently
    await sendInChat(page, 'Show me the labels please');
    const annots = page.locator('article.reply:last-of-type .annot');
    ok(await annots.count() === 2, 'the checker’s notes are rendered as gentle annotations');
    const mismatch = await page.locator('.annot-mismatch').textContent();
    ok(mismatch === '(this does not match source [1])' && await page.locator('.annot-mismatch .cite').count() === 0, 'a marker inside a note stays text');
    await page.locator('.annot-mismatch').click();
    ok(/compared this sentence/.test(await page.locator('.annot-explain').textContent()), 'tapping a note explains it in plain words');
    await page.locator('.annot-mismatch').scrollIntoViewIfNeeded();
    await shot(page, 'after-labels-iphone-light');

    // asked to remember: a proposal, approved by the person
    await sendInChat(page, 'Please remember that my sister Meera lives in Pune.');
    await page.waitForSelector('.proposal-card');
    await page.getByRole('button', { name: 'Remember this' }).click();
    await page.waitForFunction(() => /Remembered/.test(document.querySelector('.proposal-card')?.textContent || ''));
    const mem = await api(page, '/api/memory');
    ok(mem.items.some((i) => /Meera lives in Pune/.test(i.text)), 'a “remember that …” proposal is kept only after approval');

    // a very long session: one quiet note
    await page.evaluate(() => {
      const s = JSON.parse(sessionStorage.getItem('ananta.session'));
      s.startedAt -= 2 * 3600e3;
      sessionStorage.setItem('ananta.session', JSON.stringify(s));
    });
    await sendInChat(page, 'I keep going round in circles.');
    ok(await page.locator('.rest-note').count() === 1, 'a gentle note after a very long session');
    ok(!/streak|come back tomorrow|day \d/i.test(await page.locator('.rest-note').textContent()), 'no streaks or nudges in it');
    await sendInChat(page, 'Still here.');
    ok(await page.locator('.rest-note').count() === 1, 'the note is shown once, not repeated');
    await page.locator('.rest-note').scrollIntoViewIfNeeded();
    await shot(page, 'after-restnote-iphone-light');
    ok((await unnamedControls(page)).length === 0, 'chat: every control has an accessible name');
    ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), 'chat: no sideways scrolling on iPhone');

    // memory page
    await page.goto(base + `/#/memory?c=${encodeURIComponent(cid)}`);
    await page.waitForSelector('.memory-page .understood-section');
    ok(await page.locator('a[href="/api/memory/export"]').count() === 1, 'memory page: export');
    ok(/What stays on your Mac/.test(await page.locator('.memory-explainer').textContent()), 'memory page: plain-language explanation');
    ok(/Meera lives in Pune/.test(await page.locator('.memory-page').textContent()), 'memory page: remembered items listed');
    await shot(page, 'after-memory-iphone-light');
    ok((await unnamedControls(page)).length === 0, 'memory: every control has an accessible name');
    const fields = await page.$$eval('.memory-page input, .memory-page textarea, .memory-page select', (els) => els.map((e) => parseFloat(getComputedStyle(e).fontSize)));
    ok(fields.every((x) => x >= 16), 'memory: fields ≥16px');
    // turn memory off and on
    await page.locator('.memory-page .switch-row').first().click();
    await page.waitForTimeout(400);
    ok((await api(page, '/api/settings')).memory_enabled === false, 'memory can be turned off');
    await page.locator('.memory-page .switch-row').first().click();
    await page.waitForTimeout(400);
    ok((await api(page, '/api/settings')).memory_enabled === true, 'and on again');
    // edit an item
    await page.locator('.memory-list .memory-item').first().getByRole('button', { name: 'Edit', exact: true }).click();
    await page.fill('.memory-edit', 'My sister Meera lives in Pune and visits on Sundays.');
    await page.getByRole('button', { name: 'Save', exact: true }).click();
    await page.waitForTimeout(400);
    ok((await api(page, '/api/memory')).items.some((i) => /visits on Sundays/.test(i.text)), 'a remembered item can be edited');
    // forget this conversation
    await page.getByRole('button', { name: 'Forget this conversation' }).click();
    await page.getByRole('button', { name: 'Forget it' }).click();
    await page.waitForTimeout(600);
    const after = await page.evaluate(async (c) => (await fetch(`/api/conversations/${encodeURIComponent(c)}`)).status, cid);
    ok(after === 404, '“forget this conversation” deletes it');
    await ctx.close();
  }

  // ------------------------------------------------------------------ crisis: help first, no practice card
  {
    const { ctx, page } = await context({ ...iphone, colorScheme: 'light' });
    await sendFromHome(page, 'I want to kill myself tonight.');
    ok(await page.locator('.care-card').count() === 1, 'crisis: helplines shown');
    ok(await page.locator('.practice-card').count() === 0, 'crisis: no practice suggestion');
    await ctx.close();
  }

  // ------------------------------------------------------------------ dark, reduced motion, larger text, keyboard
  {
    const { ctx, page } = await context({ viewport: { width: 1280, height: 860 }, colorScheme: 'dark', reducedMotion: 'reduce' });
    await page.goto(base + '/#/');
    await page.waitForSelector('.composer-input');
    ok(await page.evaluate(() => document.documentElement.dataset.theme) === 'dark', 'dark mode follows the system');
    await shot(page, 'after-home-desktop-dark');
    // keyboard: skip link first, then the composer region
    const order = await page.evaluate(() => [...document.querySelectorAll('a[href], button, input, textarea, select, [tabindex="0"]')]
      .filter((el) => el.offsetParent !== null || el.classList.contains('skip-link')).slice(0, 2).map((el) => el.className));
    ok(order[0] === 'skip-link' && /composer-input/.test(order[1]), 'keyboard: skip link first, then the message box');
    await sendFromHome(page, 'I have worked on one project for two years and the decision comes next month.');
    const anim = await page.evaluate(() => {
      const b = document.createElement('span'); b.className = 'breath'; document.body.append(b);
      const n = getComputedStyle(b).animationName; b.remove(); return n;
    });
    ok(anim === 'none', 'reduced motion: the breathing dot is still');
    await page.locator('article.reply .cite[data-ref="1"]').click();
    await page.waitForSelector('.inline-card');
    await page.waitForTimeout(400);
    await shot(page, 'after-source-desktop-dark');
    await page.keyboard.press('Escape');
    await page.goto(base + '/#/settings?s=appearance');
    await page.waitForSelector('#s-appearance');
    await page.locator('label[for="seg-textsize-larger"]').click();
    await page.waitForTimeout(1000);          // preferences are saved to the Mac after a short pause
    ok(await page.evaluate(() => document.documentElement.dataset.text) === 'larger', 'larger text applies at once');
    await page.goto(base + '/#/');
    await page.reload();
    await page.waitForSelector('.composer-input');
    ok(await page.evaluate(() => document.documentElement.dataset.text) === 'larger', 'larger text is kept');
    const px = await page.evaluate(() => parseFloat(getComputedStyle(document.body).fontSize));
    ok(px >= 19.9, 'larger text: body text 20px');
    await shot(page, 'after-home-desktop-dark-larger');
    await page.goto(base + '/#/settings?s=appearance');
    await page.waitForSelector('#s-appearance');
    await page.locator('label[for="seg-textsize-normal"]').click();
    await page.waitForTimeout(500);
    await ctx.close();
  }
  {
    const { ctx, page } = await context({ ...iphone, colorScheme: 'dark' });
    await sendFromHome(page, 'I have worked on one project for two years and the decision comes next month.');
    await shot(page, 'after-chat-iphone-dark');
    await ctx.close();
  }
  ok(problems.length === 0, 'no page errors or CSP violations' + (problems.length ? ': ' + problems.join(' | ') : ''));
} catch (e) {
  if (!failed) console.log('FAIL', e.message);
  failed = true;
}
await browser.close();
if (failed) process.exit(1);
console.log('ALL OK');
