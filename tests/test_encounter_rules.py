"""Finite declarative encounter rules: validation, combat integration, replay."""
import copy,json
import pytest
from ud import combat,encounter_rules as rules
from ud.rpg import foundation,finalize,local_bio

def rule(id,priority,**kw):
    return {"id":id,"name":id,"description":"A bounded fictional rule.","duration":2,"priority":priority,"mods":{"initiative":.10},**kw}

def cfg():
    return {"initial_stability":70,"round_delta":-10,"max_active":2,"max_layers":6,"individual_round_delta":-5,
        "stability_affinity":{"brawler":"stable"},
        "rules":[rule("light",1),rule("dark",9,conflicts=["light"],mods={"initiative":-.12},trigger={"stability_max":60}),
                 rule("echo",8,echo_damage=.20),rule("silence",11,blocked_statuses=["stunned"])]}

def snapshot(monkeypatch,config=None,layers=None,overrides=None,boss=None):
    config=config or cfg();layers=layers or {}
    scene="test-scene"
    r= combat.read;ab= combat.abilities
    skill={"id":"control_stability","name":"Control","category":"buff","target":"self","ap":1,"rank":1,"level":1,"cooldown":1,"accuracy":1,"critical":False,
           "classes":["brawler"],"effects":[{"op":"ap","power":1}],"encounter_effect":{"stability_delta":20,"individual_delta":20,"counter":"dark","activate":"light"}}
    monkeypatch.setattr(combat,"read",lambda k,default=None:
        {"encounter":config,"revive_cap":1} if k=="combat_rules" else layers if k=="encounter_layers" else r(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**ab(),skill["id"]:skill})
    def c(seed,name):
        b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
        st=finalize(b,local_bio(b));st["loadout"]=[skill["id"]];st["abilities"]={skill["id"]:1};st["passives"]=[]
        return {"id":name,"name":name,"state":st}
    s=combat.make_battle([c(111,"x")],[c(112,"y")],91,control="both",scene_condition={"scene":scene},encounter_setup=overrides,boss_setup=boss,mode="boss" if boss else "arena")
    s["order"]=["A0","B0"];s["turn"]=0
    return s

def active(s):return {x["id"] for x in s["encounter"]["active_rules"]}
def events(s,kind):return [x for x in s["log"] if x["kind"]==kind]
def test_conflict_priority_duration_and_telegraph(monkeypatch):
    s=snapshot(monkeypatch,overrides={"rules":["light","echo"]})
    d=s["encounter"];assert active(s)=={"light","echo"}
    assert not rules.activate(s,"light",combat.log)
    s["round"]=2;rules.round_start(s,combat.log)
    assert d["stability"]==60 and any(x["id"]=="dark" and x["round"]==3 for x in d["pending_rules"])
    # The pending rule never changes the current-round modifiers.
    assert "dark" not in active(s)
    s["round"]=3;rules.round_start(s,combat.log)
    assert active(s)=={"dark"}
    assert not rules.activate(s,"light",combat.log)
    assert rules.activate(s,"silence",combat.log)
    assert not rules.activate(s,"echo",combat.log)
    assert len(active(s))==2
    assert rules.blocked_status(s,s["units"][0],"stunned")
    s["round"]=5;rules.round_start(s,combat.log);assert not active(s)
    assert not rules.blocked_status(s,s["units"][0],"stunned")
    assert len(events(s,"encounter_rule_start"))==4

def test_stability_ability_counters_and_replays(monkeypatch):
    s=snapshot(monkeypatch,overrides={"stability":95,"rules":["dark"]})
    clone=json.loads(json.dumps(s))
    for obj in [s,clone]:combat.action(obj,"control_stability","A0")
    assert s["last_events"]==clone["last_events"]
    assert s["encounter"]==clone["encounter"] and active(s)=={"light"}
    assert s["encounter"]["stability"]==100 and s["units"][0]["stability"]==90
    assert s["units"]==clone["units"]
    public=combat.public_state(s)["encounter"]
    assert "definitions" not in public and "layers" not in public and public["active_rules"][0]["remaining"]==2
    # Rule cannot be repeatedly generated without bound by authored ability.
    for i in range(10):
        rules._remove(s,"light",combat.log,"test")
        rules.activate(s,"light",combat.log)
    assert s["encounter"]["activations"]["light"]==3

