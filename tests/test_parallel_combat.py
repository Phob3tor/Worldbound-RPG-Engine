"""Parallel resources, bounded temporary summons, combat snapshots and AI."""
import copy,json
from pathlib import Path
import pytest
from ud import combat,combat_resources as resources,combat_summons as summons
from ud.rpg import foundation,finalize,local_bio

def resource_rules():
    return {"definitions":[{"id":"mana","name":"Mana","color":"#0077ff","max":8,"start":5,"regen":1,"action_gain":0},{"id":"focus","name":"Focus","color":"#ff7700","max":6,"start":3,"regen":1,"action_gain":0}],"classes":{"brawler":["mana","focus"]},"default":[]}

def template(owner_death="remove"):
    return {"max_per_team":2,"max_per_owner":1,"max_total_per_team":3,"templates":[{"id":"test_wisp","name":"Wisp","archetype":"medic","duration":2,"owner_death":owner_death,"stats":{"hp":.5,"attack":.5,"defense":.7,"initiative":.8},"damage_type":"melee","basic_power":.85,"abilities":[]}]}

def ability(id,effects,costs=None,target="self",gains=None):
    a={"id":id,"name":id,"target":target,"category":"buff","ap":5,"cooldown":0,"accuracy":1,"critical":False,"classes":["brawler"],"level":1,"rank":1,"effects":effects}
    if costs is not None:a["resource_costs"]=costs
    if gains:a["resource_gains"]=gains
    return a

@pytest.fixture
def battle(monkeypatch):
    cfg=resource_rules();sm=template()
    defs={
        "call_wisp":ability("call_wisp",[{"op":"summon","summon":"test_wisp","power":1}],{"mana":2,"focus":1}),
        "spend_both":ability("spend_both",[{"op":"resource","resource":"mana","power":1}],{"mana":2,"focus":2},gains={"focus":1}),
        "steal_mana":ability("steal_mana",[{"op":"transfer_resource","resource":"mana","power":2}],{"focus":1},"enemy"),
        "drain_focus":ability("drain_focus",[{"op":"drain_resource","resource":"focus","power":2}],{"mana":1},"enemy"),
        "revive_test":ability("revive_test",[{"op":"revive","power":.2}],{"mana":1},"ally"),
    }
    read= combat.read;old= combat.abilities
    monkeypatch.setattr(combat,"read",lambda k,default=None:cfg if k=="combat_resources" else sm if k=="summons" else read(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**old(),**defs})
    def build():
        def character(seed,id):
            b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
            st=finalize(b,local_bio(b));st["loadout"]=list(defs);st["abilities"]={x:1 for x in defs};st["passives"]=[]
            return {"id":id,"name":id,"state":st}
        s=combat.make_battle([character(111,"A-owner"),character(112,"A-second")],[character(113,"B-owner")],91,control="both")
        s["order"]=["A0","B0","A1"];s["turn"]=0
        return s
    return build,defs,cfg,sm

def test_multi_cost_atomic_and_gain(battle):
    build,defs,*_=battle;s=build();u=combat.active(s)
    u["resources"]["mana"]["current"]=5;u["resources"]["focus"]["current"]=1
    assert "spend_both" not in [a["id"] for a in combat.available(s,u)]
    before=copy.deepcopy(u["resources"])
    with pytest.raises(ValueError):combat.action(s,"spend_both",u["id"])
    assert u["resources"]==before
    u["resources"]["focus"]["current"]=3;ap=u["ap"]
    combat.action(s,"spend_both",u["id"])
    assert u["resources"]["mana"]["current"]==4 and u["resources"]["focus"]["current"]==2
    assert u["ap"]==ap # explicit multi-cost replaces AP
    assert any(e.get("resource")=="mana" and e["delta"]==-2 for e in s["log"])

def test_transfer_drain_and_bounds(battle):
    build,defs,*_=battle;s=build();u=combat.active(s);t=combat.get(s,"B0")
    u["resources"]["mana"]["current"]=7;t["resources"]["mana"]["current"]=5
    resources.apply(s,u,t,defs["steal_mana"]["effects"][0],combat.log)
    assert u["resources"]["mana"]["current"]==8 and t["resources"]["mana"]["current"]==4
    resources.apply(s,u,t,{"op":"transfer_resource","resource":"mana","power":3,"direction":"give"},combat.log)
    assert u["resources"]["mana"]["current"]==5 and t["resources"]["mana"]["current"]==7
    resources.apply(s,u,t,defs["drain_focus"]["effects"][0],combat.log)
    assert t["resources"]["focus"]["current"]==1
    assert resources.change(t,"mana",-99)==-7 and resources.change(t,"missing",4)==0

