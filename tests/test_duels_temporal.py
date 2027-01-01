"""Optional tactical one-on-one mode, timed atmosphere and opposing fictional pools."""
import copy,json
import pytest
from ud import combat,duels,temporal,combat_resources as R
from ud.rpg import foundation,finalize,local_bio
@pytest.fixture
def scenario(monkeypatch):
    cfg={"duels":{"enabled":True},"time_states":{"enabled":True,"states":[{"id":"dawn","name":"Dawn","mods":{"accuracy":.04},"resource_regen":{"dread":-1}},{"id":"midnight","name":"Midnight","mods":{"initiative":.06},"resource_regen":{"dread":1}}],"scene_states":{"square":["dawn","midnight"]}},"resource_pressure":{"resolve":"resolve","dread":"dread","max_accuracy_penalty":.12,"max_initiative_penalty":.12,"max_control_vulnerability":.1,"max_resolve_resistance":.1}}
    defs={"definitions":[{"id":"resolve","name":"Resolve","color":"#000000","max":10,"start":5,"regen":1,"regen_timing":"round"},{"id":"dread","name":"Dread","color":"#ffffff","max":10,"start":0,"regen":0,"regen_timing":"round","polarity":"negative"}],"default":["resolve","dread"]}
    for m in (duels,temporal):monkeypatch.setattr(m,"read",lambda k,default=None:cfg if k=="world_rules" else default)
    old=combat.read;monkeypatch.setattr(combat,"read",lambda k,default=None:defs if k=="combat_resources" else old(k,default))
    def c(seed,id):
        st=foundation(seed,overrides={"archetype":"brawler","rank":3});st["level"]=20
        st=finalize(st,local_bio(st));st["loadout"]=[];st["abilities"]={};st["passives"]=[]
        return {"id":id,"name":id,"state":st}
    def build(state="dawn"):
        s=combat.make_battle([c(5,"owner")],[c(7,"opponent")],33,control="both",duel=True,time_state=state,scene_condition={"scene":"square"})
        s["order"]=["A0","B0"];s["turn"]=0
        for u in s["units"]:u["hp"]=u["max_hp"]=100000
        return s
    return build,cfg,defs

def test_duel_tactical_turns_stances_and_replay(scenario):
    build,*_=scenario;s=build();u=combat.get(s,"A0");t=combat.get(s,"B0")
    assert s["duel"]["phase"]=="decision" and s["time_state"]["id"]=="dawn"
    assert {a["id"] for a in combat.available(s,u)}>=set(duels.ACTIONS)
    combat.action(s,"duel_focus","A0");assert duels.stance(s,u)["focus"] and combat.active(s) is t
    combat.action(s,"duel_guard","B0");assert duels.stance(s,t)["guard"]
    guarded=combat.estimate(s,u,t,{"op":"damage","type":"melee","power":1},1)
    replay=json.loads(json.dumps(s));combat.action(s,"duel_feint","B0");combat.action(replay,"duel_feint","B0")
    assert s["last_events"]==replay["last_events"] and not duels.stance(s,t)["guard"]
    combat.action(s,"duel_wait","B0")
    assert combat.estimate(s,u,t,{"op":"damage","type":"melee","power":1},1)>guarded
    combat.action(s,"basic","B0");assert not duels.stance(s,u)["focus"] and not duels.stance(s,u)["feint"]
    assert s["duel"]["last_resolution"]["ability"]=="basic"
    assert {e["phase"] for e in s["log"] if e["kind"]=="duel_phase"}>=set(duels.STAGES)

def test_temporal_pressure_decay_and_recover(scenario):
    build,*_=scenario;s=build("midnight");u=combat.get(s,"A0");t=combat.get(s,"B0")
    u["resources"]["dread"]["current"]=10
    penalty=temporal.pressure_mods(s,u);assert -.12<=penalty["accuracy"]<0
    before=penalty["accuracy"]
    combat.action(s,"duel_recover","A0")
    assert u["resources"]["dread"]["current"]==7 and u["resources"]["resolve"]["current"]==7
    assert temporal.pressure_mods(s,u)["accuracy"]>before
    combat.action(s,"duel_wait","B0")
    assert s["round"]==2 and u["resources"]["dread"]["current"]==8
    s2=build("dawn");v=combat.get(s2,"A0");v["resources"]["dread"]["current"]=5
    combat.action(s2,"wait","A0");combat.action(s2,"wait","B0")
    assert v["resources"]["dread"]["current"]==4
    assert R.effect_score(u,t,{"op":"resource","resource":"dread","power":2})>0

