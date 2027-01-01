"""Run against a scratch clone of the benchmark SQLite DB, never live data.
Creates only the two new test indexes and verifies the returned IDs."""
import argparse,sqlite3,time,statistics,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('scratch_db',type=Path);p.add_argument('--profile',default='fluidbench-10000');args=p.parse_args()
db=sqlite3.connect(args.scratch_db)
assert db.execute("select 1 from accounts where username=?",(args.profile,)).fetchone(),"Use a synthetic benchmark DB"
owner=db.execute("select id from accounts where username=?",(args.profile,)).fetchone()[0]
cases={'roster_recent':('select id,name from characters where owner=? and enemy=0 and deleted=0 and archived=0 order by created desc,id asc limit 48',(owner,)),
       'inventory_recent':("select id,name from entries where owner=? and kind='gear' order by created desc,id asc limit 48",(owner,))}
def measure():
    out={}
    for k,(sql,params) in cases.items():
        plan=[r[3] for r in db.execute('EXPLAIN QUERY PLAN '+sql,params)]
        db.execute(sql,params).fetchall();elapsed=[]
        for _ in range(10):
            t=time.perf_counter();res=db.execute(sql,params).fetchall();elapsed.append((time.perf_counter()-t)*1000)
        out[k]={'plan':plan,'median_ms':round(statistics.median(elapsed),4),'rows':len(res),'ids':[r[0] for r in res]}
    return out
# Explicitly refuse a DB already migrated to the test indexes.
assert not db.execute("select 1 from sqlite_master where type='index' and name in ('ix_char_owner_status_recent','ix_entry_owner_kind_recent')").fetchone()
before=measure()
db.execute("create index ix_char_owner_status_recent on characters(owner,enemy,deleted,archived,created DESC,id ASC)")
db.execute("create index ix_entry_owner_kind_recent on entries(owner,kind,created DESC,id ASC)")
db.commit();after=measure()
for k in cases:
    assert before[k]['ids']==after[k]['ids']
    del before[k]['ids'];del after[k]['ids']
print(json.dumps({'before':before,'after':after},indent=2))
