"""Arena of Empires: reproducible nation, class and loadout balance scenarios.

Real server-side battle engine, mirrored orientation, mixed team comparisons.
No image/text inference, synthetic game data only.
"""
import argparse,json,statistics,itertools,random,copy
from collections import Counter,defaultdict
from ud.content import module_scope,classes,read,ranks
from ud.rpg import foundation,finalize,local_bio,stats
from ud.gear_rules import (SLOTS,roll_gear,equipment_snapshot,enhanced_bonuses,
                           compatible_gear,conflicting_anchors,eligible_equipment,loadout_occupancy)
from ud.combat import make_battle,simulate
from ud import talents
from ud import talent_graph

def invest_talents(st):
    cfg=talents.config()
    role=classes()[st["archetype"]].get("role")
    preference={"tank":{"hp","defense","shield_power","resistance"},
                "healer":{"healing_power","hp","status_resistance"},
                "support":{"initiative","status_accuracy","hp"},
                "controller":{"status_accuracy","initiative","accuracy"},
                "debuffer":{"status_accuracy","initiative","accuracy"}}.get(role,{"attack","crit","crit_damage","accuracy"})
    used=talents.allocation(st)
    for _ in range(32):
        choices=[]
        for tree in talent_graph.trees_for(cfg,st):
            for node in tree["nodes"]:
                if talent_graph.reason(cfg,st,tree,node,used):continue
                score=sum(2 if e.get("stat") in preference else 1 for e in node["effects"])
                choices.append((score,node["id"]))
        if not choices:break
        _,id=max(choices)
        talents.spend(st,id);used=talents.allocation(st)
    talents.validate_state(st)

def invest_gear(st,seed):
    rank,level=st["rank"],st["level"]
    for j,slot in enumerate(SLOTS):
        # All ten configured positions are visited, with one snapshot only for
        # multi-slot gear. Never forge statistics or equip invalid categories.
        if slot in loadout_occupancy(st["equipment"]):continue
        for offset in range(150):
            item=roll_gear(seed*23+j*31+offset,rank,level,"normal",force_slot=slot)
            if item["rank"]>rank or item["required_level"]>level or not compatible_gear(item,st,slot):continue
            if conflicting_anchors(st["equipment"],item,slot):continue
            item["id"]=f"{seed}-{slot}"
            item["upgrade_level"]=2;item["bonuses"]=enhanced_bonuses(item["base_bonuses"],2)
            st["equipment"][slot]=equipment_snapshot(item,slot);break
    assert st["equipment"] and len(eligible_equipment(st))==len(st["equipment"])

def member(seed,cl,rank,level,nation=None,gear=False,train=False,talent=False):
    overrides={"archetype":cl,"rank":rank}
    if nation:overrides["faction_id"]=nation
    b=foundation(seed,"custom",overrides);b["level"]=level
    st=finalize(b,local_bio(b))
    if train:st["training"]={k:5 for k in st["training"]}
    if gear:invest_gear(st,seed)
    if talent:invest_talents(st)
    return {"id":str(seed),"name":f"{cl}-{seed}","state":st}

def team(seed,roles,rank=4,level=40,nation=None,**kwargs):
    return [member(seed+i*13,cl,rank,level,nation,**kwargs) for i,cl in enumerate(roles)]

def fight(a,b,seed,swap=False):
    if {u["id"] for u in a}&{u["id"] for u in b}:b=[{**u,"id":"right-"+u["id"]} for u in b]
    left,right=(b,a) if swap else (a,b)
    state=simulate(make_battle(left,right,seed,control="ai",difficulty="hard"))
    assert state["status"]=="complete" and state["round"]<=state["round_limit"]
    assert all(0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5 and u.get("revive_count",0)<=1 for u in state["units"])
    win=state["winner"];out="draw" if win=="draw" else "left" if (win=="A")!=swap else "right"
    return out,state["round"]

