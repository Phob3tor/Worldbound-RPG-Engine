"""Deterministic quick-to-full Modern Horror balance sample using actual combat.

Pair the same seed across both sides (negates team ordering) and report draws
separately. Equal faction comparisons use classes compatible with both groups.
Class tests use a mixed team; pure healer-vs-DPS is not a fairness criterion.
"""
import argparse, json, statistics, itertools, random
from collections import Counter, defaultdict
from ud.content import module_scope, classes, read, ranks
from ud.rpg import foundation, finalize, local_bio, stats
from ud.gear_rules import SLOTS, roll_gear, equipment_snapshot, enhanced_bonuses, compatible_gear
from ud.combat import make_battle, simulate

def member(seed,cl,rank,level,faction=None,invest=False):
    overrides={"archetype":cl,"rank":rank}
    if faction:overrides["faction_id"]=faction
    b=foundation(seed,"custom",overrides);b["level"]=level
    st=finalize(b,local_bio(b))
    if invest:
        st["training"]={k:5 for k in st["training"]}
        for j,slot in enumerate(SLOTS):
            for i in range(120):
                gear=roll_gear(seed*23+j*31+i,rank,level,"normal",force_slot=slot)
                if gear["rank"]<=rank and gear["required_level"]<=level and compatible_gear(gear,st):
                    gear["id"]=f"{seed}-{slot}"
                    gear["upgrade_level"]=2;gear["bonuses"]=enhanced_bonuses(gear["base_bonuses"],2)
                    st["equipment"][slot]=equipment_snapshot(gear)
                    break
    return {"id":str(seed),"name":f"{cl}-{seed}","state":st}

def team(seed,roles,rank=4,level=40,faction=None,invest=False):
    return [member(seed+i*13,cl,rank,level,faction,invest) for i,cl in enumerate(roles)]

def fight(a,b,seed,swap=False):
    left,right=(b,a) if swap else (a,b)
    state=simulate(make_battle(left,right,seed,control="ai",difficulty="hard"))
    assert state["status"]=="complete" and state["round"]<=state["round_limit"]
    assert all(0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5 and u.get("revive_count",0)<=1 for u in state["units"])
    win=state["winner"];out="draw" if win=="draw" else "left" if (win=="A")!=swap else "right"
    return out,state["round"]

