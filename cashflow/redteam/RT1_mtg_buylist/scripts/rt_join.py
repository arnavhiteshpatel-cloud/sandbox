"""RT1 re-join: CK buylist vs Mana Pool lowest NM ask, finish-aware (normal/foil/etched), with matching-risk flags."""
import json, sys, csv, statistics, re, collections
ck = json.load(open(sys.argv[1]))['data']; mp = json.load(open(sys.argv[2]))['data']
mpi = collections.defaultdict(list)
for m in mp:
    for sid in set([m.get('scryfall_id')] + (m.get('scryfall_ids') or [])):
        if sid: mpi[sid].append(m)
cksid = collections.Counter((c.get('scryfall_id'), c['is_foil']) for c in ck if c.get('scryfall_id'))
SPECIAL = re.compile(r'serial|raised|galaxy|surge|textured|confetti|etched|step-and-compleat|oil slick|halo|gilded|double rainbow|ripple|fracture|mana foil|neon|rainbow', re.I)
rows = []
for c in ck:
    sid = c.get('scryfall_id'); ms = mpi.get(sid)
    if not ms or c.get('qty_buying', 0) <= 0: continue
    b = float(c['price_buy'] or 0)
    if b <= 0 or b >= 100: continue
    foil = c['is_foil'] == 'true'; var = c.get('variation') or ''
    etched = 'etched' in var.lower()
    fin = 'etched' if etched else ('foil' if foil else 'normal')
    key = {'normal': 'price_cents_nm', 'foil': 'price_cents_nm_foil', 'etched': 'price_cents_nm_etched'}[fin]
    m = ms[0]
    nm = m.get(key)
    if not nm: continue
    p = nm / 100
    flags = []
    if len(ms) > 1: flags.append('MP_MULTI')
    if len(m.get('scryfall_ids') or []) > 1: flags.append('MP_SIDLIST')
    if cksid[(sid, c['is_foil'])] > 1: flags.append('CK_SID_SHARED')
    if SPECIAL.search(var) or SPECIAL.search(c['name']): flags.append('SPECIAL_FINISH')
    if re.search(r'JPN|Japanese|Phyrexian|PH ', var + ' ' + c['edition']): flags.append('LANG')
    if 'List' in c['edition']: flags.append('THE_LIST')
    # set/number consistency: CK sku like 'C20-123' or 'FBLC-0096'
    sku = c.get('sku', '')
    mm = re.match(r'F?([A-Z0-9]+)-0*(\w+)$', sku)
    if mm and m.get('number') and mm.group(2).lstrip('0') != str(m['number']).lstrip('0'): flags.append('NUM_MISMATCH')
    if foil and not m.get('price_cents_foil') and not m.get('price_cents_etched'): flags.append('MP_NOFOIL')
    rows.append(dict(name=c['name'], edition=c['edition'], variation=var, sku=sku, finish=fin, ck_buy=b, ck_qty=c['qty_buying'],
                     ck_retail=float(c['price_retail'] or 0), mp_nm=p, mp_any=(m.get({'normal':'price_cents','foil':'price_cents_foil','etched':'price_cents_etched'}[fin]) or 0)/100,
                     mp_qty=m.get('available_quantity'), mp_set=m.get('set_code'), mp_num=m.get('number'), ratio=round(b / p, 3),
                     flags='|'.join(flags), mp_url=m.get('url'), ck_url='https://www.cardkingdom.com/' + c['url']))
print('matched', len(rows))
json.dump(rows, open(sys.argv[3], 'w'))
