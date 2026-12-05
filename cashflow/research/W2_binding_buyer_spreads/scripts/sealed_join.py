"""CK sealed buylist (api.cardkingdom.com/api/sealed_pricelist) vs Mana Pool lowest sealed ask (manapool.com/api/v1/prices/sealed). Name join."""
import json, re, sys, csv, difflib
ck = json.load(open(sys.argv[1]))['data']; mp = json.load(open(sys.argv[2]))['data']
def norm(s):
    s = s.lower().replace('&', 'and').replace('’', "'")
    s = re.sub(r'\b(magic the gathering|mtg)\b', '', s)
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = s.replace('set booster', 'setbooster').replace('draft booster', 'draftbooster').replace('collector booster', 'collectorbooster')
    return ' '.join(s.split())
mpi = {}
for m in mp:
    if m.get('language_id', 'EN') != 'EN': continue
    mpi.setdefault(norm(m['name']), []).append(m)
keys = list(mpi)
rows = []
for c in ck:
    b = float(c['price_buy'] or 0)
    if b <= 0 or int(c['qty_buying'] or 0) <= 0: continue
    k = norm(c['name']); how = 'exact'
    if k not in mpi:
        cand = difflib.get_close_matches(k, keys, n=1, cutoff=0.93)
        if not cand: continue
        k = cand[0]; how = 'fuzzy'
    m = min(mpi[k], key=lambda x: x['low_price'])
    ask = m['low_price'] / 100
    rows.append(dict(ck_name=c['name'], mp_name=m['name'], match=how, ck_buy=b, ck_qty=c['qty_buying'], ck_retail=float(c['price_retail'] or 0),
                     mp_low=ask, mp_qty=m['available_quantity'], ratio=round(b / ask, 3), gross=round(b - ask, 2),
                     ck_url='https://www.cardkingdom.com/' + c['url'], mp_url=m['url']))
print('CK sealed SKUs buying:', sum(1 for c in ck if float(c['price_buy'] or 0) > 0 and int(c['qty_buying'] or 0) > 0), ' matched to MP:', len(rows),
      '(exact', sum(r['match'] == 'exact' for r in rows), ')')
import statistics
print('median CK buy / MP low ask:', statistics.median(r['ratio'] for r in rows))
pos = sorted([r for r in rows if r['ratio'] >= 1.0], key=lambda r: -r['gross'])
print('CK buy >= MP ask:', len(pos))
for r in pos: print(f"{r['gross']:8.2f} ck {r['ck_buy']:8.2f} x{r['ck_qty']} mp {r['mp_low']:8.2f} x{r['mp_qty']} {r['match']:5} {r['ck_name'][:50]} || {r['mp_name'][:50]}")
with open(sys.argv[3], 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(sorted(rows, key=lambda r: -r['ratio']))
