"""Optional shared-resource, morale, humanitarian interaction regression."""
import copy,json
import pytest
from ud import combat,team_support as ts,operations
from ud.rpg import foundation,finalize,local_bio

def cfg():
    return {"morale_resource":"morale","resolve_resource":"resolve","focus_resource":"focus","coordination_max":20,"coordination_start":2,"supplies_max":20,"supplies_start":8,"psychological_types":["psychological"],"morale_tiers":[{"id":"strained","name":"Strained","description":"Temporary low morale","at":0,"initiative":-.08,"status_resistance":-.04,"focus_regen_delta":-1},{"id":"steady","name":"Steady","description":"Neutral","at":40},{"id":"hopeful","name":"Hopeful","description":"Temporary support","at":80,"initiative":.05,"status_resistance":.05,"team_support":.06}],"diversity":[{"networks":2,"coordination_start":1},{"networks":3,"initiative":.03},{"networks":4,"status_resistance":.04},{"networks":5,"team_support":.06}]}
def rcfg():
    return {"ap_mode":"both","default":["morale","resolve","focus"],"definitions":[{"id":k,"name":k,"color":"#000000","max":10,"start":5,"regen":1 if k=="focus" else 0,"action_gain":0} for k in ("morale","resolve","focus")]}
def ocfg():
    return {"intel_resource":"focus","influence_resource":"resolve","team_intel_max":20,"team_influence_max":20,"exposure_thresholds":[{"id":"quiet","name":"Quiet","at":0,"description":"Quiet"}],"offensive_exposure":0,"negotiation":{"enabled":True,"round_limit":12,"goal":14}}
def skill(id,e,target="self",effects=None):
    return {"id":id,"name":id,"description":"Fictional test","target":target,"category":"support","ap":1,"rank":1,"level":1,"cooldown":1,"accuracy":1.0,"critical":False,"effects":effects or [],"classes":["brawler"],"support_effect":e}
def battle(monkeypatch,initial=None,operation=None,left_n=1,right_n=1,relationships=None):
    c=cfg();r=combat.read;ab=combat.abilities
    defs={a["id"]:a for a in [skill("support_paid",{"supplies_cost":2,"coordination_cost":1,"morale_delta":2}),skill("support_cooldown",{"coordination_cost":1,"cooldown_relief":1,"affinity_morale":1},"ally"),skill("support_gated",{"morale_min":75,"coordination_delta":1}),skill("psychological_probe",{"coordination_delta":1},"enemy",[{"op":"damage","type":"psychological","power":1.0,"lifesteal":.4}])]}
    monkeypatch.setattr(combat,"read",lambda k,default=None:{"team_support":c,"operations":ocfg(),"basic_type":"melee"} if k=="combat_rules" else rcfg() if k=="combat_resources" else r(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**ab(),**defs})
    def unit(seed,name):
        b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
        st=finalize(b,local_bio(b));st["loadout"]=list(defs);st["abilities"]={k:1 for k in defs};st["passives"]=[]
        return {"id":name,"name":name,"state":st}
    s=combat.make_battle([unit(111+i,"left"+str(i)) for i in range(left_n)],[unit(222+i,"right"+str(i)) for i in range(right_n)],31,control="both",max_rounds=20,team_support_setup=initial,operation_setup=operation,relationship_pairs=relationships)
    if not s["operation"].get("negotiation"):s["order"]=[u["id"] for u in s["units"]];s["turn"]=0
    return s
def ids(s,u):return {a["id"] for a in combat.available(s,u)}
def test_atomic_paid_and_morale_gate(monkeypatch):
    s=battle(monkeypatch,{"initial":{"A":{"coordination":1,"supplies":2,"morale":20}}});u=s["units"][0]
    assert ts.morale(s,u)==20 and ts.mods(s,u)["initiative"]==-.08
    assert "support_gated" not in ids(s,u) and "basic" in ids(s,u) and "team_support_encourage" in ids(s,u)
    combat.action(s,"support_paid");assert ts.row(s,"A")["supplies"]==0 and ts.row(s,"A")["coordination"]==0 and ts.morale(s,u)==40
    assert "support_paid" not in ids(s,u)
def test_psychological_does_not_remove_hp_or_heal(monkeypatch):
    s=battle(monkeypatch);a,b=s["units"];a["hp"]-=100;b["shield"]=100
    a_hp,b_hp,b_shield=a["hp"],b["hp"],b["shield"]
    before=(ts.value(s,b,"morale"),ts.value(s,b,"resolve"))
    combat.damage_raw(s,a,b,10000,"psychological",True)
    assert a["hp"]==a_hp and b["hp"]==b_hp and b["shield"]==b_shield and b["record"]["taken"]==0
    assert ts.value(s,b,"morale")<before[0] and ts.value(s,b,"resolve")<before[1] and any(x["kind"]=="psychological_impact" for x in s["log"])
