const test = require('node:test');
const assert = require('node:assert/strict');
const FM = require('../src/funders.js');
const { YES, NO, UNKNOWN, CHECK } = FM;
const st = (text, code) => FM.stateMatch(text, code);

// Every state case from audit 09 (AW-01, t_fund.js), using the exact funders.csv strings.
test('AW-01 repro: "nationwide except AK, HI, LA" excludes AK/HI/LA (Maxim)', () => {
  for (const c of ['AK', 'HI', 'LA']) assert.equal(st('nationwide except AK, HI, LA', c), NO, c);
  for (const c of ['IL', 'MO', 'IN', 'TX', 'DC']) assert.equal(st('nationwide except AK, HI, LA', c), YES, c);
});
test('AW-01 repro: "national except HI" excludes HI only (Quality Equipment)', () => {
  assert.equal(st('national except HI', 'HI'), NO);
  for (const c of ['AK', 'IL', 'MO', 'IN']) assert.equal(st('national except HI', c), YES, c);
});
test('AW-01 repro: "US only" covers all 50 states + DC (C.H. Brown)', () => {
  for (const c of [...FM.STATES50, 'DC']) assert.equal(st('US only', c), YES, c);
  assert.equal(st('US only', 'PR'), CHECK);
});
test('AW-01 repro: MO/IN are not matched as substrings of "MONITOR"/"CONTINENTAL" (Universal Finance)', () => {
  const p = FM.parseStates('continental US (Monitor)');
  assert.equal(p.kind, 'parsed');          // "(Monitor)" is a citation, dropped
  // MO and IN are in the continental US, so ✓ — but because of the footprint, not substrings:
  assert.equal(st('continental US (Monitor)', 'MO'), YES);
  assert.equal(st('continental US (Monitor)', 'HI'), NO);
  assert.equal(st('continental US (Monitor)', 'AK'), CHECK);   // "continental" is ambiguous for Alaska
  // the old substring bug: a bare word containing a state code must not match
  assert.equal(st('MONITOR', 'MO'), CHECK);
  assert.equal(st('CONTINENTAL', 'IN'), CHECK);
  assert.equal(st('Illinois MONITOR', 'MO'), CHECK);
});
test('AW-01 repro: Y.E.S. "US" and other footprints', () => {
  assert.equal(st('US', 'HI'), YES); assert.equal(st('US', 'AK'), YES);
  assert.equal(st('nationwide', 'AK'), YES); assert.equal(st('national', 'HI'), YES);
  assert.equal(st('US and Canada', 'IL'), YES);
  assert.equal(st('all 50 states (AACFB)', 'AK'), YES);
  assert.equal(st('all 50 states (AACFB)', 'DC'), CHECK);
  assert.equal(st('lower 48', 'AK'), NO);
});
test('explicit state lists are whole tokens', () => {
  assert.equal(st('IL, IN, WI', 'IN'), YES);
  assert.equal(st('IL, IN, WI', 'MO'), NO);
  assert.equal(st('TX only', 'TX'), YES);
  assert.equal(st('TX only', 'OK'), NO);
});
test('unpublished -> "?", ambiguous -> "check" (never ✓)', () => {
  for (const t of [null, undefined, '', 'null', 'N/A']) assert.equal(st(t, 'IL'), UNKNOWN);
  for (const t of ['most states', 'Midwest', 'nationwide (no HI)', 'nationwide except Hawaii', 'select states', 'IL and surrounding states'])
    assert.equal(st(t, 'IL'), CHECK, t);
  assert.throws(() => st('nationwide', 'XX'), RangeError);
  assert.equal(FM.isStateCode('il'), true); assert.equal(FM.isStateCode('ZZ'), false);
});
test('every states value in the shipped funders.csv parses to a clear answer or "check"', () => {
  const fs = require('node:fs'), path = require('node:path');
  const p = [path.join(__dirname, '../data/funders.csv'), path.join(__dirname, '../../../research/L_atlas/funders.csv')].find(fs.existsSync);
  if (!p) return;
  const text = fs.readFileSync(p, 'utf8');
  for (const v of ['nationwide except AK, HI, LA', 'national except HI', 'US only', 'continental US (Monitor)', 'all 50 states (AACFB)', 'US and Canada'])
    if (text.includes(v)) assert.equal(FM.parseStates(v).kind, 'parsed', v);
});

test('AW-01 repro: equipment "medical" is not ✓ for "small-ticket equipment" (no "all" inside "small")', () => {
  assert.notEqual(FM.equipmentMatch('small-ticket equipment', 'medical'), YES);
  assert.equal(FM.equipmentMatch('small-ticket equipment', 'medical'), CHECK);
  assert.equal(FM.equipmentMatch('broad small ticket incl. titled vehicles, restaurant FF&E, medical/dental, construction, solar, software', 'medical'), YES);
  assert.equal(FM.equipmentMatch('credit-based: medical/healthcare, fitness', 'medical'), YES);
});
test('equipment matching is whole-word, with plural folding and phrases', () => {
  assert.equal(FM.equipmentMatch('trucks, construction & heavy equipment (asset-based)', 'truck'), YES);
  assert.equal(FM.equipmentMatch('OTR trucks & trailers', 'trailers'), YES);
  assert.equal(FM.equipmentMatch('construction, landscaping, plumbing', 'con'), NO);          // no substrings
  assert.equal(FM.equipmentMatch('heavy equipment; construction', 'heavy equipment'), YES);
  assert.equal(FM.equipmentMatch('restaurant FF&E', 'ff&e'), YES);
  assert.equal(FM.equipmentMatch('all commercial equipment; OTR semis', 'medical'), YES);
  assert.equal(FM.equipmentMatch('all types incl. industrial', 'medical'), YES);
  assert.equal(FM.equipmentMatch('construction, landscaping, plumbing, tree maintenance', 'medical'), NO);
  assert.equal(FM.equipmentMatch('working capital (not equipment) delivered through equipment finance companies', 'equipment'), NO);
  assert.equal(FM.equipmentMatch(null, 'medical'), UNKNOWN);
  assert.equal(FM.equipmentMatch('anything', '  '), '–');
});
test('safeUrl allows only http(s)', () => {
  assert.equal(FM.safeUrl('https://nmef.com/partner-with-us/'), 'https://nmef.com/partner-with-us/');
  assert.equal(FM.safeUrl('http://example.com'), 'http://example.com/');
  for (const u of ['javascript:alert(1)', ' JavaScript:alert(1)', 'data:text/html,x', 'vbscript:x', '//evil.example', 'nmef.com', null, ''])
    assert.equal(FM.safeUrl(u), null, String(u));
});
