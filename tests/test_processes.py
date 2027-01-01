"""Finite declarative applications, workload, karma and objective integration."""
import copy,json
import pytest
from ud import combat,processes as proc
from ud.rpg import foundation,finalize,local_bio

def cfg():
    common={"name":"Test application","description":"Finite fictional application","jurisdiction":"miracles","stages":[{"id":"submitted","name":"Submitted","rounds":2},{"id":"review","name":"Under Review","rounds":1}],"approval_cost":1,"signatures":1,"max_delay":2,"priority":5,"owner_down":"cancel","target":"self","effects":[{"op":"resource","resource":"approval","power":2}]}
    return {"approval_resource":"approval","workload_resource":"paperwork","karma_resource":"karma","initial_workload":0,"round_workload_delta":0,
        "max_active_per_team":3,"max_active_per_owner":1,"max_total_per_team":5,"karma_max":10,"initial_karma":0,
        "karma_affinity":{"brawler":"negative"},"jurisdictions":[{"id":"miracles","name":"Miracles","description":"Fictional"}],
        "class_jurisdictions":{"brawler":["miracles"]},"red_tape_statuses":["stunned"],
        "workload_thresholds":[{"id":"manageable","name":"Manageable","at":0,"description":"No penalty"},{"id":"overload","name":"Overload","at":100,"description":"Bounded","initiative":-.12,"ap_penalty":1,"regen_penalty":1,"delay_penalty":1}],
        "applications":[{"id":"test_form",**common},{"id":"routine_form",**common,"stages":[{"id":"done","name":"Done","rounds":1}],"signatures":0,"max_delay":0}],
        "negotiation_application":"routine_form","basic_application":"routine_form"}
def resource_cfg():
    return {"ap_mode":"both","default":["approval","paperwork","karma"],"definitions":[
        {"id":"approval","name":"Approval","color":"#000000","max":10,"start":5,"regen":1,"action_gain":0},
        {"id":"paperwork","name":"Paperwork","color":"#000000","max":20,"start":0,"regen":0,"action_gain":0,"polarity":"negative"},
        {"id":"karma","name":"Karma","color":"#000000","max":20,"start":10,"regen":0,"action_gain":0}]}
def op_cfg():
    return {"intel_resource":"approval","influence_resource":"karma","team_intel_max":20,"team_influence_max":20,"exposure_thresholds":[{"id":"quiet","name":"Quiet","at":0,"description":"Quiet"}],"negotiation":{"enabled":True,"round_limit":10,"goal":14}}
def skill(id,e,target="self",**extra):
    return {"id":id,"name":id,"target":target,"category":"buff","ap":1,"level":1,"rank":1,"cooldown":0,"accuracy":1,"critical":False,
            "classes":["brawler"],"effects":[{"op":"ap","power":0}],"process_effect":e,**extra}

def build(monkeypatch,initial=None,operation=None,left_n=1,right_n=1,cfg_=None):
    c=cfg_ or cfg();r=combat.read;ab=combat.abilities
    defs={a["id"]:a for a in [
        skill("file_test",{"submit":"test_form"},resource_costs={"approval":1}),
        skill("speed_test",{"expedite":2}),skill("sign_test",{"sign":1}),
        skill("delay_test",{"delay":2},"enemy"),skill("appeal_test",{"appeal":True},"enemy"),
        skill("audit_test",{"audit":True},"enemy"),skill("relief_test",{"workload_delta":-20}),
        skill("negative_karma",{"karma_delta":-3}),skill("transfer_karma",{"karma_transfer":2},"ally")
    ]}
    monkeypatch.setattr(combat,"read",lambda k,default=None:{"processes":c,"operations":op_cfg(),"basic_type":"melee"} if k=="combat_rules" else resource_cfg() if k=="combat_resources" else r(k,default))
    monkeypatch.setattr(combat,"abilities",lambda:{**ab(),**defs})
    def unit(seed,name):
        b=foundation(seed,overrides={"archetype":"brawler","rank":3});b["level"]=20
        st=finalize(b,local_bio(b));st["loadout"]=list(defs);st["abilities"]={k:1 for k in defs};st["passives"]=[]
        return {"id":name,"name":name,"state":st}
    s=combat.make_battle([unit(111+i,"left"+str(i)) for i in range(left_n)],[unit(222+i,"right"+str(i)) for i in range(right_n)],31,control="both",max_rounds=20,process_setup=initial,operation_setup=operation)
    if not s["operation"].get("negotiation"):s["order"]=[u["id"] for u in s["units"]];s["turn"]=0
    return s

