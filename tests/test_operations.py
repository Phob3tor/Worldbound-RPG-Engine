"""Optional fictional information pools, exposure and objective protocol."""
import copy,json
import pytest
from ud import combat,operations as op
from ud.rpg import foundation,finalize,local_bio

def cfg():
    return {"intel_resource":"intel","influence_resource":"influence","team_intel_max":20,"team_intel_start":0,"team_influence_max":20,"team_influence_start":0,"exposure_start":0,
        "exposure_thresholds":[{"id":"unknown","name":"Unknown","at":0,"description":"Zero","mods":{}},
        {"id":"observed","name":"Observed","at":20,"description":"More attention","opponent_intel":1},
        {"id":"compromised","name":"Compromised","at":80,"description":"Bounded penalty","mods":{"defense":-.08},"opponent_intel":3}],
        "negotiation":{"enabled":True,"round_limit":10,"goal":14}}
def resource_rules():
    return {"ap_mode":"both","default":["intel","influence"],"definitions":[{"id":key,"name":key,"color":"#0077ff","max":10,"start":5,"regen":1,"action_gain":0} for key in ["intel","influence"]]}
def skill(id,effect,op_effect,target="self",**extra):
    return {"id":id,"name":id,"category":"buff","target":target,"ap":1,"level":1,"rank":1,"cooldown":0,"accuracy":1,"critical":False,
            "classes":["brawler"],"effects":[effect],"operation_effect":op_effect,**extra}

def build(monkeypatch,setup=None,mode="arena",left_n=1,right_n=1,control="both",max_rounds=20):
    rules=cfg();r=combat.read;ab=combat.abilities
    defs={a["id"]:a for a in [
        skill("intel_collect",{"op":"resource","resource":"intel","power":1},{"team_intel_delta":3}),
        skill("influence_collect",{"op":"resource","resource":"influence","power":1},{"team_influence_delta":3,"negotiation_power":2}),
        skill("reveal_test",{"op":"ap","power":0},{"team_intel_cost":2,"reveal":"resistances"},"enemy"),
        skill("exposure_test",{"op":"ap","power":1},{"exposure_delta":15}),
        skill("objective_test",{"op":"ap","power":1},{"objective_progress":{"item":2,"technical":2,"links":2}}),
    ]}
    monkeypatch.setattr(combat,"read",lambda k,default=None:{"operations":rules,"basic_type":"melee"} if k=="combat_rules" else resource_rules() if k=="combat_resources" else r(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**ab(),**defs})
    def c(seed,name):
        b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
        st=finalize(b,local_bio(b));st["loadout"]=list(defs);st["abilities"]={k:1 for k in defs};st["passives"]=[]
        return {"id":name,"name":name,"state":st}
    s=combat.make_battle([c(111+i,"left"+str(i)) for i in range(left_n)],[c(222+i,"right"+str(i)) for i in range(right_n)],91,mode=mode,control=control,max_rounds=max_rounds,operation_setup=setup)
    if not op.negotiation(s):s["order"]=[u["id"] for u in s["units"]];s["turn"]=0
    return s

def objective(kind,target,**kw):return {"id":"test_goal","name":"Test goal","kind":kind,"target":target,**kw}
def test_pools_atomic_and_actual_reveal_redaction(monkeypatch):
    s=build(monkeypatch,control="A")
    a,b=s["units"];p=op.side(s,"A")
    assert p["intel"]==0 and a["resources"]["intel"]["current"]>=5
    with pytest.raises(ValueError):combat.action(s,"reveal_test","B0")
    combat.action(s,"intel_collect","A0");assert p["intel"]==3
    combat.action(s,"wait","B0")
    expected=copy.deepcopy(b["resistances"]);combat.action(s,"reveal_test","B0")
    assert p["intel"]==1 and p["revealed"]["B0"]["resistances"]["damage"]==expected
    z=combat.public_state(s)
    assert "resistances" not in z["units"][1] and "passive_effects" not in z["units"][1]
    assert z["operation"]["sides"]["A"]["revealed"]["B0"]["resistances"]["damage"]==expected
    assert "config" not in z["operation"] and not z["available"] # AI opponent's actions hidden

def test_exposure_clamps_and_no_threshold_oscillation_farming(monkeypatch):
    s=build(monkeypatch);a,b=s["units"];base=op.side(s,"B")["intel"]
    op.change(s,"A","exposure",200,combat.log)
    assert op.side(s,"A")["exposure"]==100 and op.side(s,"A")["tier"]=="compromised"
    assert op.side(s,"B")["intel"]==base+4
    assert op.mods(s,a)["defense"]==-.08 and s["status"]=="active"
    for _ in range(10):
        op.change(s,"A","exposure",-200,combat.log);op.change(s,"A","exposure",200,combat.log)
    assert op.side(s,"B")["intel"]==base+4
    assert op.mods(s,a)["defense"]==-.08
    op.change(s,"A","intel",100,combat.log);assert op.side(s,"A")["intel"]==20
    op.change(s,"A","intel",-100,combat.log);assert op.side(s,"A")["intel"]==0

