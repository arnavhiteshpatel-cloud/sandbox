'use strict';
// Test helpers: a tiny XML parser (enough for eCPR files), CSV builders and xmllint wrappers.
const fs = require('fs');
const path = require('path');
const os = require('os');
const { spawnSync } = require('child_process');
const E = require('../src/ecpr.js');

const FIX = path.join(__dirname, 'fixtures');
const read = (f) => fs.readFileSync(path.join(FIX, f), 'utf8');

function decode(s) {
  return s.replace(/&(lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);/g, (m, e) =>
    e === 'lt' ? '<' : e === 'gt' ? '>' : e === 'amp' ? '&' : e === 'quot' ? '"' : e === 'apos' ? "'" :
      String.fromCodePoint(e[1] === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)));
}

/** Parse XML into {name, attrs, children, text}. Comments, PIs and the declaration are dropped.
 *  Whitespace-only text between elements is ignored; leaf text is trimmed (whitespace normalisation). */
function parseXML(xml) {
  const re = /<\?[\s\S]*?\?>|<!--[\s\S]*?-->|<(\/?)([A-Za-z_][\w:.-]*)((?:\s+[\w:.-]+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*(\/?)>|([^<]+)/g;
  const root = { name: '#root', attrs: {}, children: [], text: '' };
  const stack = [root];
  let m;
  while ((m = re.exec(xml))) {
    if (m[0].startsWith('<?') || m[0].startsWith('<!--')) continue;
    const top = stack[stack.length - 1];
    if (m[5] !== undefined) { top.text += decode(m[5]); continue; }
    if (m[1] === '/') {
      if (top.name !== m[2]) throw new Error('mismatched </' + m[2] + '>, open <' + top.name + '>');
      stack.pop(); continue;
    }
    const attrs = {};
    (m[3] || '').replace(/([\w:.-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g, (_, k, a, b) => { attrs[k] = decode(a !== undefined ? a : b); });
    const node = { name: m[2], attrs, children: [], text: '' };
    top.children.push(node);
    if (m[4] !== '/') stack.push(node);
  }
  if (stack.length !== 1) throw new Error('unclosed element <' + stack[stack.length - 1].name + '>');
  const norm = (n) => ({ name: n.name, attrs: n.attrs, text: n.children.length ? '' : n.text.replace(/\s+/g, ' ').trim(), children: n.children.map(norm) });
  return norm(root).children[0];
}

/** Flatten a tree to [path, attrs, text] tuples, in document order. */
function flatten(node, prefix = '') {
  const p = prefix + '/' + node.name;
  const out = [[p, JSON.stringify(node.attrs), node.text]];
  node.children.forEach((c) => out.push(...flatten(c, p)));
  return out;
}

function hasXmllint() { return spawnSync('xmllint', ['--version']).status === 0; }
function xmllint(xml, schema) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ecpr-'));
  const f = path.join(dir, 'x.xml');
  fs.writeFileSync(f, xml);
  const args = ['--noout'].concat(schema ? ['--schema', path.join(FIX, 'eCPR-v2.xsd')] : [], [f]);
  const r = spawnSync('xmllint', args, { encoding: 'utf8' });
  fs.rmSync(dir, { recursive: true, force: true });
  return { ok: r.status === 0, out: (r.stdout || '') + (r.stderr || '') };
}

/** Rows of the official sample as objects (column -> value), for building test CSVs. */
function sampleRows() {
  const recs = E.parseCSV(E.sampleCSV());
  const head = recs[0];
  return recs.slice(1).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
function csvFrom(rows, columns = E.COLUMN_KEYS) {
  return E.toCSV([columns].concat(rows.map((o) => columns.map((k) => (o[k] == null ? '' : o[k])))));
}
/** A simple valid one-row employee for a given week. */
function simpleRow(over = {}) {
  const base = Object.assign({}, sampleRows()[1], {
    first_name: 'Ana', last_name: 'Lopez', middle_name: '', ssn: '123456789', notes: '',
    total_rate_st: '', total_rate_ot: '', total_rate_dt: '', net_wage_paid_week: '1964.0'
  });
  return Object.assign(base, over);
}

module.exports = { E, FIX, read, parseXML, flatten, hasXmllint, xmllint, sampleRows, csvFrom, simpleRow };
