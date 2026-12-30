"""Class trees, actual combat bonus, owner-scoped spend and portable validation."""
import copy
import math
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi import FastAPI
from fastapi.testclient import TestClient
from ud.db import Base,Account,Character,get_db
from ud.auth import account
from ud.content import classes
from ud.rpg import foundation,finalize,local_bio,stats
from ud.talents import tree,earned,next_point,view,allocation,spend,validate_state,bonuses,reconcile,STATS
from ud.combat import make_battle,action,estimate,public_state
from ud.roster import router
from ud.portable import check_state

def state(cl="medic",level=1,rank=1,seed=65):
    b=foundation(seed,overrides={"archetype":cl,"rank":rank});s=finalize(b,local_bio(b));s["level"]=level
    s["passives"]=[];s["loadout"]=[]
    return s

def node(s,branch,tier):
    return next(b for b in tree(s["archetype"]) if b["id"]==branch)["nodes"][tier-1]["id"]

def test_all_class_trees_are_distinct_bounded_and_no_legacy_stat_change():
    ids=set()
    assert len(classes())==12
    for cl in classes():
        branches=tree(cl)
        assert len(branches)==3
        assert sum(len(b["nodes"]) for b in branches)==12
        assert sum(n["cap"] for b in branches for n in b["nodes"])==27
        ids.update(n["id"] for b in branches for n in b["nodes"])
        s=state(cl);b=stats(s);assert b==stats({**s,"talents":{}})
        assert "healing_power" not in b and "shield_power" not in b
        assert earned(1)==1 and view(s,stats)["remaining"]==1
    assert len(ids)==144
    assert [earned(x) for x in (1,5,6,20,50,59,60,150)]==[1,1,2,4,10,10,11,20]
    assert next_point(1)==6 and next_point(50)==60 and next_point(150) is None

def test_prerequisites_caps_and_meaningful_path():
    s=state("brawler",level=35,rank=2)
    a,b,c,d=[node(s,"impact",i) for i in range(1,5)]
    with pytest.raises(ValueError,match="Prerequisite"):spend(s,b)
    spend(s,a);spend(s,a)
    spend(s,b);spend(s,b)
    spend(s,c)
    spend(s,d)
    assert allocation(s)=={a:2,b:2,c:1,d:1}
    with pytest.raises(ValueError,match="mastered"):spend(s,d)
    validate_state(s);info=view(s,stats);assert info["spent"]==6 and info["remaining"]==1
    assert bonuses(s)["attack"]>.04
    assert stats(s)["power"]>stats({**s,"talents":{}})["power"]
    # Exact current cap and no duplicate spending across branches.
    spend(s,a)
    with pytest.raises(ValueError,match="No talent points"):spend(s,node(s,"rush",1))
    # Lowering level/refunding preserves one valid early choice.
    s["level"]=1
    returned=reconcile(s)
    assert sum(returned.values())==6 and allocation(s)=={a:1}
    s["archetype"]="medic";returned=reconcile(s)
    assert returned=={a:1} and s["talents"]=={}

def test_malformed_imports_rejected_and_stats_never_trust_forged_ids():
    s=state()
    n=node(s,"restoration",1)
    for invalid in ({n:2},{n:True},{n:1.0},{n:0},{"foreign":1},{node(s,"restoration",2):1},[n]):
        forged={**s,"talents":invalid}
        with pytest.raises(ValueError,match="talent"):check_state(forged)
    assert stats({**s,"talents":{"foreign":100}})==stats(s)
    assert stats({**s,"talents":{n:100}})["healing_power"]==pytest.approx(.025)
    spend(s,n);check_state(s)
    assert stats(s)["healing_power"]==.025
    # Legal bounded high-level allocation; utility bonuses never exceed local caps.
    s=state("medic",150,6)
    for branch in tree("medic"):
        for n in branch["nodes"]:
            for _ in range(n["cap"]):
                if earned(s["level"])==sum(s.get("talents",{}).values()):break
                spend(s,n["id"])
    validate_state(s)
    assert sum(s["talents"].values())==20
    assert all(v<=STATS[k][1] for k,v in bonuses(s).items())

