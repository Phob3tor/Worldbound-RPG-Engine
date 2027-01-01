"""Actual module rules: declarative textual predicates and bounded encounter state."""
import copy,json
from pathlib import Path
import pytest
from ud import combat,debate,operations
from ud.content import module_scope
from ud.module_registry import manifest_record
from debate_complex_stress import character,goal

@pytest.fixture(scope="module")
def world():
    r=manifest_record(Path("modules/the-grand-debate").resolve())
    assert r["valid"],r["errors"]
    with module_scope("the-grand-debate",r["data"]):yield r["data"]
@pytest.fixture(scope="module")
def thinkers(world):
    return [character(4010,"logician"),character(4011,"teacher"),character(4012,"skeptic"),character(4013,"rhetorician")]
def battle(world,thinkers,topic=None,**kw):
    d=world["combat_rules"]["debate"]
    topic=topic or next(t["id"] for t in d["topics"] if "deductive" in t["argument_types"])
    return combat.make_battle(thinkers[:2],thinkers[2:],313,control="both",max_rounds=30,debate_setup={"topic":topic,**kw.pop("debate",{})},**kw)
def ids(s,u):return {x["id"] for x in combat.available(s,u)}
def apply(s,u,**e):
    a=debate.action("test_debate","Test defined action","Fictional test",**e)
    assert debate.legal(s,u,a);debate.apply(s,u,a,[u],combat.log)
def select_turn(s,id):
    u=combat.get(s,id);assert u;u["ap"]=5;s["order"]=[id,*[v["id"] for v in s["units"] if v["id"]!=id]];s["turn"]=0;return u
def test_actual_chain_paid_and_attributed(world,thinkers):
    s=battle(world,thinkers);a=select_turn(s,"A0");assert "debate_begin_deductive" in ids(s,a)
    combat.action(s,"debate_begin_deductive")
    for step,actor in [("premise","A1"),("reason","A0"),("evidence","A1"),("conclusion","A0")]:
        u=select_turn(s,actor);p=debate.chain(s,"A")
        z=debate.next_stage(s,p);before={k:debate.value(s,u,k) for k in ("evidence","insight")}
        assert z["id"]==step and "debate_"+step in ids(s,u)
        combat.action(s,"debate_"+step)
        for k in before:assert debate.value(s,u,k)<=before[k]-z.get(k+"_cost",0)+(1 if step=="conclusion" else 0)
    r=debate.row(s,"A");assert r["completed"]==1 and not r["chain"]
    assert [z["actor"] for z in r["history"][0]["parts"]]==["A0","A1","A0","A1","A0"]
    assert [z["stage"] for z in r["history"][0]["parts"]]==list(debate.STAGES)
    assert any(e["kind"]=="debate_completed" for e in s["log"])
def test_audience_not_proof(world,thinkers):
    s=battle(world,thinkers);a=combat.get(s,"A0");start={k:debate.value(s,a,k) for k in ("coherence","evidence","insight")}
    for _ in range(30):apply(s,a,audience=3)
    assert debate.row(s,"A")["audience"]==20 and debate.row(s,"A")["completed"]==0 and not debate.chain(s,"A")
    assert start=={k:debate.value(s,a,k) for k in start}
@pytest.mark.parametrize("condition,typ,parts,meta",[
 ("unsupported","deductive",["thesis"],{"contribute":"conclusion"}),
 ("circular","deductive",["thesis","premise"],{"contribute":"reason"}),
 ("contradiction","deductive",["thesis","premise"],{"contribute":"premise"}),
 ("generalization","inductive",["thesis","premise"],{"contribute":"conclusion"}),
 ("false_choice","deliberation",["thesis","premise"],{"contribute":"conclusion"}),
 ("misrepresentation","deductive",["thesis","premise"],{"contribute":"premise"}),
 ("equivocation","deductive",["thesis"],{"contribute":"thesis"}),
 ("irrelevant","deductive",["thesis"],{"contribute":"thesis","argument_type":"analogy"}),
 ("popularity","deductive",["thesis"],{"contribute":"conclusion"}),
 ("personal","deductive",["thesis","premise"],{"contribute":"reason","examine":True}),
 ("confirmation","observation",["thesis","premise","reason","evidence"],{"contribute":"evidence"}),
])
def test_all_fallacies_actual_connection_predicate(world,thinkers,condition,typ,parts,meta):
    c=world["combat_rules"]["debate"];topic=next(t["id"] for t in c["topics"] if typ in t["argument_types"])
    s=battle(world,thinkers,topic);a,b=combat.get(s,"A0"),combat.get(s,"B0")
    e={**meta,"flaw":condition};assert not debate.flaw_condition(s,a,e,None) # name alone never suffices
    apply(s,a,contribute="thesis",argument_type=typ)
    p=debate.chain(s,"A");d=debate.definition(s,p)
    for step in parts[1:]:
        assert debate.next_stage(s,p)["id"]==step
        apply(s,a,contribute=step)
    if condition in ("misrepresentation","personal"):apply(s,b,contribute="thesis",argument_type=typ)
    if condition=="popularity":apply(s,a,audience=3)
    if condition=="irrelevant" and "analogy" not in debate.topic_types(s):
        # The authored predicate itself is scoped to the current chain type.
        # Supply a different known type as explicit attempted replacement.
        e["argument_type"]=next(x["id"] for x in c["argument_types"] if x["id"]!=typ)
    before=p["stage"];assert debate.flaw_condition(s,a,e,p),condition
    apply(s,a,**e);assert p["stage"]==before and p["flaw"]["condition"]==condition and not p["identified"]
    assert not any(z["id"]==p["flaw"]["status_id"] for z in a["effects"])
    apply(s,b,examine=True);assert p["identified"] and debate.row(s,"B")["identified"]==1
    apply(s,b,examine=True);assert debate.row(s,"B")["identified"]==1
    assert any(z["id"]==p["flaw"]["status_id"] for z in a["effects"])
    apply(s,a,correct=True);assert "flaw" not in p and debate.row(s,"A")["corrected"]==1 and p["stage"]==before
    assert not any(z["id"] in {f["status_id"] for f in c["fallacies"]} for z in a["effects"])
