"""Reproducible, bounded mixed-team balance audit of Arcane Realms.

Actual seeded engine battles, same random stream for matched classes/peoples.
Each pair runs in both orientations. Deliberately sparse samples: this is a
sanity check identifying gross outliers rather than a competitive meta claim.
"""
import argparse,copy,itertools,json,random,statistics
from collections import Counter,defaultdict
from ud.content import module_scope,classes,read
from ud.rpg import foundation,finalize,local_bio
from ud.combat import make_battle,simulate
from ud.names import name_text
from balance_arena import invest_gear,invest_talents

def create(seed,cls,people,rank=4,level=40,gear=False,train=False,talent=False):
    b=foundation(seed,"custom",{"archetype":cls,"faction_id":people,"rank":rank});b["level"]=level
    st=finalize(b,local_bio(b))
    if train:st["training"]={k:5 for k in st["training"]}
    if gear:invest_gear(st,seed)
    if talent:invest_talents(st)
    return dict(id=str(seed)+people+cls,name=name_text(st["identity"]),state=st)

def fight(a,b,seed,swap=False):
    left,right=(b,a) if swap else (a,b)
    st=simulate(make_battle(left,right,seed,control="ai",difficulty="hard"))
    assert st["status"]=="complete",st["round"]
    assert st["round"]<=st["round_limit"]
    for u in st["units"]:
        assert 0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5
        assert u.get("revive_count",0)<=1
        assert all(0<=p["current"]<=p["max"] for p in u.get("resources",{}).values())
    winner=st["winner"]
    return ("draw" if winner=="draw" else "left" if (winner=="A")!=swap else "right"),st["round"]

def audit(full=False,seed=72651,retest=False,final_retest=False):
    rng=random.Random(seed)
    P=read("species"); peoples=list(P); roles=list(classes())
    nations=defaultdict(Counter); classes_result=defaultdict(Counter); progression=defaultdict(Counter)
    rounds=[]; records=[]
    def record(label,left,right,seed,swap):
        winner,rnd=fight(left,right,seed,swap);rounds.append(rnd)
        records.append(dict(kind=label,winner=winner,round=rnd,seed=seed,swap=swap))
        return winner
    def add(tbl,x,y,res):
        tbl[x]["wins" if res=="left" else "losses" if res=="right" else "draws"]+=1
        tbl[y]["wins" if res=="right" else "losses" if res=="left" else "draws"]+=1
    # Matched ability/class pools and base attributes; compare peoples where
    # both share at least three professions. Unlike Arena, ancestry resistance
    # and population-specific signature skills intentionally remain different.
    groups=list(itertools.combinations(peoples,2)) if full else [(p,peoples[(i+j)%len(peoples)]) for i,p in enumerate(peoples) for j in (1,5)]
    for i,(p,q) in enumerate(groups):
        common=sorted(set(P[p]["allowed_classes"])&set(P[q]["allowed_classes"]))
        cs=rng.sample(common,3)
        base=700000+i*37
        if retest and not ({'humans','goblins','elementals'} if final_retest else {'humans','goblins','elementals','wood_elves','trolls','fae'}).intersection((p,q)):continue
        left=[create(base+13*j,c,p) for j,c in enumerate(cs)]
        right=[create(base+13*j,c,q) for j,c in enumerate(cs)]
        for swap in (False,True):
            res=record("people",left,right,883000+i,swap);add(nations,p,q,res)
    print("People:",json.dumps(nations),flush=True)
    # Focal class changes; companions and source seeds match. Pick random
    # compatible common ancestry and 2 legal companions. Every class
    # participates even in quick ring schedule.
    pairs=list(itertools.combinations(roles,2)) if full else [(p,roles[(i+j)%len(roles)]) for i,p in enumerate(roles) for j in (1,7)]
    for i,(p,q) in enumerate(pairs):
        allowed=[n for n in peoples if {p,q}<=set(P[n]["allowed_classes"])]
        people=rng.choice(allowed)
        companions=rng.sample(sorted(set(P[people]["allowed_classes"])-{p,q}),2)
        base=650000+i*43
        if retest and not ({'necromancer','summoner','druid','bard','spellblade'} if final_retest else {'warrior','necromancer','summoner','druid','bard','death_knight','spellblade'}).intersection((p,q)):continue
        a=[create(base+11*j,c,people) for j,c in enumerate([p,*companions])]
        b=[create(base+11*j,c,people) for j,c in enumerate([q,*companions])]
        for swap in (False,True):
            res=record("class",a,b,942000+i,swap);add(classes_result,p,q,res)
    print("Classes:",json.dumps(classes_result),flush=True)
    mixed=['warrior','ranger','priest','mage','summoner']
    def mixed_team(base,rank,level,**kw):
        return [create(base+i*17,c,"humans",rank,level,**kw) for i,c in enumerate(mixed)]
    for j in range(0 if retest else 4):
        base=181000+j*32
        a=mixed_team(base,4,50); b=mixed_team(base+100000,4,50)
        progression["equal"][record("equal",a,b,10+j,j%2==1)]+=1
        b=mixed_team(base+100000,6,50)
        progression["rank_gap"][record("rank_gap",a,b,20+j,j%2==1)]+=1
        a=mixed_team(base,4,50,gear=True,train=True)
        progression["gear_training_rank_gap"][record("gear_training_rank_gap",a,b,30+j,j%2==1)]+=1
        a=mixed_team(base,4,50,gear=True,train=True,talent=True)
        progression["talents_gear_rank_gap"][record("talents_gear_rank_gap",a,b,40+j,j%2==1)]+=1
        progression["starter"][record("starter",mixed_team(base,1,1),mixed_team(base+100000,1,1)[:2],50+j,j%2==1)]+=1
    print("Progression:",json.dumps(progression),flush=True)
    return dict(trials=len(rounds),min_rounds=min(rounds),max_rounds=max(rounds),mean_rounds=round(statistics.mean(rounds),2),peoples=nations,classes=classes_result,progression=progression,records=records,full=full,seed=seed,retest=retest,final_retest=final_retest)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--full",action="store_true");p.add_argument("--retest",action="store_true");p.add_argument("--final-retest",action="store_true");p.add_argument("--output",default="docs/arcane-balance-results.json");p.add_argument("--seed",type=int,default=72651);args=p.parse_args()
    from ud.module_registry import get_module
    rec=get_module("arcane-realms");assert rec and rec["valid"], rec.get("errors") if rec else "missing module"
    with module_scope("arcane-realms",copy.deepcopy(rec["data"])):
        result=audit(args.full,args.seed,args.retest or args.final_retest,args.final_retest)
    with open(args.output,"w") as f:json.dump(result,f,indent=2);f.write("\n")
    print("Complete",result["trials"],result["mean_rounds"],flush=True)
