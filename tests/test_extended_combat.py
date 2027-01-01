"""Bounded opt-in combat extensions: execution, AI and validation."""
import copy,json
import pytest
from ud import combat,combat_extended as ext
from ud.rpg import foundation,finalize,local_bio

def skill(id,effects,target="self",**extra):
    return {"id":id,"name":id,"target":target,"category":"buff","ap":0,"cooldown":0,"accuracy":1,"critical":False,"classes":["brawler"],"level":1,"rank":1,"effects":effects,**extra}

@pytest.fixture
def scenario(monkeypatch):
    strike={"op":"damage","type":"melee","power":.1}
    defs={a["id"]:a for a in [
        skill("burst",[strike,strike],"all_enemies",category="damage",tags=["power"]),
        skill("borrow",[{"op":"mimic","power":1,"duration":2}],"enemy"),
        skill("enemy_bolt",[strike],"enemy",category="damage",copyable=True,resource_costs={"test":5},resource_gains={"test":1}),
        skill("speed",[{"op":"extra_action","power":1,"to":"self"}]),
        skill("speed_again",[{"op":"extra_action","power":1}]),
        skill("change_shape",[{"op":"shapeshift","power":1,"form":"beast","duration":2}]),
        skill("claw",[strike],"enemy",category="damage"),
        skill("martial",[strike],"enemy",category="damage",tags=["martial"]),
        skill("reaction",[{"op":"passive_reflect","power":.1}],"self",category="passive",ability_type="reaction"),
    ]}
    rule={"id":"impact","name":"Impact","required_statuses":["marked"],"damage_types":["melee"],"require_partner":True,"bonus_damage":.2,"effects":[{"op":"damage","type":"melee","power":.1}],"consume_statuses":["marked"],"cooldown":1,"max_per_turn":1}
    cfg={"max_combo_chain":2,"status_combos":[rule,{**rule,"id":"second","cooldown":0,"max_per_turn":2}],
         "forms":[{"id":"beast","name":"Beast","mods":{"attack":.2},"abilities":["claw"],"replace_abilities":True}]}
    status=[{"id":"marked","kind":"negative"},{"id":"muted","kind":"negative","suppress_tags":["power"]}]
    read=combat.read;old=combat.abilities
    monkeypatch.setattr(combat,"read",lambda k,default=None:cfg if k=="combat_rules" else read(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**old(),**defs})
    def build():
        def c(seed,id,skills):
            b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
            st=finalize(b,local_bio(b));st["loadout"]=skills;st["abilities"]={x:1 for x in skills};st["passives"]=[]
            return {"id":id,"name":id,"state":st}
        a=[c(111,"A-owner",["burst","borrow","speed","speed_again","change_shape","martial"]),c(112,"A-second",[])]
        b=[c(113,"B-owner",["enemy_bolt"]),c(114,"B-second",[])]
        s=combat.make_battle(a,b,91,control="both")
        s["order"]=["A0","B0","B1","A1"];s["turn"]=0
        for u in s["units"]:u.update(hp=10000,max_hp=10000);u["stats"].update(accuracy=5,evasion=0)
        s["statuses"].update({x["id"]:x for x in status})
        ext.begin_turn(s,combat.active(s));return s
    return build,defs,cfg,status

def ids(s,u):return {a["id"] for a in combat.available(s,u)}
def mark(t,source="A1"):t["effects"].append({"id":"marked","turns":3,"source":source})
def next_a(s):
    while combat.active(s)["id"]!="A0":combat.action(s,"wait",combat.active(s)["id"])

def test_combos_consumption_partner_chain_and_cooldown(scenario):
    build,defs,*_=scenario;s=build();u=combat.active(s);t=combat.get(s,"B0");t2=combat.get(s,"B1")
    e=defs["burst"]["effects"][0];mark(t,"A0")
    assert not ext.matches(s,u,t,e,"burst")
    t["effects"]=[];mark(t);mark(t2)
    assert [r["id"] for r,_ in ext.matches(s,u,t,e,"burst")]==["impact"]
    assert combat.estimate(s,u,t,e,1,"burst")>combat.estimate(s,u,t,e,1,include_extended=False)
    replay=json.loads(json.dumps(s));combat.action(s,"burst","B0");combat.action(replay,"burst","B0")
    assert s["last_events"]==replay["last_events"]
    procs=[x for x in s["log"] if x["kind"]=="combo"]
    assert len(procs)==2 and {x["combo"] for x in procs}=={"impact","second"}
    assert u["combo_chain_used"]==2 and all(not combat.has(t,"marked") for t in (t,t2))
    next_a(s);mark(t)
    assert [r["id"] for r,_ in ext.matches(s,u,t,e,"burst")]==["second"]

