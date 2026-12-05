import requests, re, sys, json, concurrent.futures as cf, hashlib, os
from bs4 import BeautifulSoup
H={'User-Agent':'Mozilla/5.0 (research; public info only)'}
OUT=sys.argv[2]
PAT=re.compile(r'(fico|credit score|time in business|years? in business|\bTIB\b|app(lication)?[- ]only|start[- ]?ups?|commission|points?\b|\$\s?\d[\d,\.]*\s?(k|m|mm|million)?|\d+\s?(hours?|days?)|states?\b|nationwide|broker|minimum|maximum|up to)',re.I)
def go(u):
    try:
        r=requests.get(u,headers=H,timeout=25,verify='/root/.ccr/ca-bundle.crt')
        s=BeautifulSoup(r.text,'html.parser')
        for t in s(['script','style','noscript','svg']): t.decompose()
        txt=re.sub(r'\s+',' ',s.get_text(' ',strip=True))
        fn=os.path.join(OUT,hashlib.md5(u.encode()).hexdigest()[:10]+'.txt')
        open(fn,'w').write(u+'\n'+r.url+'\n'+str(r.status_code)+'\n'+txt)
        return u,r.status_code,r.url,len(txt),fn
    except Exception as e:
        return u,'ERR',str(e)[:80],0,None
urls=[l.strip() for l in open(sys.argv[1]) if l.strip()]
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(go,urls): print(json.dumps(res))
