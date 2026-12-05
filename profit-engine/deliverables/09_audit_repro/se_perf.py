import sys, time, json, os, tempfile
sys.path.insert(0, '/home/user/sandbox/profit-engine/software/signal_engine')
from signalengine.db import connect
from signalengine.resolve import resolve
from signalengine.scoring import score_all
scoring=json.load(open('/home/user/sandbox/profit-engine/software/signal_engine/config/scoring.json'))
con=connect(''+sys.argv[1]+'')
t=time.time(); score_all(con,scoring); print("score_all on live copy (3.7k entities): %.2fs"%(time.time()-t))
p=os.path.join(tempfile.mkdtemp(),'big.db'); con=connect(p)
con.executemany("INSERT INTO entities(norm_name,display_name,state,city,zip,first_seen,last_seen,ids_json) VALUES (?,?,?,?,?,?,?,?)",
  [(f"CARRIER {i}",f"Carrier {i}","IL","X","60601","t","t",json.dumps({"usdot":str(i)})) for i in range(100000)])
con.commit()
t=time.time()
for i in range(200): resolve(con,f"New Co {i}",state="IL",zip_code="60601",ids={"usdot":str(10**7+i)})
print("200 resolve() calls with 100k entities: %.2fs (%.1f ms each)"%(time.time()-t,(time.time()-t)/200*1000))
print(con.execute("EXPLAIN QUERY PLAN SELECT id FROM entities WHERE json_extract(ids_json, '$.usdot') = '1'").fetchall())