def test_round_layer_and_false_awakening_are_monotone(monkeypatch):
    layers={"test-scene":[{"name":"Surface","background":"test-scene"},{"name":"Deep","background":"deep","trigger_round":2,"rules":["echo"]},
                         {"name":"Deeper","background":"final","false_awakening":True,"hp_fraction":.25,"rules":["dark"]}]}
    s=snapshot(monkeypatch,layers=layers)
    assert s["encounter"]["layer"]==0 and events(s,"encounter_layer_warning")
    s["round"]=2;rules.round_start(s,combat.log);assert s["encounter"]["layer"]==1 and s["encounter"]["background"]=="deep"
    target=s["units"][1];target["hp"]=0
    assert not combat.check_end(s) and target["hp"]==round(target["max_hp"]*.25)
    assert s["encounter"]["layer"]==2 and s["encounter"]["background"]=="final"
    assert len(events(s,"false_awakening"))==1
    target["hp"]=0;assert combat.check_end(s)
    assert s["winner"]=="A" and len(events(s,"false_awakening"))==1

def test_echo_is_bounded_and_does_not_reenter(monkeypatch):
    s=snapshot(monkeypatch,overrides={"rules":["echo"]})
    a,b=s["units"];a["stats"]["accuracy"]=100;b["stats"]["evasion"]=0
    b["hp"]=b["max_hp"]=100000
    # Two strikes in one action should produce at most one echo.
    s["abilities"]["basic"]["effects"]*=2
    combat.action(s,"basic","B0")
    echo=events(s,"encounter_echo")
    assert len(echo)==1
    hits=[e for e in events(s,"damage") if e["actor"]=="A0"]
    assert len(hits)==3 and hits[1]["amount"]<=round(hits[0]["amount"]*.20)

def test_legacy_replay_has_no_encounter_state():
    def c(seed):
        x=foundation(seed,overrides={"archetype":"brawler","rank":1})
        return {"id":str(seed),"name":str(seed),"state":finalize(x,local_bio(x))}
    s=combat.make_battle([c(11)],[c(12)],19)
    assert "encounter" not in s and all("stability" not in x for x in s["units"])
    clone=json.loads(json.dumps(s))
    combat.simulate(s);combat.simulate(clone)
    assert s["log"]==clone["log"] and s["winner"]==clone["winner"]

def test_config_validation_rejects_bad_data():
    from ud.module_registry import get_module
    data=copy.deepcopy(get_module("underworld-dynasty")["data"])
    data["combat_rules"]={**data.get("combat_rules",{}),"encounter":cfg()}
    rules.validate(data)
    for mutate in [
        lambda d:d["combat_rules"]["encounter"].update(max_layers=100),
        lambda d:d["combat_rules"]["encounter"]["rules"][0].update(duration=100),
        lambda d:d["combat_rules"]["encounter"]["rules"][0].update(echo_damage=.9),
        lambda d:d["combat_rules"]["encounter"]["rules"][0].update(conflicts=["hallucinated"]),
        lambda d:d["combat_rules"]["encounter"]["rules"][0].update(trigger={"stability_max":-1}),
        lambda d:d["abilities"][0].update(encounter_effect={"arbitrary_code":"yes"}),
    ]:
        bad=copy.deepcopy(data);mutate(bad)
        with pytest.raises(ValueError):rules.validate(bad)

def test_invalid_override_rejected(monkeypatch):
    for override in [{"stability":101},{"rules":["unknown"]},{"resources":{"unknown":5}},{"allowed_forms":["unknown"]}]:
        with pytest.raises(ValueError):snapshot(monkeypatch,overrides=override)

