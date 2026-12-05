import ijson, lzma, sys, collections
c=collections.Counter(); n=0
with lzma.open(sys.argv[1],'rb') as f:
    for uuid,v in ijson.kvitems(f,'data',use_float=True):
        for medium,provs in v.items():
            for p,d in provs.items():
                for kind in ('buylist','retail'):
                    if d.get(kind): c[(medium,p,kind)]+=1
        n+=1
        if n>=60000: break
for k,v in sorted(c.items()): print(k,v)
