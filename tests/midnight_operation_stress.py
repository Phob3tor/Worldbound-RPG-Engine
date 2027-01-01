"""Actual fictional Operation stress suite. Separate from 10,000 regular fights.
Uses real authored legal characters, abilities, fixed encounters, and engine AI.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,json,random,time
from pathlib import Path
from ud import combat,operations as op,combat_resources as resources
from ud.content import module_scope,abilities,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,slots,ability_available
from ud.campaign_elites import opponents,boss_setup
from ud.world_rules import scene_condition
import balance_wild as opt
SUPPORT=("intelligence_analyst","diplomat","scientist","medical_officer","negotiator","communications_officer","strategist","handler","informant","art_specialist")
OFFENSE=("field_agent","marksman","close_combat_specialist","infiltrator")
SEED=1212027

def make(seed,cl,rank,level,support=True,prefer_op=None):
    s=foundation(seed,"custom",{"rank":rank,"archetype":cl});s["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(s,local_bio(s))
    legal=[a for a in abilities().values() if a.get("category")!="passive" and not a.get("summon_only") and ability_available(s,a,False)]
    nonoff=[a for a in legal if not any(e["op"]=="damage" for e in a["effects"])]
    chosen=nonoff if support and nonoff else legal
    if prefer_op:
        chosen=sorted(chosen,key=lambda a:(not any(e["op"]==prefer_op for e in a["effects"]),not bool(a.get("operation_effect")),a["id"]))
    else:
        rng=random.Random(seed);rng.shuffle(chosen)
        chosen=sorted(chosen,key=lambda a:not bool(a.get("operation_effect")))
    selected=chosen[:slots(s)[0]]
    if selected:
        s["loadout"]=[a["id"] for a in selected]
        for a in selected:s["abilities"][a["id"]]=1
    assert s["loadout"] and all(ability_available(s,abilities()[k],False) for k in s["loadout"]+s["passives"])
    return {"id":str(seed),"name":s["identity"]["first_name"],"state":s,"portrait":None}

def normalized(s):
    return json.dumps({k:v for k,v in s.items() if k not in ("started_at","duration")},sort_keys=True,default=str,separators=(",",":"))
def invariant(s):
    assert s["status"]=="complete" and 1<=s["round"]<=s["round_limit"]
    d=s["operation"];cfg=d["config"]
    for row in d["sides"].values():
        assert 0<=row["intel"]<=cfg["team_intel_max"] and 0<=row["influence"]<=cfg["team_influence_max"] and 0<=row["exposure"]<=100
        assert len(row["seen_tiers"])==len(set(row["seen_tiers"]))<=len(cfg["exposure_thresholds"])
        assert all(0<=v<=100 for v in row["progress"].values())
    for u in s["units"]:
        assert 0<=u["hp"]<=u["max_hp"] and 0<=u.get("exposure",0)<=100
        assert all(0<=v["current"]<=v["max"]<=20 for v in u.get("resources",{}).values())
        assert u.get("operation_cover_switches",0)<=3
    if op.negotiation(s):
        assert s["round_limit"]<=12
        assert all(0<=v<=20 for v in d["negotiation"]["scores"].values())
        assert sum(sum(u["record"]["uses"].values()) for u in s["units"])<=2*s["round_limit"]
        assert not any(e["kind"] in ("damage","heal","down") for e in s["log"])

def finish(s,replay=False):
    if replay:
        for _ in range(3):
            if s["status"]=="active":combat.ai(s)
        q=json.loads(json.dumps(s));combat.simulate(s);combat.simulate(q)
        assert normalized(s)==normalized(q)
    else:combat.simulate(s)
    invariant(s);return s

def obj(kind,target,**kw):return {"id":"stress_goal","name":kind.replace("_"," "),"kind":kind,"target":target,**kw}

def counts_add(counts,label,s):
    counts[label]+=1;counts[label+"_winner_"+s["winner"]]+=1
    counts[label+"_reason_"+str(s["operation"].get("reason") or "ordinary")]+=1
    counts["rounds"]+=s["round"]
    counts["actions"]+=sum(sum(u["record"]["uses"].values()) for u in s["units"])
    counts["information_reveals"]+=sum(len(v) for row in s["operation"]["sides"].values() for v in row["revealed"].values())
    counts["cover_switches"]+=sum(u.get("operation_cover_switches",0) for u in s["units"])
    counts["thresholds_crossed"]+=sum(max(0,len(row["seen_tiers"])-1) for row in s["operation"]["sides"].values())

def probes(pool,other):
    # All fourteen kinds are tested against actual authored modules, using
    # their existing generic actions, actual status semantics and real HP.
    config=op.config();out={}
    select={
       "intel_at_least":("operation_analyze",2),"influence_at_least":("operation_influence",2),
       "secure_item":("operation_secure_item",1),"solve_technical":("operation_technical",1),"link_information":("operation_link",1)
    }
    def start(kind,target=1,**kw):
        raw={"objectives":[obj(kind,target,**kw)],"allow_defeat":False}
        if kind=="convince":raw["negotiation"]=True
        s=combat.make_battle([pool[0]],[other[0]],SEED,control="both",max_rounds=12,operation_setup=raw)
        if not op.negotiation(s):s["order"]=["A0","B0"];s["turn"]=0
        return s
    def advance_a(s):
        while s["status"]=="active" and combat.active(s)["side"]!="A":combat.action(s,"wait",combat.active(s)["id"])
    for kind,(aid,target) in select.items():
        s=start(kind,target);combat.action(s,aid,"A0");assert s["winner"]=="A" and s["operation"]["reason"]=="objective_completed";invariant(s);out[kind]=True
    for kind,kwargs in [("exposure_at_most",{"rounds":2}),("survive",{}),("protect",{"index":0}),("assessment",{"limit":80})]:
        s=start(kind,100 if kind=="exposure_at_most" else 2,**kwargs)
        for _ in range(6):
            if s["status"]!="active":break
            combat.action(s,"wait",combat.active(s)["id"])
        assert s["winner"]=="A",kind;invariant(s);out[kind]=True
    s=start("reveal_information",1)
    # Intel acquired by normal action and consumed by the reveal.
    combat.action(s,"operation_analyze","A0");advance_a(s)
    combat.action(s,"operation_reveal_resistance","B0")
    assert s["winner"]=="A" and op.side(s,"A")["revealed"]["B0"]["resistances"]["damage"]==combat.get(s,"B0")["resistances"];out["reveal_information"]=True;invariant(s)
    s=start("leader_defeated",1);v=combat.get(s,"B0");v["shield"]=0;v["effects"]=[];v["passive_effects"]=[]
    a=combat.get(s,"A0");a["stats"]["attack"]=1000000;a["stats"]["accuracy"]=10;v["stats"]["evasion"]=0;combat.action(s,"basic","B0");assert s["status"]=="complete" and s["winner"]=="A";out["leader_defeated"]=True;invariant(s)
    s=start("convince",4)
    while s["status"]=="active":combat.action(s,"negotiation_argument")
    assert s["winner"]=="A";invariant(s);out["convince"]=True
    # Controlled actual status probes, not counted as simulated fights:
    # pick a real authored skill and preserve its ordinary costs/targets.
    for kind,operation in [("neutralize_effects","cleanse"),("precision_control","status")]:
        profile=make(SEED+22+(operation=="status"),"medical_officer" if operation=="cleanse" else "investigator",6,80,False,prefer_op=operation)
        s=combat.make_battle([profile],[other[0]],SEED+7,control="both",max_rounds=12,operation_setup={"objectives":[obj(kind,1)],"allow_defeat":False})
        u=combat.get(s,"A0");v=combat.get(s,"B0")
        s["order"]=["A0","B0"];s["turn"]=0
        for pool_ in u.get("resources",{}).values():pool_["current"]=pool_["max"]
        u["ap"]=5
        choices=[a for a in combat.available(s,u) if any(e["op"]==operation and (operation!="status" or s["statuses"].get(e.get("status"),{}).get("kind")=="negative") for e in a["effects"]) and a["target"] in (("self","ally","all_allies") if operation=="cleanse" else ("enemy","all_enemies","random_enemies"))]
        if not choices:raise AssertionError(("No actual authored legal action for probe",kind,[a["id"] for a in combat.available(s,u)]))
        if operation=="cleanse":
            st=next(k for k,x in s["statuses"].items() if x["kind"]=="negative" and not x.get("stun"))
            u["effects"].append({"id":st,"turns":2,"stacks":1,"source":"B0"})
        else:
            u["stats"]["status_accuracy"]=5;v["stats"]["status_resistance"]=0;u["stats"]["accuracy"]=5;v["stats"]["evasion"]=0
            v["hp"]=v["max_hp"]=100000
        for i in range(5):
            if s["status"]!="active":break
            combat.action(s,choices[0]["id"],"A0" if operation=="cleanse" else "B0")
            if s["status"]!="active":break
            advance_a(s);u["cooldowns"].clear();u["ap"]=5
            for pool_ in u.get("resources",{}).values():pool_["current"]=pool_["max"]
        assert s["winner"]=="A",(kind,s["operation"]);invariant(s);out[kind]=True
    return out

def run(n,output):
    started=time.monotonic();rec=get_module("midnight-society");assert rec and rec["valid"],rec.get("errors") if rec else "missing module"
    data=rec["data"];rng=random.Random(SEED);counts=collections.Counter();kinds=collections.Counter()
    with module_scope("midnight-society",data):
        pool={}
        for tier,(rank,level) in enumerate([(3,20),(4,45),(6,100)]):
            for cl in SUPPORT+OFFENSE:
                for v in range(2):
                    pool.setdefault((tier,cl in SUPPORT),[]).append(make(rng.randrange(1,2**30),cl,rank,level,cl in SUPPORT))
        print("Legal operation profiles:",sum(map(len,pool.values())),flush=True)
        opt_start=opt.cached_ranked;combat.ranked_actions=opt_start
        # Equal-size teams, rotating representatives. Actual no-HP outcomes.
        for i in range(n):
            tier=i%3;size=1+i%3
            support=rng.sample(pool[tier,True],size);offense=rng.sample(pool[tier,False],size)
            left,right=(support,offense) if i%2==0 else (offense,support)
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="negotiation",control="auto",difficulty="hard")
            hp=[(u["hp"],u["max_hp"]) for u in s["units"]];replay=i%10==0;finish(s,replay)
            assert hp==[(u["hp"],u["max_hp"]) for u in s["units"]]
            counts_add(counts,"negotiations",s);counts["replays"]+=replay
            counts["support_negotiation_wins"]+=s["winner"]==("A" if i%2==0 else "B")
        print("Negotiations",dict(counts),flush=True)
        examples=[obj("intel_at_least",4),obj("influence_at_least",4),obj("secure_item",2),obj("solve_technical",2),obj("link_information",2),obj("protect",3,index=0),obj("survive",3),obj("exposure_at_most",50,rounds=3),obj("assessment",3,limit=60),obj("reveal_information",2)]
        scenes=list(data["prompts"]["catalog"]["scenes"])
        for i in range(n):
            tier=i%3;left=rng.sample(pool[tier,True],3);right=rng.sample(pool[tier,False],3)
            goal=examples[i%len(examples)]
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="arena",control="auto",difficulty="hard",max_rounds=35,scene_condition=scene_condition(scenes[i%len(scenes)]),
                                 operation_setup={"objectives":[goal],"allow_defeat":False,"mission_type":"information"})
            r=i%10==0;finish(s,r);counts_add(counts,"support_objectives",s);counts["replays"]+=r
            kinds[goal["kind"]+":attempts"]+=1;kinds[goal["kind"]+":wins"]+=s["winner"]=="A"
            if s["winner"]=="A":
                assert s["operation"]["reason"]=="objective_completed"
                counts["support_wins_with_living_opponents"]+=any(u["side"]=="B" and u["hp"]>0 for u in s["units"])
        print("Support objectives",dict(counts),dict(kinds),flush=True)
        missions=[m for c in data["campaign"] for m in c["missions"] if m.get("conditions",{}).get("operations")]
        fixed={m["id"]:opponents(m) for m in missions if m.get("encounter")}
        for i in range(n):
            m=missions[i%len(missions)];q=m["conditions"]["operations"];is_duel=bool(m.get("duel"))
            size=1 if is_duel else max(3,m["conditions"].get("min_team",1))
            left=rng.sample(pool[2,True],size);right=fixed.get(m["id"])
            if right is None:right=rng.sample(pool[1,False],m["size"])
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="campaign",control="auto",difficulty=m.get("difficulty","hard"),max_rounds=m.get("round_limit",45),
                                 boss_setup=boss_setup(m),duel=is_duel,scene_condition=scene_condition(m["background"]),operation_setup=q)
            r=i%10==0;finish(s,r);counts_add(counts,"authored_missions",s);counts["replays"]+=r
            counts["authored_unique_"+m["id"]]+=1
        exact=probes(pool[2,True],pool[2,False]);assert len(exact)==len(op.OBJECTIVES)
        print("All fourteen explicit real mechanic probes:",exact,flush=True)
    unique=sum(k.startswith("authored_unique_") for k in counts)
    out={k:v for k,v in counts.items() if not k.startswith("authored_unique_")}
    out.update({"authored_unique_missions":unique,"exact_objective_probes":exact,"support_results_by_goal":dict(kinds),"profiles":sum(map(len,pool.values())),"seed":SEED,"seconds":round(time.monotonic()-started,2)})
    Path(output).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(out,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--count",type=int,default=100);p.add_argument("--output",default="docs/midnight-operation-stress.json")
    a=p.parse_args();run(a.count,a.output)
