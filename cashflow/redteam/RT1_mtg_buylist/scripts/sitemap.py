import requests,re,sys,concurrent.futures as cf
H={'User-Agent':'Mozilla/5.0 (research; public info only)'}
def get(u):
    try:
        r=requests.get(u,headers=H,timeout=20,verify='/root/.ccr/ca-bundle.crt'); return r.status_code,r.text
    except Exception as e: return 'ERR',''
def go(d):
    found=set(); 
    for sm in [f'https://{d}/sitemap.xml',f'https://{d}/sitemap_index.xml',f'https://{d}/page-sitemap.xml',f'https://{d}/wp-sitemap.xml']:
        s,t=get(sm)
        if s!=200: continue
        locs=re.findall(r'<loc>\s*([^<\s]+)\s*</loc>',t)
        subs=[l for l in locs if l.endswith('.xml')]
        for l in locs:
            if re.search(r'broker|originator|referral|partner|iso\b|funder',l,re.I): found.add(l)
        for sub in subs[:8]:
            s2,t2=get(sub)
            for l in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>',t2):
                if re.search(r'broker|originator|referral|partner',l,re.I): found.add(l)
        if found: break
    return d,sorted(found)[:12]
ds=[l.strip() for l in open(sys.argv[1]) if l.strip()]
with cf.ThreadPoolExecutor(10) as ex:
    for d,f in ex.map(go,ds): print(d,f)
