/* Atlas training simulator: SYNTHETIC equipment-finance cases + grading.
   EVERYTHING HERE IS A TEACHING MODEL. The tier rules, document thresholds, rate bands and term limits are
   simplified, illustrative assumptions drawn from the kinds of criteria funders publish for broker programs.
   They are NOT any funder's real credit policy and do NOT predict real approvals. Edit RULES to match the
   rate sheets and credit guidelines of the funders you actually sign with. */
(function (root) {
  'use strict';

  const RULES = {
    tiers: [  // first match wins; evaluated after hard-decline checks
      { tier: 'A', minFico: 700, minTib: 3, maxNsf: 1, allowDerog: false },
      { tier: 'B', minFico: 650, minTib: 2, maxNsf: 3, allowDerog: false },
      { tier: 'C', minFico: 600, minTib: 1, maxNsf: 5, allowDerog: true },
      { tier: 'D', minFico: 550, minTib: 0, maxNsf: 8, allowDerog: true },
    ],
    startupMinFico: 680,                      // TIB < 2 years treated as start-up program unless tier D
    appOnlyMax: { A: 150000, B: 150000, C: 75000, D: 0, Startup: 50000 },
    rateBand: { A: [0.07, 0.10], B: [0.10, 0.14], C: [0.14, 0.22], D: [0.22, 0.35], Startup: [0.15, 0.28] },
    pointsBand: { A: [0.02, 0.04], B: [0.03, 0.06], C: [0.05, 0.08], D: [0.06, 0.10], Startup: [0.05, 0.08] },
    usefulLifeYears: { 'Class 8 truck': 10, 'Trailer': 15, 'Excavator': 12, 'Skid steer': 10, 'CNC machine': 15,
      'Commercial kitchen line': 8, 'Dental chair & imaging': 8, 'Medspa laser': 6, 'Car lift & alignment rig': 12,
      'Commercial mower fleet': 6, 'Wide-format printer': 6, 'Restaurant POS & refrigeration': 7 },
    maxTermMonths: 72,
    priceInflationFlag: 0.20,                 // invoice > 20% above market value
  };

  const DOCS = {
    application: 'Signed credit application',
    quote: 'Equipment quote / invoice',
    dl: "Guarantor driver's licence",
    bank3: 'Last 3 months business bank statements',
    tax2: '2 years business tax returns',
    fin: 'Interim financial statements (YTD P&L + balance sheet)',
    pfs: 'Personal financial statement',
    resume: 'Owner resume / industry-experience letter',
    title: 'Copy of title (front & back) + lien release if applicable',
    bos: 'Private-party bill of sale + inspection photos/serial verification',
    insurance: 'Insurance certificate naming funder loss payee (before funding)',
    voided: 'Voided check / ACH form (before funding)',
    relparty: 'Related-party disclosure + independent valuation',
  };

  const FUNDER_CATS = {
    bank: 'Bank / captive / prime independent',
    prime: 'Prime-to-mid independent lessor',
    mid: 'Near-prime / mid-tier independent',
    subprime: 'Subprime / credit-challenged specialist (down payment, higher rate)',
    startup: 'Start-up program funder',
    privateparty: 'Funder that accepts private-party / auction sales',
    none: 'Do not submit yet (fix issues first / decline likely)',
  };

  const RED_FLAGS = {
    related: 'Vendor appears related to the borrower',
    inflated: 'Invoice price well above market value',
    stacking: 'Many recent credit inquiries / possible stacking',
    nsf: 'Frequent NSFs / overdrafts',
    lien: 'Open tax lien or judgment',
    bk: 'Bankruptcy history',
    disclosure: 'State commercial-financing disclosure law applies (e.g. CA, NY, UT, VA, GA, FL, CT, TX, MO, KS)',
    agevterm: 'Requested term exceeds remaining useful life of used equipment',
  };
  const DISCLOSURE_STATES = ['CA', 'NY', 'UT', 'VA', 'GA', 'FL', 'CT', 'TX', 'MO', 'KS'];

  // --- deterministic PRNG so a case number always reproduces the same case -------------------------
  function rng(seed) {
    let s = seed >>> 0 || 1;
    return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  }
  const pick = (r, a) => a[Math.floor(r() * a.length)];
  const between = (r, lo, hi) => lo + (hi - lo) * r();
  const round = (x, to) => Math.round(x / to) * to;

  const NAMES1 = ['Prairie', 'Lakeshore', 'Ridgeline', 'Northfield', 'Cedar', 'Ironwood', 'Riverbend', 'Bluestem',
    'Granite', 'Heartland', 'Maple', 'Summit', 'Crossroads', 'Oak Valley', 'Sterling'];
  const INDUSTRY = [
    ['Trucking (for-hire)', 'Class 8 truck', 60000, 180000, true],
    ['Trucking (for-hire)', 'Trailer', 25000, 70000, true],
    ['Excavation contractor', 'Excavator', 90000, 350000, true],
    ['Landscaping', 'Skid steer', 35000, 85000, true],
    ['Landscaping', 'Commercial mower fleet', 25000, 70000, false],
    ['Machine shop', 'CNC machine', 80000, 400000, false],
    ['Restaurant', 'Commercial kitchen line', 30000, 160000, false],
    ['Restaurant', 'Restaurant POS & refrigeration', 15000, 60000, false],
    ['Dental practice', 'Dental chair & imaging', 60000, 250000, false],
    ['Medspa', 'Medspa laser', 60000, 180000, false],
    ['Auto repair', 'Car lift & alignment rig', 20000, 80000, false],
    ['Sign & print shop', 'Wide-format printer', 20000, 120000, false],
  ];
  const STATES = ['IL', 'WI', 'IN', 'IA', 'MO', 'KY', 'OH', 'MI', 'MN', 'TX', 'CA', 'NY'];

  function generateCase(seed) {
    const r = rng(seed * 2654435761);
    const [industry, equipment, lo, hi, titled] = pick(r, INDUSTRY);
    const fico = Math.round(between(r, 0, 1) < 0.08 ? between(r, 500, 560) : between(r, 560, 815));
    const tib = r() < 0.2 ? round(between(r, 0, 1.9), 0.5) : round(between(r, 2, 25), 1);
    const used = r() < 0.5;
    const ageYears = used ? Math.round(between(r, 1, 12)) : 0;
    const vendorType = used ? pick(r, ['Independent dealer', 'Private party', 'Auction', 'Franchise dealer'])
                            : pick(r, ['Franchise dealer', 'Franchise dealer', 'Independent dealer']);
    const marketValue = round(between(r, lo, hi), 500);
    const inflated = r() < 0.1;
    const price = inflated ? round(marketValue * between(r, 1.25, 1.6), 500) : round(marketValue * between(r, 0.95, 1.08), 500);
    const related = r() < 0.07;
    const down = r() < 0.3 ? round(price * pick(r, [0.1, 0.15, 0.2]), 500) : 0;
    const usefulLife = RULES.usefulLifeYears[equipment];
    const c = {
      seed, synthetic: true,
      business: { name: `${pick(r, NAMES1)} ${industry.split(' ')[0]} ${pick(r, ['LLC', 'Inc.', 'Co.'])} (SYNTHETIC)`,
                  industry, entity: pick(r, ['LLC', 'S-Corp', 'Sole proprietor', 'C-Corp']), tibYears: tib,
                  state: pick(r, STATES), annualRevenue: round(between(r, 150000, 4000000), 10000),
                  avgDailyBalance: round(between(r, 2000, 120000), 500), nsf3mo: r() < 0.7 ? 0 : Math.round(between(r, 1, 12)),
                  paidAsAgreedEquipmentLoans: r() < 0.5 ? Math.round(between(r, 1, 4)) : 0 },
      guarantor: { fico, ownershipPct: pick(r, [51, 60, 75, 100, 100]),
                   openTaxLien: r() < 0.07, judgment: r() < 0.05,
                   bankruptcy: r() < 0.08 ? { discharged: r() < 0.8, yearsAgo: Math.round(between(r, 1, 9)) } : null,
                   inquiries90d: r() < 0.15 ? Math.round(between(r, 5, 14)) : Math.round(between(r, 0, 3)) },
      equipment: { type: equipment, condition: used ? 'Used' : 'New', ageYears, titled, vendorType: related ? 'Independent dealer' : vendorType,
                   vendorNote: related ? 'Vendor shares the borrower\'s last name and business address' : '',
                   price, marketValue, usefulLifeYears: usefulLife },
      request: { amount: price - down, downPayment: down, termMonths: pick(r, [36, 48, 60, 72]) },
    };
    // documents already provided by the dealer/customer (randomly incomplete)
    const provided = ['application', 'quote'];
    for (const d of ['dl', 'bank3', 'tax2', 'fin', 'title', 'insurance', 'voided']) if (r() < 0.35) provided.push(d);
    c.provided = provided;
    c.flagsTruth = { related, inflated };
    return c;
  }

  // --- reference answer (the teaching model's view) -------------------------------------------------
  function assess(c) {
    const g = c.guarantor, b = c.business, e = c.equipment, q = c.request;
    const notes = [], flags = [];
    const derog = g.openTaxLien || g.judgment || (g.bankruptcy && (!g.bankruptcy.discharged || g.bankruptcy.yearsAgo < 2));
    if (g.openTaxLien || g.judgment) flags.push('lien');
    if (g.bankruptcy) flags.push('bk');
    if (b.nsf3mo >= 4) flags.push('nsf');
    if (g.inquiries90d >= 5) flags.push('stacking');
    if (c.flagsTruth.related) flags.push('related');
    if (e.price > e.marketValue * (1 + RULES.priceInflationFlag)) flags.push('inflated');
    if (DISCLOSURE_STATES.includes(b.state)) flags.push('disclosure');
    const remainingLifeMonths = (e.usefulLifeYears - e.ageYears) * 12;
    if (e.condition === 'Used' && q.termMonths > remainingLifeMonths) flags.push('agevterm');

    let tier = null, declineReasons = [];
    if (g.fico < 550) declineReasons.push('Guarantor FICO below 550');
    if (g.bankruptcy && !g.bankruptcy.discharged) declineReasons.push('Undischarged bankruptcy');
    if (b.nsf3mo > 8) declineReasons.push('More than 8 NSFs in 3 months');
    if (e.condition === 'Used' && remainingLifeMonths < 12)
      declineReasons.push('Equipment is at or past the end of its useful life: too little collateral life to finance');
    if (flags.includes('related') || flags.includes('inflated'))
      declineReasons.push('Unresolved vendor/valuation red flag: must be resolved before any submission');
    if (!declineReasons.length) {
      for (const t of RULES.tiers) {
        if (g.fico >= t.minFico && b.tibYears >= t.minTib && b.nsf3mo <= t.maxNsf && (t.allowDerog || !derog)) { tier = t.tier; break; }
      }
      if (!tier) declineReasons.push('No tier fits the combination of credit, time in business and bank behaviour');
    }
    let program = tier;
    if (tier && b.tibYears < 2 && tier !== 'D') {
      program = g.fico >= RULES.startupMinFico ? 'Startup' : 'D';
      notes.push(b.tibYears < 2 ? 'Under 2 years in business: start-up program rules apply' : '');
    }
    const decision = declineReasons.length ? 'decline-likely' : program;

    // documents
    const need = new Set(['application', 'quote', 'dl', 'insurance', 'voided']);
    if (decision !== 'decline-likely') {
      const appOnly = RULES.appOnlyMax[program] ?? 0;
      if (q.amount > appOnly || ['C', 'D', 'Startup'].includes(program)) need.add('bank3');
      if (q.amount > Math.max(appOnly, 75000) && program !== 'Startup') { need.add('tax2'); need.add('fin'); }
      if (program === 'Startup') { need.add('resume'); need.add('pfs'); }
      if (q.amount > 250000) need.add('pfs');
    }
    if (e.titled && e.condition === 'Used') need.add('title');
    if (['Private party', 'Auction'].includes(e.vendorType)) need.add('bos');
    if (flags.includes('related')) need.add('relparty');
    const missing = [...need].filter(d => !c.provided.includes(d));

    // funder category
    let funder = 'none';
    if (decision === 'A') funder = 'bank';
    else if (decision === 'B') funder = 'prime';
    else if (decision === 'C') funder = 'mid';
    else if (decision === 'D') funder = 'subprime';
    else if (decision === 'Startup') funder = 'startup';
    if (funder !== 'none' && ['Private party', 'Auction'].includes(e.vendorType) && ['C', 'D', 'Startup'].includes(decision))
      notes.push('Private-party/auction source narrows the funder list: confirm the funder accepts it');
    const altFunder = ['Private party', 'Auction'].includes(e.vendorType) && funder !== 'none' ? 'privateparty' : null;

    const maxTerm = e.condition === 'Used' ? Math.max(0, Math.min(RULES.maxTermMonths, remainingLifeMonths)) : RULES.maxTermMonths;
    const rateBand = RULES.rateBand[decision] || null;
    const pointsBand = RULES.pointsBand[decision] || null;
    const commissionRange = pointsBand ? [q.amount * pointsBand[0], q.amount * pointsBand[1]] : [0, 0];
    return { decision, tier, program, declineReasons, flags, need: [...need], missing, funder, altFunder,
             maxTerm, rateBand, pointsBand, commissionRange, notes: notes.filter(Boolean) };
  }

  // --- grading -----------------------------------------------------------------------------------
  function grade(c, ans) {
    const ref = assess(c), out = [];
    let pts = 0, max = 0;
    const item = (label, ok, weight, explain) => { max += weight; if (ok) pts += weight; out.push({ label, ok, weight, explain }); };
    item('Credit tier / program', ans.decision === ref.decision, 25,
         ref.declineReasons.length ? `Reference: decline-likely — ${ref.declineReasons.join('; ')}`
                                   : `Reference: ${ref.decision} (FICO ${c.guarantor.fico}, ${c.business.tibYears} yrs in business, ${c.business.nsf3mo} NSFs)`);
    const want = new Set(ref.missing), got = new Set(ans.missing || []);
    const tp = [...got].filter(d => want.has(d)).length, fp = [...got].filter(d => !want.has(d)).length;
    const docScore = want.size === 0 ? (got.size === 0 ? 1 : 0.5) : Math.max(0, (tp - 0.5 * fp) / want.size);
    max += 20; pts += 20 * docScore;
    out.push({ label: 'Missing documents', ok: docScore >= 0.99, weight: 20, partial: docScore,
               explain: `Reference missing: ${ref.missing.map(d => DOCS[d]).join('; ') || 'none'}` });
    item('Funder category', ans.funder === ref.funder || (ref.altFunder && ans.funder === ref.altFunder), 15,
         `Reference: ${FUNDER_CATS[ref.funder]}${ref.altFunder ? ' (or ' + FUNDER_CATS[ref.altFunder] + ')' : ''}`);
    item('Term within limit', Number(ans.term) > 0 ? Number(ans.term) <= ref.maxTerm : ref.decision === 'decline-likely', 10,
         `Reference max term: ${ref.maxTerm} months${c.equipment.condition === 'Used' ? ` (useful life ${c.equipment.usefulLifeYears} yrs − age ${c.equipment.ageYears})` : ''}`);
    const comm = Number(ans.commission) || 0;
    item('Commission estimate in range', ref.decision === 'decline-likely' ? comm === 0 :
         comm >= ref.commissionRange[0] * 0.8 && comm <= ref.commissionRange[1] * 1.2, 10,
         ref.pointsBand ? `Reference: $${Math.round(ref.commissionRange[0]).toLocaleString()}–$${Math.round(ref.commissionRange[1]).toLocaleString()} (${ref.pointsBand.map(p => (p * 100).toFixed(0)).join('–')} points, illustrative)` : 'Reference: $0 — no fundable deal yet');
    const wf = new Set(ref.flags), gf = new Set(ans.flags || []);
    const ftp = [...gf].filter(f => wf.has(f)).length, ffp = [...gf].filter(f => !wf.has(f)).length;
    const fScore = wf.size === 0 ? (gf.size === 0 ? 1 : 0.5) : Math.max(0, (ftp - 0.5 * ffp) / wf.size);
    max += 20; pts += 20 * fScore;
    out.push({ label: 'Red flags & compliance', ok: fScore >= 0.99, weight: 20, partial: fScore,
               explain: `Reference flags: ${ref.flags.map(f => RED_FLAGS[f]).join('; ') || 'none'}` });
    return { score: Math.round(100 * pts / max), items: out, reference: ref };
  }

  const OBJECTIONS = [
    { q: 'We already have a captive / manufacturer finance program.',
      a: 'Keep it — use us as the second look. Captives approve the A-paper; we place the B/C, start-up and used/private-party deals they decline, so you sell units you would otherwise lose. No cost to you, and we never quote against your captive on deals it approves.',
      keys: ['complement, not replace', 'declined-deal recovery', 'no cost to dealer'] },
    { q: 'Your rates are higher than the bank down the street.',
      a: 'For bank-quality customers the bank may well win, and you should send them there. Our value is speed and approval breadth: app-only up to the funder limit, decisions in hours, and funders for credit profiles banks do not take. Compare approvals per month, not rate on the best customer.',
      keys: ['concede where true', 'speed', 'approval breadth'] },
    { q: 'I don\'t want my customers bothered or hard-pulled by five lenders.',
      a: 'We submit to the one or two funders whose published criteria fit, not a shotgun. We tell you before any submission and we never contact your customer without your say-so.',
      keys: ['targeted submissions', 'dealer controls the relationship'] },
    { q: 'How do you get paid? Is this going to cost my customer more?',
      a: 'The funder pays us; the rate and any fees are disclosed to your customer in writing before they sign (and in states with commercial financing disclosure laws, in the required format). You will see the same terms the customer sees.',
      keys: ['transparent compensation', 'written disclosure', 'state disclosure compliance'] },
    { q: 'We tried a broker before and they disappeared after the first deal.',
      a: 'Fair. Hold us to a service level: credit decision status within one business day, a named contact, and a monthly report of every deal you sent us and what happened. If we miss it, stop sending deals.',
      keys: ['service-level commitment', 'reporting', 'low-risk trial'] },
    { q: 'Just send me a rate sheet.',
      a: 'Rates depend on credit tier, term and equipment age, so a sheet would mislead your customers. What I can give you is a payment-estimate tool with honest ranges and a one-page application; you get a real quote within a day.',
      keys: ['avoid misleading rate promises', 'payment estimator', 'fast real quote'] },
  ];

  const api = { RULES, DOCS, FUNDER_CATS, RED_FLAGS, generateCase, assess, grade, OBJECTIONS, DISCLOSURE_STATES };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AtlasSim = api;
})(this);
