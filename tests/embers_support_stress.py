"""Actual abstract RPG support stress separate from the 10k overall audit."""
from __future__ import annotations
import argparse,collections,json,random,time
from pathlib import Path
from ud import combat,team_support as ts
from ud.content import module_scope,abilities,ranks
from ud.module_registry import get_module
from ud.compatibility import matrix
from ud.rpg import foundation,finalize,local_bio,slots,ability_available
import balance_wild as opt
SEED=1152027
SUPPORT=("doctor","field_medic","nurse","logistician","radio_operator","teacher","diplomat","humanitarian","rescue_coordinator","network_coordinator","team_leader")
MIX=("resistance_fighter","guardian","field_officer","veteran","observer","mechanic","engineer","courier","journalist")
def character(seed,cl,rank,level,fid=None):
    s=foundation(seed,"custom",{"rank":rank,"archetype":cl,**({"faction_id":fid} if fid else {})});s["level"]=min(level,ranks()[rank]["max_level"]);s=finalize(s,local_bio(s))
    legal=[a for a in abilities().values() if a.get("category")!="passive" and ability_available(s,a,False)]
    rnd=random.Random(seed);rnd.shuffle(legal)
    if cl in SUPPORT:legal.sort(key=lambda a:(not bool(a.get("support_effect")),not any(e["op"] in ("heal","shield") for e in a["effects"])))
    chosen=legal[:slots(s)[0]]
    if chosen:
        s["loadout"]=[a["id"] for a in chosen]
        for a in chosen:s["abilities"][a["id"]]=1
    assert s["loadout"] and all(ability_available(s,abilities()[x],False) for x in s["loadout"]+s["passives"])
    return {"id":str(seed),"name":s["identity"]["first_name"],"state":s}
def stable(s):return json.dumps({k:v for k,v in s.items() if k not in ("started_at","duration")},sort_keys=True,default=str)
def inv(s,counts,done=False):
    c=ts.current(s)
    for id in ("A","B"):
        r=ts.row(s,id)
        assert 0<=r["coordination"]<=c["coordination_max"] and 0<=r["supplies"]<=c["supplies_max"] and 0<=ts.team_morale(s,id)<=100
        assert 0<=r["supply_replenishments"]<=4 and all(0<=v<=8 for v in r["progress"].values())
        assert 0<=r["diversity"]<=5 and r["diversity_mods"]["initiative"]<=.05 and r["diversity_mods"]["status_resistance"]<=.06 and r["diversity_mods"]["coordination_start"]<=3
        counts["max_replenishments"]=max(counts["max_replenishments"],r["supply_replenishments"]);counts["max_coordination"]=max(counts["max_coordination"],r["coordination"]);counts["max_supplies"]=max(counts["max_supplies"],r["supplies"])
    for u in s["units"]:assert 0<=u["hp"]<=u["max_hp"] and 0<=ts.morale(s,u)<=100 and 0<=u["ap"]<=5 and all(0<=p["current"]<=p["max"]<=20 for p in u["resources"].values())
    if done:assert s["status"]=="complete" and s["round"]<=s["round_limit"]
def finish(s,c,replay=False):
    if replay:
        for i in range(3):
            if s["status"]=="active":combat.ai(s)
        p=json.loads(json.dumps(s));combat.simulate(p)
    n=0
    while s["status"]=="active" and n<1500:
        combat.ai(s);inv(s,c);n+=1
    inv(s,c,True)
    if replay:assert stable(s)==stable(p);c["replays"]+=1
    c["actions"]+=sum(sum(u["record"]["uses"].values()) for u in s["units"]);c["rounds"]+=s["round"]
    c["psychological_events"]+=sum(e["kind"]=="psychological_impact" for e in s["log"])
    c["cooldown_events"]+=sum(e["kind"]=="team_support_cooldown" for e in s["log"])
    c["milestones"]+=sum(sum(ts.row(s,id)["progress"].values()) for id in ("A","B"))
    c["coordinated_actions"]+=sum(ts.row(s,id)["coordinated_actions"] for id in ("A","B"))
