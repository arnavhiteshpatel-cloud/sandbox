'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('./helpers');
const { E } = H;

test('escapeXML escapes the five XML special characters and drops invalid control characters', () => {
  assert.equal(E.escapeXML(`A&B <x> "q" 'a'`), 'A&amp;B &lt;x&gt; &quot;q&quot; &apos;a&apos;');
  assert.equal(E.escapeXML('a\u0001b\u000Bc￾d\te'), 'abcd\te');
  assert.equal(E.escapeXML(']]>'), ']]&gt;');
});

test('names, address, notes, classification attribute and check number with & < > quotes round-trip safely', () => {
  const row = H.simpleRow({
    contractor_name: 'Smith & Sons <Concrete> "LLC"',
    awarding_body: "O'Brien County & City",
    first_name: 'Zoë & "Jo"', last_name: "O'Neil <Jr>", middle_name: '<script>',
    street: '1 A&B "Main" St', city: "Coeur d'Alene", notes: 'Line <b>bold</b> & more',
    classification: 'Operator "Group 1" & <Class A>', craft: "Operating Engineer's & Co",
    check_num: 'ACH&<1>'
  });
  const r = E.convert(H.csvFrom([row]));
  assert.deepEqual(r.errors, []);
  const xml = r.files[0].xml;
  assert.ok(!/<script>/.test(xml));
  assert.match(xml, /<CPR:classification name="Operator &quot;Group 1&quot; &amp; &lt;Class A&gt;">/);
  const t = H.parseXML(xml);
  const get = (node, ...names) => names.reduce((n, nm) => n.children.find((c) => c.name === 'CPR:' + nm), node);
  assert.equal(get(t, 'contractorInfo', 'contractorName').text, 'Smith & Sons <Concrete> "LLC"');
  assert.equal(get(t, 'projectInfo', 'awardingBody').text, "O'Brien County & City");
  const emp = get(t, 'payrollInfo', 'employees', 'employee');
  assert.equal(get(emp, 'firstName').text, 'Zoë & "Jo"');
  assert.equal(get(emp, 'lastName').text, "O'Neil <Jr>");
  assert.equal(get(emp, 'middleName').text, '<script>');
  assert.equal(get(emp, 'address', 'street').text, '1 A&B "Main" St');
  assert.equal(get(emp, 'notes').text, 'Line <b>bold</b> & more');
  assert.equal(get(emp, 'classifications', 'classification').attrs.name, 'Operator "Group 1" & <Class A>');
  assert.equal(get(emp, 'classifications', 'classification', 'craft').text, "Operating Engineer's & Co");
  assert.equal(get(emp, 'earnings', 'checkNum').text, 'ACH&<1>');
  if (H.hasXmllint()) {
    const wf = H.xmllint(xml, false); assert.ok(wf.ok, wf.out);
    const v = H.xmllint(xml, true); assert.ok(v.ok, v.out);
  }
});

test('quoted CSV fields with commas, quotes and newlines parse correctly', () => {
  const recs = E.parseCSV('a,b,c\r\n"x, y","say ""hi""","multi\nline"\r\n');
  assert.deepEqual(recs.map((r) => r.slice()), [['a', 'b', 'c'], ['x, y', 'say "hi"', 'multi\nline']]);
  assert.deepEqual(E.parseCSV('﻿a,b\n1,2').map((r) => r.slice()), [['a', 'b'], ['1', '2']]);
});

test('summary CSV neutralises spreadsheet formulas in text cells', () => {
  const r = E.convert(H.csvFrom([H.simpleRow({ first_name: '=HYPERLINK("x")', last_name: '+Cmd' })]));
  assert.deepEqual(r.errors, []);
  const s = r.files[0].summaryCsv;
  assert.ok(s.includes(`"'+Cmd, =HYPERLINK(""x"")"`), s);
});