def test_damage_heal_down_bounded_once(monkeypatch):
    s=battle(monkeypatch,left_n=2);a,t,b=s["units"];a0=ts.morale(s,a);b0=ts.morale(s,b)
    for _ in range(3):combat.damage_raw(s,a,b,b["max_hp"]*.20,"melee")
    assert ts.morale(s,a)==a0+10 and ts.morale(s,b)==b0-10
    t["hp"]-=100;coord=ts.row(s,"A")["coordination"]
    for _ in range(3):combat.heal_raw(s,a,t,25)
    assert ts.row(s,"A")["coordination"]==coord+1
    assert ts.value(s,t,"morale")==6
def test_supply_replenish_cap_and_pool_bounds(monkeypatch):
    s=battle(monkeypatch,{"initial":{"A":{"supplies":0,"coordination":0}}});u=s["units"][0];r=ts.row(s,"A")
    a=ts.action("probe","Probe","Probe",supplies_delta=3,coordination_delta=3)
    for _ in range(20):ts.apply(s,u,a,[u],combat.log)
    assert r["supplies"]==12 and r["coordination"]==20 and r["supply_replenishments"]==4
def test_progress_not_people_or_duplicate(monkeypatch):
    s=battle(monkeypatch);u=s["units"][0];r=ts.row(s,"A")
    a=ts.action("probe","Probe","Probe",progress={"aid":3})
    for _ in range(10):ts.apply(s,u,a,[u],combat.log)
    assert r["progress"]["aid"]==3
    for i in range(2,20):s["round"]=i;ts.apply(s,u,a,[u],combat.log)
    assert r["progress"]["aid"]==8
def test_cooldown_affinity_once(monkeypatch):
    s=battle(monkeypatch,left_n=2,relationships=[{"members":["left0","left1"],"affinity":35,"together":20}]);u,t=s["units"][:2]
    assert ts.value(s,t,"morale")==6
    t["cooldowns"]={"old1":4,"old2":3};a=s["abilities"]["support_cooldown"];ts.apply(s,u,a,[t],combat.log);ts.apply(s,u,a,[t],combat.log)
    assert t["cooldowns"]=={"old1":3,"old2":3};assert ts.value(s,t,"morale")==8
def test_low_morale_floor(monkeypatch):
    s=battle(monkeypatch,{"initial":{"A":{"morale":0}}});a=s["units"][0];assert ts.regen(s,a,"focus")==-1
    for _ in range(10):ts.round_start(s,combat.log)
    assert ts.value(s,a,"morale")==1
    for i in range(2,9):s["round"]=i;ts.round_start(s,combat.log)
    assert ts.morale(s,a)==30 and "basic" in ids(s,a)
@pytest.mark.parametrize("kind,target",[("aid_delivered",3),("evacuation_completed",3),("withdrawal_completed",3),("protection_completed",3),("relay_completed",3),("morale_at_least",60),("supplies_at_least",10),("coordination_at_least",6)])
def test_nonviolent_goals_no_hp_and_replay(monkeypatch,kind,target):
    q={"objectives":[{"id":"goal_one","name":"Abstract service milestone","kind":kind,"target":target}],"allow_defeat":False,"negotiation":True}
    s=battle(monkeypatch,operation=q,left_n=2,right_n=2);hp=[u["hp"] for u in s["units"]];p=json.loads(json.dumps(s))
    for z in (s,p):combat.simulate(z);assert z["winner"]=="A" and z["operation"]["reason"]=="negotiated_objective" and [u["hp"] for u in z["units"]]==hp
    assert s["team_support"]==p["team_support"] and s["log"]==p["log"]
def test_diverse_thresholds_and_no_faction_preference(monkeypatch):
    s=battle(monkeypatch,left_n=5);a=s["units"][:5]
    for i,u in enumerate(a):u["faction_id"]="fictional_network_"+str(i)
    ts.setup(s,cfg(),{},combat.log);r=ts.row(s,"A")
    assert r["diversity"]==5 and r["diversity_thresholds"]==[2,3,4,5] and r["coordination"]==3 and r["diversity_mods"]["initiative"]==.03 and r["diversity_mods"]["status_resistance"]==.04
    for u in a:u["faction_id"]="fictional_network_single"
    ts.setup(s,cfg(),{},combat.log);r=ts.row(s,"A");assert r["diversity"]==1 and not r["diversity_thresholds"] and r["coordination"]==2
