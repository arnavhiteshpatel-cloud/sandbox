/* Atlas funder-criteria parsing. Pure functions, no dependencies. Runs in the browser and under node (tests).
   The funder list is free text copied from public broker-program pages, so every matcher here returns one of
     '✓'      the published text clearly covers the criterion,
     '✗'      the published text clearly excludes it,
     '?'      the funder publishes nothing for this criterion,
     'check'  the text exists but is ambiguous: confirm with the funder's rep (never shown as a ✓).
   State matching works on whole 2-letter codes only (never substrings of words such as "MONITOR"), and
   equipment matching works on whole words only (never "all" inside "small"). */
(function (root) {
  'use strict';

  const YES = '✓', NO = '✗', UNKNOWN = '?', CHECK = 'check';

  const STATES50 = ('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ ' +
                    'NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY').split(' ');
  const TERRITORIES = ['PR', 'GU', 'VI', 'AS', 'MP'];
  const CODES = new Set([...STATES50, 'DC', ...TERRITORIES]);
  const CONTIGUOUS = STATES50.filter(s => s !== 'AK' && s !== 'HI');

  const isBlank = v => v === null || v === undefined || /^\s*(|null|none|n\/a)\s*$/i.test(String(v));
  const isStateCode = code => CODES.has(String(code || '').trim().toUpperCase());

  /* Phrases that describe a whole-country footprint. Each maps to include / exclude / check sets.
     "nationwide", "national", "US" (incl. "US only", "US and Canada") = all 50 states + DC.
     "all 50 states" = the 50 states; DC is not named, so DC = check.
     "continental US" is used both for the lower 48 and for the 49 mainland states, so AK = check, HI = ✗.
     US territories are never assumed covered by a national footprint: check. */
  const ALL = { include: [...STATES50, 'DC'], exclude: [], check: TERRITORIES };
  const FIFTY = { include: STATES50, exclude: [], check: ['DC', ...TERRITORIES] };
  const CONTINENTAL = { include: [...CONTIGUOUS, 'DC'], exclude: ['HI'], check: ['AK', ...TERRITORIES] };
  const LOWER48 = { include: [...CONTIGUOUS, 'DC'], exclude: ['AK', 'HI'], check: TERRITORIES };
  const BASES = {
    'nationwide': ALL, 'national': ALL, 'nationally': ALL, 'us': ALL, 'usa': ALL, 'united states': ALL,
    'all states': ALL, 'nationwide us': ALL, 'us nationwide': ALL, 'national us': ALL,
    'us and canada': ALL, 'usa and canada': ALL, 'united states and canada': ALL, 'us & canada': ALL,
    'all 50 states': FIFTY, '50 states': FIFTY, 'all fifty states': FIFTY,
    'continental us': CONTINENTAL, 'continental usa': CONTINENTAL, 'continental united states': CONTINENTAL,
    'contiguous us': LOWER48, 'contiguous usa': LOWER48, 'contiguous united states': LOWER48,
    'lower 48': LOWER48, 'lower 48 states': LOWER48, '48 contiguous states': LOWER48,
  };
  const EXCEPT_RE = /\s*[,;:\-–—]?\s*\b(?:except(?:\s+for)?|excluding|excludes|excl\.?|other than|but not)\s*:?\s*/i;

  // "AK, HI and LA" -> ['AK','HI','LA']; null if any token is not an upper-case 2-letter code.
  function parseCodeList(text) {
    const toks = String(text).split(/\s*(?:,|;|\/|&|\band\b|\bor\b|\s)\s*/).filter(Boolean);
    if (!toks.length) return null;
    for (const t of toks) if (!/^[A-Z]{2}$/.test(t) || !CODES.has(t)) return null;
    return toks;
  }

  /* Parse the free-text `states` column into an explicit structure:
       {kind:'unpublished'}                         nothing published
       {kind:'ambiguous', raw, reason}              text we will not guess at -> 'check' for every state
       {kind:'parsed', raw, include, exclude, check} Sets of 2-letter codes */
  function parseStates(text) {
    if (isBlank(text)) return { kind: 'unpublished' };
    const raw = String(text).trim();
    const ambiguous = reason => ({ kind: 'ambiguous', raw, reason });
    // Parentheticals such as "(Monitor)" or "(AACFB)" are source citations and are dropped. A parenthetical that
    // carries geography or a restriction ("(no HI)", "(TX only)") is not something we guess at.
    let unclear = null;
    const s = raw.replace(/\(([^)]*)\)/g, (m, inner) => {
      if (/\b(except|exclud|excl|only|not|no|but)\b/i.test(inner) || inner.split(/[^A-Za-z]+/).some(t => CODES.has(t)))
        unclear = 'restriction inside parentheses';
      return ' ';
    }).replace(/\s+/g, ' ').trim();
    if (unclear) return ambiguous(unclear);
    if (/[()]/.test(s)) return ambiguous('unbalanced parentheses');

    const parts = s.split(EXCEPT_RE);
    if (parts.length > 2) return ambiguous('more than one exclusion clause');
    const [basePart, exceptPart] = parts;
    let exclude = [];
    if (exceptPart !== undefined) {
      exclude = parseCodeList(exceptPart.replace(/[.\s]+$/, ''));
      if (!exclude) return ambiguous('exclusion list is not plain state codes');
    }

    const key = basePart.toLowerCase().replace(/\./g, '').replace(/\b(only|all of the|the)\b/g, ' ')
      .replace(/\s+/g, ' ').trim();
    let include, check = [], baseExclude = [];
    if (BASES[key]) {
      ({ include, check, exclude: baseExclude } = BASES[key]);
    } else {
      // an explicit list of states, e.g. "IL, IN, WI" or "TX only"
      const list = parseCodeList(basePart.replace(/\bonly\b/gi, ' ').trim());
      if (!list) return ambiguous('not a recognised footprint or list of state codes');
      if (exceptPart !== undefined) return ambiguous('state list with exclusions');
      include = list;
    }
    const excl = new Set([...baseExclude, ...exclude]);
    return { kind: 'parsed', raw, include: new Set(include.filter(c => !excl.has(c))), exclude: excl,
             check: new Set(check.filter(c => !excl.has(c))) };
  }

  // Does a funder's `states` text cover state `code`? Returns '✓' | '✗' | '?' | 'check'. Throws on a bad code.
  function stateMatch(text, code) {
    const st = String(code || '').trim().toUpperCase();
    if (!CODES.has(st)) throw new RangeError(`"${code}" is not a US state code`);
    const p = typeof text === 'object' && text && text.kind ? text : parseStates(text);
    if (p.kind === 'unpublished') return UNKNOWN;
    if (p.kind === 'ambiguous') return CHECK;
    if (p.exclude.has(st)) return NO;
    if (p.include.has(st)) return YES;
    if (p.check.has(st)) return CHECK;
    return NO;
  }

  // Whole-word tokens with a light plural fold ("trucks" -> "truck", "industries" -> "industry").
  function words(s) {
    return String(s).toLowerCase().split(/[^a-z0-9]+/).filter(Boolean).map(w =>
      w.length > 4 && w.endsWith('ies') ? w.slice(0, -3) + 'y' : w.length > 3 && /[^su]s$/.test(w) ? w.slice(0, -1) : w);
  }

  const ALL_EQUIPMENT_RE = /\b(all (commercial |types of )?(equipment|types)|any (type of )?equipment|general equipment)\b/i;
  const NOT_EQUIPMENT_RE = /\bnot equipment\b/i;
  // Text that lists only examples or describes ticket size rather than equipment type: never a confident ✗ or ✓.
  const HEDGE_RE = /\b(e\.?g\.?|examples?|incl\.?|including|such as|broad|most|various|small[- ]ticket|micro[- ]ticket|mid\/large ticket|large ticket|titled and non-titled|equipment (financ\w*|purchase|and)|all)\b/i;

  // Does a funder's `equipment_focus` text cover keyword `kw`? Returns '✓' | '✗' | '?' | 'check' ('–' for no keyword).
  function equipmentMatch(text, kw) {
    const k = words(kw || '');
    if (!k.length) return '–';
    if (isBlank(text)) return UNKNOWN;
    const t = String(text);
    if (NOT_EQUIPMENT_RE.test(t)) return NO;
    const w = words(t);
    for (let i = 0; i + k.length <= w.length; i++) if (k.every((x, j) => w[i + j] === x)) return YES;
    if (ALL_EQUIPMENT_RE.test(t)) return YES;
    if (HEDGE_RE.test(t)) return CHECK;
    return NO;
  }

  // Only http(s) links are rendered; anything else (javascript:, data:, relative junk) returns null.
  function safeUrl(u) {
    if (isBlank(u)) return null;
    try {
      const url = new URL(String(u).trim());
      return url.protocol === 'https:' || url.protocol === 'http:' ? url.href : null;
    } catch (e) { return null; }
  }

  const api = { YES, NO, UNKNOWN, CHECK, STATES50, isStateCode, parseStates, stateMatch, equipmentMatch, words, safeUrl };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AtlasFunders = api;
})(this);
