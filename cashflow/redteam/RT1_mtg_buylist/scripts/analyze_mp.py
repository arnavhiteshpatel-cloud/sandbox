"""For each candidate, parse its Mana Pool page listings; find EN NM listings of the right finish; compute copies buyable with positive margin and seller IDs."""
import json, re, sys, hashlib, os, collections
c = json.load(open(sys.argv[1])); pages = sys.argv[2]; TAX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.07
pat = re.compile(r'\{inventoryId:"[^"]+",sellerId:"([^"]+)",quantityAvailable:(\d+),priceCents:(\d+),shippingOptions:\[.*?\],country:"(\w*)",product:\{id:"[^"]+",type:"mtg_single",cardId:"([^"]+)",languageId:"(\w+)",conditionId:"(\w+)",finishId:"(\w+)"')
FIN = {'normal': 'NF', 'foil': 'FO', 'etched': 'EF'}
def payout(r):
    b = r['ck_buy']; ex = 0.75 if r['finish'] != 'normal' else (0.80 if b < 15 else 0.85)
    return b * (0.8 + 0.2 * ex)
out = []
for r in c:
    fn = os.path.join(pages, hashlib.md5(r['mp_url'].encode()).hexdigest() + '.html')
    if not os.path.exists(fn): continue
    s = open(fn).read()
    L = [dict(seller=m[0], qty=int(m[1]), cents=int(m[2]), lang=m[5], cond=m[6], fin=m[7]) for m in pat.findall(s)]
    cards = set(m[4] for m in pat.findall(s))
    f = FIN[r['finish']]
    nm_en = sorted([l for l in L if l['fin'] == f and l['cond'] == 'NM' and l['lang'] == 'EN'], key=lambda l: l['cents'])
    nm_any = sorted([l for l in L if l['fin'] == f and l['cond'] == 'NM'], key=lambda l: l['cents'])
    po = payout(r)
    good = []  # listings where per-card gross margin (before inbound shipping) > 0
    for l in nm_en:
        g = po - l['cents'] / 100 * 1.042 * (1 + TAX) - 0.20
        if g > 0: good.append(dict(l, gross=round(g, 2)))
    copies = sum(min(l['qty'], 99) for l in good)
    out.append(dict(r, n_listings=len(L), n_cardids=len(cards), lowest_nm_en=(nm_en[0]['cents'] / 100 if nm_en else None),
                    lowest_nm_any=(nm_any[0]['cents'] / 100 if nm_any else None), lowest_nm_lang=(nm_any[0]['lang'] if nm_any else None),
                    n_nm_en=len(nm_en), good_listings=good, good_copies=copies, good_sellers=len(set(g['seller'] for g in good)),
                    payout=round(po, 2)))
json.dump(out, open(sys.argv[4], 'w'))
print('analyzed', len(out))
