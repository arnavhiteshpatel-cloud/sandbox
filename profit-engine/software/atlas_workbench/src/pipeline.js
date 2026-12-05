/* Atlas pipeline CSV import/export. Pure functions, no dependencies. Runs in the browser and under node (tests).
   Import never silently coerces: every row is either accepted with clean values or rejected with a reason. */
(function (root) {
  'use strict';

  const COLS = ['name', 'src', 'amt', 'fun', 'stage', 'comm', 'at'];
  const STAGES = ['Lead', 'Application', 'Submitted', 'Approved', 'Docs out', 'Funded', 'Declined', 'Lost'];
  const PROB = { Lead: .05, Application: .15, Submitted: .3, Approved: .6, 'Docs out': .8, Funded: 1, Declined: 0, Lost: 0 };

  // Case/space-insensitive stage lookup: "funded", " DOCS  OUT " -> canonical name; null if unknown.
  function normaliseStage(v) {
    const k = String(v ?? '').trim().replace(/\s+/g, ' ').toLowerCase();
    return STAGES.find(s => s.toLowerCase() === k) || null;
  }

  // "1,500", "$1,500.50", " 2500 " -> number; "" -> 0; anything else (incl. negatives, "1.5k", "1,50") -> NaN.
  function parseMoney(v) {
    const s = String(v ?? '').trim().replace(/^\$\s*/, '');
    if (s === '') return 0;
    if (!/^(\d{1,3}(,\d{3})+|\d+)(\.\d+)?$/.test(s)) return NaN;
    return parseFloat(s.replace(/,/g, ''));
  }

  // RFC 4180-style parser: quoted fields may contain commas, doubled quotes and newlines.
  function parseCsv(text) {
    const rows = []; let row = [], f = '', q = false, i = 0;
    const s = String(text).replace(/^﻿/, '');
    while (i < s.length) {
      const c = s[i];
      if (q) {
        if (c === '"' && s[i + 1] === '"') { f += '"'; i += 2; continue; }
        if (c === '"') { q = false; i++; continue; }
        f += c; i++; continue;
      }
      if (c === '"') { q = true; i++; continue; }
      if (c === ',') { row.push(f); f = ''; i++; continue; }
      if (c === '\r' || c === '\n') {
        row.push(f); rows.push(row); row = []; f = '';
        i += c === '\r' && s[i + 1] === '\n' ? 2 : 1; continue;
      }
      f += c; i++;
    }
    if (f !== '' || row.length) { row.push(f); rows.push(row); }
    return rows.filter(r => !(r.length === 1 && r[0].trim() === ''));
  }

  // Undo the export's formula guard: a leading ' before = + - @ was added by csvCell().
  const unguard = v => /^'[=+\-@\t\r]/.test(v) ? v.slice(1) : v;

  /* Parse an exported pipeline CSV. Returns {rows, rejected:[{line, reason, raw}], error}.
     `error` is set (and rows empty) when the file as a whole is unusable (e.g. wrong header). */
  function importPipelineCsv(text, now = new Date().toISOString()) {
    const all = parseCsv(text);
    if (!all.length) return { rows: [], rejected: [], error: 'The file is empty.' };
    const header = all[0].map(h => h.trim().toLowerCase());
    const missing = COLS.filter(c => c !== 'at' && !header.includes(c));
    if (missing.length) return { rows: [], rejected: [], error: `Header must contain ${COLS.join(',')} (missing: ${missing.join(', ')}).` };
    const idx = Object.fromEntries(COLS.map(c => [c, header.indexOf(c)]));
    const rows = [], rejected = [];
    all.slice(1).forEach((v, k) => {
      const line = k + 2, get = c => idx[c] >= 0 ? unguard(String(v[idx[c]] ?? '').trim()) : '';
      const reasons = [];
      if (v.length > header.length) reasons.push(`${v.length} columns, header has ${header.length}`);
      const name = get('name'); if (!name) reasons.push('name is empty');
      const stage = normaliseStage(get('stage'));
      if (!stage) reasons.push(`unknown stage "${get('stage')}" (allowed: ${STAGES.join(', ')})`);
      const amt = parseMoney(get('amt')), comm = parseMoney(get('comm'));
      if (Number.isNaN(amt)) reasons.push(`amount "${get('amt')}" is not a number`);
      if (Number.isNaN(comm)) reasons.push(`commission "${get('comm')}" is not a number`);
      let at = get('at');
      if (!at) at = now;
      else if (Number.isNaN(Date.parse(at))) reasons.push(`date "${at}" is not a date`);
      if (reasons.length) rejected.push({ line, reason: reasons.join('; '), raw: v.join(',') });
      else rows.push({ name, src: get('src'), amt, fun: get('fun'), stage, comm, at });
    });
    return { rows, rejected, error: null };
  }

  // CSV cell with spreadsheet formula-injection guard (cells starting = + - @ tab CR get a leading ').
  function csvCell(v) {
    let s = String(v ?? '');
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;
    return '"' + s.replace(/"/g, '""') + '"';
  }
  const exportPipelineCsv = rows => [COLS.join(','), ...rows.map(x => COLS.map(k => csvCell(x[k])).join(','))].join('\n');

  // Clean whatever is in storage: drop non-objects, fix numbers so totals can never show NaN. An unknown stage is kept
  // as text (the UI flags it and weights it 0) rather than silently re-labelled.
  function sanitiseRows(d) {
    if (!Array.isArray(d)) throw new TypeError('stored pipeline is not a list');
    return d.filter(x => x && typeof x === 'object').map(x => ({
      name: String(x.name ?? ''), src: String(x.src ?? ''), fun: String(x.fun ?? ''),
      amt: Number.isFinite(+x.amt) ? +x.amt : 0, comm: Number.isFinite(+x.comm) ? +x.comm : 0,
      stage: normaliseStage(x.stage) || String(x.stage ?? ''), at: String(x.at ?? ''),
    }));
  }

  const api = { COLS, STAGES, PROB, normaliseStage, parseMoney, parseCsv, importPipelineCsv, csvCell, exportPipelineCsv, sanitiseRows };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AtlasPipeline = api;
})(this);