def test_boss_phase_changes_layer_and_false_awakening_preserves_final_floor(monkeypatch):
    def p(i,threshold):return {"name":"Phase "+str(i),"description":"Stage","telegraph":"Attention","threshold":threshold,"mechanic":"strike","power":.05}
    boss={"id":"dream_test","name":"Dream Test","color":"#fff000","hp_factor":1,"attack_factor":1,"phases":[p(1,1.),p(2,.50),p(3,.25)],"set_id":"none","set_name":"None"}
    tier={"id":"street","label":"Street","tier_rules":{"hp":1,"attack":1}}
    layers={"test-scene":[{"name":"Surface","background":"test-scene"},{"name":"Reflection","background":"mirror","boss_phase":2,"rules":["echo"]},
                         {"name":"Last","background":"last","boss_phase":3},{"name":"False ending","background":"false","false_awakening":True}]}
    s=snapshot(monkeypatch,layers=layers,boss=(boss,tier))
    a,b=s["units"];b["shield"]=0
    combat.damage_raw(s,a,b,b["max_hp"]*10,"melee")
    assert s["boss"]["phase"]==2 and s["encounter"]["layer"]==1
    combat.damage_raw(s,a,b,b["max_hp"]*10,"melee")
    assert s["boss"]["phase"]==3 and s["encounter"]["layer"]==2
    combat.damage_raw(s,a,b,b["max_hp"]*10,"melee");assert s["boss"]["defeated"]
    assert not combat.check_end(s) and not s["boss"]["defeated"]
    assert 0<b["hp"]<=round(b["max_hp"]*.25) and s["encounter"]["layer"]==3
    combat.damage_raw(s,a,b,b["max_hp"]*10,"melee")
    assert combat.check_end(s) and s["winner"]=="A" and len(events(s,"false_awakening"))==1

def test_reverse_order_changes_next_round_not_current_turn(monkeypatch):
    config=cfg();config["rules"][0]["initiative_order"]="reverse"
    s=snapshot(monkeypatch,config=config)
    a,b=s["units"];a["stats"]["initiative"]=200;b["stats"]["initiative"]=10
    combat.order(s);assert s["order"]==["A0","B0"]
    assert rules.activate(s,"light",combat.log)
    assert s["order"]==["A0","B0"]
    combat.order(s);assert s["order"]==["B0","A0"]
    rules._remove(s,"light",combat.log,"countered")
    combat.order(s);assert s["order"]==["A0","B0"]

def test_action_resource_gain_capped_and_only_for_matching_operations(monkeypatch):
    config=cfg()
    for r in config["rules"][:2]:r["action_resources"]=[{"resource":"focus","amount":2,"ops":["shield"]}]
    config["rules"][1]["conflicts"]=[]
    s=snapshot(monkeypatch,config=config,overrides={"rules":["light","dark"]})
    u=s["units"][0]
    u["resources"]={"focus":{"current":1,"max":5,"name":"Focus","regen":0,"action_gain":0}}
    rules.action_resource_gain(s,u,{"effects":[{"op":"ap","power":1}]},combat.log)
    assert u["resources"]["focus"]["current"]==1
    rules.action_resource_gain(s,u,{"effects":[{"op":"shield","power":.2},{"op":"shield","power":.1}]},combat.log)
    assert u["resources"]["focus"]["current"]==3

def test_starting_at_later_layer_executes_opening_without_false_awakening(monkeypatch):
    layers={"test-scene":[{"id":"surface","name":"Surface","background":"test-scene"},{"id":"deep","name":"Deep","background":"deep","false_awakening":True,"rules":["echo"]}]}
    s=snapshot(monkeypatch,layers=layers,overrides={"layer":"deep"})
    assert s["encounter"]["layer_count"]==1 and s["encounter"]["layer_name"]=="Deep"
    assert active(s)=={"echo"} and not events(s,"false_awakening")
    s["units"][1]["hp"]=0;assert combat.check_end(s)
    assert s["winner"]=="A" and not events(s,"false_awakening")

def test_private_form_portrait_restores_original(monkeypatch):
    s=snapshot(monkeypatch)
    u=s["units"][0];u["portrait"]="normal";u["alternative_portraits"]={"alternate_form":"specific"}
    u["temporary_form"]={"id":"alternate_form","turns":2}
    assert combat.public_state(s)["units"][0]["portrait"]=="specific"
    assert u["portrait"]=="normal"
    u.pop("temporary_form")
    assert combat.public_state(s)["units"][0]["portrait"]=="normal"

def test_healing_echo_is_actual_fraction_not_double_scaled(monkeypatch):
    cfg_=cfg();cfg_["rules"][2]["echo_heal"]=.20
    s=snapshot(monkeypatch,config=cfg_,overrides={"rules":["echo"]})
    a=s["units"][0];a["max_hp"]=1000;a["hp"]=100;a["stats"]["healing_power"]=1
    s["abilities"]["basic"].update(target="self",effects=[{"op":"heal","power":.1}],category="support")
    combat.action(s,"basic","A0")
    heals=[e["amount"] for e in events(s,"heal") if e["target"]=="A0"]
    assert len(heals)==2 and heals[1]<=round(heals[0]*.2)