def test_extra_action_no_second_tick_and_no_chain(scenario):
    build,*_=scenario;s=build();u=combat.active(s);u["effects"]=[{"id":"marked","turns":3,"source":"B0"}]
    u["resources"]={"test":{"id":"test","name":"Test","color":"#000000","max":10,"current":1,"regen":0,"action_gain":1}}
    s["abilities"]["martial"]={**s["abilities"]["martial"],"resource_gains":{"test":2}}
    combat.action(s,"speed","A0")
    assert combat.active(s) is u and u["in_extra_action"] and u["effects"][0]["turns"]==3
    assert u["cooldowns"]["speed"]==1 and "speed_again" not in ids(s,u)
    with pytest.raises(ValueError):combat.action(s,"speed_again","A0")
    assert u["resources"]["test"]["current"]==2
    combat.action(s,"martial","B0")
    assert u["resources"]["test"]["current"]==4 # explicit gains work; no second automatic gain
    assert combat.active(s) is not u and not u["in_extra_action"] and u["effects"][0]["turns"]==2
    next_a(s);assert "speed_again" in ids(s,u)
    s["round_limit"]=3
    combat.simulate(s,1000);assert s["status"]=="complete"

def test_mimic_copy_cost_level_expiry_and_target(scenario):
    build,defs,*_=scenario;s=build();u=combat.active(s);t=combat.get(s,"B0")
    u["ability_levels"]["enemy_bolt"]=5;t["last_ability"]="enemy_bolt"
    assert [x["id"] for x in combat.valid_targets(s,u,defs["borrow"])]==["B0"]
    original=list(u["abilities"])
    combat.action(s,"borrow","B0");assert u["temporary_copy"]["turns"]==2
    next_a(s);a=next(x for x in combat.available(s,u) if x["id"]=="enemy_bolt")
    assert a["copied"] and a["ap"]==3 and "resource_costs" not in a and "resource_gains" not in a
    assert ext.ability_level(s,u,"enemy_bolt")==1
    combat.action(s,"enemy_bolt","B0");assert u["temporary_copy"]["turns"]==1
    next_a(s);combat.action(s,"wait","A0");assert u["abilities"]==original and not u.get("temporary_copy")

def test_shape_replacement_and_suppression(scenario):
    build,defs,*_=scenario;s=build();u=combat.active(s);attack=combat.val(s,u,"attack")
    u["effects"]=[{"id":"muted","turns":1,"source":"B0"}]
    assert "burst" not in ids(s,u) and {"basic","wait","martial"}<=ids(s,u)
    combat.action(s,"change_shape","A0");assert combat.val(s,u,"attack")>attack and u["temporary_form"]["turns"]==2
    next_a(s);assert {"basic","wait","claw"}==ids(s,u)
    combat.action(s,"claw","B0");next_a(s);combat.action(s,"wait","A0")
    assert not u.get("temporary_form") and combat.val(s,u,"attack")==attack and "burst" in u["abilities"]

def test_validation_rejects_recursive_or_excessive(scenario):
    _,defs,cfg,status=scenario
    data={"combat_rules":cfg,"abilities":list(defs.values()),"status_effects":status,"damage_types":["melee"]}
    assert ext.validate(data)
    for mutate in [
        lambda d:d["combat_rules"].update(max_combo_chain=4),
        lambda d:d["combat_rules"]["forms"][0].update(abilities=["borrow"]),
        lambda d:d["combat_rules"]["status_combos"][0].update(effects=[{"op":"extra_action","power":1}]),
        lambda d:next(a for a in d["abilities"] if a["id"]=="borrow").update(copyable=True),
    ]:
        broken=copy.deepcopy(data);mutate(broken)
        with pytest.raises(ValueError):ext.validate(broken)

def test_native_passives_deduplicate_and_reactions_are_bounded(scenario,monkeypatch):
    build,defs,*_=scenario
    monkeypatch.setattr(combat,"innate_passives",lambda st:["reaction"])
    b=foundation(42,overrides={"archetype":"brawler","rank":3})
    st=finalize(b,local_bio(b));st["passives"]=["reaction"];st["abilities"]["reaction"]=1
    unit=combat.make_unit({"id":"test","name":"test","state":st},"A",0,"mid",defs)
    assert [x for x in unit["passive_effects"] if x["op"]=="passive_reflect"]==[{"op":"passive_reflect","power":.1}]
    s=build();u=combat.active(s);t=combat.get(s,"B0")
    u["effects"]=[{"id":"muted","turns":2,"source":"B0"}]
    assert "burst" not in ids(s,u) and "martial" in ids(s,u)
    combat.action(s,"martial","B0")
    # Reflect from a passive isn't an active power and doesn't recurse.
    hits=[e for e in s["last_events"] if e["kind"]=="damage"]
    assert len(hits)==2 and hits[0]["actor"]=="A0" and hits[1]["actor"]=="B0"

def test_full_auto_simulation_honors_100_round_cap_with_extra_actions(scenario,monkeypatch):
    build,*_=scenario;s=build();template=combat.active(s)
    s["units"]=[]
    for side in ("A","B"):
        for i in range(5):
            u=copy.deepcopy(template);u.update(id=f"{side}{i}",character=f"{side}-{i}",side=side,abilities=["speed"],ability_levels={"speed":1})
            u["stats"]["initiative"]=50
            u["cooldowns"]={};s["units"].append(u)
    s["round_limit"]=100
    combat.order(s);s["turn"]=0;count=0
    def choose(s):
        nonlocal count
        count+=1;u=combat.active(s)
        a="speed" if "speed" in ids(s,u) else "wait"
        return combat.action(s,a,u["id"])
    monkeypatch.setattr(combat,"ai",choose)
    combat.simulate(s,1000)
    assert s["status"]=="complete" and s["winner"]=="draw" and s["round"]==100
    assert 1000<count<=2000
