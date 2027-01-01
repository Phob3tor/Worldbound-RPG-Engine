"""Reproducible large owner-local list benchmark, direct actual endpoint functions."""
import json,os,statistics,time,tracemalloc
from sqlalchemy import create_engine,event,insert
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Character,Entry,uid
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear
from ud.roster import roster
from ud.gear import list_gear
N=int(os.environ.get("FLUID_CHARS","2500"));G=int(os.environ.get("FLUID_ITEMS","12000"))
engine=create_engine('sqlite://')
Base.metadata.create_all(engine)
S=sessionmaker(engine,expire_on_commit=False)
with module_scope('underworld-dynasty'), S() as db:
    owner,other=uid(),uid()
    db.execute(insert(Account),[dict(id=x,username=x,password="unused",display=x,settings={},training=100) for x in (owner,other)])
    bases=[foundation(i) for i in range(24)]
    states=[finalize(b,local_bio(b)) for b in bases]
    ids=[uid() for _ in range(N)]
    db.execute(insert(Character),[dict(id=x,owner=owner,name=f"Hero {i:05d}",rank=states[i%24]["rank"],level=states[i%24]["level"],archetype=states[i%24]["archetype"],state=states[i%24],created=i+1) for i,x in enumerate(ids)])
    pool=[roll_gear(i,i%6+1,i%40+1) for i in range(128)]
    rows=[]
    for i in range(G):
        g=dict(pool[i%128]);g.update(id=uid(),description="Synthetic item "+("sample prose "*50),generation={"status":"queued" if i%27==0 else "complete"},equipped_to=ids[i%N] if i%5==0 else None)
        rows.append(dict(id=g["id"],owner=owner,kind="gear",name=g["name"],data=g,created=i+1))
    db.execute(insert(Entry),rows);db.commit();del rows
    a=db.get(Account,owner)
    calls=[];event.listen(engine,"before_cursor_execute",lambda *x:calls.append(x[2]))
    out={}
    for name,fn in {
        "gear_recent":lambda:list_gear(db=db,a=a,page=1,limit=48),
        "gear_filtered":lambda:list_gear(db=db,a=a,page=4,limit=48,rarity=3,equipped="no",sort="rarity"),
        "roster_recent":lambda:roster(db=db,a=a,page=1,limit=48,standing_min=0),
        "roster_power":lambda:roster(db=db,a=a,page=1,limit=48,sort="power",standing_min=0),
    }.items():
        times=[];qs=[];peak=[]
        for i in range(3):
            calls.clear();tracemalloc.start();t=time.perf_counter();r=fn();times.append(round((time.perf_counter()-t)*1000,1));peak.append(tracemalloc.get_traced_memory()[1]);tracemalloc.stop();qs.append(len(calls))
        out[name]={"median_ms":statistics.median(times),"max_peak_mib":round(max(peak)/1048576,2),"queries":qs,"payload_bytes":len(json.dumps(r)),"total":r["total"]}
    print(json.dumps({"characters":N,"items":G,"results":out},indent=2))
