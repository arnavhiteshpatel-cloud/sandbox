'use strict';
// End-to-end check in headless Chromium (skipped when Playwright is not installed).
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

let playwright = null;
try { playwright = require('playwright'); } catch (e) { /* optional */ }
const DIST = path.join(__dirname, '..', 'dist', 'ecpr_converter.html');
const OFFICIAL = fs.readFileSync(path.join(__dirname, 'fixtures', 'V2-eCPR-Sample-Schema.xml'), 'utf8');

test('browser: convert the sample, download XML, no console errors, no network requests', { skip: !playwright && 'playwright not installed', timeout: 60000 }, async () => {
  const browser = await playwright.chromium.launch();
  try {
    const context = await browser.newContext({ acceptDownloads: true });
    const page = await context.newPage();
    const problems = [], requests = [];
    page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') problems.push(m.type() + ': ' + m.text()); });
    page.on('pageerror', (e) => problems.push('pageerror: ' + e.message));
    page.on('request', (r) => requests.push(r.url()));
    const url = pathToFileURL(DIST).href;
    await page.goto(url);

    // Template download
    let [dl] = await Promise.all([page.waitForEvent('download'), page.click('#btnTemplate')]);
    const tpl = fs.readFileSync(await dl.path(), 'utf8');
    assert.match(tpl, /^contractor_name,contractor_pwcr,/);

    // Load example and convert
    await page.click('#btnExample');
    await page.click('#btnConvert');
    const status = await page.textContent('#status');
    assert.match(status, /Converted 1 payroll file\(s\) with 3 warning\(s\)/);
    assert.equal(await page.locator('#errorsBox').isHidden(), true);
    assert.equal(await page.textContent('pre.xml-preview'), OFFICIAL);

    [dl] = await Promise.all([page.waitForEvent('download'), page.click('button[data-kind="xml"]')]);
    assert.equal(dl.suggestedFilename(), 'eCPR_V2_100004_2026-07-12.xml');
    assert.equal(fs.readFileSync(await dl.path(), 'utf8'), OFFICIAL);
    [dl] = await Promise.all([page.waitForEvent('download'), page.click('button[data-kind="summary"]')]);
    assert.match(fs.readFileSync(await dl.path(), 'utf8'), /TOTALS/);

    // Error path: break a value, expect an error table and no download buttons
    await page.fill('#csvInput', (await page.inputValue('#csvInput')).replace('2026-07-12,false', '2026-07-32,false'));
    await page.click('#btnConvert');
    assert.match(await page.textContent('#status'), /error\(s\) found/);
    assert.match(await page.textContent('#errorsTable'), /not a valid calendar date/);
    assert.equal(await page.locator('button[data-kind="xml"]').count(), 0);

    // File input path
    await page.setInputFiles('#fileInput', path.join(__dirname, 'fixtures', 'official_sample.csv'));
    await page.waitForFunction(() => document.getElementById('csvInput').value.length > 100);
    await page.click('#btnConvert');
    assert.equal(await page.textContent('pre.xml-preview'), OFFICIAL);

    assert.deepEqual(problems, []);
    assert.deepEqual(requests.filter((u) => u !== url), [], 'no requests besides the page itself');
  } finally {
    await browser.close();
  }
});