def goal(k,n):return {"id":"support_goal","name":k,"kind":k,"target":n}
def run(n,output):
    started=time.monotonic();rec=get_module("embers_of_resistance");assert rec and rec["valid"],rec and rec.get("errors");data=rec["data"]
    rnd=random.Random(SEED);counts=collections.Counter();results=collections.Counter()
    with module_scope("embers_of_resistance",data):
        mat=matrix(data);fids=list(mat);pool={}
        for rank,lv in ((3,25),(5,75)):
            for idx,fid in enumerate(fids):
                legal=mat[fid]["classes"];cs=[x for x in SUPPORT if x in legal];ms=[x for x in MIX if x in legal]
                classes=(rnd.sample(cs,min(3,len(cs)))+rnd.sample(ms,min(3,len(ms))))[:6];assert len(classes)>=5,(fid,classes)
                pool[(rank,fid)]=[character(rnd.randrange(1,2**30),cl,rank,lv,fid) for cl in classes]
        print("Actual legal profiles",sum(map(len,pool.values())),flush=True);combat.ranked_actions=opt.cached_ranked
        for i in range(n):
            rank=3 if i%2==0 else 5
            f=rnd.choice(fids);same=rnd.sample(pool[(rank,f)],5)
            ds=rnd.sample(fids,5);diverse=[rnd.choice(pool[(rank,x)]) for x in ds]
            seed=rnd.randrange(1,2**30)
            for direction,(a,b) in enumerate(((diverse,same),(same,diverse))):
                s=combat.make_battle(a,b,seed,control="auto",max_rounds=30,team_support_setup={"initial":{"A":{"morale":20 if i%3==0 else 65},"B":{"morale":20 if i%3==0 else 65}}})
                assert ts.row(s,"A")["diversity"]==(5 if direction==0 else 1)
                finish(s,counts,i%10==0 and direction==0)
                counts["mixed_fights"]+=1;results["draw" if s["winner"]=="draw" else "diverse" if (s["winner"]=="A")== (direction==0) else "single"]+=1
            if (i+1)%10==0:print("paired",i+1,dict(results),flush=True)
        goals={"aid_delivered":3,"evacuation_completed":3,"withdrawal_completed":3,"protection_completed":3,"relay_completed":3,"morale_at_least":60,"supplies_at_least":10,"coordination_at_least":8}
        for i,(k,num) in enumerate(goals.items()):
            for j in range(5):
                a=[rnd.choice(pool[(3,f)]) for f in rnd.sample(fids,3)];b=[rnd.choice(pool[(3,f)]) for f in rnd.sample(fids,3)]
                s=combat.make_battle(a,b,rnd.randrange(1,2**30),control="auto",mode="campaign",max_rounds=20,operation_setup={"negotiation":True,"allow_defeat":False,"objectives":[goal(k,num)]},team_support_setup={"initial":{"A":{"morale":50,"supplies":5,"coordination":1}}})
                hp=[u["hp"] for u in s["units"]];finish(s,counts,j==0);counts["nonviolent_missions"]+=1
                assert hp==[u["hp"] for u in s["units"]] and not any(e["kind"] in ("damage","heal","down") for e in s["log"])
                results[k+":attempts"]+=1
                if s["winner"]=="A":assert s["operation"]["reason"]=="negotiated_objective";results[k+":wins"]+=1
            print(k,results[k+":wins"],"/5",flush=True)
    d={**counts,"results":dict(results),"seconds":round(time.monotonic()-started,2)};Path(output).write_text(json.dumps(d,indent=2)+"\n");print(d,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--count",type=int,default=30);p.add_argument("--output",default="docs/embers-support-stress.json");a=p.parse_args();run(a.count,a.output)
