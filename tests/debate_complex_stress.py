"""Actual debate scenarios, distinct from the 10k ordinary paired audit."""
from __future__ import annotations
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import combat,debate
from ud.content import module_scope,abilities,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,slots,ability_available
from ud.world_rules import scene_condition
import balance_wild as opt
SEED=1142703
SUPPORT=("skeptic","teacher","mentor","mediator","dialectician","scholar","historian","ethicist","contemplative")
OFFENSE=("logician","rhetorician","mathematician","geometer","metaphysician","orator","free_thinker","analogy_master")
def character(seed,cl,rank=4,level=50,faction=None):
    s=foundation(seed,"custom",{"rank":rank,"archetype":cl,**({"faction_id":faction} if faction else {})});s["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(s,local_bio(s))
    legal=[a for a in abilities().values() if a.get("category")!="passive" and ability_available(s,a,False)]
    rng=random.Random(seed);rng.shuffle(legal)
    selected=legal[:slots(s)[0]]
    if selected:
        s["loadout"]=[a["id"] for a in selected]
        for a in selected:s["abilities"][a["id"]]=1
    assert s["loadout"]
    return {"id":str(seed),"name":s["identity"]["first_name"],"state":s}
def stable(s):return json.dumps({k:v for k,v in s.items() if k not in ("started_at","duration")},sort_keys=True,default=str)
def inv(s,counts,finished=False):
    q=s["debate"];cfg=q["config"];assert 0<=q["shared"]<=cfg["shared_max"]
    for id in ("A","B"):
        r=q["sides"][id];assert 0<=r["audience"]<=cfg["audience_max"] and len(r["history"])==r["completed"]<=8 and 0<=r["identified"]<=8 and 0<=r["corrected"]<=8 and 0<=q["contributions"][id]<=cfg["shared_max"]
        for p in r["history"]:
            assert not p.get("flaw") and [z["stage"] for z in p["parts"]]==[z["id"] for z in debate.definition(s,p)["stages"]]
        if (p:=r["chain"]):assert [z["stage"] for z in p["parts"]]==[z["id"] for z in debate.definition(s,p)["stages"]][:p["stage"]]
    for u in s["units"]:assert 0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5 and all(0<=p["current"]<=p["max"]<=20 for p in u["resources"].values())
    if finished:assert s["status"]=="complete" and s["round"]<=s["round_limit"] and q["resolution"] in ("shared_understanding","concession","unresolved")
def finish(s,counts,replay=False):
    if replay:
        for i in range(3):
            if s["status"]=="active":combat.ai(s)
        p=json.loads(json.dumps(s));combat.simulate(p)
    n=0
    while s["status"]=="active" and n<1500:
        combat.ai(s);inv(s,counts);n+=1
    inv(s,counts,True)
    if replay:assert stable(s)==stable(p);counts["replays"]+=1
    counts["actions"]+=sum(sum(u["record"]["uses"].values()) for u in s["units"]);counts["rounds"]+=s["round"]
    counts["chains"]+=sum(r["completed"] for r in s["debate"]["sides"].values())
    counts["identified"]+=sum(r["identified"] for r in s["debate"]["sides"].values())
    counts["corrections"]+=sum(r["corrected"] for r in s["debate"]["sides"].values())
def goal(k,n):return {"id":"stress_goal","name":k,"kind":k,"target":n}
def run(n,output):
    started=time.monotonic();rec=get_module("the-grand-debate");assert rec and rec["valid"],rec and rec.get("errors");data=rec["data"]
    rng=random.Random(SEED);counts=collections.Counter();results=collections.Counter()
    with module_scope("the-grand-debate",data):
        pool={k:[character(rng.randrange(1,2**30),cl) for cl in clset] for k,clset in (("support",SUPPORT),("offense",OFFENSE))}
        print("Actual legal profiles",sum(map(len,pool.values())),flush=True);combat.ranked_actions=opt.cached_ranked
        topics=[x["id"] for x in data["combat_rules"]["debate"]["topics"]]
        for i in range(n):
            left=rng.sample(pool["support"],3);right=rng.sample(pool["offense"],3);seed=rng.randrange(1,2**30)
            for direction,(a,b) in enumerate(((left,right),(right,left))):
                s=combat.make_battle(a,b,seed,control="auto",max_rounds=35,debate_setup={"topic":topics[i%len(topics)],"format":"public"})
                finish(s,counts,replay=i%10==0 and direction==0);counts["paired_fights"]+=1
                results["paired_"+("draw" if s["winner"]=="draw" else "support" if (s["winner"]=="A")== (direction==0) else "offense")]+=1
            if (i+1)%10==0:print("paired",i+1,dict(results),flush=True)
        for i in range(n):
            left=rng.sample(pool["support"],3);right=rng.sample(pool["offense"],3)
            g=goal("shared_understanding",12)
            s=combat.make_battle(left,right,rng.randrange(1,2**30),control="auto",max_rounds=25,
              debate_setup={"topic":topics[i%len(topics)],"format":"symposium","cooperative":True},operation_setup={"objectives":[g],"allow_defeat":False})
            finish(s,counts,replay=i%10==0);counts["cooperative"]+=1
            results["cooperative_"+s["debate"]["resolution"]]+=1
            if s["winner"]=="A":assert all(s["debate"]["contributions"].values()) and s["debate"]["resolution"]=="shared_understanding"
        print(dict(counts),dict(results),flush=True)
    Path(output).write_text(json.dumps({**counts,"results":dict(results),"seconds":round(time.monotonic()-started,2)},indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--count",type=int,default=25);p.add_argument("--output",default="docs/debate-complex-stress.json");a=p.parse_args();run(a.count,a.output)
