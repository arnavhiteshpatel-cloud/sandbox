/* Atlas finance math. Pure functions, no dependencies. Runs in the browser and under node (tests).
   Conventions: rates are nominal annual decimals (0.12 = 12%), monthly compounding, payments monthly.
   "advance" = number of payments collected at signing (common in equipment leases: 1 or 2). */
(function (root) {
  'use strict';

  // Payment for PV `amount` over `n` months at annual `rate`, with balloon/residual `fv` owed at end,
  // and `advance` payments collected at signing (advance payments reduce the number of later payments).
  function payment(amount, rate, n, fv = 0, advance = 0) {
    if (n <= 0) throw new Error('term must be positive');
    if (advance < 0 || advance >= n) throw new Error('advance must be between 0 and term-1');
    const r = rate / 12;
    if (r === 0) return (amount - fv) / n;
    // amount = adv*P + P * a(n-adv) * v^0 ... with arrears payments for months 1..(n-adv), residual at month n
    const annuity = (1 - Math.pow(1 + r, -(n - advance))) / r;
    const pvFv = fv / Math.pow(1 + r, n);
    return (amount - pvFv) / (advance + annuity);
  }

  // Present value of a payment stream (inverse of payment()).
  function presentValue(pmt, rate, n, fv = 0, advance = 0) {
    const r = rate / 12;
    if (r === 0) return pmt * n + fv;
    const annuity = (1 - Math.pow(1 + r, -(n - advance))) / r;
    return pmt * (advance + annuity) + fv / Math.pow(1 + r, n);
  }

  // Solve for the annual rate that makes presentValue == amount (bisection; robust, monotone in rate).
  function impliedRate(amount, pmt, n, fv = 0, advance = 0) {
    if (pmt * n + fv < amount - 1e-9) return NaN;            // payments never repay principal
    let lo = 0, hi = 5;                                        // 0% .. 500% APR
    for (let i = 0; i < 200; i++) {
      const mid = (lo + hi) / 2;
      if (presentValue(pmt, mid, n, fv, advance) > amount) lo = mid; else hi = mid;
    }
    return (lo + hi) / 2;
  }

  const rateFactor = (amount, pmt) => pmt / amount;

  /* Broker compensation when the funder pays the broker the present value of the rate spread.
     The customer's payment is set at sellRate; the funder only needs buyRate. The funder can therefore fund
     PV(payments at buyRate) and the excess over the equipment amount is the broker's upfront commission. */
  function spreadCommission(amount, buyRate, sellRate, n, fv = 0, advance = 0) {
    const pmt = payment(amount, sellRate, n, fv, advance);
    const pvAtBuy = presentValue(pmt, buyRate, n, fv, advance);
    return { payment: pmt, commission: pvAtBuy - amount, points: (pvAtBuy - amount) / amount };
  }

  // Inverse: what sell rate yields a target commission in points (e.g. 0.05 = 5 points)?
  function sellRateForPoints(amount, buyRate, points, n, fv = 0, advance = 0) {
    const target = amount * (1 + points);
    const pmt = payment(target, buyRate, n, fv, advance);       // payment that is worth `target` at buy rate
    return impliedRate(amount, pmt, n, fv, advance);
  }

  /* Compare common structures for the same equipment. residualPct applies to FMV (assumed by the user — FMV
     residuals are set by the funder) and to 10% PUT. $1-out and EFA have no residual. */
  function compareStructures({ amount, rate, n, advance = 0, fmvRate = null, fmvResidualPct = 0.15, docFee = 0 }) {
    const rows = [];
    const add = (name, r, fv, note) => {
      const p = payment(amount, r, n, fv, advance);
      rows.push({ name, rate: r, payment: p, residual: fv, totalPaid: p * n + fv + docFee,
                  costOfFinancing: p * n + fv + docFee - amount, rateFactor: p / amount, note });
    };
    add('EFA / loan', rate, 0, 'Customer owns from day one; no residual');
    add('$1 buyout lease', rate, 0, 'Economically like an EFA; title transfers for $1 at end');
    add('10% PUT lease', rate, amount * 0.10, 'Customer MUST buy at 10% at end');
    add('FMV lease', fmvRate ?? rate, amount * fmvResidualPct,
        'Residual is an ASSUMPTION; customer may return, renew or buy at fair market value');
    return rows;
  }

  /* Broker deal economics: upfront commission (points or spread) + doc fee retained, minus rep split and
     a clawback reserve for early default/prepayment (funder chargeback provisions vary: verify per funder). */
  function brokerDeal({ amount, commissionPoints = 0, spreadCommissionUsd = 0, docFeeRetained = 0, repSplit = 0,
                        clawbackReservePct = 0 }) {
    const gross = amount * commissionPoints + spreadCommissionUsd + docFeeRetained;
    const rep = gross * repSplit;
    const reserve = gross * clawbackReservePct;
    return { gross, rep, reserve, net: gross - rep - reserve };
  }

  function amortization(amount, rate, n, fv = 0, advance = 0) {
    const p = payment(amount, rate, n, fv, advance), r = rate / 12, rows = [];
    let bal = amount - advance * p;
    for (let m = 1; m <= n - advance; m++) {
      const interest = bal * r, principal = p - interest;
      bal -= principal;
      rows.push({ month: m, payment: p, interest, principal, balance: Math.max(bal, 0) });
    }
    return rows;
  }

  const api = { payment, presentValue, impliedRate, rateFactor, spreadCommission, sellRateForPoints,
                compareStructures, brokerDeal, amortization };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AtlasFinance = api;
})(this);