def audit(samples=2):
    rng=random.Random(809758)
    species=read("species");cls=list(classes())
    rows={};totals=defaultdict(Counter);rounds=[]
    def record(label,left,right,seed,swap):
        out,r=fight(left,right,seed,swap);rounds.append(r)
        rows.setdefault(label,[]).append((out,r))
        return out
    # Pair all factions at equal levels, with random but shared legal roles.
    for index,(f1,f2) in enumerate(itertools.combinations(species,2)):
        common=[c for c in cls if c in species[f1]["allowed_classes"] and c in species[f2]["allowed_classes"]]
        for n in range(samples):
            roles=rng.sample(common,3)
            a=team(100000+index*1000+n*43,roles,faction=f1)
            b=team(500000+index*1000+n*43,roles,faction=f2)
            for swap in (False,True):
                out=record("factions",a,b,600000+index*100+n,swap)
                totals[f1][("wins" if out=="left" else "losses" if out=="right" else "draws")]+=1
                totals[f2][("wins" if out=="right" else "losses" if out=="left" else "draws")]+=1
    print("Faction aggregate:",dict(totals),flush=True)
    byclass=defaultdict(Counter)
    for index,(c1,c2) in enumerate(itertools.combinations(cls,2)):
        # Evaluate focal class in an otherwise matched three-person team.
        common_factions=[f for f,d in species.items() if {c1,c2}<=set(d["allowed_classes"])]
        for n in range(samples):
            if common_factions:f1=f2=rng.choice(common_factions)
            else:
                # A pair of classes with no common permitted faction must
                # use different, legal origins. Their companions remain
                # matched classes; this one comparison is confounded by faction.
                f1=rng.choice([f for f,d in species.items() if c1 in d["allowed_classes"]])
                f2=rng.choice([f for f,d in species.items() if c2 in d["allowed_classes"]])
            common=[c for c in species[f1]["allowed_classes"] if c in species[f2]["allowed_classes"] and c not in (c1,c2)]
            roles=rng.sample(common,2)
            a=team(200000+index*1000+n*43,[c1,*roles],faction=f1)
            b=team(900000+index*1000+n*43,[c2,*roles],faction=f2)
            for swap in (False,True):
                out=record("classes",a,b,720000+index*100+n,swap)
                byclass[c1][("wins" if out=="left" else "losses" if out=="right" else "draws")]+=1
                byclass[c2][("wins" if out=="right" else "losses" if out=="left" else "draws")]+=1
    print("Class aggregate:",dict(byclass),flush=True)
    mixed=["guardian","executioner","channeler","hexbinder","reaper"]
    offense=["executioner","reaper","nightstalker","harbinger","revenant"]
    for n in range(max(12,samples*6)):
        swap=n%2==1
        a=team(300000+n*51,mixed,4,50);b=team(700000+n*51,mixed,4,50)
        record("equal_mixed",a,b,83700+n,swap)
        c=team(600000+n*71,offense,6,50)
        record("rank4_vs_rank6",a,c,83700+n,swap)
        invested=team(300000+n*51,mixed,4,50,invest=True)
        record("invested_rank4_vs_rank6",invested,c,83700+n,swap)
        small=team(100000+n*42,offense[:2],1,1)
        record("starter_vs_early",team(200000+n*59,mixed,1,1),small,987000+n,swap)
    summaries={}
    for label,values in rows.items():
        counts=Counter(x[0] for x in values)
        summaries[label]={"trials":len(values),"left_wins":counts["left"],"right_wins":counts["right"],"draws":counts["draw"],"mean_rounds":round(statistics.mean(x[1] for x in values),2)}
    result={"scenarios":summaries,"factions":dict(totals),"classes":dict(byclass),"total_trials":sum(len(x) for x in rows.values()),"mean_rounds":round(statistics.mean(rounds),2)}
    print(json.dumps(result,indent=2),flush=True)
    return result

def matched_factions(samples):
    """Same aptitudes, growth, rank, level and classes on both sides;
    this isolates the faction and subtype effects from random team draws."""
    rng=random.Random(826519);defs=read("species");cls=list(classes())
    totals=defaultdict(Counter);rounds=[]
    for index,(f1,f2) in enumerate(itertools.combinations(defs,2)):
        common=[c for c in cls if c in defs[f1]["allowed_classes"] and c in defs[f2]["allowed_classes"]]
        for n in range(samples):
            roles=rng.sample(common,3)
            seed=440000+index*1000+n*43
            a=team(seed,roles,faction=f1);b=team(seed,roles,faction=f2)
            for x in b:x["id"]="right-"+x["id"]
            assert all(x["state"]["aptitude"]==y["state"]["aptitude"] and x["state"]["growth"]==y["state"]["growth"] for x,y in zip(a,b))
            for swap in (False,True):
                out,r=fight(a,b,944000+index*100+n,swap);rounds.append(r)
                totals[f1][("wins" if out=="left" else "losses" if out=="right" else "draws")]+=1
                totals[f2][("wins" if out=="right" else "losses" if out=="left" else "draws")]+=1
    result={"trials":len(rounds),"mean_rounds":round(statistics.mean(rounds),2),"factions":dict(totals)}
    print("Matched-seed faction aggregate:",json.dumps(result,indent=2),flush=True)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--samples",type=int,default=2)
    p.add_argument("--matched",type=int,default=0,help="matched seeds per faction pair, both orientations")
    p.add_argument("--matched-only",action="store_true")
    p.add_argument("--output")
    args=p.parse_args()
    with module_scope("modern-horror"):
        result={} if args.matched_only else audit(args.samples)
        if args.matched:result["matched_factions"]=matched_factions(args.matched)
    if args.output:open(args.output,"w").write(json.dumps(result,indent=2)+"\n")
