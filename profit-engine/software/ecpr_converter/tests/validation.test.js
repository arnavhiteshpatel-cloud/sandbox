'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('./helpers');
const { E } = H;

const R = (over) => H.simpleRow(over);
function run(rows, columns) { return E.convert(typeof rows === 'string' ? rows : H.csvFrom(rows, columns)); }
function expectError(rows, row, column, re, columns) {
  const r = run(rows, columns);
  assert.equal(r.ok, false, 'expected an error');
  assert.equal(r.files.length, 0, 'no files when there are errors');
  const hit = r.errors.find((e) => e.row === row && (column === null || e.column === column) && re.test(e.message));
  assert.ok(hit, 'expected error at row ' + row + ' column ' + column + ' matching ' + re + '; got:\n' + JSON.stringify(r.errors, null, 1));
  return r;
}
function expectWarning(rows, row, column, re) {
  const r = run(rows);
  assert.deepEqual(r.errors, []);
  assert.ok(r.warnings.find((w) => w.row === row && w.column === column && re.test(w.message)), JSON.stringify(r.warnings, null, 1));
  return r;
}

test('baseline row is valid with no warnings', () => {
  const r = run([R()]);
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.warnings, []);
});

test('empty input and header-only input', () => {
  expectError('', 1, '', /empty/);
  expectError(E.templateCSV(), 2, '', /No data rows/);
});

test('missing required column in header', () => {
  const cols = E.COLUMN_KEYS.filter((k) => k !== 'craft');
  expectError([R()], 1, '', /Missing required column\(s\): craft/, cols);
});

test('missing required values', () => {
  for (const k of ['contractor_name', 'first_name', 'last_name', 'street', 'city', 'state', 'zip', 'classification', 'craft',
    'employee_level', 'rate_st', 'gross_this_project', 'gross_all_work', 'net_wage_paid_week', 'check_num', 'contractor_pwcr', 'project_id', 'week_ending']) {
    expectError([R({ [k]: '' })], 2, k, /required/);
  }
  expectError([R({ ssn: '', itin: '' })], 2, 'ssn', /ssn or itin is required/);
});

test('row numbers count the header as row 1 and include blank lines', () => {
  const csv = H.csvFrom([R(), R({ ssn: '222334444', first_name: '' })]);
  const lines = csv.split('\r\n');
  lines.splice(2, 0, ''); // blank line becomes row 3; second employee is row 4
  expectError(lines.join('\r\n'), 4, 'first_name', /first_name is required/);
});

test('bad dates', () => {
  expectError([R({ week_ending: '2026-07-32' })], 2, 'week_ending', /not a valid calendar date/);
  expectError([R({ week_ending: '2026-02-29' })], 2, 'week_ending', /not a valid calendar date/);
  expectError([R({ week_ending: 'July 12' })], 2, 'week_ending', /not a valid calendar date/);
  expectError([R({ week_ending: '2010-01-06' })], 2, 'week_ending', /earliest allowed week ending is 2010-01-07/);
  expectError([R({ day3_date: '2026-13-08' })], 2, 'day3_date', /not a valid calendar date/);
});

test('day dates must match the week ending', () => {
  expectError([R({ day7_date: '2026-07-11' })], 2, 'day7_date', /does not match week_ending 2026-07-12: day 7 must be 2026-07-12/);
  expectError([R({ week_ending: '2026-07-19' })], 2, 'day1_date', /day 1 must be 2026-07-13/);
});

test('hours must be numeric, non-negative, < 100, max 2 decimals', () => {
  expectError([R({ day2_st: 'eight' })], 2, 'day2_st', /is not a number of hours/);
  expectError([R({ day2_ot: '-1' })], 2, 'day2_ot', /must not be negative/);
  expectError([R({ day2_dt: '1.234' })], 2, 'day2_dt', /more than 2 decimal places/);
  expectError([R({ day2_st: '100', tot_hrs_st: '' })], 2, 'day2_st', /less than 100 hours/);
});

test('money fields must be numeric', () => {
  expectError([R({ ded_fica: 'abc' })], 2, 'ded_fica', /is not a number/);
  expectError([R({ rate_st: '10000' })], 2, 'rate_st', /less than 10,000/);
  expectError([R({ fringe_pension: '(5.00)' })], 2, 'fringe_pension', /must not be negative/);
});

test('totals mismatch: total hours and total deductions', () => {
  expectError([R({ tot_hrs_st: '35.0' })], 2, 'tot_hrs_st', /is 35.0 but the daily straight-time hours add up to 36.0/);
  expectError([R({ tot_hrs_ot: '1' })], 2, 'tot_hrs_ot', /add up to 0.0/);
  expectError([R({ total_deductions: '40.00' })], 2, 'total_deductions', /add up to 36.0/);
});

test('SSN / ITIN format and uniqueness', () => {
  expectError([R({ ssn: '12345' })], 2, 'ssn', /must be exactly 9 digits/);
  expectError([R({ ssn: '12345678' })], 2, 'ssn', /leading zeros/);
  expectError([R({ ssn: '', itin: '9123' })], 2, 'itin', /must be exactly 9 digits/);
  // same SSN used for two different people
  expectError([R(), R({ first_name: 'Bob', classification: 'Other class' })], 3, 'first_name', /Each SSN\/ITIN must belong to exactly one person/);
  // dashes are accepted and removed
  const r = run([R({ ssn: '123-45-6789' })]);
  assert.match(r.files[0].xml, /<CPR:ssn>123456789<\/CPR:ssn>/);
});