def act_ids(s,u):return {a["id"] for a in combat.available(s,u)}
def tick(s,r):
    s["round"]=r;proc.round_start(s,combat.log)

def test_submit_cost_stage_sign_and_execute_after_round(monkeypatch):
    s=build(monkeypatch);u=combat.get(s,"A0");before=proc.approval(s,u)
    combat.action(s,"file_test","A0");p=s["processes"]["queue"][0]
    assert p["state"]=="processing" and p["stage"]==0 and proc.approval(s,u)==before-2
    assert "file_test" not in act_ids(s,u) # per-owner cap
    assert proc.sign(s,u,p,1,combat.log) and not proc.sign(s,u,p,1,combat.log)
    assert proc.expedite(s,u,p,{"expedite":2},combat.log);assert p["remaining"]==1 and p["stage"]==1 and p["state"]=="processing"
    assert p["expedited"]==2 and not proc.expedite(s,u,p,{"expedite":2},combat.log)
    tick(s,2);assert p["state"]=="executed" and proc.row(s,"A")["executed"]==1
    assert proc.approval(s,u)>=before-2+2
    tick(s,4);assert proc.row(s,"A")["executed"]==1

def test_delay_appeal_deadline_and_owner_incapacitation(monkeypatch):
    s=build(monkeypatch);a,b=s["units"];combat.action(s,"file_test","A0");p=s["processes"]["queue"][0]
    assert proc.delay(s,b,p,2,combat.log) and not proc.delay(s,b,p,2,combat.log)
    proc.appeal(s,b,a,{},combat.log);proc.appeal(s,b,a,{},combat.log)
    assert proc.row(s,"B")["appeals"]==1 and p["appealed"] and p["delay"]<=2
    for r in range(2,p["deadline"]+1):tick(s,r)
    assert p["state"]=="rejected" and proc.row(s,"A")["rejected"]==1
    s2=build(monkeypatch);a2=combat.get(s2,"A0");combat.action(s2,"file_test","A0");a2["hp"]=0;tick(s2,2)
    assert s2["processes"]["queue"][0]["state"]=="cancelled"

def test_workload_max_never_blocks_basic_or_relief(monkeypatch):
    s=build(monkeypatch,{"initial":{"A":{"workload":100,"karma":-7,"approval":5}}})
    u=s["units"][0];assert proc.workload(s,u)==proc.team_workload(s,"A")==100 and proc.karma(s,u)==-7
    assert proc.effective_tier(s,u)["id"]=="overload" and proc.mods(s,u)["initiative"]==-.12
    assert {"basic","wait","relief_test","process_reduce_workload"}<=act_ids(s,u)
    assert next(a for a in combat.available(s,u) if a["id"]=="file_test")["ap"]==2
    combat.action(s,"relief_test","A0");assert proc.workload(s,u)==80 and proc.team_workload(s,"A")==80
    assert proc.regen_penalty(s,u,"approval")==0

def test_signed_karma_transfer_and_bounds(monkeypatch):
    s=build(monkeypatch,{"initial":{"A":{"karma":-6}}},left_n=2)
    u,t=s["units"][:2];before=proc.karma(s,u)+proc.karma(s,t)
    proc.transfer_karma(s,u,t,2,combat.log)
    assert proc.karma(s,u)==-4 and proc.karma(s,t)==-8 and proc.karma(s,u)+proc.karma(s,t)==before
    proc.change_karma(s,u,-100,combat.log);assert proc.karma(s,u)==-10
    proc.change_karma(s,t,100,combat.log);assert proc.karma(s,t)==10

def test_approval_atomic_and_no_chain(monkeypatch):
    s=build(monkeypatch,{"initial":{"A":{"approval":1}}});u=s["units"][0];u["resources"]["approval"]["current"]=1
    assert "file_test" not in act_ids(s,u)
    with pytest.raises(ValueError):combat.action(s,"file_test","A0")
    assert proc.approval(s,u)==1 and not s["processes"]["queue"]
    combat.action(s,"process_file","A0");assert proc.approval(s,u)==0
    tick(s,2);assert proc.approval(s,u)==2 and proc.row(s,"A")["executed"]==1

