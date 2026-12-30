"""Team synergies are displayable, bounded, and real combat mechanics."""
import copy
import math
import pytest
from fastapi import FastAPI,HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ud.db import Base,Account,Character,Entry,get_db
from ud.auth import account
from ud.rpg import foundation, finalize, local_bio
from ud.combat import make_battle, val, estimate, action, public_state, simulate
from ud.synergies import (COMBO_CAP,STAT_CAPS, definitions, resolve, factions_for,
                          router, damage_combo)

def recruit(i,archetype):
    state=finalize(foundation(i,overrides={"archetype":archetype,"rank":5}),local_bio(foundation(i,overrides={"archetype":archetype,"rank":5})))
    # Isolate tests from stochastic passive/gear modifiers.
    state.update(passives=[],loadout=[],equipment={})
    return {"id":f"char{i}","name":f"Character {i}","state":state}

def members(classes):
    return [{"id":f"char{i}","character":f"char{i}","archetype":name} for i,name in enumerate(classes)]

def by_id(result,id):
    return next(x for x in result["active"] if x["id"]==id)

def test_all_seven_rules_and_exact_capped_modifiers():
    assert len(definitions())==7
    a=members(["bodyguard","brawler","medic","strategist","mastermind"])
    factions={f"char{i}":[{"id":"f1","name":"One"},{"id":"f2","name":"Two"}] for i in [0,1,2]}
    res=resolve(a,factions)
    assert {s["id"] for s in res["active"]}=={"frontline_partners","protective_care","coordinated_command","versatile_team","family_bonds"}
    assert by_id(res,"family_bonds")["faction"]=="One"
    assert res["modifiers"]["char0"]==pytest.approx({"defense":.11,"initiative":.09,"attack":.03})
    assert res["modifiers"]["char1"]==pytest.approx({"attack":.08,"initiative":.09,"defense":.07})
    assert res["modifiers"]["char3"]==pytest.approx({"defense":.04,"initiative":.09})
    b=resolve(members(["technician","hacker","marksman"]))
    assert {s["id"] for s in b["active"]}=={"digital_precision","signal_network"}
    assert b["modifiers"]["char0"]=={"status_accuracy":.05}
    assert b["modifiers"]["char2"]=={}
    assert not resolve(members(["medic"]*5))["active"]
    # Repeated memberships and overlapping custom groups cannot counterfeit thresholds.
    overlap={"id":"dup","name":"Duplicate","description":"No","groups":[["medic"],["medic"]],"distinct_classes":0,"faction_min":0,"effects":[{"type":"stat","stat":"attack","power":.1}]}
    assert not resolve(members(["medic"]),rules=[overlap])["active"]
    assert not resolve(members(["medic"]),{"char0":[{"id":"x","name":"X"}]*4})["active"]

def test_static_modifiers_change_combat_values_and_old_snapshot_is_unchanged():
    a=[recruit(1,"bodyguard"),recruit(2,"medic"),recruit(3,"brawler"),recruit(4,"hacker")]
    b=[recruit(5,"bodyguard"),recruit(6,"medic")]
    factions={r["id"]:[{"id":"f1","name":"Crew"}] for r in a[:3]}
    baseline=make_battle(a,b,777,synergy_enabled=False)
    initial=make_battle(a,b,777,synergy_factions=factions)
    assert "synergies" not in baseline and all("synergy_mods" not in u for u in baseline["units"])
    assert initial["synergies"]["A"]["active"] and initial["synergies"]["B"]["active"]
    assert val(initial,initial["units"][0],"defense")==pytest.approx(val(baseline,baseline["units"][0],"defense")*1.11)
    assert val(initial,initial["units"][2],"attack")==pytest.approx(val(baseline,baseline["units"][2],"attack")*1.08)
    assert val(initial,initial["units"][3],"initiative")==pytest.approx(val(baseline,baseline["units"][3],"initiative")*1.04)
    assert val(initial,initial["units"][4],"defense")==pytest.approx(val(baseline,baseline["units"][4],"defense")*1.04)
    # Runtime never depends on edited owner faction records or current content.
    saved=copy.deepcopy(initial)
    factions.clear()
    assert saved["synergies"]["A"]==initial["synergies"]["A"]
    assert "synergy_rules" not in public_state(saved) and "synergy_factions" not in public_state(saved)
    simulate(baseline,1)
    assert "synergies" not in baseline and all("synergy_mods" not in u for u in baseline["units"])

