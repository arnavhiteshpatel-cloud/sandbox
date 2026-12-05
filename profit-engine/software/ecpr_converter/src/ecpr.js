/*
 * ecpr.js - CSV -> California DIR eCPR XML (schema version 2.0) converter.
 *
 * Pure functions, no dependencies, no I/O, no network. Works in the browser
 * (window.ECPR) and in Node (module.exports).
 *
 * Spec followed: "eCPR XML Guidelines, XML Schema Version 2.0" (DIR, Nov 2026),
 * the official V2 sample/blank XML files and the eCPR-v2.xsd schema.
 * This is an independent tool; it is not affiliated with or endorsed by DIR.
 */
(function (root) {
  'use strict';

  var NS = 'https://www.dir.ca.gov/Public-Works/CPR/eCPR-v2.xsd';
  var SCHEMA_VERSION = '2.0';
  var MAX_EMPLOYEES = 500;
  var EARLIEST_WEEK_ENDING = '2010-01-07';

  // ---------------------------------------------------------------------------
  // Column definitions (the CSV template). level: P = payroll (same on every row
  // of one project/week), E = employee (same on every row of one employee; may be
  // left blank on that employee's 2nd+ rows), C = classification (per row).
  // req: 'yes' | 'no' | 'cond'
  // ---------------------------------------------------------------------------
  var COLUMNS = [];
  function col(key, level, req, desc) { COLUMNS.push({ key: key, level: level, req: req, desc: desc }); }
  col('contractor_name', 'P', 'yes', 'Contractor / company legally responsible for this payroll. Max 56 characters.');
  col('contractor_pwcr', 'P', 'yes', 'Your DIR Public Works Contractor Registration number: exactly 10 digits.');
  col('awarding_body', 'P', 'no', 'Optional, for reference only. Max 56 characters.');
  col('project_id', 'P', 'yes', 'DIR project ID (digits only, 1-18 digits).');
  col('week_ending', 'P', 'yes', 'Payroll week ending date, YYYY-MM-DD (M/D/YYYY also accepted). The week is this date and the 6 days before it.');
  col('statement_of_np', 'P', 'no', 'true = statement of non-performance (no work this week; leave employee columns empty). Blank = false.');
  col('first_name', 'E', 'yes', 'Employee first name. Max 56 characters.');
  col('last_name', 'E', 'yes', 'Employee last name. Max 56 characters.');
  col('middle_name', 'E', 'no', 'Optional. Max 56 characters.');
  col('street', 'E', 'yes', 'Employee street address. Max 100 characters.');
  col('city', 'E', 'yes', 'Max 250 characters.');
  col('state', 'E', 'yes', '2-letter state code, e.g. CA.');
  col('zip', 'E', 'yes', '12345 or 12345-6789.');
  col('ssn', 'E', 'cond', '9 digits (dashes/spaces removed). SSN or ITIN is required on every row; it identifies the employee.');
  col('itin', 'E', 'cond', '9 digits. Use when the employee has no SSN.');
  col('notes', 'E', 'no', 'Optional free text, max 256 characters. DIR strips HTML tags.');
  col('classification', 'C', 'yes', 'Classification name as used on your certified payroll (e.g. "Laborer Group 1").');
  col('craft', 'C', 'yes', 'Craft name (e.g. "Laborer and Related Classifications"). Max 100 characters.');
  col('employee_level', 'C', 'yes', 'journeyman or apprentice.');
  col('apprentice_level', 'C', 'cond', 'Required for apprentices: whole number 1-10 (apprenticeship period). Leave empty for journeyman.');
  for (var d = 1; d <= 7; d++) {
    col('day' + d + '_date', 'C', 'no', 'Optional date of day ' + d + ' (YYYY-MM-DD). If given it must equal week_ending minus ' + (7 - d) + ' day(s). Blank = calculated.');
    col('day' + d + '_st', 'C', 'no', 'Day ' + d + ' straight-time hours (0 to 99.99, max 2 decimals). Blank = 0.');
    col('day' + d + '_ot', 'C', 'no', 'Day ' + d + ' overtime hours. Blank = 0.');
    col('day' + d + '_dt', 'C', 'no', 'Day ' + d + ' double-time hours. Blank = 0.');
  }
  col('tot_hrs_st', 'C', 'no', 'Optional check total of straight-time hours. Blank = calculated; if given it must equal the daily sum.');
  col('tot_hrs_ot', 'C', 'no', 'Optional check total of overtime hours.');
  col('tot_hrs_dt', 'C', 'no', 'Optional check total of double-time hours.');
  col('fringe_paid_to_employee', 'C', 'yes', 'true if fringe is paid to the worker in cash (true/false, yes/no). At least one of the two must be true.');
  col('fringe_paid_to_plan', 'C', 'yes', 'true if fringe is paid to an approved benefit plan.');
  col('fringe_health_welfare', 'C', 'no', 'Hourly fringe amount. Blank = 0.');
  col('fringe_vacation_holiday', 'C', 'no', 'Hourly fringe amount. Blank = 0.');
  col('fringe_pension', 'C', 'no', 'Hourly fringe amount. Blank = 0.');
  col('fringe_training', 'C', 'no', 'Hourly fringe amount. Blank = 0.');
  col('fringe_other', 'C', 'no', 'Hourly fringe amount for any other category. Blank = 0.');
  col('rate_st', 'C', 'yes', 'Base straight-time hourly rate (0 to 9999.99).');
  col('rate_ot', 'C', 'no', 'Base overtime hourly rate. Blank = 0.');
  col('rate_dt', 'C', 'no', 'Base double-time hourly rate. Blank = 0.');
  col('total_rate_st', 'C', 'no', 'Total ST rate = base + all fringe amounts. Blank = calculated. Sent as entered (DIR does not recalculate).');
  col('total_rate_ot', 'C', 'no', 'Total OT rate = base OT + all fringe amounts. Blank = calculated.');
  col('total_rate_dt', 'C', 'no', 'Total DT rate = base DT + all fringe amounts. Blank = calculated.');
  col('travel_subs', 'E', 'no', 'Employer-paid travel/subsistence this week. Not a deduction. Blank = 0.');
  col('ded_fed_tax', 'E', 'no', 'Federal income tax withheld. Blank = 0.');
  col('ded_fica', 'E', 'no', 'FICA (Social Security + Medicare). Blank = 0.');
  col('ded_state_tax', 'E', 'no', 'State income tax. Blank = 0.');
  col('ded_sdi', 'E', 'no', 'CA SDI. Blank = 0.');
  col('ded_fund_admin', 'E', 'no', 'Fund administration. Blank = 0.');
  col('ded_savings', 'E', 'no', 'Savings. Blank = 0.');
  col('ded_dues', 'E', 'no', 'Union dues. Blank = 0.');
  col('ded_other', 'E', 'no', 'Any other deduction. Blank = 0.');
  col('total_deductions', 'E', 'no', 'Optional check total. Blank = calculated; if given it must equal the sum of the ded_ columns.');
  col('gross_this_project', 'E', 'yes', 'Gross wages earned on this project this week.');
  col('gross_all_work', 'E', 'yes', 'Gross wages earned on all work this week.');
  col('net_wage_paid_week', 'E', 'yes', 'Net wages paid for the week.');
  col('check_num', 'E', 'yes', 'Check or transaction number; "CASH" for cash. Max 20 characters.');

  var COLUMN_KEYS = COLUMNS.map(function (c) { return c.key; });
  var COLUMN_BY_KEY = {};
  COLUMNS.forEach(function (c) { COLUMN_BY_KEY[c.key] = c; });

  var DED_FIELDS = [
    ['ded_fed_tax', 'fedTax'], ['ded_fica', 'FICA'], ['ded_state_tax', 'stateTax'], ['ded_sdi', 'SDI'],
    ['ded_fund_admin', 'fundAdmin'], ['ded_savings', 'savings'], ['ded_dues', 'dues'], ['ded_other', 'other']
  ];
  var FRINGE_FIELDS = [
    ['fringe_health_welfare', 'healthWelfare'], ['fringe_vacation_holiday', 'vacationHoliday'],
    ['fringe_pension', 'pension'], ['fringe_training', 'training'], ['fringe_other', 'other']
  ];
  var EMP_TEXT = ['first_name', 'last_name', 'middle_name', 'street', 'city', 'state', 'zip', 'itin', 'notes', 'check_num'];
  var EMP_NUM = ['travel_subs'].concat(DED_FIELDS.map(function (f) { return f[0]; }),
    ['total_deductions', 'gross_this_project', 'gross_all_work', 'net_wage_paid_week']);
  var EMPLOYEE_DATA_KEYS = COLUMNS.filter(function (c) { return c.level !== 'P'; }).map(function (c) { return c.key; });

  // ---------------------------------------------------------------------------
  // CSV
  // ---------------------------------------------------------------------------
  /** Parse CSV (RFC 4180; also tab-separated if the header has tabs and no commas).
   *  Returns array of records (arrays of strings). Each record has .line (1-based record number). */
  function parseCSV(text) {
    text = String(text == null ? '' : text);
    if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
    var firstLine = text.split(/\r\n|\n|\r/, 1)[0] || '';
    var delim = (firstLine.indexOf('\t') >= 0 && firstLine.indexOf(',') < 0) ? '\t' : ',';
    var records = [], rec = [], field = '', i = 0, inQ = false, n = text.length, c;
    while (i < n) {
      c = text[i];
      if (inQ) {
        if (c === '"') {
          if (text[i + 1] === '"') { field += '"'; i += 2; continue; }
          inQ = false; i++; continue;
        }
        field += c; i++; continue;
      }
      if (c === '"' && field === '') { inQ = true; i++; continue; }
      if (c === delim) { rec.push(field); field = ''; i++; continue; }
      if (c === '\r' || c === '\n') {
        rec.push(field); field = ''; records.push(rec); rec = [];
        if (c === '\r' && text[i + 1] === '\n') i++;
        i++; continue;
      }
      field += c; i++;
    }
    if (field !== '' || rec.length) { rec.push(field); records.push(rec); }
    records.forEach(function (r, idx) { r.line = idx + 1; });
    return records;
  }

  function csvCell(v) {
    v = v == null ? '' : String(v);
    return /[",\r\n]/.test(v) || /^\s|\s$/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  }
  function toCSV(rows) { return rows.map(function (r) { return r.map(csvCell).join(','); }).join('\r\n') + '\r\n'; }

  function normHeader(h) {
    return String(h).trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
  }

  // ---------------------------------------------------------------------------
  // Value helpers
  // ---------------------------------------------------------------------------
  function clean(s) { return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }
  function cleanNotes(s) { return String(s == null ? '' : s).replace(/\r\n?/g, '\n').trim(); }

  /** Parse a non-negative decimal. Returns {cents, text} or {error}. Accepts "$1,234.50". */
  function parseAmount(raw) {
    var s = String(raw).trim().replace(/^\$/, '').replace(/,(?=\d{3}(\D|$))/g, '');
    if (/^\(.*\)$/.test(s) || /^-/.test(s)) return { error: 'must not be negative' };
    s = s.replace(/^\+/, '');
    if (!/^(\d+(\.\d*)?|\.\d+)$/.test(s)) return { error: 'is not a number' };
    var parts = s.split('.');
    var intPart = parts[0].replace(/^0+(?=\d)/, '') || '0';
    var frac = parts.length > 1 ? parts[1] : null;
    if (frac !== null && frac.length > 2) {
      if (/^0*$/.test(frac.slice(2))) frac = frac.slice(0, 2);
      else return { error: 'has more than 2 decimal places' };
    }
    if (frac === '') frac = null;
    var text = frac === null ? intPart + '.0' : intPart + '.' + frac;
    var cents = Number(intPart) * 100 + (frac === null ? 0 : Number((frac + '00').slice(0, 2)));
    return { cents: cents, text: text };
  }
  /** Format integer cents like the official sample: 4000 -> "40.0", 1579 -> "15.79", 650 -> "6.5". */
  function fmtCents(cents) {
    var neg = cents < 0; cents = Math.abs(Math.round(cents));
    var s = Math.floor(cents / 100) + '.' + ('0' + (cents % 100)).slice(-2);
    s = s.replace(/0$/, '');
    if (/\.$/.test(s)) s += '0';
    return (neg ? '-' : '') + s;
  }
  function parseBool(raw) {
    var s = String(raw).trim().toLowerCase();
    if (s === '') return undefined;
    if (['true', 't', 'yes', 'y', '1', 'x'].indexOf(s) >= 0) return true;
    if (['false', 'f', 'no', 'n', '0'].indexOf(s) >= 0) return false;
    return null;
  }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  /** Parse YYYY-MM-DD (or YYYY/MM/DD, M/D/YYYY). Returns ISO string or null if not a real date. */
  function parseDate(raw) {
    var s = String(raw).trim(), m, y, mo, da;
    if ((m = /^(\d{4})[-\/](\d{1,2})[-\/](\d{1,2})$/.exec(s))) { y = +m[1]; mo = +m[2]; da = +m[3]; }
    else if ((m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(s))) { y = +m[3]; mo = +m[1]; da = +m[2]; }
    else return null;
    var dt = new Date(Date.UTC(y, mo - 1, da));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== da) return null;
    return y + '-' + pad2(mo) + '-' + pad2(da);
  }
  function addDays(iso, n) {
    var p = iso.split('-');
    var dt = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n));
    return dt.getUTCFullYear() + '-' + pad2(dt.getUTCMonth() + 1) + '-' + pad2(dt.getUTCDate());
  }
  function weekday(iso) {
    var p = iso.split('-');
    return ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])).getUTCDay()];
  }
  function digitsOnly(raw) { return String(raw).replace(/[\s-]/g, ''); }

  // ---------------------------------------------------------------------------
  // XML
  // ---------------------------------------------------------------------------
  // Characters not allowed in XML 1.0 are removed (validation warns about them).
  var INVALID_XML_CHARS = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g;
  var HAS_INVALID_XML_CHAR = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/;
  function escapeXML(s) {
    return String(s == null ? '' : s).replace(INVALID_XML_CHARS, '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&apos;');
  }

  /** Build eCPR V2 XML for one payroll (one project, one week). Layout mirrors the official sample. */
  function toXML(p) {
    var out = [];
    function line(ind, s) { out.push(new Array(ind + 1).join('  ') + s); }
    function el(ind, name, text) { line(ind, '<CPR:' + name + '>' + escapeXML(text) + '</CPR:' + name + '>'); }
    out.push('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>');
    line(0, '<CPR:eCPR xmlns:CPR="' + NS + '">');
    el(1, 'version', SCHEMA_VERSION);
    line(1, '<CPR:contractorInfo>');
    el(2, 'contractorName', p.contractorName);
    el(2, 'contractorPWCR', p.contractorPWCR);
    line(1, '</CPR:contractorInfo>');
    line(1, '<CPR:projectInfo>');
    el(2, 'awardingBody', p.awardingBody);
    el(2, 'projectID', p.projectID);
    line(1, '</CPR:projectInfo>');
    line(1, '<CPR:payrollInfo>');
    el(2, 'statementOfNP', p.statementOfNP ? 'true' : 'false');
    el(2, 'forWeekEnding', p.weekEnding);
    if (!p.statementOfNP) {
      line(2, '<CPR:employees>');
      p.employees.forEach(function (e) {
        line(3, '<CPR:employee>');
        el(4, 'firstName', e.firstName);
        el(4, 'lastName', e.lastName);
        el(4, 'middleName', e.middleName);
        line(4, '<CPR:address>');
        el(5, 'street', e.street); el(5, 'city', e.city); el(5, 'state', e.state); el(5, 'zip', e.zip);
        line(4, '</CPR:address>');
        el(4, 'ssn', e.ssn);
        el(4, 'itin', e.itin);
        el(4, 'notes', e.notes);
        line(4, '<CPR:classifications>');
        e.classifications.forEach(function (c) {
          line(5, '<CPR:classification name="' + escapeXML(c.name) + '">');
          el(6, 'craft', c.craft);
          el(6, 'employeeLevel', c.employeeLevel);
          el(6, 'apprenticeLevel', c.apprenticeLevel);
          line(6, '<CPR:hrsWorkedEachDay>');
          c.days.forEach(function (dd) {
            line(7, '<CPR:day id="' + dd.id + '">');
            el(8, 'date', dd.date); el(8, 'straightTime', dd.st); el(8, 'overtime', dd.ot); el(8, 'doubletime', dd.dt);
            line(7, '</CPR:day>');
          });
          line(6, '</CPR:hrsWorkedEachDay>');
          line(6, '<CPR:fringePaid>');
          el(7, 'paidToEmployee', c.paidToEmployee ? 'true' : 'false');
          el(7, 'paidToBenefitPlan', c.paidToBenefitPlan ? 'true' : 'false');
          line(6, '</CPR:fringePaid>');
          line(6, '<CPR:fringe>');
          FRINGE_FIELDS.forEach(function (f) { el(7, f[1], c.fringe[f[1]]); });
          line(6, '</CPR:fringe>');
          line(6, '<CPR:totHrs>');
          el(7, 'totHrsStraightTime', c.totSt); el(7, 'totHrsOvertime', c.totOt); el(7, 'totHrsDoubletime', c.totDt);
          line(6, '</CPR:totHrs>');
          line(6, '<CPR:hrlyPayRate>');
          el(7, 'hrlyPayRateStraightTime', c.rateSt); el(7, 'hrlyPayRateOvertime', c.rateOt); el(7, 'hrlyPayRateDoubletime', c.rateDt);
          el(7, 'totalHrlyPayRateStraightTime', c.totalRateSt); el(7, 'totalHrlyPayRateOvertime', c.totalRateOt); el(7, 'totalHrlyPayRateDoubletime', c.totalRateDt);
          line(6, '</CPR:hrlyPayRate>');
          line(5, '</CPR:classification>');
        });
        line(4, '</CPR:classifications>');
        line(4, '<CPR:payments>');
        el(5, 'travelSubs', e.travelSubs);
        line(4, '</CPR:payments>');
        line(4, '<CPR:deductions>');
        DED_FIELDS.forEach(function (f) { el(5, f[1], e.deductions[f[1]]); });
        el(5, 'totalDeductions', e.deductions.total);
        line(4, '</CPR:deductions>');
        line(4, '<CPR:earnings>');
        el(5, 'grossThisProject', e.grossThisProject); el(5, 'grossAllWork', e.grossAllWork);
        el(5, 'netWagePaidWeek', e.netWagePaidWeek); el(5, 'checkNum', e.checkNum);
        line(4, '</CPR:earnings>');
        line(3, '</CPR:employee>');
      });
      line(2, '</CPR:employees>');
    }
    line(1, '</CPR:payrollInfo>');
    line(0, '</CPR:eCPR>');
    return out.join('\n');
  }

  // ---------------------------------------------------------------------------
  // WH-347-style weekly summary CSV (layout inspired by the federal WH-347; NOT the official form)
  // ---------------------------------------------------------------------------
  function safeText(v) { v = v == null ? '' : String(v); return /^[=+\-@\t\r]/.test(v) ? "'" + v : v; }
  function maskId(e) {
    if (e.ssn) return 'SSN xxx-xx-' + e.ssn.slice(-4);
    if (e.itin) return 'ITIN xxx-xx-' + e.itin.slice(-4);
    return '';
  }
  function toSummaryCSV(p) {
    var rows = [];
    rows.push(['Weekly certified payroll summary (WH-347-style layout; not an official form; generated from your CSV)']);
    rows.push(['Contractor', safeText(p.contractorName)]);
    rows.push(['PWCR', p.contractorPWCR]);
    rows.push(['Project ID', p.projectID]);
    rows.push(['Awarding body', safeText(p.awardingBody)]);
    rows.push(['Week ending', p.weekEnding]);
    rows.push(['Statement of non-performance', p.statementOfNP ? 'yes' : 'no']);
    rows.push([]);
    if (p.statementOfNP) { rows.push(['No work performed this week.']); return toCSV(rows); }
    var dates = [];
    for (var i = 6; i >= 0; i--) dates.push(addDays(p.weekEnding, -i));
    var head = ['Employee', 'ID (last 4)', 'Classification', 'Craft', 'Level'];
    dates.forEach(function (dt) { head.push(dt + ' ST', dt + ' OT', dt + ' DT'); });
    head = head.concat(['Total ST hrs', 'Total OT hrs', 'Total DT hrs', 'Rate ST', 'Rate OT', 'Rate DT',
      'Fringe per hr', 'Fringe paid to', 'Total rate ST', 'Gross this project', 'Gross all work',
      'Fed tax', 'FICA', 'State tax', 'SDI', 'Fund admin', 'Savings', 'Dues', 'Other ded.', 'Total deductions',
      'Travel/subsistence', 'Net wages paid', 'Check #']);
    rows.push(head);
    var tot = { hours: new Array(21).fill(0), st: 0, ot: 0, dt: 0, gross: 0, all: 0, ded: {}, total: 0, travel: 0, net: 0 };
    p.employees.forEach(function (e) {
      e.classifications.forEach(function (c, ci) {
        var name = [e.lastName, e.firstName].join(', ') + (e.middleName ? ' ' + e.middleName : '');
        var r = [safeText(name), maskId(e), safeText(c.name), safeText(c.craft),
          c.employeeLevel === 'apprentice' ? 'Apprentice ' + c.apprenticeLevel : 'Journeyman'];
        c.days.forEach(function (dd, di) {
          r.push(dd.st, dd.ot, dd.dt);
          tot.hours[di * 3] += parseAmount(dd.st).cents; tot.hours[di * 3 + 1] += parseAmount(dd.ot).cents; tot.hours[di * 3 + 2] += parseAmount(dd.dt).cents;
        });
        tot.st += parseAmount(c.totSt).cents; tot.ot += parseAmount(c.totOt).cents; tot.dt += parseAmount(c.totDt).cents;
        var fringeSum = FRINGE_FIELDS.reduce(function (a, f) { return a + parseAmount(c.fringe[f[1]]).cents; }, 0);
        var paidTo = [c.paidToEmployee ? 'employee' : '', c.paidToBenefitPlan ? 'plan' : ''].filter(Boolean).join(' + ');
        r.push(c.totSt, c.totOt, c.totDt, c.rateSt, c.rateOt, c.rateDt, fmtCents(fringeSum), paidTo, c.totalRateSt);
        if (ci === 0) {
          r.push(e.grossThisProject, e.grossAllWork);
          DED_FIELDS.forEach(function (f) { r.push(e.deductions[f[1]]); tot.ded[f[1]] = (tot.ded[f[1]] || 0) + parseAmount(e.deductions[f[1]]).cents; });
          r.push(e.deductions.total, e.travelSubs, e.netWagePaidWeek, safeText(e.checkNum));
          tot.gross += parseAmount(e.grossThisProject).cents; tot.all += parseAmount(e.grossAllWork).cents;
          tot.total += parseAmount(e.deductions.total).cents; tot.travel += parseAmount(e.travelSubs).cents;
          tot.net += parseAmount(e.netWagePaidWeek).cents;
        } else {
          for (var k = 0; k < 14; k++) r.push('');
        }
        rows.push(r);
      });
    });
    var t = ['TOTALS', '', '', '', ''];
    tot.hours.forEach(function (h) { t.push(fmtCents(h)); });
    t.push(fmtCents(tot.st), fmtCents(tot.ot), fmtCents(tot.dt), '', '', '', '', '', '', fmtCents(tot.gross), fmtCents(tot.all));
    DED_FIELDS.forEach(function (f) { t.push(fmtCents(tot.ded[f[1]] || 0)); });
    t.push(fmtCents(tot.total), fmtCents(tot.travel), fmtCents(tot.net), '');
    rows.push(t);
    return toCSV(rows);
  }

  // ---------------------------------------------------------------------------
  // Validation + model building
  // ---------------------------------------------------------------------------
  /**
   * Validate CSV text and build payroll models.
   * Returns { errors: [{row, column, message}], warnings: [...], payrolls: [...] }.
   * Row numbers are spreadsheet row numbers (header = row 1).
   */
  function validate(csvText) {
    var errors = [], warnings = [];
    function err(row, column, message) { errors.push({ row: row, column: column || '', message: message }); }
    function warn(row, column, message) { warnings.push({ row: row, column: column || '', message: message }); }

    var recs = parseCSV(csvText);
    // skip leading completely blank lines
    while (recs.length && recs[0].every(function (v) { return v.trim() === ''; })) recs.shift();
    if (!recs.length) { err(1, '', 'The CSV is empty. Start from the template (first row = column names).'); return { errors: errors, warnings: warnings, payrolls: [] }; }

    var header = recs[0].map(normHeader), headerLine = recs[0].line;
    var idx = {};
    header.forEach(function (h, i) {
      if (!h) return;
      if (idx[h] !== undefined) { err(headerLine, h, 'Column "' + h + '" appears more than once in the header.'); return; }
      idx[h] = i;
      if (!COLUMN_BY_KEY[h]) warn(headerLine, h, 'Unknown column "' + h + '" is ignored.');
    });
    var data = recs.slice(1).filter(function (r) { return !r.every(function (v) { return v.trim() === ''; }); })
      .map(function (r) {
        return {
          row: r.line, raw: r,
          get: function (k) { var i = idx[k]; return i === undefined || i >= r.length ? '' : String(r[i]).trim(); }
        };
      });
    if (!data.length) { err(headerLine + 1, '', 'No data rows found below the header row.'); return { errors: errors, warnings: warnings, payrolls: [] }; }
    data.forEach(function (r) {
      if (r.raw.length > header.length && r.raw.slice(header.length).some(function (v) { return v.trim() !== ''; }))
        err(r.row, '', 'Row has more values (' + r.raw.length + ') than the header has columns (' + header.length + '). Check for unquoted commas.');
    });

    var anyEmployeeRow = data.some(function (r) { return parseBool(r.get('statement_of_np')) !== true; });
    var required = ['contractor_name', 'contractor_pwcr', 'project_id', 'week_ending'];
    if (anyEmployeeRow) required = required.concat(COLUMNS.filter(function (c) { return c.req === 'yes' && c.level !== 'P'; }).map(function (c) { return c.key; }));
    var missingCols = required.filter(function (k) { return idx[k] === undefined; });
    if (missingCols.length) err(headerLine, '', 'Missing required column(s): ' + missingCols.join(', ') + '. Download the template to see all columns.');
    var noIdCol = anyEmployeeRow && idx.ssn === undefined && idx.itin === undefined;
    if (noIdCol) err(headerLine, '', 'The CSV needs an "ssn" column, an "itin" column, or both.');
    if (missingCols.length || noIdCol) return { errors: errors, warnings: warnings, payrolls: [] };

    // Control characters
    data.forEach(function (r) {
      r.raw.forEach(function (v, i) {
        if (HAS_INVALID_XML_CHAR.test(v)) warn(r.row, header[i], 'Contains control characters that are not allowed in XML; they will be removed.');
      });
    });

    // ---- group rows by contractor PWCR + project + week ----
    var groups = [], groupByKey = {};
    data.forEach(function (r) {
      var ok = true;
      var pwcr = digitsOnly(r.get('contractor_pwcr'));
      if (!r.get('contractor_pwcr')) { err(r.row, 'contractor_pwcr', 'contractor_pwcr is required.'); ok = false; }
      else if (!/^\d{10}$/.test(pwcr)) {
        err(r.row, 'contractor_pwcr', 'contractor_pwcr "' + r.get('contractor_pwcr') + '" must be exactly 10 digits (your DIR PWCR number).' +
          (/e\+/i.test(r.get('contractor_pwcr')) ? ' Your spreadsheet converted it to scientific notation; format the column as Text.' : ''));
        ok = false;
      }
      var proj = r.get('project_id').replace(/\s/g, '');
      if (!proj) { err(r.row, 'project_id', 'project_id is required.'); ok = false; }
      else if (!/^\d{1,18}$/.test(proj)) { err(r.row, 'project_id', 'project_id "' + r.get('project_id') + '" must be numeric (1-18 digits), as registered with DIR.'); ok = false; }
      var weRaw = r.get('week_ending'), we = parseDate(weRaw);
      if (!weRaw) { err(r.row, 'week_ending', 'week_ending is required.'); ok = false; }
      else if (!we) { err(r.row, 'week_ending', 'week_ending "' + weRaw + '" is not a valid calendar date. Use YYYY-MM-DD, e.g. 2026-07-12.'); ok = false; }
      else if (we < EARLIEST_WEEK_ENDING) { err(r.row, 'week_ending', 'week_ending ' + we + ' is too early; the earliest allowed week ending is ' + EARLIEST_WEEK_ENDING + '.'); ok = false; }
      var key = pwcr + '|' + proj + '|' + (we || weRaw);
      r.weekEnding = we;
      if (!groupByKey[key]) { groupByKey[key] = { key: key, pwcr: pwcr, projectID: proj, weekEnding: we, rows: [], valid: true }; groups.push(groupByKey[key]); }
      groupByKey[key].rows.push(r);
      if (!ok) groupByKey[key].valid = false;
    });

    var payrolls = [];
    groups.forEach(function (g) {
      var p = { contractorPWCR: g.pwcr, projectID: g.projectID, weekEnding: g.weekEnding, rows: g.rows.map(function (r) { return r.row; }), employees: [] };
      var name = mergeText(g.rows, 'contractor_name', 'this project and week');
      p.contractorName = name.value;
      if (!name.value) err(name.row, 'contractor_name', 'contractor_name is required.');
      else if (name.value.length > 56) err(name.row, 'contractor_name', 'contractor_name is ' + name.value.length + ' characters; the maximum is 56.');
      var ab = mergeText(g.rows, 'awarding_body', 'this project and week');
      p.awardingBody = ab.value;
      if (ab.value.length > 56) err(ab.row, 'awarding_body', 'awarding_body is ' + ab.value.length + ' characters; the maximum is 56.');

      var npVals = g.rows.map(function (r) {
        var b = parseBool(r.get('statement_of_np'));
        if (b === null) err(r.row, 'statement_of_np', 'statement_of_np "' + r.get('statement_of_np') + '" must be true or false (blank = false).');
        return b === true;
      });
      p.statementOfNP = npVals[0];
      if (npVals.some(function (v) { return v !== npVals[0]; })) {
        err(g.rows[npVals.indexOf(!npVals[0])].row, 'statement_of_np', 'statement_of_np must be the same on every row of a project/week; rows ' +
          p.rows.join(', ') + ' mix true and false. A non-performance week cannot list employees.');
        payrolls.push(p); return;
      }
      if (g.weekEnding && weekday(g.weekEnding) !== 'Sunday')
        warn(g.rows[0].row, 'week_ending', 'week_ending ' + g.weekEnding + ' is a ' + weekday(g.weekEnding) + '. The DIR guidelines describe the payroll week as Monday through Sunday; confirm this matches your project\'s payroll week.');

      if (p.statementOfNP) {
        g.rows.forEach(function (r) {
          if (EMPLOYEE_DATA_KEYS.some(function (k) { return r.get(k) !== ''; }))
            warn(r.row, '', 'statement_of_np is true, so employee data on this row is ignored (DIR ignores employees in a non-performance statement).');
        });
        payrolls.push(p); return;
      }
      if (!g.valid) { payrolls.push(p); return; }
      buildEmployees(g, p);
      payrolls.push(p);
    });

    // Duplicate payroll within one file is impossible (grouped), but warn on several contractors/projects
    payrolls.forEach(function (p) {
      p.filename = 'eCPR_V2_' + p.projectID + '_' + p.weekEnding + '.xml';
      p.summaryFilename = 'payroll_summary_' + p.projectID + '_' + p.weekEnding + '.csv';
    });
    return { errors: errors, warnings: warnings, payrolls: payrolls };

    // ---- helpers with access to err/warn ----
    function mergeText(rows, key, scope, opts) {
      opts = opts || {};
      var norm = opts.norm || clean, value = '', row = rows[0].row;
      rows.forEach(function (r) {
        var raw = r.get(key);
        if (raw === '') return;
        var v = norm(raw);
        if (value === '') { value = v; row = r.row; return; }
        var same = opts.equal ? opts.equal(value, v) : value === v;
        if (!same) err(r.row, key, key + ' "' + raw + '" differs from "' + value + '" on row ' + row + ' for ' + scope + '. ' + (opts.hint || 'Use the same value on every row (or leave it blank after the first).'));
      });
      return { value: value, row: row };
    }

    function amountField(row, key, raw, o) {
      // o: {required, max, label}
      if (raw === '') {
        if (o.required) { err(row, key, key + ' is required.'); return null; }
        return { cents: 0, text: '0.0', blank: true };
      }
      var a = parseAmount(raw);
      if (a.error) { err(row, key, key + ' "' + raw + '" ' + a.error + '.'); return null; }
      if (o.max !== undefined && a.cents >= o.max * 100) { err(row, key, key + ' ' + a.text + ' must be less than ' + o.max.toLocaleString('en-US') + '.'); return null; }
      return a;
    }

    function buildEmployees(g, p) {
      // group by SSN (or ITIN when no SSN)
      var emps = [], byKey = {};
      g.rows.forEach(function (r) {
        var ssnRaw = r.get('ssn'), itinRaw = r.get('itin');
        var ssn = digitsOnly(ssnRaw), itin = digitsOnly(itinRaw), bad = false;
        if (ssnRaw && !/^\d{9}$/.test(ssn)) {
          err(r.row, 'ssn', 'ssn "' + ssnRaw + '" must be exactly 9 digits (dashes and spaces are removed automatically).' +
            (/^\d{7,8}$/.test(ssn) ? ' If your spreadsheet dropped leading zeros, format the column as Text.' : ''));
          bad = true;
        }
        if (itinRaw && !/^\d{9}$/.test(itin)) { err(r.row, 'itin', 'itin "' + itinRaw + '" must be exactly 9 digits.'); bad = true; }
        if (!ssnRaw && !itinRaw) { err(r.row, 'ssn', 'ssn or itin is required on every row (it identifies the employee; each row is one employee x classification).'); bad = true; }
        if (bad) return;
        var key = ssn ? 'ssn:' + ssn : 'itin:' + itin;
        if (!byKey[key]) { byKey[key] = { key: key, ssn: ssn, rows: [] }; emps.push(byKey[key]); }
        byKey[key].rows.push(r);
      });

      var itinOwner = {};
      emps.forEach(function (eg) {
        var first = eg.rows[0].row;
        var who = eg.ssn ? 'the employee with SSN ending ' + eg.ssn.slice(-4) : 'the employee with ITIN ending ' + eg.key.slice(-4);
        var e = { ssn: eg.ssn, rows: eg.rows.map(function (r) { return r.row; }), classifications: [], deductions: {} };
        var nameHint = 'Each SSN/ITIN must belong to exactly one person; duplicate SSNs cause DIR to reject the employees. If this is the same person, use identical values.';
        var t = {};
        EMP_TEXT.forEach(function (k) {
          var opts = { hint: (k === 'first_name' || k === 'last_name') ? nameHint : undefined };
          if (k === 'notes') opts.norm = cleanNotes;
          if (k === 'itin') { opts.norm = digitsOnly; }
          if (k === 'state') opts.norm = function (v) { return clean(v).toUpperCase(); };
          t[k] = mergeText(eg.rows, k, who, opts);
        });
        e.firstName = t.first_name.value; e.lastName = t.last_name.value; e.middleName = t.middle_name.value;
        e.street = t.street.value; e.city = t.city.value; e.state = t.state.value; e.notes = t.notes.value;
        e.itin = t.itin.value; e.checkNum = t.check_num.value;
        [['first_name', 56], ['last_name', 56], ['middle_name', 56], ['street', 100], ['city', 250], ['notes', 256], ['check_num', 20]].forEach(function (lm) {
          var v = t[lm[0]].value, isReq = COLUMN_BY_KEY[lm[0]].req === 'yes';
          if (isReq && !v) err(t[lm[0]].row, lm[0], lm[0] + ' is required.' + (lm[0] === 'check_num' ? ' Use "CASH" for cash payments.' : ''));
          else if (v.length > lm[1]) err(t[lm[0]].row, lm[0], lm[0] + ' is ' + v.length + ' characters; the maximum is ' + lm[1] + '.');
        });
        if (!e.state) err(t.state.row, 'state', 'state is required (2-letter code, e.g. CA).');
        else if (!/^[A-Z]{2}$/.test(e.state)) err(t.state.row, 'state', 'state "' + e.state + '" must be a 2-letter code such as CA.');
        var zipRaw = t.zip.value;
        if (/^\d{9}$/.test(zipRaw)) zipRaw = zipRaw.slice(0, 5) + '-' + zipRaw.slice(5);
        e.zip = zipRaw;
        if (!zipRaw) err(t.zip.row, 'zip', 'zip is required.');
        else if (!/^\d{5}(-\d{4})?$/.test(zipRaw)) err(t.zip.row, 'zip', 'zip "' + zipRaw + '" must be 12345 or 12345-6789.' + (/^\d{3,4}$/.test(zipRaw) ? ' If your spreadsheet dropped leading zeros, format the column as Text.' : ''));
        if (/<[a-z\/!]/i.test(e.notes)) warn(t.notes.row, 'notes', 'notes contain HTML-like tags; DIR strips HTML tags before storage.');
        if (e.itin && eg.ssn) warn(t.itin.row, 'itin', 'Both ssn and itin are given; DIR uses the SSN.');
        if (e.itin && e.itin[0] !== '9') warn(t.itin.row, 'itin', 'ITINs normally start with 9; check that this is not an SSN.');
        if (e.itin) {
          if (itinOwner[e.itin] && itinOwner[e.itin] !== eg) err(t.itin.row, 'itin', 'ITIN ending ' + e.itin.slice(-4) + ' is also used on row ' + itinOwner[e.itin].rows[0].row + ' for a different SSN/employee.');
          else itinOwner[e.itin] = eg;
        }

        // numeric employee-level fields
        var n = {};
        var okNums = true;
        EMP_NUM.forEach(function (k) {
          var m = mergeText(eg.rows, k, who, {
            equal: function (a, b) { var x = parseAmount(a), y = parseAmount(b); return !x.error && !y.error ? x.cents === y.cents : a === b; }
          });
          var a = amountField(m.row, k, m.value, { required: COLUMN_BY_KEY[k].req === 'yes', max: 100000000 });
          if (!a) okNums = false;
          n[k] = a; n[k + '_row'] = m.row;
        });
        if (okNums) {
          e.travelSubs = n.travel_subs.text;
          var dedSum = 0;
          DED_FIELDS.forEach(function (f) { e.deductions[f[1]] = n[f[0]].text; dedSum += n[f[0]].cents; });
          if (n.total_deductions.blank) e.deductions.total = fmtCents(dedSum);
          else {
            e.deductions.total = n.total_deductions.text;
            if (n.total_deductions.cents !== dedSum)
              err(n.total_deductions_row, 'total_deductions', 'total_deductions is ' + n.total_deductions.text + ' but the ded_ columns add up to ' + fmtCents(dedSum) +
                '. totalDeductions must equal the sum of the deductions and must not include travel_subs or fringe.');
          }
          e.grossThisProject = n.gross_this_project.text; e.grossAllWork = n.gross_all_work.text; e.netWagePaidWeek = n.net_wage_paid_week.text;
          e._dedKey = DED_FIELDS.map(function (f) { return n[f[0]].cents; }).join('|');
          e._dedSum = dedSum;
          var totalDed = n.total_deductions.blank ? dedSum : n.total_deductions.cents;
          if (n.gross_this_project.cents > n.gross_all_work.cents)
            warn(n.gross_this_project_row, 'gross_this_project', 'gross_this_project (' + e.grossThisProject + ') is larger than gross_all_work (' + e.grossAllWork + '); gross for all work normally includes this project.');
          if (n.net_wage_paid_week.cents !== n.gross_all_work.cents - totalDed && n.net_wage_paid_week.cents !== n.gross_this_project.cents - totalDed)
            warn(n.net_wage_paid_week_row, 'net_wage_paid_week', 'net_wage_paid_week (' + e.netWagePaidWeek + ') is not gross minus total deductions (' +
              fmtCents(n.gross_all_work.cents - totalDed) + ' using gross_all_work). DIR stores the value as entered; please double-check.');
          if (n.net_wage_paid_week.cents > n.gross_all_work.cents)
            warn(n.net_wage_paid_week_row, 'net_wage_paid_week', 'net_wage_paid_week is larger than gross_all_work.');
          e._grossCents = n.gross_this_project.cents;
        }

        // classifications (one per row)
        var classKeys = {};
        var dayTotals = [0, 0, 0, 0, 0, 0, 0];
        eg.rows.forEach(function (r) {
          var c = buildClassification(r, g.weekEnding, e);
          if (!c) return;
          var ck = [c.name, c.craft, c.employeeLevel, c.apprenticeLevel].join('|').toLowerCase();
          if (classKeys[ck]) { err(r.row, 'classification', 'Duplicate classification "' + c.name + '" (' + c.craft + ', ' + c.employeeLevel + ') for ' + who + ' (also on row ' + classKeys[ck] + '). Combine the hours into one row per classification per week.'); return; }
          classKeys[ck] = r.row;
          c._dayCents.forEach(function (v, i) { dayTotals[i] += v; });
          e.classifications.push(c);
        });
        dayTotals.forEach(function (v, i) {
          if (v > 2400) err(eg.rows[0].row, 'day' + (i + 1) + '_st', 'Day ' + (i + 1) + ' (' + addDays(g.weekEnding, i - 6) + '): ' + who + ' has ' + fmtCents(v) +
            ' total hours across all classifications (rows ' + e.rows.join(', ') + '); the maximum is 24 per day.');
        });
        p.employees.push(e);
      });

      if (p.employees.length > MAX_EMPLOYEES)
        err(g.rows[0].row, '', 'This project/week has ' + p.employees.length + ' employees; DIR accepts at most ' + MAX_EMPLOYEES + ' employees per XML file. Split the payroll into several files.');

      // FAQ: identical deduction breakdowns across employees are suspicious
      var seen = {};
      p.employees.forEach(function (e) {
        if (!e._dedKey || e._dedSum === 0) return;
        if (seen[e._dedKey]) warn(e.rows[0], 'ded_fed_tax', 'Deductions are identical to the employee on row ' + seen[e._dedKey].rows[0] + '. Check that deductions are mapped per employee, not copied.');
        else seen[e._dedKey] = e;
      });
    }

    function buildClassification(r, weekEnding, e) {
      var row = r.row, ok = true;
      var c = { row: row, name: clean(r.get('classification')), craft: clean(r.get('craft')) };
      if (!c.name) { err(row, 'classification', 'classification is required (the classification name, e.g. "Laborer Group 1").'); ok = false; }
      if (!c.craft) { err(row, 'craft', 'craft is required.'); ok = false; }
      else if (c.craft.length > 100) { err(row, 'craft', 'craft is ' + c.craft.length + ' characters; the maximum is 100.'); ok = false; }
      var lvlRaw = r.get('employee_level'), lvl = lvlRaw.toLowerCase();
      if (lvl === 'journeyperson' || lvl === 'journey') lvl = 'journeyman';
      c.employeeLevel = lvl;
      if (!lvlRaw) { err(row, 'employee_level', 'employee_level is required: journeyman or apprentice.'); ok = false; }
      else if (lvl !== 'journeyman' && lvl !== 'apprentice') { err(row, 'employee_level', 'employee_level "' + lvlRaw + '" must be journeyman or apprentice.'); ok = false; }
      var al = r.get('apprentice_level');
      c.apprenticeLevel = '';
      if (lvl === 'apprentice') {
        if (!al) { err(row, 'apprentice_level', 'apprentice_level is required for apprentices: a whole number from 1 to 10.'); ok = false; }
        else if (!/^\d+$/.test(al) || +al < 1 || +al > 10) { err(row, 'apprentice_level', 'apprentice_level "' + al + '" must be a whole number from 1 to 10.'); ok = false; }
        else c.apprenticeLevel = String(+al);
      } else if (lvl === 'journeyman' && al) { err(row, 'apprentice_level', 'apprentice_level must be empty when employee_level is journeyman.'); ok = false; }

      // days
      c.days = []; c._dayCents = [];
      var sums = { st: 0, ot: 0, dt: 0 };
      for (var i = 1; i <= 7; i++) {
        var expected = weekEnding ? addDays(weekEnding, i - 7) : '';
        var dRaw = r.get('day' + i + '_date'), dIso = expected;
        if (dRaw) {
          var parsed = parseDate(dRaw);
          if (!parsed) { err(row, 'day' + i + '_date', 'day' + i + '_date "' + dRaw + '" is not a valid calendar date (use YYYY-MM-DD).'); ok = false; }
          else if (parsed !== expected) {
            err(row, 'day' + i + '_date', 'day' + i + '_date ' + parsed + ' does not match week_ending ' + weekEnding + ': day ' + i + ' must be ' + expected +
              ' (day 7 = week ending date; the 7 days are consecutive).');
            ok = false;
          }
        }
        var dd = { id: i, date: dIso }, dayCents = 0;
        ['st', 'ot', 'dt'].forEach(function (h) {
          var k = 'day' + i + '_' + h, raw = r.get(k);
          if (raw === '') { dd[h] = '0.0'; return; }
          var a = parseAmount(raw);
          if (a.error) { err(row, k, k + ' "' + raw + '" ' + (a.error === 'is not a number' ? 'is not a number of hours' : a.error) + '.'); ok = false; return; }
          if (a.cents >= 10000) { err(row, k, k + ' ' + a.text + ' must be less than 100 hours.'); ok = false; return; }
          dd[h] = a.text; sums[h] += a.cents; dayCents += a.cents;
        });
        c.days.push(dd); c._dayCents.push(dayCents);
      }
      [['st', 'tot_hrs_st', 'totSt', 'straight-time'], ['ot', 'tot_hrs_ot', 'totOt', 'overtime'], ['dt', 'tot_hrs_dt', 'totDt', 'double-time']].forEach(function (t) {
        var raw = r.get(t[1]);
        c[t[2]] = fmtCents(sums[t[0]]);
        if (raw === '') return;
        var a = parseAmount(raw);
        if (a.error) { err(row, t[1], t[1] + ' "' + raw + '" ' + a.error + '.'); ok = false; return; }
        if (a.cents !== sums[t[0]]) { err(row, t[1], t[1] + ' is ' + a.text + ' but the daily ' + t[3] + ' hours add up to ' + fmtCents(sums[t[0]]) + '.'); ok = false; return; }
        c[t[2]] = a.text;
      });
      if (ok && sums.st + sums.ot + sums.dt === 0) { err(row, 'day1_st', 'This classification has no hours. Total hours must be greater than 0 (use statement_of_np = true for a week with no work).'); ok = false; }

      // fringe paid flags
      var pe = parseBool(r.get('fringe_paid_to_employee')), pp = parseBool(r.get('fringe_paid_to_plan'));
      if (pe === null) { err(row, 'fringe_paid_to_employee', 'fringe_paid_to_employee "' + r.get('fringe_paid_to_employee') + '" must be true or false.'); ok = false; }
      if (pp === null) { err(row, 'fringe_paid_to_plan', 'fringe_paid_to_plan "' + r.get('fringe_paid_to_plan') + '" must be true or false.'); ok = false; }
      c.paidToEmployee = pe === true; c.paidToBenefitPlan = pp === true;
      if (pe !== null && pp !== null && !c.paidToEmployee && !c.paidToBenefitPlan) {
        err(row, 'fringe_paid_to_employee', 'At least one of fringe_paid_to_employee or fringe_paid_to_plan must be true.'); ok = false;
      }
      // fringe amounts
      c.fringe = {}; var fringeSum = 0;
      FRINGE_FIELDS.forEach(function (f) {
        var a = amountField(row, f[0], r.get(f[0]), { max: 100000000 });
        if (!a) { ok = false; return; }
        c.fringe[f[1]] = a.text; fringeSum += a.cents;
      });
      // rates
      var rates = {};
      [['rate_st', 'rateSt', true], ['rate_ot', 'rateOt', false], ['rate_dt', 'rateDt', false]].forEach(function (t) {
        var a = amountField(row, t[0], r.get(t[0]), { required: t[2], max: 10000 });
        if (!a) { ok = false; return; }
        c[t[1]] = a.text; rates[t[0]] = a.cents;
      });
      if (!ok) return null;
      [['st', 'rate_st', 'straight-time'], ['ot', 'rate_ot', 'overtime'], ['dt', 'rate_dt', 'double-time']].forEach(function (t) {
        if (sums[t[0]] > 0 && rates[t[1]] === 0) warn(row, t[1], t[1] + ' is 0 but the employee has ' + t[2] + ' hours.');
      });
      var mism = [];
      [['total_rate_st', 'totalRateSt', 'rate_st'], ['total_rate_ot', 'totalRateOt', 'rate_ot'], ['total_rate_dt', 'totalRateDt', 'rate_dt']].forEach(function (t) {
        var computed = rates[t[2]] + fringeSum, raw = r.get(t[0]);
        if (raw === '') {
          if (computed >= 1000000) { err(row, t[0], t[0] + ' (base rate + fringe = ' + fmtCents(computed) + ') must be less than 10,000.'); ok = false; return; }
          c[t[1]] = fmtCents(computed); return;
        }
        var a = amountField(row, t[0], raw, { max: 10000 });
        if (!a) { ok = false; return; }
        c[t[1]] = a.text;
        if (a.cents !== computed) mism.push(t[0] + ' ' + a.text + ' (base + fringe = ' + fmtCents(computed) + ')');
        if (e._grossCents !== undefined && a.cents === e._grossCents && a.cents > 0)
          warn(row, t[0], t[0] + ' equals gross_this_project; it should be an hourly rate, not a wage total (see DIR eCPR FAQ).');
      });
      if (!ok) return null;
      if (mism.length) warn(row, 'total_rate_st', 'Total rate differs from base rate + fringe: ' + mism.join('; ') +
        '. DIR stores these totals as entered without recalculating; confirm they are correct.');
      return c;
    }
  }

  /** Validate + generate. Files are generated only when there are no errors. */
  function convert(csvText) {
    var v = validate(csvText);
    var files = [];
    if (!v.errors.length) {
      v.payrolls.forEach(function (p) {
        files.push({
          filename: p.filename, xml: toXML(p),
          summaryFilename: p.summaryFilename, summaryCsv: toSummaryCSV(p),
          projectID: p.projectID, weekEnding: p.weekEnding, statementOfNP: p.statementOfNP,
          employeeCount: p.employees.length,
          classificationCount: p.employees.reduce(function (a, e) { return a + e.classifications.length; }, 0)
        });
      });
    }
    return { ok: v.errors.length === 0, errors: v.errors, warnings: v.warnings, payrolls: v.payrolls, files: files };
  }

  function templateCSV() { return toCSV([COLUMN_KEYS]); }

  /** CSV equivalent of DIR's official V2-eCPR-Sample-Schema.xml (John Smith, two classifications). */
  function sampleCSV() {
    var base = {
      contractor_name: 'Happy Contractor', contractor_pwcr: '2000024488', awarding_body: '', project_id: '100004',
      week_ending: '2026-07-12', statement_of_np: 'false',
      first_name: 'John', last_name: 'Smith', middle_name: 'Ray', street: '100 Common Street', city: 'Common Place',
      state: 'CA', zip: '91234', ssn: '111223334', itin: '', notes: 'Add employee notes here',
      travel_subs: '10.0', ded_fed_tax: '1.0', ded_fica: '2.0', ded_state_tax: '3.0', ded_sdi: '4.0', ded_fund_admin: '5.0',
      ded_savings: '6.0', ded_dues: '7.0', ded_other: '8.0', total_deductions: '36.0',
      gross_this_project: '1245.0', gross_all_work: '2000.0', net_wage_paid_week: '1245.0', check_num: '1007'
    };
    function row(extra, st, ot) {
      var o = {}, k;
      for (k in base) o[k] = base[k];
      for (k in extra) o[k] = extra[k];
      for (var i = 1; i <= 7; i++) {
        o['day' + i + '_date'] = '2026-07-' + pad2(5 + i);
        o['day' + i + '_st'] = st[i - 1]; o['day' + i + '_ot'] = ot[i - 1]; o['day' + i + '_dt'] = '0.0';
      }
      return COLUMN_KEYS.map(function (k) { return o[k] == null ? '' : o[k]; });
    }
    var r1 = row({
      classification: 'Carrier Driver', craft: 'Asbestos and Lead Abatement (Laborer)', employee_level: 'apprentice', apprentice_level: '5',
      fringe_paid_to_employee: 'true', fringe_paid_to_plan: 'false',
      fringe_health_welfare: '1.0', fringe_vacation_holiday: '2.0', fringe_pension: '3.0', fringe_training: '0.0', fringe_other: '0.0',
      tot_hrs_st: '40.0', tot_hrs_ot: '1.0', tot_hrs_dt: '0.0',
      rate_st: '12.0', rate_ot: '45.0', rate_dt: '60.0', total_rate_st: '15.0', total_rate_ot: '45.0', total_rate_dt: '60.0'
    }, ['8.0', '8.0', '8.0', '8.0', '8.0', '0.0', '0.0'], ['1.0', '0.0', '0.0', '0.0', '0.0', '0.0', '0.0']);
    var r2 = row({
      classification: 'Box Operator -', craft: 'Operating Engineer', employee_level: 'journeyman', apprentice_level: '',
      fringe_paid_to_employee: 'false', fringe_paid_to_plan: 'true',
      fringe_health_welfare: '15.79', fringe_vacation_holiday: '4.12', fringe_pension: '15.88', fringe_training: '0.64', fringe_other: '3.00',
      tot_hrs_st: '36.0', tot_hrs_ot: '0.0', tot_hrs_dt: '0.0',
      rate_st: '32.10', rate_ot: '48.15', rate_dt: '64.20', total_rate_st: '30.0', total_rate_ot: '45.0', total_rate_dt: '60.0'
    }, ['8.0', '8.0', '4.0', '8.0', '8.0', '0.0', '0.0'], ['0.0', '0.0', '0.0', '0.0', '0.0', '0.0', '0.0']);
    return toCSV([COLUMN_KEYS, r1, r2]);
  }

  var api = {
    NS: NS, SCHEMA_VERSION: SCHEMA_VERSION, MAX_EMPLOYEES: MAX_EMPLOYEES, COLUMNS: COLUMNS, COLUMN_KEYS: COLUMN_KEYS,
    parseCSV: parseCSV, toCSV: toCSV, parseAmount: parseAmount, fmtCents: fmtCents, parseDate: parseDate, addDays: addDays,
    escapeXML: escapeXML, validate: validate, convert: convert, toXML: toXML, toSummaryCSV: toSummaryCSV,
    templateCSV: templateCSV, sampleCSV: sampleCSV
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ECPR = api;
})(typeof self !== 'undefined' ? self : this);
