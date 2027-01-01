"""Actual Celestial stress: delayed processes, reviews, signed pools and talks.
Separate from the 10k ordinary balance audit. Deterministic fictional RPG only.
"""
from __future__ import annotations
import argparse,collections,copy,json,random,time
from pathlib import Path
from ud import combat,processes as proc
from ud.content import module_scope,abilities,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,slots,ability_available
from ud.world_rules import scene_condition
import balance_wild as opt
SEED=1312027
SUPPORT=("clerk","senior_bureaucrat","filing_assistant","stamp_master","process_optimizer","miracle_administrator","appeals_specialist","reincarnation_officer","bureaucratic_summoner","department_director")
OPPOSE=("reaper","debt_collector","underpaid_intern","auditor","tax_collector","compliance_officer","forms_specialist","regulatory_inspector")
def character(seed,cl,rank,level,prefer=None):
    s=foundation(seed,"custom",{"rank":rank,"archetype":cl});s["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(s,local_bio(s))
    legal=[a for a in abilities().values() if a.get("category")!="passive" and not a.get("summon_only") and ability_available(s,a,False)]
    rng=random.Random(seed);rng.shuffle(legal)
    if prefer:legal.sort(key=lambda a:(not prefer(a),not bool(a.get("process_effect"))))
    else:legal.sort(key=lambda a:(not bool(a.get("process_effect",{}).get("submit")),not bool(a.get("process_effect"))))
    selected=legal[:slots(s)[0]]
    if selected:
        s["loadout"]=[a["id"] for a in selected]
        for a in selected:s["abilities"][a["id"]]=1
    assert s["loadout"] and all(ability_available(s,abilities()[k],False) for k in s["loadout"]+s["passives"])
    return {"id":str(seed),"name":s["identity"]["first_name"],"state":s,"portrait":None}

def normalized(s):
    return json.dumps({k:v for k,v in s.items() if k not in ("started_at","duration")},sort_keys=True,default=str,separators=(",",":"))
def invariant(s,counts,complete=False):
    cfg=proc.current(s)
    for id in ("A","B"):
        r=proc.row(s,id);assert 0<=proc.team_workload(s,id)<=100 and -10<=proc.team_karma(s,id)<=10 and 0<=proc.team_approval(s,id)<=20
        assert r["submitted"]<=cfg["max_total_per_team"]
        active=proc.pending(s,id);assert len(active)<=cfg["max_active_per_team"]
        counts["max_active_per_team"]=max(counts["max_active_per_team"],len(active))
        assert all(n<=cfg["max_active_per_owner"] for n in collections.Counter(x["owner"] for x in active).values())
        if complete:assert r["submitted"]==r["executed"]+r["rejected"]+r["cancelled"]
    for p in s["processes"]["queue"]:
        d=proc.definitions(s)[p["type"]]
        assert p["delay"]<=d["max_delay"] and p["expedited"]<=2 and p["signatures"]<=d["signatures"]
        assert p["deadline"]-p["submitted_round"]<=13
        assert 0<=p["stage"]<len(d["stages"]) and p["remaining"]>=0
        assert not combat.get(s,p["owner"]).get("summon") if combat.get(s,p["owner"]) else True
        counts["max_delay_seen"]=max(counts["max_delay_seen"],p["delay"]);counts["max_expedited_seen"]=max(counts["max_expedited_seen"],p["expedited"])
        if complete:assert p["state"] in proc.TERMINAL and p["final_round"] is not None
    for u in s["units"]:
        assert 0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5
        assert 0<=proc.workload(s,u)<=100 and -10<=proc.karma(s,u)<=10 and 0<=proc.approval(s,u)<=20
        assert all(0<=p["current"]<=p["max"]<=20 for p in u.get("resources",{}).values())
    if complete:assert s["status"]=="complete" and s["round"]<=s["round_limit"] and not proc.pending(s)

def finish(s,counts,replay=False):
    if replay:
        for _ in range(3):
            if s["status"]=="active":combat.ai(s);invariant(s,counts)
        q=json.loads(json.dumps(s));combat.simulate(q)
    steps=0
    while s["status"]=="active" and steps<4000:
        combat.ai(s);steps+=1;invariant(s,counts)
    invariant(s,counts,complete=True)
    if replay:assert normalized(s)==normalized(q);counts["replays"]+=1
    return s

def tally(counts,label,s):
    counts[label]+=1;counts[label+"_winner_"+s["winner"]]+=1
    counts["rounds"]+=s["round"];counts["actions"]+=sum(sum(u["record"]["uses"].values()) for u in s["units"])
    counts["summons_seen"]+=sum(bool(u.get("summon")) for u in s["units"])
    for id in ("A","B"):
        r=proc.row(s,id)
        for k in ("submitted","executed","rejected","cancelled","appeals","audits"):counts[k]+=r[k]
    for p in s["processes"]["queue"]:
        counts["expedited_applications"]+=p["expedited"]>0
        counts["delayed_applications"]+=p["delay"]>0
        counts["signed_applications"]+=p["signatures"]>0

def goal(kind,target,**kw):return {"id":"stress_goal","name":kind.replace("_"," "),"kind":kind,"target":target,**kw}

def probes(data,counts,partner):
    # Explicit, actual authored application submissions. Deterministically
    # supply signatures and advance each checkpoint to exercise its output,
    # including non-HP effects and the delayed revive. Not counted as fights.
    c=data["combat_rules"]["processes"];done={}
    for i,d in enumerate(c["applications"]):
        skills=[a for a in data["abilities"] if a.get("process_effect",{}).get("submit")==d["id"]]
        assert skills,d["id"]
        a=skills[0];cl=a["classes"][0]
        u=character(SEED+9000+i,cl,6,100,lambda x:x["id"]==a["id"])
        st=u["state"];assert ability_available(st,a,False)
        st["loadout"]=list(dict.fromkeys([a["id"],*st["loadout"]]))[:slots(st)[0]];st["abilities"][a["id"]]=1
        left=[u,partner[0]];right=[partner[1]]
        s=combat.make_battle(left,right,SEED+100+i,control="both",max_rounds=20,operation_setup={"initial":{"A":{"intel":20,"influence":20}}},process_setup={"initial":{"A":{"approval":20,"workload":0}}})
        actor=combat.get(s,"A0");s["order"]=["A0","A1","B0"];s["turn"]=0;actor["ap"]=5
        for z in s["units"]:
            z["hp"]=z["max_hp"]=20000
            for p in z.get("resources",{}).values():
                if p["id"] not in (c["workload_resource"],c["karma_resource"]):p["current"]=p["max"]
        target="A1" if a["target"] in ("ally","all_allies") else "B0" if a["target"] in ("enemy","all_enemies") else "A0"
        if any(e["op"]=="revive" for e in d["effects"]):combat.get(s,"A1")["hp"]=0
        assert a["id"] in {x["id"] for x in combat.available(s,actor)},(d["id"],a["id"],actor["resources"])
        combat.action(s,a["id"],target)
        p=next(x for x in s["processes"]["queue"] if x["type"]==d["id"])
        for _ in range(d.get("signatures",0)):proc.sign(s,actor,p,1,combat.log)
        for tick in range(s["round"]+1,p["deadline"]+1):
            if p["state"] not in proc.ACTIVE:break
            s["round"]=tick;proc.round_start(s,combat.log)
        assert p["state"]=="executed",(d["id"],p);done[d["id"]]=True
        if any(e["op"]=="revive" for e in d["effects"]):assert combat.get(s,"A1")["hp"]>0
        invariant(s,counts)
    # Real committee generation, existing owner/team caps, and a controlled
    # optional support-only process effect. A committee can sign but cannot file.
    recruit=character(SEED+9300,"bureaucratic_summoner",6,100,lambda a:any(e["op"]=="summon" for e in a["effects"]))
    summon_skill=next(a for a in abilities().values() if a["id"] in recruit["state"]["loadout"] and any(e["op"]=="summon" for e in a["effects"]))
    s=combat.make_battle([recruit],[partner[0]],SEED+9301,control="both")
    actor=combat.get(s,"A0");s["order"]=["A0","B0"];s["turn"]=0;actor["ap"]=5
    for pool in actor["resources"].values():pool["current"]=pool["max"]
    combat.action(s,summon_skill["id"],"A0")
    committee=next(u for u in s["units"] if u.get("summon"))
    assert not proc.legal(s,committee,{"process_effect":{"submit":c["basic_application"]}})
    # Existing summon is used as the actor of an allowed sign-only effect.
    typ=next(a for a in c["applications"] if a.get("signatures"))
    p=proc.submit(s,actor,{"process_effect":{"submit":typ["id"]}},[actor],combat.log)
    proc.apply(s,committee,{"process_effect":{"sign":1}},[committee],combat.log)
    assert p["signatures"]==1 and not any(x["owner"]==committee["id"] for x in s["processes"]["queue"])
    counts["committee_probe"]=1
    return done

def run(n,output):
    started=time.monotonic();rec=get_module("celestial-bureaucracy");assert rec and rec["valid"],rec.get("errors") if rec else "missing module"
    data=rec["data"];rng=random.Random(SEED);counts=collections.Counter();kinds=collections.Counter()
    with module_scope("celestial-bureaucracy",data):
        pool={}
        for tier,(rank,level) in enumerate([(3,25),(6,100)]):
            for cl in SUPPORT+OPPOSE:
                pool.setdefault((tier,cl in SUPPORT),[]).append(character(rng.randrange(1,2**30),cl,rank,level))
        print("Legal workflow profiles:",sum(map(len,pool.values())),flush=True);combat.ranked_actions=opt.cached_ranked
        scenes=list(data["prompts"]["catalog"]["scenes"])
        for i in range(n):
            tier=i%2;left=rng.sample(pool[tier,True],3);right=rng.sample(pool[tier,False],3)
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="arena",control="auto",difficulty="hard",max_rounds=35,scene_condition=scene_condition(scenes[i%len(scenes)]))
            finish(s,counts,replay=i%10==0);tally(counts,"process_team_fights",s)
        print("Complex team fights:",dict(counts),flush=True)
        examples=[goal("applications_executed",2),goal("workload_at_most",50,rounds=3),goal("approvals_at_least",10),goal("audits_completed",2),goal("appeals_resolved",1),goal("karma_balanced",2,rounds=3)]
        for i in range(n):
            tier=i%2;left=rng.sample(pool[tier,True],3);right=rng.sample(pool[tier,False],3);g=examples[i%len(examples)]
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="arena",control="auto",difficulty="hard",max_rounds=30,
                scene_condition=scene_condition(scenes[(i+7)%len(scenes)]),operation_setup={"objectives":[g],"allow_defeat":False},
                process_setup={"initial":{"A":{"workload":75+i%2*25,"approval":2,"karma":-7 if i%2 else 7}}})
            finish(s,counts,replay=i%10==0);tally(counts,"strict_objective_fights",s)
            kinds[g["kind"]+":attempts"]+=1;kinds[g["kind"]+":wins"]+=s["winner"]=="A"
            if s["winner"]=="A":assert s["operation"]["reason"]=="objective_completed"
        print("Strict goals:",dict(kinds),dict(counts),flush=True)
        for i in range(n):
            tier=i%2;size=1+i%3;left=rng.sample(pool[tier,True],size);right=rng.sample(pool[tier,False],size)
            g=goal("applications_executed",1 if size==1 else 2) if i%2==0 else goal("convince",7)
            s=combat.make_battle(left,right,rng.randrange(1,2**30),mode="negotiation",control="auto",difficulty="hard",
                operation_setup={"negotiation":True,"objectives":[g],"allow_defeat":False},process_setup={"initial":{"A":{"workload":i%101,"approval":3}}})
            hp=[u["hp"] for u in s["units"]];finish(s,counts,replay=i%10==0);tally(counts,"administrative_duels",s)
            assert hp==[u["hp"] for u in s["units"]] and s["round_limit"]<=12
            assert not any(e["kind"] in ("damage","heal","down") for e in s["log"])
            kinds["duel_"+g["kind"]+":attempts"]+=1;kinds["duel_"+g["kind"]+":wins"]+=s["winner"]=="A"
        done=probes(data,counts,pool[1,True]);assert len(done)==len(data["combat_rules"]["processes"]["applications"])
    output_data={**counts,"goal_results":dict(kinds),"authored_application_probes":done,"profiles":sum(map(len,pool.values())),"seed":SEED,"seconds":round(time.monotonic()-started,2)}
    Path(output).write_text(json.dumps(output_data,indent=2,sort_keys=True)+"\n");print(output_data,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--count",type=int,default=100);p.add_argument("--output",default="docs/celestial-process-stress.json")
    a=p.parse_args();run(a.count,a.output)
