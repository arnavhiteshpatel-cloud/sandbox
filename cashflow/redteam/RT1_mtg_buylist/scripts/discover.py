import requests, re, sys, json, concurrent.futures as cf
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
H={'User-Agent':'Mozilla/5.0 (research bot; public info only)'}
KW=re.compile(r'broker|originator|referral|partner|iso\b|resellers?|vendor|dealer',re.I)
def go(u):
    try:
        r=requests.get(u,headers=H,timeout=25,verify='/root/.ccr/ca-bundle.crt')
        s=BeautifulSoup(r.text,'html.parser')
        links=set()
        for a in s.find_all('a',href=True):
            t=(a.get_text(' ',strip=True)+' '+a['href'])
            if KW.search(t):
                full=urljoin(r.url,a['href'])
                if urlparse(full).netloc.split('.')[-2:]==urlparse(r.url).netloc.split('.')[-2:]:
                    links.add(full)
        return u,r.status_code,r.url,sorted(links)[:25]
    except Exception as e:
        return u,'ERR',str(e)[:100],[]
urls=[l.strip() for l in open(sys.argv[1]) if l.strip()]
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(go,urls):
        print(json.dumps(res))