test('PWCR and project ID format', () => {
  expectError([R({ contractor_pwcr: '12345' })], 2, 'contractor_pwcr', /exactly 10 digits/);
  expectError([R({ contractor_pwcr: '2.00E+09' })], 2, 'contractor_pwcr', /scientific notation/);
  expectError([R({ project_id: 'P-100' })], 2, 'project_id', /must be numeric/);
});

test('employee level and apprentice level', () => {
  expectError([R({ employee_level: 'foreman' })], 2, 'employee_level', /must be journeyman or apprentice/);
  expectError([R({ employee_level: 'apprentice', apprentice_level: '' })], 2, 'apprentice_level', /required for apprentices/);
  expectError([R({ employee_level: 'apprentice', apprentice_level: '11' })], 2, 'apprentice_level', /1 to 10/);
  expectError([R({ employee_level: 'apprentice', apprentice_level: '2.5' })], 2, 'apprentice_level', /whole number/);
  expectError([R({ employee_level: 'journeyman', apprentice_level: '3' })], 2, 'apprentice_level', /must be empty/);
  const r = run([R({ employee_level: 'Apprentice', apprentice_level: '07' })]);
  assert.match(r.files[0].xml, /<CPR:employeeLevel>apprentice<\/CPR:employeeLevel>\n\s+<CPR:apprenticeLevel>7<\/CPR:apprenticeLevel>/);
});

test('fringe paid flags', () => {
  expectError([R({ fringe_paid_to_employee: 'false', fringe_paid_to_plan: 'no' })], 2, 'fringe_paid_to_employee', /At least one/);
  expectError([R({ fringe_paid_to_plan: 'maybe' })], 2, 'fringe_paid_to_plan', /must be true or false/);
});

test('address fields', () => {
  expectError([R({ state: 'Calif' })], 2, 'state', /2-letter code/);
  expectError([R({ zip: '9123' })], 2, 'zip', /12345 or 12345-6789/);
  expectError([R({ street: 'x'.repeat(101) })], 2, 'street', /maximum is 100/);
  expectError([R({ check_num: 'x'.repeat(21) })], 2, 'check_num', /maximum is 20/);
  expectError([R({ notes: 'n'.repeat(257) })], 2, 'notes', /maximum is 256/);
  const r = run([R({ state: 'ca', zip: '912341234' })]);
  assert.match(r.files[0].xml, /<CPR:state>CA<\/CPR:state>\n\s+<CPR:zip>91234-1234<\/CPR:zip>/);
});

test('more than 24 hours on one day across classifications', () => {
  const a = R({ day1_st: '8.0', day1_ot: '4.0' , tot_hrs_st: '', tot_hrs_ot: '' });
  const b = R({ classification: 'Second class', day1_st: '8.0', day1_dt: '5.0', tot_hrs_st: '', tot_hrs_dt: '',
    first_name: '', last_name: '', street: '', city: '', gross_this_project: '' });
  expectError([a, b], 2, 'day1_st', /25.0 total hours across all classifications .*maximum is 24/);
});

test('classification with zero hours, and duplicate classification rows', () => {
  const zero = {}; for (let d = 1; d <= 7; d++) zero['day' + d + '_st'] = '0';
  expectError([R(Object.assign(zero, { tot_hrs_st: '' }))], 2, 'day1_st', /no hours/);
  expectError([R(), R()], 3, 'classification', /Duplicate classification/);
});

test('conflicting employee details across that employee\'s rows', () => {
  expectError([R(), R({ classification: 'Second', gross_this_project: '999.0' })], 3, 'gross_this_project', /differs from "1245.0" on row 2/);
});

test('payroll-level consistency', () => {
  expectError([R(), R({ ssn: '222334444', contractor_name: 'Other Co' })], 3, 'contractor_name', /differs/);
  const np = 'contractor_name,contractor_pwcr,project_id,week_ending,statement_of_np\nX,2000024488,100004,2026-07-12,true\n';
  const mixed = H.csvFrom([R({ statement_of_np: 'true' }), R({ ssn: '222334444' })]);
  expectError(mixed, 3, 'statement_of_np', /mix true and false/);
  assert.deepEqual(run(np).errors, []);
});

test('more than 500 employees in one payroll', () => {
  const rows = [];
  for (let i = 0; i < 501; i++) rows.push(R({ ssn: String(100000000 + i), ded_fed_tax: String(i + 1), total_deductions: '', net_wage_paid_week: String(1964 - i) }));
  expectError(rows, 2, '', /at most 500 employees/);
});

test('warnings: non-Sunday week ending, NP with employee data, identical deductions, gross > all work', () => {
  const sat = {}; for (let d = 1; d <= 7; d++) sat['day' + d + '_date'] = '';
  expectWarning([R(Object.assign(sat, { week_ending: '2026-07-11' }))], 2, 'week_ending', /is a Saturday/);
  const np = 'contractor_name,contractor_pwcr,project_id,week_ending,statement_of_np,first_name\nX,2000024488,100004,2026-07-12,true,Ann\n';
  expectWarning(np, 2, '', /employee data on this row is ignored/);
  expectWarning([R(), R({ ssn: '222334444', first_name: 'Bo' })], 3, 'ded_fed_tax', /identical to the employee on row 2/);
  expectWarning([R({ gross_this_project: '2500.0', net_wage_paid_week: '2464.0' })], 2, 'gross_this_project', /larger than gross_all_work/);
});
