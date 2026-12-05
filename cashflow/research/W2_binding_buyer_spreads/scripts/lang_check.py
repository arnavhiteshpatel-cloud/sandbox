"""Re-run C2's CK-vs-Mana Pool join with the language-aware /prices/variants export (EN or JA, NM, matching finish),
adding Mana Pool's 4.2% buyer fee (variants low_price excludes it). Same cost model as C2 live_join.py."""
import json, sys, csv, statistics
ck = json.load(open(sys.argv[1]))['data']
sing = {m['scryfall_id']: m for m in json.load(open(sys.argv[2]))['data'] if m.get('scryfall_id')}
var = {}
for v in json.load(open(sys.argv[3]))['data']:
    if v['product_type'] != 'mtg_single' or v['condition_id'] != 'NM' or not v.get('scryfall_id'): continue
    var[(v['scryfall_id'], v['finish_id'], v['language_id'])] = v
def net(b, p): return b * (0.8 + 0.2 * 0.85) - (p * 1.07 + 0.30 + 0.20)
rows = []
for c in ck:
    b = float(c['price_buy'] or 0)
    if c.get('qty_buying', 0) <= 0 or b <= 0 or b >= 100: continue
    foil = c['is_foil'] == 'true'
    lang = 'JA' if ('JPN' in c['edition'] or 'JPN' in c['variation'] or 'Japanese' in c['variation']) else 'EN'
    m = sing.get(c['scryfall_id'])
    old = (m or {}).get('price_cents_nm_foil' if foil else 'price_cents_nm')
    old = old / 100 if old else None
    v = var.get((c['scryfall_id'], 'FO' if foil else 'NF', lang))
    if foil and not v: v = var.get((c['scryfall_id'], 'EF', lang))
    new = round(v['low_price'] * 1.042 / 100, 2) if v else None
    rows.append(dict(name=c['name'], edition=c['edition'], variation=c['variation'], foil=foil, lang=lang, ck_buy=b, ck_qty=c['qty_buying'],
                     mp_singles_nm=old, mp_variant_nm_lang=new, net_old=round(net(b, old), 2) if old else None,
                     net_new=round(net(b, new), 2) if new else None))
old_q = [r for r in rows if r['net_old'] is not None and r['net_old'] >= 1]
new_q = [r for r in rows if r['net_new'] is not None and r['net_new'] >= 1]
print('C2 method (singles export, language unspecified) net>=$1:', len(old_q))
print('language-aware NM (variants, +4.2% fee) net>=$1:', len(new_q), ' median net', statistics.median(r['net_new'] for r in new_q) if new_q else None)
lost = [r for r in old_q if r['net_new'] is None or r['net_new'] < 1]
print('C2 candidates that fail with language-correct NM price:', len(lost))
for r in sorted(lost, key=lambda r: -(r['net_old']))[:20]:
    print(f"  {r['name'][:32]:32} {r['edition'][:26]:26} {'F' if r['foil'] else ' '} {r['lang']} ck {r['ck_buy']:6.2f} singlesNM {r['mp_singles_nm']} -> {r['lang']}NM {r['mp_variant_nm_lang']}")
both = [r for r in rows if r['mp_singles_nm'] and r['mp_variant_nm_lang']]
diff = [r for r in both if abs(r['mp_singles_nm'] - r['mp_variant_nm_lang']) > 0.02 * r['mp_singles_nm'] + 0.02]
print('printings where singles NM price differs from same-language NM variant by >2%:', len(diff), 'of', len(both))
with open(sys.argv[4], 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(sorted(new_q, key=lambda r: -r['net_new']))
