const test = require('node:test');
const assert = require('node:assert/strict');
const S = require('../src/simulator.js');

test('cases are deterministic and labelled synthetic', () => {
  assert.deepEqual(S.generateCase(42), S.generateCase(42));
  assert.notDeepEqual(S.generateCase(42), S.generateCase(43));
  assert.ok(S.generateCase(7).business.name.includes('SYNTHETIC'));
});
test('reference answer scores 100 on 500 cases; empty answer scores low', () => {
  let sumEmpty = 0;
  for (let i = 1; i <= 500; i++) {
    const c = S.generateCase(i), ref = S.assess(c);
    const ans = { decision: ref.decision, missing: ref.missing, funder: ref.funder,
                  term: ref.decision === 'decline-likely' ? 0 : Math.min(c.request.termMonths, ref.maxTerm),
                  commission: (ref.commissionRange[0] + ref.commissionRange[1]) / 2, flags: ref.flags };
    if (ans.term === 0 && ref.decision !== 'decline-likely') ans.term = 1;
    assert.equal(S.grade(c, ans).score, 100, `case ${i}`);
    sumEmpty += S.grade(c, {}).score;
  }
  assert.ok(sumEmpty / 500 < 40, String(sumEmpty / 500));
});
test('hard declines', () => {
  const c = S.generateCase(1);
  c.guarantor.fico = 520;
  assert.equal(S.assess(c).decision, 'decline-likely');
});
test('case mix covers every outcome', () => {
  const seen = new Set();
  for (let i = 1; i <= 400; i++) seen.add(S.assess(S.generateCase(i)).decision);
  for (const d of ['A', 'B', 'C', 'D', 'Startup', 'decline-likely']) assert.ok(seen.has(d), d);
});