def test_time_passive_and_no_permanent_control_lock(scenario):
    build,*_=scenario
    dawn=build("dawn");mid=build("midnight")
    for s in (dawn,mid):
        u=combat.get(s,"A0");u["passive_effects"]=[{"op":"passive_mod","stat":"attack","power":.1,"time_states":["midnight"]}]
        u["resources"]["dread"]["current"]=10;u["resources"]["resolve"]["current"]=0
        assert {"basic","wait","duel_recover"}<={a["id"] for a in combat.available(s,u)}
        assert -.12<=temporal.pressure_mods(s,u)["accuracy"]<=0
    assert combat.mods(dawn,combat.get(dawn,"A0"))["attack"]==0
    assert combat.mods(mid,combat.get(mid,"A0"))["attack"]==.1

def test_validation_rejects_bad_duel_and_time(scenario):
    _,cfg,defs=scenario
    data={"world_rules":cfg,"combat_resources":defs,"prompts":{"catalog":{"scenes":{"square":{}}}},"campaign":[],"bosses":[],"abilities":[],"species":{},"damage_types":["melee"]}
    duels.validate(data);temporal.validate(data)
    bad=copy.deepcopy(data);bad["campaign"]=[{"missions":[{"duel":True,"size":2}]}]
    with pytest.raises(ValueError):duels.validate(bad)
    bad=copy.deepcopy(data);bad["world_rules"]["resource_pressure"]["max_accuracy_penalty"]=.95
    with pytest.raises(ValueError):temporal.validate(bad)
    bad=copy.deepcopy(data);bad["world_rules"]["time_states"]["scene_states"]["square"]=["unknown"]
    with pytest.raises(ValueError):temporal.validate(bad)

def test_seeded_duel_initiative_tie_is_fair_and_replayable(scenario):
    build,*_=scenario;s=build()
    for u in s["units"]:u["stats"]["initiative"]=50
    # Only the duel-specific local RNG is used; normal combat RNG state unchanged.
    counts={"A0":0,"B0":0};index=s["random_index"]
    for seed in range(100):
        s["seed"]=seed;combat.order(s);first=s["order"][0];counts[first]+=1
        combat.order(s);assert s["order"][0]==first
    assert 30<=counts["A0"]<=70 and s["random_index"]==index

def test_temporary_token_negative_resource_is_bounded(scenario):
    from ud.combat_summons import validate_summons
    _,_,resources=scenario
    effect={"op":"drain_resource","resource":"dread","power":2}
    skill={"id":"summon_skill_fixture","name":"Fixture","category":"support","target":"ally","ap":1,"cooldown":1,"effects":[effect]}
    template={"id":"fixture","name":"Fixture","archetype":"test","duration":2,"owner_death":"remove","stats":{"hp":.3,"defense":.5,"attack":.3,"initiative":.5},"damage_type":"melee","basic_action":"heal","basic_power":.1,"skills":[skill]}
    data={"combat_resources":resources,"summons":{"max_per_team":1,"max_per_owner":1,"max_total_per_team":2,"templates":[template]},"classes":[{"id":"test"}],"status_effects":[],"abilities":[],"damage_types":["melee"]}
    assert validate_summons(data)
    bad=copy.deepcopy(data);bad["summons"]["templates"][0]["skills"][0]["effects"][0]["resource"]="resolve"
    with pytest.raises(ValueError):validate_summons(bad)
    bad=copy.deepcopy(data);bad["summons"]["templates"][0]["skills"][0]["effects"][0]["power"]=4
    with pytest.raises(ValueError):validate_summons(bad)

def test_campaign_objectives_protect_and_survive(scenario):
    build,*_=scenario;s=build()
    # Opt-in objective checks the canonical protected character, including a
    # defeat before the other participant is KO'd.
    s.pop("duel");u=combat.get(s,"A0");s["mission_conditions"]={"protect_character":u["character"]}
    u["shield"]=0;u["passive_effects"]=[];combat.damage_raw(s,combat.get(s,"B0"),u,u["max_hp"]*2,"melee")
    assert s["mission_conditions"]["protected_failed"] and combat.check_end(s) and s["winner"]=="B"
    s=build();s.pop("duel");s["mission_conditions"]={"survive_rounds":3};s["round_limit"]=3
    for _ in range(10):
        if s["status"]!="active":break
        combat.action(s,"wait",combat.active(s)["id"])
    assert s["status"]=="complete" and s["winner"]=="A" and s["round"]==3
    assert any(e.get("objective")=="survive" and e.get("completed") for e in s["log"])
