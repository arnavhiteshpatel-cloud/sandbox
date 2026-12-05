"""Greedy basket builder over Mana Pool listings that beat CK buylist. Mana Pool US shipping (OBSERVED 2026-12-05, manapool.com/shipping-rates):
per seller package <$60: 1-14 cards $1.35 letter, 15-199 cards $6.49; >= $60 free. Buyer fee 4.2% on singles (support article 31270101309719).
Usage: basket.py an.json exclude_ids.txt tax downgrade_rate out.json"""
import json, sys, collections
a = json.load(open(sys.argv[1])); excl = set(open(sys.argv[2]).read().split()) if sys.argv[2] != '-' else set()
TAX = float(sys.argv[3]); DG = float(sys.argv[4])
OUT_PER_CARD = 0.20   # tracked bubble mailer to CK (~$6) spread over ~30 cards
def payout(x):
    b = x['ck_buy']; ex = 0.75 if x['finish'] != 'normal' else (0.80 if b < 15 else 0.85)
    return b * ((1 - DG) + DG * ex)
def ship(n, sub): return 0 if sub >= 60 else (1.35 if n < 15 else 6.49)
# candidate items: (printing key, seller, price, qty, gross per card)
items = []
for x in a:
    if x['sku'] in excl: continue
    po = payout(x)
    for l in x['good_listings']:
        cost = l['cents'] / 100 * 1.042 * (1 + TAX)
        g = po - cost - OUT_PER_CARD
        if g > 0: items.append(dict(key=x['sku'], name=x['name'], seller=l['seller'], price=l['cents'] / 100, cost=cost, qty=l['qty'], g=g, cap=x['ck_qty'], ckbuy=x['ck_buy']))
cap = {x['sku']: x['ck_qty'] for x in a}
by_seller = collections.defaultdict(list)
for it in items: by_seller[it['seller']].append(it)
chosen = []
while True:
    best = None
    for s, its in by_seller.items():
        take = []; used = collections.Counter()
        for it in sorted(its, key=lambda i: -i['g']):
            n = min(it['qty'], cap[it['key']] - used[it['key']])
            if n > 0: take.append((it, n)); used[it['key']] += n
        if not take: continue
        ncards = sum(n for _, n in take); sub = sum(it['price'] * n for it, n in take)
        net = sum(it['g'] * n for it, n in take) - ship(ncards, sub)
        if net > 0 and (best is None or net > best[0]): best = (net, s, take, ncards, sub)
    if not best: break
    net, s, take, ncards, sub = best
    chosen.append(dict(seller=s, net=round(net, 2), cards=ncards, subtotal=round(sub, 2), ship=ship(ncards, sub), lines=[(it['name'], it['key'], n, it['price'], round(it['g'], 2)) for it, n in take]))
    for it, n in take: cap[it['key']] -= n
    del by_seller[s]
tot_cards = sum(c['cards'] for c in chosen); tot_net = sum(c['net'] for c in chosen); capital = sum(sum(l[3] * l[2] for l in c['lines']) for c in chosen) * 1.042 * (1 + TAX)
print(f'sellers {len(chosen)} cards {tot_cards} net ${tot_net:.2f} net/card ${tot_net / max(tot_cards, 1):.2f} capital ${capital:.2f}')
print('cards per seller:', collections.Counter(c['cards'] for c in chosen))
json.dump(chosen, open(sys.argv[5], 'w'), indent=1)
