"""Generic opt-in anatomy invariants against real engine data and combat."""
import copy
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible
from ud.compatibility import candidates
from ud import anatomy as A,combat,gear_rules,world_rules,synergies

@pytest.fixture
def pack():
    d=copy.deepcopy(get_module("modern-horror")["data"])
    scenes=list(d["prompts"]["catalog"]["scenes"])[:2-0]
    slots=d["gear_rules"]["slots"]
    d["status_effects"].append({"id":"fixture_burrowed","name":"Fixture Burrowed","kind":"positive","stack":1,"mods":{}})
    d["anatomy"]={"enabled":True,"types":{
        "ground":{"name":"Ground","allowed_slots":slots,"allowed_movements":["run","burrow"]},
        "air":{"name":"Flying","allowed_slots":slots,"allowed_movements":["fly"]}},
        "sizes":{"tiny":{"name":"Tiny","modifiers":{"initiative":.10,"evasion":.04,"defense":-.06}},
                 "huge":{"name":"Huge","modifiers":{"initiative":-.085,"defense":.10,"status_resistance":.05}}},
        "movements":{"run":{"name":"Run","modifiers":{}},"fly":{"name":"Fly","ground_mitigation":.22},"burrow":{"name":"Burrow","withdraw_status":"fixture_burrowed"}},
        "habitats":{"home":{"name":"Home","scene_ids":[scenes[0]],"matched_modifiers":{"initiative":.04},"movement_bonuses":{"fly":{"evasion":.015}}},
                    "away":{"name":"Away","scene_ids":[scenes[1]],"matched_modifiers":{"defense":.03}}},
        "class_requirements":{}}
    for fid,p in d["species"].items():
        for i,v in enumerate(p["subtypes"]):
            air=i%2==1
            v.update(taxon_id="fixture_"+fid,taxon_name="Fixture "+fid,variant_kind="breed" if air else "species",scientific_name="Fixture testus",
                     anatomy_id="air" if air else "ground",size_id="tiny" if air else "huge",movement_ids=["fly"] if air else ["run","burrow"],
                     habitat_ids=["away"] if air else ["home"],natural_slots=[slots[-1] if air else slots[0]] if fid==next(iter(d["species"])) and i<2 else slots)
    d["synergies"].append({"id":"fixture_mixed","name":"Fixture mixed","description":"Two creatures with different locomotion.","anatomy_conditions":{"movement":{"distinct":2},"size":{"distinct":2}},"effects":[{"type":"stat","stat":"initiative","power":.02}]})
    A.validate(d)
    return d

def character(seed,fid,sub,cl=None):
    ov={"faction_id":fid,"subtype":sub,"rank":2}
    if cl:ov["archetype"]=cl
    b=foundation(seed,"custom",ov);b["level"]=10
    s=finalize(b,local_bio(b))
    return {"id":str(seed),"name":"Fixture "+str(seed),"state":s}

def test_taxonomy_class_ability_and_natural_slots(pack):
    fid=next(iter(pack["species"]));ground,air=pack["species"][fid]["subtypes"][:2]
    # Restrict one variant to one actual legal class, intersected with existing matrix.
    with module_scope("modern-horror",pack):
        legal=candidates(fid,ground["id"],data=pack)
        cl=next(iter(legal))
        ground["allowed_classes"]=[cl]
        assert list(candidates(fid,ground["id"],data=pack))==[cl]
        a=character(100,fid,ground["id"],cl)["state"];b=character(101,fid,air["id"])["state"]
        assert a["anatomy_version"]==1 and A.facts(a)["movement_ids"]==["run","burrow"] and A.facts(b)["size_id"]=="tiny"
        assert a["age_phase"] in A.PHASES
        A.validate_state(a)
        forged={**a,"movement_ids":["fly"]}
        with pytest.raises(ValueError):A.validate_state(forged)
        req={"id":"fixture_air","movements":["fly"]}
        assert not ability_compatible(a,req,allow_legacy=True) and ability_compatible(b,req)
        slots=pack["gear_rules"]["slots"]
        item=gear_rules.roll_gear(123,force_slot=slots[-1])
        assert not gear_rules.compatible_gear(item,a,slots[-1])
        for seed in range(10):
            item=gear_rules.roll_gear(seed,wearers=[a])
            assert any(gear_rules.compatible_gear(item,a,k) for k in gear_rules.allowed_slots(item))
            assert item["slot"]==slots[0]

def test_bounded_size_habitat_flight_and_burrow(pack):
    fid=next(iter(pack["species"]));ground,air=pack["species"][fid]["subtypes"][:2]
    scene=list(pack["prompts"]["catalog"]["scenes"])[0]
    with module_scope("modern-horror",pack):
        a=character(42,fid,ground["id"]);b=character(43,fid,air["id"]);c=character(44,fid,ground["id"])
        # Hold identical base statistics and change only the authored variant.
        st=copy.deepcopy(a["state"]);st["subtype"]=air["id"];A.assign(st)
        huge=stats(a["state"]);tiny=stats(st)
        assert tiny["initiative"]>huge["initiative"] and tiny["defense"]<huge["defense"]
        assert tiny["initiative"]/huge["initiative"]<1.3 and huge["defense"]/tiny["defense"]<1.3
        s=combat.make_battle([a,b],[c,b],10,scene_condition=world_rules.scene_condition(scene))
        assert s["habitat"]["id"]=="home"
        u,t,z=s["units"][0],s["units"][3],s["units"][2]
        assert u["habitat_matched"] and not t["habitat_matched"] and t["habitat_mods"]["evasion"]>0
        # Same actual estimate, only grounded flag differs.
        effect={"op":"damage","power":1,"type":next(iter(pack["damage_types"]))}
        test={"id":"fixture_test","target":"enemy","effects":[effect],"grounded":False}
        s["abilities"]["fixture_test"]=test
        normal=combat.estimate(s,u,t,effect,1,"fixture_test")
        test["grounded"]=True
        ground_damage=combat.estimate(s,u,t,effect,1,"fixture_test")
        assert ground_damage==pytest.approx(normal*.78)
        # One positive status withdraws only while another target can be hit.
        combat.apply_status(s,z,z,{"op":"status","status":"fixture_burrowed","duration":2,"chance":1})
        assert A.withdrawn(z)
        assert z not in combat.valid_targets(s,u,test)
        assert z in combat.valid_targets(s,u,{**test,"movement_counter":True})
        assert z in combat.valid_targets(s,u,{**test,"target":"all_enemies"})
        t["hp"]=0;assert z in combat.valid_targets(s,u,test)
        # Air unit cannot acquire the configured burrow status.
        combat.apply_status(s,s["units"][1],s["units"][1],{"op":"status","status":"fixture_burrowed","duration":2})
        assert not A.withdrawn(s["units"][1])
        assert any(x["id"]=="fixture_mixed" for x in s["synergies"]["A"]["active"])
        assert not synergies._anatomy_match({"movement":{"distinct":2}},[u])  # one animal, two movement IDs

def test_legacy_modules_have_no_anatomy():
    with module_scope("underworld-dynasty"):
        st=foundation(341,"standard")
        assert not A.config() and not A.facts(st) and "anatomy_version" not in st
        assert A.gear_slot_allowed(st,["armor"]) and A.ability_allowed(st,{"id":"legacy"})
        A.validate_state(st)
