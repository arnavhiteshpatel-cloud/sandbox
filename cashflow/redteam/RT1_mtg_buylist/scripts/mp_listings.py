import re, sys, collections
s = open(sys.argv[1]).read()
pat = re.compile(r'\{inventoryId:"[^"]+",sellerId:"([^"]+)",quantityAvailable:(\d+),priceCents:(\d+),shippingOptions:\[.*?\],country:"(\w*)",product:\{id:"[^"]+",type:"mtg_single",cardId:"([^"]+)",languageId:"(\w+)",conditionId:"(\w+)",finishId:"(\w+)"')
L = [dict(seller=m[0], qty=int(m[1]), cents=int(m[2]), country=m[3], card=m[4], lang=m[5], cond=m[6], fin=m[7]) for m in pat.findall(s)]
print('listings parsed', len(L), 'cardIds', collections.Counter(l['card'] for l in L))
for fin in sorted(set(l['fin'] for l in L)):
    for lang in sorted(set(l['lang'] for l in L)):
        nm = sorted(l['cents'] for l in L if l['fin']==fin and l['lang']==lang and l['cond']=='NM')
        if nm: print(fin, lang, 'NM n=%d lowest=%s first5=%s' % (len(nm), nm[0], nm[:5]))
