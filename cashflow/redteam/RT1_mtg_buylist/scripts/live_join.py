"""Live, condition-correct check: Card Kingdom NM buy price vs Mana Pool lowest NM listing (same scryfall_id + finish)."""
import json, sys, csv, statistics
ck = json.load(open(sys.argv[1]))['data']; mp = json.load(open(sys.argv[2]))['data']
mpi = {m['scryfall_id']: m for m in mp if m.get('scryfall_id')}
def net(ckb, p, ship_in=0.30, ship_out=0.20, tax=0.07):
    return ckb * (0.8 + 0.2 * 0.85) - (p * (1 + tax) + ship_in + ship_out)
rows = []
for c in ck:
    m = mpi.get(c.get('scryfall_id'))
    if not m or c.get('qty_buying', 0) <= 0: continue
    b = float(c['price_buy'] or 0)
    if b <= 0 or b >= 100: continue
    foil = c['is_foil'] == 'true'
    nm = m.get('price_cents_nm_foil' if foil else 'price_cents_nm')
    if not nm: continue
    p = nm / 100
    rows.append(dict(name=c['name'], edition=c['edition'], variation=c['variation'], foil=foil, ck_buy=b, ck_qty=c['qty_buying'],
                     mp_nm=p, mp_qty=m.get('available_quantity'), ratio=round(b / p, 3), net=round(net(b, p), 2), mp_url=m.get('url'),
                     ck_url='https://www.cardkingdom.com/' + c['url']))
print('matched printings CK is buying (<$100) with a Mana Pool NM listing:', len(rows))
for th in (1.0, 1.15):
    q = [r for r in rows if r['ck_buy'] >= th * r['mp_nm'] + (1 if th > 1 else 0)]
    pos = [r for r in q if r['net'] > 0]
    print(f'CK buy >= {th}x NM ask{" + $1" if th>1 else ""}: {len(q)} printings; net>0 after costs: {len(pos)}; '
          f'sum net (1 copy each, capped at 1): ${sum(r["net"] for r in pos):.0f}; median net ${statistics.median([r["net"] for r in pos]) if pos else 0:.2f}')
q = sorted([r for r in rows if r['net'] >= 1.0], key=lambda r: -r['net'])
print('printings with net >= $1/card:', len(q), ' sum over min(ck_qty,2) copies: $%.0f' % sum(r['net'] * min(r['ck_qty'], 2) for r in q))
ratios = [r['ratio'] for r in rows]
print('median CK buy / MP NM ask:', statistics.median(ratios))
with open(sys.argv[3], 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(q)
for r in q[:25]: print(f"{r['net']:7.2f} ck {r['ck_buy']:6.2f} x{r['ck_qty']:<3} mpNM {r['mp_nm']:6.2f} x{r['mp_qty']:<4} {'F' if r['foil'] else ' '} {r['name'][:30]} | {r['edition'][:28]} {r['variation'][:20]}")
