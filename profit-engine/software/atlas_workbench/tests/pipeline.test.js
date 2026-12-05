const test = require('node:test');
const assert = require('node:assert/strict');
const PL = require('../src/pipeline.js');

// Exact CSV from audit 09 t_pipe.js
const AUDIT_CSV = 'name,src,amt,fun,stage,comm,at\n"Acme Paving",dealer,50000,NMEF,funded,2500,2026-12-01\n"Bob\'s Tow",x,30000,AFG,Approved,"1,500",2026-12-02\n"=HYPERLINK(""http://evil.example"",""click"")",x,1,y,Lead,0,2026-12-03\n';

test('AW-02 repro: stage is case-insensitive and "1,500" parses', () => {
  const r = PL.importPipelineCsv(AUDIT_CSV);
  assert.equal(r.error, null); assert.equal(r.rejected.length, 0);
  assert.equal(r.rows[0].stage, 'Funded'); assert.equal(r.rows[0].comm, 2500);
  assert.equal(r.rows[1].comm, 1500);
  assert.equal(r.rows[2].name, '=HYPERLINK("http://evil.example","click")');
  for (const x of r.rows) assert.ok(Number.isFinite(x.amt) && Number.isFinite(x.comm) && x.stage in PL.PROB);
});
test('AW-02: money formats', () => {
  assert.equal(PL.parseMoney('1,500'), 1500); assert.equal(PL.parseMoney('$1,500'), 1500);
  assert.equal(PL.parseMoney('$ 1,500.50'), 1500.5); assert.equal(PL.parseMoney(' 2500 '), 2500);
  assert.equal(PL.parseMoney(''), 0);
  for (const bad of ['abc', '1,50', '-5', '1.5k', '12,34,567', 'NaN']) assert.ok(Number.isNaN(PL.parseMoney(bad)), bad);
});
test('AW-02: invalid rows are rejected with reasons, not imported as NaN/0', () => {
  const csv = 'name,src,amt,fun,stage,comm,at\nGood,d,"$10,000",F,docs out,500,2026-12-01\nBad stage,d,1,F,Won,1,2026-12-01\nBad amt,d,ten,F,Lead,1,2026-12-01\n,d,1,F,Lead,1,2026-12-01\nBad date,d,1,F,Lead,1,yesterday\n';
  const r = PL.importPipelineCsv(csv);
  assert.deepEqual(r.rows.map(x => [x.name, x.stage, x.amt]), [['Good', 'Docs out', 10000]]);
  assert.deepEqual(r.rejected.map(x => x.line), [3, 4, 5, 6]);
  assert.match(r.rejected[0].reason, /unknown stage "Won"/);
  assert.match(r.rejected[1].reason, /amount "ten"/);
  assert.match(r.rejected[2].reason, /name is empty/);
  assert.match(r.rejected[3].reason, /not a date/);
});
test('AW-02: bad header / empty file is an error', () => {
  assert.ok(PL.importPipelineCsv('').error);
  assert.ok(PL.importPipelineCsv('a,b,c\n1,2,3\n').error);
});
test('AW-03: export guards formula cells and round-trips through import', () => {
  for (const [v, out] of [['=1+1', `"'=1+1"`], ['+x', `"'+x"`], ['-x', `"'-x"`], ['@SUM(1)', `"'@SUM(1)"`], ['\tx', `"'\tx"`], ['\rx', `"'\rx"`], ['ok', '"ok"'], ['a"b', '"a""b"']])
    assert.equal(PL.csvCell(v), out, JSON.stringify(v));
  const rows = PL.importPipelineCsv(AUDIT_CSV).rows;
  const csv = PL.exportPipelineCsv(rows);
  assert.ok(csv.includes(`"'=HYPERLINK(""http://evil.example"",""click"")"`));
  assert.ok(!/(^|,)"=/m.test(csv));
  assert.deepEqual(PL.importPipelineCsv(csv).rows, rows);
});
test('CSV parser handles quoted commas, quotes and newlines', () => {
  assert.deepEqual(PL.parseCsv('a,"b,c","d""e"\r\n"multi\nline",2,3\n'), [['a', 'b,c', 'd"e'], ['multi\nline', '2', '3']]);
});
test('sanitiseRows: corrupt storage values cannot produce NaN totals', () => {
  const r = PL.sanitiseRows([{ name: 'x', amt: 'NaN', comm: null, stage: 'funded' }, null, 5, { name: 'y', stage: 'Weird', amt: 1, comm: 2 }]);
  assert.deepEqual(r.map(x => [x.amt, x.comm, x.stage]), [[0, 0, 'Funded'], [1, 2, 'Weird']]);
  assert.throws(() => PL.sanitiseRows({}), TypeError);
});