def test_summon_cap_expiry_owner_death_and_no_revive(battle):
    build,defs,*_=battle;s=build();u=combat.active(s)
    combat.action(s,"call_wisp",u["id"])
    w=combat.get(s,"AS1")
    assert w["summon"] and w["character"] is None and w["owner_unit"]=="A0"
    assert w["id"] not in s["order"] # no mid-round insertion
    assert w in combat.valid_targets(s,combat.get(s,"B0"),combat.BASIC)
    assert not combat.can_revive(s,w) and summons.capacity(s,u,"test_wisp")==0
    assert summons.capacity(s,w,"test_wisp")==0
    # Second owner may summon another companion, then team cap reached.
    summons.summon_units(s,combat.get(s,"A1"),"test_wisp",3,combat.log)
    assert len([x for x in combat.live(s,"A") if x.get("summon")])==2
    combat.order(s);assert w["id"] in s["order"]
    summons.finish_turn(s,w,combat.log);assert w["duration_remaining"]==1
    summons.finish_turn(s,w,combat.log);assert w["summon_departed"] and w["hp"]==0 and w not in combat.live(s)
    assert w not in combat.valid_targets(s,u,defs["revive_test"])
    # Defeating owner removes active linked summons; killing summon does not count as a reward kill.
    summons.summon_units(s,u,"test_wisp",1,combat.log);w3=combat.get(s,"AS3")
    enemy=combat.get(s,"B0");before=enemy["record"]["kills"]
    combat.damage_raw(s,enemy,w3,10**9,"melee");assert w3["summon_departed"] and enemy["record"]["kills"]==before
    assert summons.capacity(s,u,"test_wisp")==0 # finite total cap
    second=combat.get(s,"A1");w2=combat.get(s,"AS2")
    combat.damage_raw(s,enemy,second,10**9,"melee")
    assert w2["summon_departed"] and enemy["record"]["kills"]==before+1

def test_ai_and_public_snapshot(battle):
    build,defs,*_=battle;s=build();u=combat.active(s)
    s["difficulty"]="expert"
    # Summon utility is considered by tactical AI, then actual combat proceeds.
    from ud.tactics import ranked_actions
    candidates=ranked_actions(s,u,combat.available,combat.valid_targets,combat.estimate,combat.val,combat.mods,combat.has)
    assert any(a=="call_wisp" and score>0 for score,a,t in candidates)
    combat.action(s,"call_wisp",u["id"]);public=combat.public_state(s)
    assert any(x.get("summon") for x in public["units"]) and "summon_rules" not in public
    assert all(x["resources"]["mana"]["current"]<=x["resources"]["mana"]["max"] for x in public["units"] if "resources" in x)
    combat.simulate(s,1000);assert s["status"]=="complete"
    report=combat.public_state(s)["combat_report"]
    assert any(u["character"] is None for u in report["summary"]["units"])
    assert max(s["summon_totals"].values())<=3

def test_validation_rejects_bad_costs_and_recursive_summon(battle):
    _,defs,rr,sm=battle
    data={"combat_resources":rr,"summons":sm,"classes":[{"id":"brawler"},{"id":"medic"}],"factions":{"factions":{"test":{"id":"test"}}},"abilities":list(defs.values()),"damage_types":["melee"]}
    resources.validate_resources(data);summons.validate_summons(data)
    broken=copy.deepcopy(data);broken["abilities"][0]["resource_costs"]={"nonexistent":2}
    with pytest.raises(ValueError):resources.validate_resources(broken)
    broken=copy.deepcopy(data);broken["summons"]["templates"][0]["abilities"]=["call_wisp"]
    with pytest.raises(ValueError):summons.validate_summons(broken)

