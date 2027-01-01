"""Optional, scene-authoritative, symmetric and temporary environment effects."""
import copy,json
import pytest
from ud import combat,environment_hazards as hazards,world_rules
from ud.content import module_scope,read
from ud.rpg import foundation,finalize,local_bio

def hazard_raw():
    d={"name":"Test storm","description":"Mild exposure.","countermeasures":"Resistance and cleanse.",
       "status":"test_exposure","duration":2,"interval":3,"resistance_type":"melee","resource_penalty":1,
       "class_protection":{"medic":.4},"damage_modifiers":{"melee":.15}}
    return {"definitions":{"storm":d,"safe":{"name":"Safe","description":"Safe","countermeasures":"None"}},
            "scenes":{"warehouse":"storm","garage":"safe"}}

@pytest.fixture
def setup():
    status={"id":"test_exposure","name":"Exposure","kind":"negative","mods":{"initiative":-.1},"stack":1}
    clean={"id":"test_clean","name":"Clean","category":"support","target":"self","ap":0,"rank":1,"level":1,"cooldown":0,"accuracy":1,"critical":False,
           "classes":["brawler"],"effects":[{"op":"cleanse","power":1}]}
    definitions=read("status_effects")+[status]
    abilities=read("abilities")+[clean]
    with module_scope("underworld-dynasty",{"hazards":hazard_raw(),"status_effects":definitions,"abilities":abilities}):
        def character(seed,id,resist=0):
            b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
            st=finalize(b,local_bio(b));st["loadout"]=["test_clean"];st["abilities"]={"test_clean":1};st["passives"]=[]
            st["resistances"]["melee"]=resist
            return {"id":id,"name":id,"state":st}
        def battle(scene="warehouse",protected=False):
            a=character(103,"A",.80 if protected else 0);b=character(104,"B")
            s=combat.make_battle([a],[b],19,control="both",scene_condition=world_rules.scene_condition(scene))
            for u in s["units"]:u["stats"]["status_resistance"]=0;u["stats"]["resistance"]=0
            return s
        yield battle,definitions,abilities

def test_validation_rejects_bad_unknown_and_unbounded(setup):
    _,statuses,abilities=setup
    data={"hazards":hazard_raw(),"status_effects":statuses,"abilities":abilities,"classes":read("classes"),
          "species":read("species",{}),"damage_types":read("damage_types"),"prompts":read("prompts")}
    assert hazards.validate(data)["environment_hazards"]==2
    for broken in ("status","damage","interval","scene"):
        b=copy.deepcopy(data);h=b["hazards"]["definitions"]["storm"]
        if broken=="status":h["status"]="stunned"
        if broken=="damage":h["damage_modifiers"]["melee"]=.50
        if broken=="interval":h["interval"]=1
        if broken=="scene":b["hazards"]["scenes"]["weird"]="storm"
        with pytest.raises(ValueError):hazards.validate(b)

def test_symmetric_pulse_and_resistance_reduces_exposure(setup):
    build,*_=setup;s=build();u,v=s["units"]
    assert s["scene_condition"]["id"]=="storm"
    assert all(combat.has(x,"test_exposure") for x in (u,v))
    assert all(next(e for e in x["effects"] if e["id"]=="test_exposure")["source"]=="environment" for x in (u,v))
    assert len([e for e in s["log"] if e["kind"]=="environment_exposure"])==2
    protected=build(protected=True)
    assert not combat.has(protected["units"][0],"test_exposure") and combat.has(protected["units"][1],"test_exposure")
    assert protected["units"][0]["environment_protection"]>=.60
    # Cleanse is genuine, and exposure doesn't immediately recur during the same round.
    a=combat.active(s);combat.action(s,"test_clean",a["id"])
    assert not combat.has(a,"test_exposure")
    hazards.expose(s,a,combat.log);assert not combat.has(a,"test_exposure")
    while s["round"]<4 and s["status"]=="active":combat.action(s,"wait",combat.active(s)["id"])
    assert all(combat.has(x,"test_exposure") for x in s["units"])
    assert all(x["environment_exposure_round"]==4 for x in s["units"])
    # No repeated stacking for a single pulse; state resumes without reapplying.
    restored=json.loads(json.dumps(s));before=copy.deepcopy(restored["units"])
    hazards.expose_all(restored,combat.log);assert restored["units"]==before

def test_damage_and_resource_penalty_bounded_and_safe_zone(setup):
    build,*_=setup;s=build();u,v=s["units"]
    e={"op":"damage","power":1,"type":"melee"}
    amount=combat.estimate(s,u,v,e,1);clone=copy.deepcopy(s);clone.pop("scene_condition")
    assert combat.estimate(clone,clone["units"][0],clone["units"][1],e,1)*1.15==pytest.approx(amount)
    assert hazards.resource_penalty(s,u)==1
    u["trait_effects"]={};u["resources"]={"test":{"id":"test","name":"Test","color":"#000000","regen":2,"current":1,"max":10,"action_gain":0}}
    from ud import combat_resources
    combat_resources.regenerate(s,u,combat.log);assert u["resources"]["test"]["current"]==2
    safe=build("garage")
    assert safe["scene_condition"]["id"]=="safe" and not any(combat.has(x,"test_exposure") for x in safe["units"])
    assert hazards.resource_penalty(safe,safe["units"][0])==0 and hazards.damage_multiplier(safe,"melee")==1
    assert "scene_condition" not in build("nightclub")

def test_environment_source_is_not_a_character_kill(setup):
    build,*_=setup;s=build()
    # Existing DOT resolver can process an anonymous environment, without
    # awarding an environmental kill to either team or mutating the roster.
    s["statuses"]["test_exposure"]["dot"]=.05
    u=combat.active(s);u["hp"]=1;u["shield"]=0
    combat.start_turn(s)
    assert all(x["record"]["kills"]==0 for x in s["units"])
    assert s["status"]=="complete"