def test_cooperative_both_sides_no_hp_and_replay(world,thinkers):
    s=battle(world,thinkers,debate={"format":"symposium","cooperative":True},operation_setup={"objectives":[goal("shared_understanding",8)],"allow_defeat":False})
    p=json.loads(json.dumps(s));hp={u["id"]:u["hp"] for u in s["units"]}
    for q in (s,p):
        for i in range(20):
            if q["status"]!="active":break
            combat.action(q,"debate_agree")
    assert s["winner"]==p["winner"]=="A" and s["debate"]==p["debate"] and s["debate"]["resolution"]=="shared_understanding"
    assert all(s["debate"]["contributions"].values()) and hp=={u["id"]:u["hp"] for u in s["units"]}
    assert s["log"]==p["log"]
def test_caps_and_no_evidence_no_conclusion(world,thinkers):
    s=battle(world,thinkers);a=combat.get(s,"A0")
    apply(s,a,contribute="thesis",argument_type="deductive");apply(s,a,contribute="premise");apply(s,a,contribute="reason")
    debate.res(s,a,"evidence")["current"]=0
    assert not debate.legal(s,a,debate.action("probe","Probe","Probe",contribute="evidence"))
    assert not debate.legal(s,a,debate.action("probe","Probe","Probe",contribute="conclusion"))
    for _ in range(40):apply(s,a,evidence=3,insight=3,coherence=3)
    assert all(p["current"]<=p["max"]<=20 for p in a["resources"].values())
    apply(s,a,contribute="evidence");apply(s,a,contribute="conclusion");assert debate.row(s,"A")["completed"]==1
def test_setup_validation(world):
    c=world["combat_rules"]["debate"];oc=world["combat_rules"]["operations"]
    with pytest.raises(ValueError):debate.validate_setup({"initial":{"shared":21}},c)
    with pytest.raises(ValueError):operations.validate_setup({"objectives":[goal("arguments_completed",9)]},config=oc,debate_config=c)
    d=copy.deepcopy(world);d["abilities"][0]["effects"].append({"op":"status","status":c["fallacies"][0]["status_id"],"duration":2})
    with pytest.raises(ValueError):debate.validate(d)
def test_mentoring_pair_bonus(world,thinkers):
    a,b=copy.deepcopy(thinkers[:2]);a["academy_effects"]={"mentor":b["id"],"mods":{"attack":.04}}
    s=combat.make_battle([a,b],[thinkers[2]],443,control="both");base=combat.make_battle(thinkers[:2],[thinkers[2]],443,control="both")
    for i in (0,1):assert debate.value(s,s["units"][i],"insight")==debate.value(base,base["units"][i],"insight")+1
    assert s["units"][0]["stats"]["attack"]==pytest.approx(base["units"][0]["stats"]["attack"]*1.04)

def test_scene_default_and_explicit_precedence(world,thinkers):
    from ud.world_rules import scene_condition
    c=world["combat_rules"]["debate"]
    scene=next(iter(c["scene_defaults"]));topic=c["scene_defaults"][scene]["topic"]
    s=combat.make_battle(thinkers[:1],thinkers[2:3],135,mode="raid",control="both",scene_condition=scene_condition(scene))
    assert s["debate"]["topic"]["id"]==topic and s["debate"]["format"]=="symposium" and not s["debate"]["cooperative"]
    other=next(t["id"] for t in c["topics"] if t["id"]!=topic)
    s=combat.make_battle(thinkers[:1],thinkers[2:3],135,mode="boss",control="both",scene_condition=scene_condition(scene),debate_setup={"topic":other,"format":"logical","cooperative":True})
    assert s["debate"]["topic"]["id"]==other and s["debate"]["format"]=="logical" and s["debate"]["cooperative"]

def test_no_explicit_goal_cooperative_resolution(world,thinkers):
    s=battle(world,thinkers,debate={"format":"symposium","cooperative":True,"initial":{"shared":18}})
    # A fills the pool; B must still actively acknowledge the shared result.
    a=select_turn(s,"A0");combat.action(s,"debate_agree");assert s["status"]=="active"
    b=select_turn(s,"B0");combat.action(s,"debate_agree");assert s["status"]=="complete" and s["debate"]["resolution"]=="shared_understanding"
