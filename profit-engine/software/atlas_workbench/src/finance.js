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

  /* Solve for the annual rate that makes presentValue == amount (bisection; robust, monotone in rate).
     Returns NaN when no non-negative rate works (payments never repay principal) and Infinity when the rate is
     above MAX_RATE (10,000% APR): callers must show both as "not achievable", never as a number. Rates between
     500% and MAX_RATE are solved exactly (the bracket widens) rather than silently capped. */
  const MAX_RATE = 100;
  function impliedRate(amount, pmt, n, fv = 0, advance = 0) {
    if (!(amount > 0) || !(pmt >= 0) || pmt * n + fv < amount - 1e-9) return NaN;   // never repays principal
    let lo = 0, hi = 5;                                                             // start at 0% .. 500% APR
    while (presentValue(pmt, hi, n, fv, advance) > amount) {
      if (hi >= MAX_RATE) return Infinity;
      hi = Math.min(hi * 2, MAX_RATE);
    }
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

  /* Compare common structures for the same equipment. Residuals are a % of the EQUIPMENT COST (not the amount
     financed after a down payment): FMV uses residualPct (assumed by the user — FMV residuals are set by the
     funder), the PUT lease uses 10%. $1-out and EFA have no residual. `amount` is the amount financed;
     `equipmentCost` defaults to it (no down payment). A residual at or above the amount financed is not a
     workable structure: that row gets payment NaN and `invalid: true`. */
  function compareStructures({ amount, rate, n, advance = 0, fmvRate = null, fmvResidualPct = 0.15, docFee = 0,
                               equipmentCost = amount }) {
    const rows = [];
    const add = (name, r, fv, note) => {
      if (fv >= amount) {
        rows.push({ name, rate: r, payment: NaN, residual: fv, totalPaid: NaN, costOfFinancing: NaN, rateFactor: NaN,
                    invalid: true, note: 'Residual is at or above the amount financed: structure not applicable' });
        return;
      }
      const p = payment(amount, r, n, fv, advance);
      rows.push({ name, rate: r, payment: p, residual: fv, totalPaid: p * n + fv + docFee,
                  costOfFinancing: p * n + fv + docFee - amount, rateFactor: p / amount, note });
    };
    add('EFA / loan', rate, 0, 'Customer owns from day one; no residual');
    add('$1 buyout lease', rate, 0, 'Economically like an EFA; title transfers for $1 at end');
    add('10% PUT lease', rate, equipmentCost * 0.10, 'Customer MUST buy at 10% of equipment cost at end');
    add('FMV lease', fmvRate ?? rate, equipmentCost * fmvResidualPct,
        'Residual (% of equipment cost) is an ASSUMPTION; customer may return, renew or buy at fair market value');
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

  const api = { MAX_RATE, payment, presentValue, impliedRate, rateFactor, spreadCommission, sellRateForPoints,
                compareStructures, brokerDeal, amortization };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AtlasFinance = api;
})(this);