@pytest.mark.parametrize("kind",["intel_at_least","influence_at_least","secure_item","solve_technical","link_information"])
def test_nonoffensive_objective_real_win(monkeypatch,kind):
    s=build(monkeypatch,{"objectives":[objective(kind,2)],"allow_defeat":False})
    ability={"intel_at_least":"intel_collect","influence_at_least":"influence_collect"}.get(kind,"objective_test")
    combat.action(s,ability,"A0")
    assert s["winner"]=="A" and s["status"]=="complete"
    assert op.side(s,"B")["downed"]==[] and s["operation"]["reason"]=="objective_completed"
    assert s["units"][1]["hp"]==s["units"][1]["max_hp"]

def test_exposure_and_completed_rounds_objective(monkeypatch):
    s=build(monkeypatch,{"objectives":[objective("exposure_at_most",10,rounds=2)],"allow_defeat":False})
    assert s["status"]=="active"
    for _ in range(4):combat.action(s,"wait",combat.active(s)["id"])
    assert s["status"]=="complete" and s["winner"]=="A" and s["operation"]["completed_rounds"]==2

def test_protect_fails_if_ally_downed_even_if_revived(monkeypatch):
    s=build(monkeypatch,{"objectives":[objective("protect",2,index=0)],"allow_defeat":False},left_n=2)
    a=s["units"][0];a["hp"]=0;combat.log(s,"down","B0","A0");a["hp"]=1
    s["operation"]["completed_rounds"]=2
    assert not op.update_objectives(s,combat.log)
    assert "A0" in op.side(s,"A")["downed"]

def test_mandatory_objective_prevents_combat_shortcut(monkeypatch):
    s=build(monkeypatch,{"objectives":[objective("intel_at_least",10)],"allow_defeat":False})
    s["units"][1]["hp"]=0
    assert combat.check_end(s) and s["winner"]=="B" and s["operation"]["reason"]=="objective_unmet"

def test_negotiation_is_hp_free_bounded_replay(monkeypatch):
    s=build(monkeypatch,{"negotiation":True},mode="negotiation",left_n=3,right_n=1)
    original=[(u["hp"],u["max_hp"]) for u in s["units"]]
    clone=json.loads(json.dumps(s));combat.simulate(s);combat.simulate(clone)
    assert s["status"]=="complete" and s["round"]<=10
    assert [(u["hp"],u["max_hp"]) for u in s["units"]]==original
    assert s["log"]==clone["log"] and s["operation"]==clone["operation"]
    assert all(e["kind"] not in ("damage","heal","down") for e in s["log"])
    assert sum(sum(u["record"]["uses"].values()) for u in s["units"])<=20

def test_negotiation_alternative_influence_goal(monkeypatch):
    s=build(monkeypatch,{"negotiation":True,"objectives":[objective("influence_at_least",6)],"allow_defeat":False},mode="training")
    for _ in range(20):
        if s["status"]!="active":break
        actor=combat.active(s)
        combat.action(s,"negotiation_trust" if actor["side"]=="A" else "negotiation_argument")
    assert s["winner"]=="A" and s["operation"]["reason"]=="negotiated_objective"
    assert all(u["hp"]==u["max_hp"] for u in s["units"])

def test_validation_rejects_malformed_and_impossible():
    for value in [
        {"objectives":[objective("exposure_at_most",5)]},
        {"objectives":[objective("intel_at_least",21)]},
        {"objectives":[objective("leader_defeated",2)]},
        {"objectives":[objective("survive",10)]},
        {"negotiation":True,"objectives":[objective("leader_defeated",1)]},
        {"negotiation":True,"objectives":[objective("reveal_information",1)]},
        {"negotiation":True,"objectives":[objective("secure_item",6)]},
        {"negotiation":True,"objectives":[objective("solve_technical",9)]},
        {"objectives":[objective("assessment",2,rounds=3)]},
        {"initial":{"A":{"intel":30}}},
        {"allow_defeat":False},
    ]:
        with pytest.raises(ValueError):op.validate_setup(value,config=cfg(),round_limit=8)

def test_old_module_has_no_operation_state():
    def c(seed):
        x=foundation(seed,overrides={"archetype":"brawler","rank":1})
        return {"id":str(seed),"name":str(seed),"state":finalize(x,local_bio(x))}
    s=combat.make_battle([c(2)],[c(3)],31)
    assert "operation" not in s and all("exposure" not in u for u in s["units"])
