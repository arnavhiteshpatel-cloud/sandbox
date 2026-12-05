'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('./helpers');
const { E } = H;

const OFFICIAL = H.read('V2-eCPR-Sample-Schema.xml');
const FIXTURE_CSV = H.read('official_sample.csv');

// Decimal elements are compared by numeric value in the "loose" comparison (8 vs 8.0).
const DECIMAL_LEAF = /\/CPR:(straightTime|overtime|doubletime|healthWelfare|vacationHoliday|pension|training|other|totHrs\w+|hrlyPayRate\w+|totalHrlyPayRate\w+|travelSubs|fedTax|FICA|stateTax|SDI|fundAdmin|savings|dues|totalDeductions|grossThisProject|grossAllWork|netWagePaidWeek)$/;
function looseEqual(a, b) {
  const fa = H.flatten(H.parseXML(a)), fb = H.flatten(H.parseXML(b));
  assert.equal(fa.length, fb.length, 'same number of nodes');
  fa.forEach((x, i) => {
    const y = fb[i];
    assert.equal(x[0], y[0], 'element path/order at node ' + i);
    assert.equal(x[1], y[1], 'attributes at ' + x[0]);
    if (DECIMAL_LEAF.test(x[0]) && x[2] !== '' && y[2] !== '') assert.equal(Number(x[2]), Number(y[2]), 'value at ' + x[0]);
    else assert.equal(x[2], y[2], 'text at ' + x[0]);
  });
}

test('fixture CSV is in sync with ECPR.sampleCSV()', () => {
  assert.equal(FIXTURE_CSV, E.sampleCSV());
});

test('official sample CSV converts with no errors and is byte-identical to DIR V2-eCPR-Sample-Schema.xml', () => {
  const r = E.convert(FIXTURE_CSV);
  assert.deepEqual(r.errors, []);
  assert.equal(r.files.length, 1);
  assert.equal(r.files[0].filename, 'eCPR_V2_100004_2026-07-12.xml');
  assert.equal(r.files[0].xml, OFFICIAL);
});

test('official sample: structure and values equal after whitespace normalisation', () => {
  const xml = E.convert(FIXTURE_CSV).files[0].xml;
  assert.deepEqual(H.parseXML(xml), H.parseXML(OFFICIAL));
  // Element order inside employee and classification follows the guideline order exactly
  const emp = H.parseXML(xml).children[3].children[2].children[0];
  assert.deepEqual(emp.children.map((c) => c.name.slice(4)),
    ['firstName', 'lastName', 'middleName', 'address', 'ssn', 'itin', 'notes', 'classifications', 'payments', 'deductions', 'earnings']);
  assert.deepEqual(emp.children[7].children[0].children.map((c) => c.name.slice(4)),
    ['craft', 'employeeLevel', 'apprenticeLevel', 'hrsWorkedEachDay', 'fringePaid', 'fringe', 'totHrs', 'hrlyPayRate']);
});

test('official sample: known spec inconsistencies are reported as warnings, not errors', () => {
  const r = E.convert(FIXTURE_CSV);
  const msgs = r.warnings.map((w) => w.column + ': ' + w.message);
  assert.equal(r.warnings.length, 3, msgs.join('\n'));
  assert.ok(msgs.some((m) => /net_wage_paid_week/.test(m)));
  assert.equal(msgs.filter((m) => /Total rate differs/.test(m)).length, 2);
});

test('loose round trip: integers, $ and commas, blank 2nd-row employee fields, blank dates/totals', () => {
  const rows = H.sampleRows();
  for (const r of rows) {
    for (let d = 1; d <= 7; d++) { r['day' + d + '_date'] = ''; r['day' + d + '_st'] = r['day' + d + '_st'].replace('.0', ''); }
    r.tot_hrs_st = r.tot_hrs_ot = r.tot_hrs_dt = '';
  }
  rows[0].gross_all_work = '$2,000.00';
  rows[0].total_deductions = '';
  rows[0].ssn = '111-22-3334';
  rows[0].week_ending = '7/12/2026';
  for (const k of ['first_name', 'last_name', 'middle_name', 'street', 'city', 'state', 'zip', 'notes', 'travel_subs',
    'ded_fed_tax', 'ded_fica', 'gross_this_project', 'gross_all_work', 'net_wage_paid_week', 'check_num', 'total_deductions']) rows[1][k] = '';
  rows[1].ded_other = '8';
  const r = E.convert(H.csvFrom(rows));
  assert.deepEqual(r.errors, []);
  looseEqual(r.files[0].xml, OFFICIAL);
});