def test_persistent_summon_still_cannot_win_after_party_defeat(battle):
    build,_,_,sm=battle;sm["templates"][0]["owner_death"]="persist"
    s=build();u=combat.get(s,"A0");enemy=combat.get(s,"B0")
    summons.summon_units(s,u,"test_wisp",1,combat.log);w=combat.get(s,"AS1")
    combat.damage_raw(s,enemy,u,10**9,"melee")
    assert w["hp"]>0 and not combat.check_end(s)
    combat.damage_raw(s,enemy,combat.get(s,"A1"),10**9,"melee")
    assert combat.check_end(s) and s["winner"]=="B" and w["summon_departed"]

def test_support_summon_heal_and_duration(battle):
    build,_,_,sm=battle;sm["templates"][0].update(basic_action="heal",basic_power=.18)
    s=build();u=combat.get(s,"A0")
    summons.summon_units(s,u,"test_wisp",1,combat.log);w=combat.get(s,"AS1")
    u["hp"]=u["max_hp"]//2;before=u["hp"]
    s["order"]=[w["id"],"B0","A0","A1"];s["turn"]=0
    a=next(x for x in combat.available(s,w) if x["id"]=="basic")
    assert a["target"]=="ally" and a["effects"][0]["op"]=="heal"
    combat.action(s,"basic",u["id"])
    assert u["hp"]>before and w["record"]["healing"]>0 and w["duration_remaining"]==1

def test_boss_can_summon_and_drain_resources(battle):
    build,_,_,_=battle;s=build();u=combat.get(s,"B0");victim=combat.get(s,"A0")
    from ud.bosses import boss_turn
    s["mode"]="boss";s["boss"]={"boss_unit":u["id"],"turns":0,"countdown":1,"phase":1,"phase_name":"Call","telegraph":"Call","phases":[{"mechanic":"summon","power":1,"summon":"test_wisp"}]}
    boss_turn(s,u,combat.damage_raw,combat.heal_raw)
    assert combat.get(s,"BS1")["owner_unit"]=="B0"
    before=victim["resources"]["mana"]["current"]
    s["boss"].update(countdown=1,phases=[{"mechanic":"resource_drain","power":2,"resource":"mana"}])
    boss_turn(s,u,combat.damage_raw,combat.heal_raw)
    assert victim["resources"]["mana"]["current"]==max(0,before-2)

def test_race_and_class_resource_assignment_with_stat_bonuses(monkeypatch):
    cfg=resource_rules();cfg["classes"]["brawler"]=["mana"];cfg["groups"]={"faction":{"humans":["focus"]}}
    from ud import groupings
    monkeypatch.setattr(groupings,"groups_for",lambda b:{"faction":"humans"})
    u={"stats":{"resource_max:mana":3,"resource_start:mana":4,"resource_regen:mana":5}}
    resources.assign(u,{"archetype":"brawler"},cfg)
    assert set(u["resources"])=={"mana","focus"}
    assert u["resources"]["mana"]["max"]==11 and u["resources"]["mana"]["current"]==9 and u["resources"]["mana"]["regen"]==5

def test_summon_only_signature_is_snapshotted_and_usable(battle):
    build,defs,rr,sm=battle
    skill={"id":"summon_skill_test_wisp","name":"Wisp Mend","target":"ally","category":"support","ap":2,"cooldown":1,"accuracy":1,"critical":False,"effects":[{"op":"heal","power":.2}]}
    sm["templates"][0]["skills"]=[skill]
    data={"combat_resources":rr,"summons":sm,"classes":[{"id":"brawler"},{"id":"medic"}],"factions":{"factions":{"test":{"id":"test"}}},"abilities":list(defs.values()),"damage_types":["melee"]}
    summons.validate_summons(data)
    broken=copy.deepcopy(data);broken["summons"]["templates"][0]["skills"][0]["effects"]=[{"op":"summon","summon":"test_wisp","power":1}]
    with pytest.raises(ValueError):summons.validate_summons(broken)
    s=build();u=combat.get(s,"A0")
    assert skill["id"] not in u["abilities"]
    summons.summon_units(s,u,"test_wisp",1,combat.log);w=combat.get(s,"AS1")
    assert skill["id"] in w["abilities"]
    u["hp"]=u["max_hp"]//2;before=u["hp"]
    s["order"]=[w["id"],"B0","A0","A1"];s["turn"]=0
    combat.action(s,skill["id"],u["id"])
    assert u["hp"]>before and w["record"]["uses"][skill["id"]]==1
