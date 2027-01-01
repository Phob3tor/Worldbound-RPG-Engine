"""One thousand deterministic actual journey-engine runs; no LLM judges.
Separate from HTTP persistence tests; no credits or artifacts awarded here."""
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import expedition_journeys as j
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ranks
SEED=1162027
WORLD="great_expedition"
def run(n,output):
    started=time.monotonic();rec=get_module(WORLD);assert rec and rec["valid"],rec and rec.get("errors");data=rec["data"]
    rng=random.Random(SEED);c=data["expedition_journeys"];counts=collections.Counter();region_stats=collections.defaultdict(collections.Counter);events=collections.Counter();choices=collections.Counter()
    with module_scope(WORLD,data):
        pool=[]
        for rank,lv in ((2,18),(5,75)):
            for cl in data["classes"]:
                seed=rng.randrange(1,2**30);s=foundation(seed,"custom",{"rank":rank,"archetype":cl["id"]});s["level"]=min(lv,ranks()[rank]["max_level"]);s=finalize(s,local_bio(s))
                pool.append(j.profile_snapshot({"id":str(seed),"name":s["identity"]["first_name"],"state":s}))
        print("Actual legal profiles",len(pool),flush=True)
        for i in range(n):
            reg=c["regions"][i%len(c["regions"])];party=rng.sample(pool,1+i%5);seed=rng.randrange(1,2**30)
            # Controlled vehicle snapshots exercise transport arithmetic;
            # actual vehicle persistence and lock checks are HTTP tests.
            v=None
            if i%4==0:v={"id":"probe", "name":"Test vehicle", "type":"expedition_automobile","capacity":8,"efficiency":2,"reliability":90,"compatible":i%8==0}
            prep=j.recommendation(c,reg,party,v)
            # Some deliberately imperfect preparation. Every template
            # retains an always-available alternative.
            if i%11==0:prep={k:0 for k in prep};counts["empty_preparation"]+=1
            elif i%3==0:prep={k:rng.randrange(v+1) for k,v in prep.items()}
            s=j.initial(c,reg,party,prep,seed,v);t=json.loads(json.dumps(s)) if i%10==0 else None
            for step in range(len(c["stages"])):
                e=j.event(s);events[e["id"]]+=1
                assert len([a for a in j.available(s) if a.get("safe")])==1
                j.auto_step(s)
                h=s["history"][-1];choices[h["choice"]]+=1;counts["choices"]+=1
                counts["safe_choices"]+=h["choice"]=="careful";counts["puzzle_choices"]+=bool(e.get("puzzle"))
                counts["discovery_events"]+=bool(h["discovery"])
                assert all(0<=v<=s["resource_max"][k] for k,v in s["supplies"].items()) and sum(s["supplies"].values())<=s["capacity"]
                assert 0<=s["fatigue"]<=12 and 0<=s["progress"]<=36 and 0<=s["insight"]<=27
                assert s["revision"]==step+1 and s["stage"]==step+1
                counts["max_fatigue"]=max(counts["max_fatigue"],s["fatigue"]);counts["max_progress"]=max(counts["max_progress"],s["progress"])
            assert s["status"] in ("complete","failed") and not j.available(s)
            if t:
                for h in s["history"]:j.resolve(t,h["choice"])
                assert t==s;counts["exact_serialized_replays"]+=1
            counts["terminal"]+=1;counts[s["status"]]+=1;region_stats[reg["id"]][s["status"]]+=1
            if i%100==99:print(i+1,dict(counts),flush=True)
    report={**counts,"profiles":len(pool),"distinct_events":len(events),"event_counts":dict(events),"choice_counts":dict(choices),"regions":{k:dict(v) for k,v in region_stats.items()},"seed":SEED,"seconds":round(time.monotonic()-started,2)}
    Path(output).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print({k:v for k,v in report.items() if k not in ("event_counts","choice_counts","regions")},flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--count",type=int,default=1000);p.add_argument("--output",default="docs/great-expedition-journey-simulations.json");a=p.parse_args();run(a.count,a.output)
