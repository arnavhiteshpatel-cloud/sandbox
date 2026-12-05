'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const E = require('../src/ecpr.js');

const ROOT = path.join(__dirname, '..');
const DIST = path.join(ROOT, 'dist', 'ecpr_converter.html');

test('dist/ecpr_converter.html is built from the current sources', () => {
  const before = fs.existsSync(DIST) ? fs.readFileSync(DIST, 'utf8') : null;
  const r = spawnSync('python3', ['build.py'], { cwd: ROOT, encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  const html = fs.readFileSync(DIST, 'utf8');
  assert.ok(html.includes(fs.readFileSync(path.join(ROOT, 'src', 'ecpr.js'), 'utf8')), 'ecpr.js inlined');
  assert.ok(!html.includes('/*__ECPR_JS__*/'));
  if (before !== null) assert.equal(before, html, 'dist was stale; it has been rebuilt - rerun tests');
});

test('built HTML makes no network requests: no fetch/XHR/websocket/beacon APIs or external resources', () => {
  const html = fs.readFileSync(DIST, 'utf8');
  const banned = [/\bfetch\s*\(/, /XMLHttpRequest/, /WebSocket/, /EventSource/, /sendBeacon/, /importScripts/, /\bimport\s*\(/,
    /<link\b/i, /<iframe\b/i, /<img\b/i, /<object\b/i, /<embed\b/i, /\burl\s*\(/i, /@import/i, /<form\b/i,
    /\b(src|href|action|formaction|poster|data)\s*=\s*["']?\s*(https?:)?\/\//i, /\.src\s*=/, /window\.open\s*\(/, /location\s*(\.href)?\s*=/];
  for (const re of banned) assert.ok(!re.test(html), 'found forbidden pattern ' + re);
  // The only absolute URL allowed is the XML namespace identifier (a name, never fetched).
  const urls = html.match(/https?:\/\/[^\s"'<>)]+/g) || [];
  assert.ok(urls.length > 0);
  for (const u of urls) assert.equal(u, E.NS, 'unexpected URL in page: ' + u);
});

test('Content-Security-Policy blocks all connections', () => {
  const html = fs.readFileSync(DIST, 'utf8');
  const m = html.match(/<meta http-equiv="Content-Security-Policy" content="([^"]+)"/);
  assert.ok(m, 'CSP meta tag present');
  assert.match(m[1], /default-src 'none'/);
  assert.match(m[1], /connect-src 'none'/);
  assert.match(m[1], /form-action 'none'/);
  assert.ok(html.indexOf(m[0]) < html.indexOf('<script'), 'CSP precedes scripts');
});

test('page carries the disclaimer, privacy statement and an inactive email placeholder', () => {
  const html = fs.readFileSync(DIST, 'utf8');
  assert.match(html, /not affiliated with, endorsed by, or provided by<\/strong>\s+the California Department of Industrial Relations/);
  assert.match(html, /not legal, tax or payroll advice/);
  assert.match(html, /makes no network requests at all/);
  assert.match(html, /placeholder only/);
  assert.match(html, /<input type="email"[^>]*disabled/);
});
