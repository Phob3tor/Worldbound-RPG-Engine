"""Fictional bounded game resources and temporary support units."""
import copy
import pytest
from ud import combat_resources as R, combat_summons as S, combat

def config():
    return {"definitions":[{"id":"energy","name":"Energy","color":"#000000","max":10,"start":5,"regen":2,"regen_timing":"round"},{"id":"reserve","name":"Reserve","color":"#ffffff","max":10,"start":1,"regen":1}],"default":["energy","reserve"],"ap_mode":"both"}

def make_unit(id="A0",side="A",**extra):
    u={"id":id,"side":side,"stats":{},"ap":3,"hp":100,"effects":[],**extra}
    return R.assign_pools(u,config(),["energy","reserve"])

def log(s,kind,source,target,**kwargs):s.setdefault("log",[]).append({"kind":kind,"source":source,"target":target,**kwargs})

def test_resource_cost_transfer_round_upkeep():
    a,b=make_unit(),make_unit("A1")
    s={"round":1,"turn":0,"units":[a,b],"statuses":{"ward":{"kind":"positive","resource_condition":{"resource":"energy","min":3},"resource_upkeep":{"resource":"energy","amount":2,"timing":"round"}}},"resource_status_conditions":True}
    a["effects"]=[{"id":"ward"}]
    a["passive_effects"]=[{"op":"passive_mod","stat":"attack","power":.1,"resource_condition":{"resource":"energy","min":3}}];a["resource_passive_conditions"]=True
    assert R.active_passives(a) and R.active_statuses(s,a)
    action={"ap":3,"resource_costs":{"energy":4}}
    a["ap"]=2;assert not R.legal(a,action);a["ap"]=3;assert R.legal(a,action);R.spend(s,a,action,log)
    assert a["ap"]==0 and a["resources"]["energy"]["current"]==1 and not R.active_passives(a) and not R.active_statuses(s,a)
    b["resources"]["energy"]["current"]=9
    R.apply(s,a,b,{"op":"transfer_resource","resource":"energy","direction":"give","power":5},log)
    assert a["resources"]["energy"]["current"]==0 and b["resources"]["energy"]["current"]==10
    R.round_start(s,log);assert a["resources"]["energy"]["current"]==0
    s["round"]=2;a["habitat_matched"]=True;s["resource_habitat_regen"]={"energy":1};R.round_start(s,log)
    assert a["resources"]["energy"]["current"]==1 and a["effects"]
    R.round_start(s,log);assert a["resources"]["energy"]["current"]==1
    assert a["resources"]["reserve"]["current"]==1
    R.regenerate(s,a,log);assert a["resources"]["reserve"]["current"]==2
    s["round"]=3;a["habitat_matched"]=False;a["resources"]["energy"]["regen"]=0;R.round_start(s,log)
    assert not a["effects"] and a["resources"]["energy"]["current"]==1
    assert [x["kind"] for x in s["log"]].count("resource_status_expired")==1
    a.pop("resource_ap_mode");assert R.legal(a,{"ap":5,"resource_costs":{"energy":1}})

def test_evolution_resource_capacity_and_fractional_regen():
    u={"id":"A0","side":"A","stats":{},"hp":100}
    R.assign_pools(u,config(),["energy"],{"capacity":.15,"regeneration":.15})
    p=u["resources"]["energy"];assert p["max"]==12
    s={}
    gains=[]
    for _ in range(10):
        p["current"]=0;R.regenerate(s,u,log,"round");gains.append(p["current"])
    assert sum(gains)==23 and max(gains)==3

def test_invalid_resource_validation():
    base={"combat_resources":config(),"classes":[],"factions":{"factions":{}},"status_effects":[],"abilities":[]}
    assert R.validate_resources(base)
    bad=copy.deepcopy(base);bad["combat_resources"]["definitions"][0]["regen_timing"]="always"
    with pytest.raises(ValueError):R.validate_resources(bad)
    bad=copy.deepcopy(base);bad["status_effects"]=[{"kind":"positive","resource_upkeep":{"resource":"energy","amount":-1}}]
    with pytest.raises(ValueError):R.validate_resources(bad)
    bad=copy.deepcopy(base);bad["abilities"]=[{"category":"passive","effects":[{"op":"passive_mod","stat":"hp","power":.1,"resource_condition":{"resource":"energy","min":1}}]}]
    with pytest.raises(ValueError):R.validate_resources(bad)

