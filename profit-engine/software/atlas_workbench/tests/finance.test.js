const test = require('node:test');
const assert = require('node:assert/strict');
const F = require('../src/finance.js');
const close = (a, b, tol = 0.01) => assert.ok(Math.abs(a - b) <= tol, `${a} != ${b}`);

test('payment matches standard amortisation (100k, 9%, 60m = 2075.84)', () => {
  close(F.payment(100000, 0.09, 60), 2075.84);
});
test('zero rate', () => close(F.payment(12000, 0, 12), 1000));
test('PV inverts payment incl. residual and advance', () => {
  for (const [a, r, n, fv, adv] of [[50000, 0.12, 36, 0, 0], [80000, 0.15, 48, 8000, 1], [250000, 0.07, 60, 37500, 2]]) {
    close(F.presentValue(F.payment(a, r, n, fv, adv), r, n, fv, adv), a, 1e-6);
  }
});
test('implied rate round-trips', () => {
  for (const r of [0.05, 0.119, 0.25, 0.45]) close(F.impliedRate(60000, F.payment(60000, r, 48, 0, 1), 48, 0, 1), r, 1e-7);
  assert.ok(Number.isNaN(F.impliedRate(10000, 100, 12)));
});
test('spread commission is zero when sell == buy and grows with spread', () => {
  close(F.spreadCommission(100000, 0.10, 0.10, 60).commission, 0, 1e-6);
  const c1 = F.spreadCommission(100000, 0.10, 0.12, 60).commission;
  const c2 = F.spreadCommission(100000, 0.10, 0.14, 60).commission;
  assert.ok(c1 > 0 && c2 > c1);
  // 2 points of rate on 60 months is roughly 4.5–5.5 points of commission
  assert.ok(c1 / 100000 > 0.04 && c1 / 100000 < 0.06, String(c1));
});
test('sellRateForPoints inverts spreadCommission', () => {
  const sr = F.sellRateForPoints(75000, 0.11, 0.05, 48, 0, 1);
  close(F.spreadCommission(75000, 0.11, sr, 48, 0, 1).points, 0.05, 1e-6);
});
test('structures: PUT/FMV payments lower than EFA', () => {
  const rows = F.compareStructures({ amount: 100000, rate: 0.1, n: 60 });
  const p = Object.fromEntries(rows.map(r => [r.name, r.payment]));
  assert.ok(p['10% PUT lease'] < p['EFA / loan'] && p['FMV lease'] < p['10% PUT lease']);
});
test('broker deal net', () => {
  const d = F.brokerDeal({ amount: 100000, commissionPoints: 0.05, docFeeRetained: 300, repSplit: 0.4, clawbackReservePct: 0.05 });
  close(d.gross, 5300); close(d.net, 5300 * 0.55);
});
test('amortisation ends at zero balance', () => {
  const rows = F.amortization(40000, 0.13, 36, 0, 1);
  assert.equal(rows.length, 35); close(rows.at(-1).balance, 0, 1e-6);
});