def audit(samples=1):
    rng=random.Random(826519);nations=list(read("species"));cls=list(classes())
    rows={};totals=defaultdict(Counter);byclass=defaultdict(Counter)
    def record(label,left,right,seed,swap):
        out,r=fight(left,right,seed,swap)
        rows.setdefault(label,[]).append((out,r))
        return out
    def add_counts(data,x,y,out):
        data[x]["wins" if out=="left" else "losses" if out=="right" else "draws"]+=1
        data[y]["wins" if out=="right" else "losses" if out=="left" else "draws"]+=1
    # Matched underlying stats isolate learned school affiliation differences.
    for index,(f1,f2) in enumerate(itertools.combinations(nations,2)):
        for n in range(samples):
            roles=rng.sample(cls,3);seed=440000+index*1000+n*43
            a=team(seed,roles,nation=f1);b=team(seed,roles,nation=f2)
            assert all(x["state"]["aptitude"]==y["state"]["aptitude"] and x["state"]["growth"]==y["state"]["growth"] and x["state"]["resistances"]==y["state"]["resistances"] for x,y in zip(a,b))
            for swap in (False,True):
                out=record("nations",a,b,944000+index*100+n,swap);add_counts(totals,f1,f2,out)
    print("Nation aggregate:",dict(totals),flush=True)
    for index,(c1,c2) in enumerate(itertools.combinations(cls,2)):
        for n in range(samples):
            group=rng.choice(nations)
            roles=rng.sample([c for c in cls if c not in (c1,c2)],2)
            # Same seed for paired companion roles and base traits. Focal
            # class talents, aptitude affinities and skills may differ.
            seed=200000+index*1000+n*43
            a=team(seed,[c1,*roles],nation=group);b=team(seed,[c2,*roles],nation=group)
            for swap in (False,True):
                out=record("classes",a,b,720000+index*100+n,swap);add_counts(byclass,c1,c2,out)
    print("Mixed class aggregate:",dict(byclass),flush=True)
    mixed=["murmillo","thraex","medicus","retiarius","tactician"]
    offense=["scissor","dimachaerus","sagittarius","bestiarius","pugilist"]
    for n in range(max(8,samples*6)):
        swap=n%2==1
        seed=300000+n*51
        a=team(seed,mixed,4,50);b=team(700000+n*51,mixed,4,50)
        record("equal_mixed",a,b,83700+n,swap)
        higher=team(600000+n*71,offense,6,50)
        record("rank4_vs_rank6",a,higher,83700+n,swap)
        geared=team(seed,mixed,4,50,gear=True,train=True)
        record("geared_rank4_vs_rank6",geared,higher,83700+n,swap)
        invested=team(seed,mixed,4,50,gear=True,train=True,talent=True)
        record("gear_talents_rank4_vs_rank6",invested,higher,83700+n,swap)
        talent_only=team(seed,mixed,4,50,talent=True)
        record("talents_vs_untrained",talent_only,a,83700+n,swap)
        small=team(100000+n*42,offense[:2],1,1)
        record("starter_vs_early",team(200000+n*59,mixed,1,1),small,987000+n,swap)
    summaries={}
    for label,values in rows.items():
        counts=Counter(x[0] for x in values)
        summaries[label]={"trials":len(values),"left_wins":counts["left"],"right_wins":counts["right"],"draws":counts["draw"],"mean_rounds":round(statistics.mean(x[1] for x in values),2)}
    result={"scenarios":summaries,"nations":dict(totals),"classes":dict(byclass),"total_trials":sum(len(x) for x in rows.values())}
    print(json.dumps(result,indent=2),flush=True)
    return result

def nation_retest(samples=1,focus=None):
    """Repeat precisely the same matched-seed pairs for the retuned schools."""
    rng=random.Random(826519);nations=list(read("species"));cls=list(classes())
    changed=set(focus) if focus else {"germanic_tribes","gauls","iberians","sarmatians"}
    totals=defaultdict(Counter);rounds=[]
    for index,(f1,f2) in enumerate(itertools.combinations(nations,2)):
        for n in range(samples):
            roles=rng.sample(cls,3);seed=440000+index*1000+n*43
            if not changed.intersection((f1,f2)):continue
            a=team(seed,roles,nation=f1);b=team(seed,roles,nation=f2)
            for swap in (False,True):
                out,r=fight(a,b,944000+index*100+n,swap);rounds.append(r)
                totals[f1]["wins" if out=="left" else "losses" if out=="right" else "draws"]+=1
                totals[f2]["wins" if out=="right" else "losses" if out=="left" else "draws"]+=1
    result={"scope":"only pairs involving the selected rebalanced schools","trials":len(rounds),"mean_rounds":round(statistics.mean(rounds),2),"nations":dict(totals),"changed":sorted(changed)}
    print(json.dumps(result,indent=2),flush=True);return result

def class_retest(samples=1):
    """Repeat the class-pairs containing the six retuned roles."""
    rng=random.Random(826519);nations=list(read("species"));cls=list(classes())
    changed={"murmillo","provocator","retiarius","tactician","bestiarius","dimachaerus"}
    for index,_ in enumerate(itertools.combinations(nations,2)):
        for n in range(samples):rng.sample(cls,3) # identical RNG sequence as full audit
    totals=defaultdict(Counter);rounds=[]
    for index,(c1,c2) in enumerate(itertools.combinations(cls,2)):
        for n in range(samples):
            group=rng.choice(nations);roles=rng.sample([c for c in cls if c not in (c1,c2)],2)
            if not changed.intersection((c1,c2)):continue
            seed=200000+index*1000+n*43
            a=team(seed,[c1,*roles],nation=group);b=team(seed,[c2,*roles],nation=group)
            for swap in (False,True):
                out,r=fight(a,b,720000+index*100+n,swap);rounds.append(r)
                totals[c1]["wins" if out=="left" else "losses" if out=="right" else "draws"]+=1
                totals[c2]["wins" if out=="right" else "losses" if out=="left" else "draws"]+=1
    result={"scope":"only pairs involving six adjusted class roles","trials":len(rounds),"mean_rounds":round(statistics.mean(rounds),2),"classes":dict(totals),"changed":sorted(changed)}
    print(json.dumps(result,indent=2),flush=True);return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--samples",type=int,default=1)
    p.add_argument("--output")
    p.add_argument("--nation-retest",action="store_true")
    p.add_argument("--nation-focus",nargs="+",help="nation IDs whose pairs should be retested")
    p.add_argument("--class-retest",action="store_true")
    args=p.parse_args()
    with module_scope("arena-of-empires"):
        result=(nation_retest(args.samples,args.nation_focus) if args.nation_retest else class_retest(args.samples) if args.class_retest else audit(args.samples))
    if args.output:open(args.output,"w").write(json.dumps(result,indent=2)+"\n")