def test_audit_rate_limit_and_status(monkeypatch):
    s=build(monkeypatch);a,b=s["units"]
    pos=next(k for k,v in s["statuses"].items() if v["kind"]=="positive")
    b["effects"]=[{"id":pos,"turns":2,"source":"B0","stacks":1}];before=proc.approval(s,b)
    proc.audit(s,a,b,combat.log);proc.audit(s,a,b,combat.log)
    assert proc.approval(s,b)==before-2 and not b["effects"] and proc.row(s,"A")["audits"]==1

def test_alternative_application_objective_replay(monkeypatch):
    s=build(monkeypatch,operation={"objectives":[{"id":"file","name":"Execute application","kind":"applications_executed","target":1}],"allow_defeat":False})
    clone=json.loads(json.dumps(s));combat.action(s,"process_file","A0");combat.action(clone,"process_file","A0")
    combat.action(s,"wait","B0");combat.action(clone,"wait","B0")
    assert s["winner"]==clone["winner"]=="A" and s["operation"]["reason"]=="objective_completed"
    assert s["processes"]==clone["processes"] and s["log"]==clone["log"]
    assert s["units"][1]["hp"]==s["units"][1]["max_hp"]

def test_administrative_negotiation_process_no_hp(monkeypatch):
    s=build(monkeypatch,operation={"negotiation":True,"objectives":[{"id":"file","name":"Process form","kind":"applications_executed","target":1}],"allow_defeat":False})
    hp=[u["hp"] for u in s["units"]]
    for _ in range(8):
        if s["status"]!="active":break
        u=combat.active(s)
        aid="negotiation_process_file" if u["side"]=="A" and not proc.row(s,"A")["submitted"] else "negotiation_argument"
        combat.action(s,aid)
    assert s["winner"]=="A" and s["operation"]["reason"]=="negotiated_objective"
    assert hp==[u["hp"] for u in s["units"]]
    assert proc.row(s,"A")["executed"]==1

def test_revive_block_expires_on_dead_unit(monkeypatch):
    s=build(monkeypatch);a,b=s["units"];st="prevent_revive";s["statuses"][st]={"id":st,"kind":"negative","prevents_revive":True}
    b["effects"]=[{"id":st,"turns":2,"stacks":1,"source":"A0"}];b["hp"]=0;proc.on_down(s,b)
    assert not combat.can_revive(s,b)
    s["round"]+=2;assert combat.can_revive(s,b)

def test_finalization_cancels_pending(monkeypatch):
    s=build(monkeypatch);combat.action(s,"file_test","A0");b=combat.get(s,"B0");b["hp"]=0
    assert combat.check_end(s);p=s["processes"]["queue"][0]
    assert p["state"]=="cancelled" and p["reason"]=="encounter_ended"

def test_bad_initial_and_objectives_rejected():
    with pytest.raises(ValueError):proc.validate_setup({"initial":{"A":{"workload":101}}},cfg())
    from ud.operations import validate_setup
    with pytest.raises(ValueError):validate_setup({"objectives":[{"id":"file","name":"File","kind":"applications_executed","target":12}]},config=op_cfg(),process_config=cfg())


def test_one_round_stage_expedites_but_does_not_execute_mid_action(monkeypatch):
    cfg_=cfg();cfg_["applications"][1]["stages"]=[{"id":"initial","name":"Initial","rounds":1},{"id":"middle","name":"Middle","rounds":1},{"id":"final","name":"Final","rounds":1}]
    s=build(monkeypatch,cfg_=cfg_);u=s["units"][0]
    combat.action(s,"process_file","A0");p=s["processes"]["queue"][0]
    assert p["stage"]==0 and p["remaining"]==1
    assert proc.expedite(s,u,p,{"expedite":2},combat.log)
    assert p["stage"]==2 and p["expedited"]==2 and p["state"]=="processing"
    assert proc.row(s,"A")["executed"]==0
    tick(s,2);assert p["state"]=="executed"