def test_real_mark_cross_role_combo_estimate_and_damage_log():
    a=[recruit(11,"marksman"),recruit(12,"hacker")]
    b=[recruit(13,"brawler")]
    s=make_battle(a,b,123)
    s["order"]=["A0","A1","B0"];s["turn"]=0
    source,partner,target=s["units"]
    e=s["abilities"]["basic"]["effects"][0]
    target["effects"]=[{"id":"exposed","source":partner["id"],"stacks":1,"turns":2},{"id":"reduced_defense","source":partner["id"],"stacks":1,"turns":2}]
    assert damage_combo(s,source,target,e)[0]==pytest.approx(1.12)
    target["effects"][0]["source"]=source["id"]
    target["effects"][1]["source"]=target["id"]
    assert damage_combo(s,source,target,e)==(1,[])
    base=estimate(s,source,target,e,1)
    target["effects"][0]["source"]=partner["id"]
    assert estimate(s,source,target,e,1)==pytest.approx(base*1.12)
    assert damage_combo(s,source,target,{"op":"heal"})==(1,[])
    # Both directions: a marksman supplies the marker and a hacker benefits.
    target["effects"][0]["source"]=source["id"]
    assert damage_combo(s,partner,target,e)[0]==pytest.approx(1.12)
    target["effects"][0]["source"]=partner["id"]
    # Identical RNG, same effects, one old battle without combo.
    old=copy.deepcopy(s);old.pop("synergies")
    for x in (old,s):
        x["units"][0]["stats"]["accuracy"]=1
        x["units"][2]["stats"]["evasion"]=0
        x["units"][2]["hp"]=x["units"][2]["max_hp"]=10000
        # Choose a known, deterministic first successful hit.
        x["seed"]=1;x["random_index"]=0
        action(x,"basic","B0")
    event=next(e for e in s["last_events"] if e["kind"]=="synergy")
    assert event["actor"]=="A0" and event["target"]=="B0" and event["partner"]=="A1" and event["bonus"]==.12
    damage=lambda x:next(e["amount"] for e in x["last_events"] if e["kind"]=="damage" and e["actor"]=="A0")
    assert damage(s)>damage(old)
    assert not any(e["kind"]=="synergy" for e in old["last_events"])
    assert abs(damage(s)-damage(old)*1.12)<=1

def test_conditional_reaction_and_caps_in_custom_rules():
    m=members(["marksman","hacker"])
    rules=definitions()
    copies=[{"id":f"extra{i}","name":f"Extra {i}","description":"test","groups":[["marksman"]],"distinct_classes":0,"faction_min":0,"effects":[{"type":"stat","stat":"attack","power":.12}]} for i in range(8)]
    r=resolve(m,rules=rules+copies)
    assert r["modifiers"]["char0"]["attack"]==STAT_CAPS["attack"]
    s=make_battle([recruit(21,"marksman"),recruit(22,"hacker")],[recruit(23,"brawler")],212)
    target=s["units"][2]
    target["effects"]=[{"id":"exposed","source":"A1","stacks":1,"turns":3}]
    r=s["synergies"]["A"]["active"][0]
    r["effects"]=[{**r["effects"][0]} for i in range(4)]
    mult,events=damage_combo(s,s["units"][0],target,{"op":"damage"})
    assert mult==pytest.approx(1+COMBO_CAP) and sum(x["bonus"] for x in events)==pytest.approx(COMBO_CAP)

def test_preview_http_owner_scoping_and_faction_membership(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'synergy.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        a=Account(username="one",password="test",display="One");other=Account(username="two",password="test",display="Two");db.add_all([a,other]);db.flush()
        ids=[]
        for i,cl in enumerate(["medic","bodyguard","brawler","hacker"]):
            c=recruit(i+31,cl);row=Character(owner=a.id if i<3 else other.id,name=c["name"],rank=5,level=1,archetype=cl,state=c["state"]);db.add(row);db.flush();ids.append(row.id)
        db.add(Entry(owner=a.id,name="Own faction",kind="faction",data={"members":ids[:3]+[ids[0]]}))
        db.add(Entry(owner=other.id,name="Foreign faction",kind="faction",data={"members":ids[:3]}))
        db.commit()
        assert {f["name"] for f in factions_for(db,a.id)[ids[0]]}=={"Own faction"}
        assert len(factions_for(db,a.id,[ids[0]]))==1
        app=FastAPI();app.include_router(router);app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
        client=TestClient(app)
        result=client.post("/api/synergies/preview",json={"ids":ids[:3]});assert result.status_code==200
        assert by_id(result.json(),"family_bonds")["faction"]=="Own faction"
        assert client.post("/api/synergies/preview",json={"ids":[ids[3]]}).status_code==404
        assert client.post("/api/synergies/preview",json={"ids":[ids[0],ids[0]]}).status_code==422
        assert client.post("/api/synergies/preview",json={"ids":ids*2}).status_code==422
        assert client.post("/api/synergies/preview",json={"ids":[]}).json()["active"]==[]
    engine.dispose()