def test_temporary_support_lifetime_owner_caps():
    t={"id":"mote","name":"Mote","archetype":"fixture","duration":2,"owner_death":"remove","order":"after_owner","stats":{"hp":.3,"attack":.3,"defense":.5,"initiative":.5},"damage_type":"signal","basic_action":"heal","basic_power":.1,"skills":[]}
    rules={"max_per_team":1,"max_per_owner":1,"max_total_per_team":2,"max_total_per_owner":1,"lifetime":"rounds","templates":[t]}
    u=make_unit();u.update(rank=1,level=1,summon_allowed=["mote"]);u["stats"].update(hp=100,attack=20,defense=20,initiative=20)
    s={"round":1,"units":[u],"summon_rules":rules,"summon_totals":{"A":0,"B":0},"summon_owner_totals":{}}
    ids=S.summon_units(s,u,"mote",3,log);assert ids==["AS1"]
    child=s["units"][-1];assert child["character"] is None and child["lifetime"]=="rounds"
    assert S.capacity(s,child,"mote")==S.capacity(s,u,"mote")==0
    assert S.order_ids(s,[child,u])==["A0","AS1"]
    s["round"]=2;S.advance_round(s,log);assert child["duration_remaining"]==2
    s["round"]=3;S.advance_round(s,log);S.advance_round(s,log);assert child["duration_remaining"]==1
    s["round"]=4;S.advance_round(s,log);assert child["hp"]==0 and S.capacity(s,u,"mote")==0
    assert len([e for e in s["log"] if e["kind"]=="summon_depart"])==1

def test_real_battle_snapshot_round_hooks(monkeypatch):
    from ud.rpg import foundation,finalize,local_bio
    # Authored optional rules on a real ordinary roster fixture.
    cfg=config()
    t={"id":"mote","name":"Mote","archetype":"brawler","duration":2,"owner_death":"remove","order":"after_owner","stats":{"hp":.3,"attack":.3,"defense":.5,"initiative":.5},"damage_type":"melee","basic_action":"heal","basic_power":.1,"skills":[]}
    rules={"max_per_team":1,"max_per_owner":1,"max_total_per_team":2,"max_total_per_owner":1,"lifetime":"rounds","templates":[t]}
    summon={"id":"fixture_summon","name":"Mote","category":"support","target":"self","ap":1,"cooldown":1,"accuracy":1,"critical":False,"classes":["brawler"],"level":1,"rank":1,"resource_costs":{"energy":2},"effects":[{"op":"summon","summon":"mote","power":1}]}
    read=combat.read;defs=combat.abilities
    monkeypatch.setattr(combat,"read",lambda k,default=None:cfg if k=="combat_resources" else rules if k=="summons" else read(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**defs(),summon["id"]:summon})
    def character(seed,id,skills):
        st=foundation(seed,overrides={"archetype":"brawler","rank":3});st["level"]=20
        st=finalize(st,local_bio(st));st["loadout"]=skills;st["abilities"]={k:1 for k in skills};st["passives"]=[]
        return {"id":id,"name":id,"state":st}
    s=combat.make_battle([character(5,"owner",[summon["id"]])],[character(7,"opponent",[])],33,control="both")
    assert s["resource_round_hooks"] and s["summon_round_hooks"]
    while combat.active(s)["id"]!="A0":combat.action(s,"wait",combat.active(s)["id"])
    combat.action(s,summon["id"],"A0")
    assert len(s["units"])==3
    child=combat.get(s,"AS1");owner=combat.get(s,"A0")
    assert owner["resources"]["energy"]["current"] in (3,5) and child["lifetime"]=="rounds"
    while s["round"]<2:combat.action(s,"wait",combat.active(s)["id"])
    assert s["order"].index("AS1")==s["order"].index("A0")+1
    while s["round"]<4:combat.action(s,"wait",combat.active(s)["id"])
    assert child["summon_departed"] and "AS1" not in s["order"]
    assert S.capacity(s,owner,"mote")==0
