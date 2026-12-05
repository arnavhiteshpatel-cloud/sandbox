import json, sys, time, subprocess, hashlib, os
c = json.load(open(sys.argv[1])); out = sys.argv[2]
urls = []
for r in c:
    if r['mp_url'] not in urls: urls.append(r['mp_url'])
for i, u in enumerate(urls):
    fn = os.path.join(out, hashlib.md5(u.encode()).hexdigest() + '.html')
    if os.path.exists(fn) and os.path.getsize(fn) > 10000: continue
    subprocess.run(['curl', '-s', '-o', fn, '--max-time', '30', u])
    time.sleep(1.2)
print('done', len(urls))