test('CSV pasted from a spreadsheet (tab-separated) converts identically', () => {
  const tsv = E.parseCSV(FIXTURE_CSV).map((r) => r.join('\t')).join('\n');
  assert.equal(E.convert(tsv).files[0].xml, OFFICIAL);
});

test('statement of non-performance produces payroll with no employees', () => {
  const csv = 'contractor_name,contractor_pwcr,project_id,week_ending,statement_of_np\nHappy Contractor,2000024488,100004,2026-07-19,true\n';
  const r = E.convert(csv);
  assert.deepEqual(r.errors, []);
  const t = H.parseXML(r.files[0].xml);
  const payroll = t.children.find((c) => c.name === 'CPR:payrollInfo');
  assert.deepEqual(payroll.children.map((c) => [c.name, c.text]), [['CPR:statementOfNP', 'true'], ['CPR:forWeekEnding', '2026-07-19']]);
});

test('rows for two weeks produce two XML files', () => {
  const a = H.simpleRow();
  const b = H.simpleRow({ week_ending: '2026-07-19' });
  for (let d = 1; d <= 7; d++) { a['day' + d + '_date'] = ''; b['day' + d + '_date'] = ''; }
  const r = E.convert(H.csvFrom([a, b]));
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.files.map((f) => f.filename), ['eCPR_V2_100004_2026-07-12.xml', 'eCPR_V2_100004_2026-07-19.xml']);
  const days = H.parseXML(r.files[1].xml).children[3].children[2].children[0].children[7].children[0].children[3].children;
  assert.deepEqual(days.map((d) => [d.attrs.id, d.children[0].text]),
    [['1', '2026-07-13'], ['2', '2026-07-14'], ['3', '2026-07-15'], ['4', '2026-07-16'], ['5', '2026-07-17'], ['6', '2026-07-18'], ['7', '2026-07-19']]);
});

test('weekly summary CSV masks SSNs and totals the hours', () => {
  const f = E.convert(FIXTURE_CSV).files[0];
  assert.ok(!f.summaryCsv.includes('111223334'));
  assert.ok(f.summaryCsv.includes('SSN xxx-xx-3334'));
  const recs = E.parseCSV(f.summaryCsv).filter((r) => r.length > 1);
  const head = recs.find((r) => r[0] === 'Employee');
  const totals = recs.find((r) => r[0] === 'TOTALS');
  assert.equal(totals[head.indexOf('Total ST hrs')], '76.0');
  assert.equal(totals[head.indexOf('Total deductions')], '36.0');
  assert.equal(totals.length, head.length);
});

test('xmllint: generated files are well-formed and valid against the official eCPR-v2.xsd', { skip: !H.hasXmllint() && 'xmllint not installed' }, () => {
  const sample = E.convert(FIXTURE_CSV).files[0].xml;
  let r = H.xmllint(sample, false); assert.ok(r.ok, r.out);
  r = H.xmllint(sample, true); assert.ok(r.ok, r.out);
  const np = E.convert('contractor_name,contractor_pwcr,project_id,week_ending,statement_of_np\nX,2000024488,100004,2026-07-19,yes\n').files[0].xml;
  r = H.xmllint(np, true); assert.ok(r.ok, r.out);
  const itin = E.convert(H.csvFrom([H.simpleRow({ ssn: '', itin: '912345678', employee_level: 'Apprentice', apprentice_level: '10' })]));
  assert.deepEqual(itin.errors, []);
  r = H.xmllint(itin.files[0].xml, true); assert.ok(r.ok, r.out);
});