def test_actual_healing_and_shield_effects_use_talent_multipliers():
    medic=state("medic")
    boosted=copy.deepcopy(medic);spend(boosted,node(boosted,"restoration",1))
    ally=state("bodyguard",seed=101)
    enemy=state("brawler",seed=50)
    def battle(s,ability):
        st=copy.deepcopy(s);st["loadout"]=[ability];st["abilities"][ability]=1
        b=make_battle([{"id":"caster","name":"Caster","state":st},{"id":"ally","name":"Ally","state":ally}],
                      [{"id":"enemy","name":"Enemy","state":enemy}],99,control="both")
        b["order"]=["A0","A1","B0"];b["turn"]=0
        b["units"][1]["hp"]=100;b["units"][1]["max_hp"]=1000
        return b
    low=battle(medic,"emergency_treatment");high=battle(boosted,"emergency_treatment")
    effect=high["abilities"]["emergency_treatment"]["effects"][0]
    assert estimate(high,high["units"][0],high["units"][1],effect,1)==pytest.approx(270*1.025)
    for x in [low,high]:action(x,"emergency_treatment","A1")
    assert low["units"][1]["hp"]==370
    assert high["units"][1]["hp"]==377
    guardian=state("bodyguard",level=11)
    shielded=copy.deepcopy(guardian)
    spend(shielded,node(shielded,"bulwark",1));spend(shielded,node(shielded,"bulwark",1));spend(shielded,node(shielded,"bulwark",2))
    low=battle(guardian,"reinforced_guard");high=battle(shielded,"reinforced_guard")
    assert next(x for x in public_state(high)["available"] if x["id"]=="reinforced_guard")["preview"]["A1"]==236
    for x in (low,high):action(x,"reinforced_guard","A1")
    assert low["units"][1]["shield"]==230 and high["units"][1]["shield"]==236

def test_http_owner_scoped_spend_reset_and_manual_reconcile(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'talent.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        a=Account(username="one",display="One",password="test");other=Account(username="two",display="Two",password="test")
        db.add_all([a,other]);db.flush()
        s=state("medic");c=Character(owner=a.id,name="Medic",rank=1,level=1,archetype="medic",state=s)
        foreign=Character(owner=other.id,name="Enemy",rank=1,level=1,archetype="medic",state=state("medic"))
        db.add_all([c,foreign]);db.commit()
        app=FastAPI();app.include_router(router);app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
        client=TestClient(app)
        url="/api/characters/"+c.id+"/talents";foreignurl="/api/characters/"+foreign.id+"/talents"
        before=client.get("/api/characters/"+c.id).json()
        result=client.get(url);assert result.status_code==200 and result.json()["remaining"]==1
        nid="medic_restoration_1"
        assert client.get(foreignurl).status_code==404
        assert client.post(foreignurl+"/allocate",json={"id":nid}).status_code==404
        r=client.post(url+"/allocate",json={"id":nid});assert r.status_code==200
        assert r.json()["talents"]["remaining"]==0 and r.json()["stats"]["healing_power"]==.025
        assert client.post(url+"/allocate",json={"id":nid}).status_code==409
        assert client.post(url+"/reset",json={"confirm":False}).status_code==409
        r=client.post(url+"/reset",json={"confirm":True});assert r.status_code==200 and r.json()["stats"]==before["stats"]
        assert r.json()["talents"]["remaining"]==1
        # Class edits cannot leave illegal talents on the new class.
        assert client.post(url+"/allocate",json={"id":nid}).status_code==200
        r=client.patch("/api/characters/"+c.id,json={"archetype":"strategist"});assert r.status_code==200
        assert r.json()["state"]["talents"]=={} and "healing_power" not in r.json()["stats"]
        assert any(h["type"]=="talents_reconciled" for h in r.json()["state"]["history"])
    engine.dispose()

def test_portable_character_round_trip_keeps_allocated_points_and_stats(tmp_path):
    from ud.portable import router as portable_router
    engine=create_engine(f"sqlite:///{tmp_path/'talent-portable.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        a=Account(username="exporter",display="Exporter",password="test");other=Account(username="importer",display="Importer",password="test")
        db.add_all([a,other]);db.flush()
        s=state("medic");spend(s,node(s,"restoration",1))
        c=Character(owner=a.id,name="Medic",rank=1,level=1,archetype="medic",state=s)
        db.add(c);db.commit()
        app=FastAPI();app.include_router(portable_router);app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
        client=TestClient(app)
        exported=client.post("/api/portable/export",json={"kind":"characters","ids":[c.id]})
        assert exported.status_code==200
        app.dependency_overrides[account]=lambda:other
        imported=client.post("/api/portable/import",files={"file":("character.zip",exported.content,"application/zip")})
        assert imported.status_code==200,imported.text
        new=db.get(Character,imported.json()["new_ids"][0]);assert new.owner==other.id and new.id!=c.id
        assert new.state["talents"]==s["talents"] and stats(new.state)==stats(s)
    engine.dispose()
