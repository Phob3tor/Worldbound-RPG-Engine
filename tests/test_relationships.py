"""Shared roster relationships are actual, bounded, and owner-local."""
import copy
import asyncio
import json
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session,sessionmaker
from fastapi import FastAPI
from fastapi.testclient import TestClient
from ud.db import Base,Account,Character,Entry,get_db
from ud.auth import account
from ud.rpg import foundation,finalize,local_bio
from ud.combat import make_battle,val,public_state
from ud.relationships import (router,initial_pair,record_battle,relations_for,relationship_type,
                              pair_key,validate_relation,resolve_relationships,remove_character_relations,attach_relationships)
from ud.synergies import router as synergy_router
from ud.relationship_lore import _graph
from ud.mock import mock_relationship_story

def recruit(i,owner=None):
    f=foundation(i,overrides={"archetype":"medic","rank":3})
    s=finalize(f,local_bio(f));s["passives"]=[];s["loadout"]=[]
    if owner is None:return {"id":"char"+str(i),"name":"Recruit "+str(i),"state":s}
    return Character(owner=owner,name="Recruit "+str(i),rank=3,level=1,archetype="medic",state=s)

def snapshot(ids,winner="A",mode="arena",**kw):
    return {"status":"complete","winner":winner,"mode":mode,"original_a":[{"id":id} for id in ids],
            "round":3,"wave":1,"waves":1,"background":"warehouse",**kw}

@pytest.fixture
def fixture(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'relationships.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    maker=sessionmaker(engine,expire_on_commit=False)
    with maker() as db:
        a=Account(username="one",display="One",password="test");other=Account(username="two",display="Two",password="test")
        db.add_all([a,other]);db.flush()
        chars=[recruit(i,a.id) for i in range(5)];outside=recruit(7,other.id)
        db.add_all(chars+[outside]);db.commit()
        yield db,a,other,chars,outside,maker
    engine.dispose()

def test_shared_rewards_friendship_rivalry_and_no_replay(fixture):
    db,a,other,chars,outside,_=fixture
    ids=[c.id for c in chars[:2]]
    for i in range(3):
        changes=record_battle(db,a,snapshot(ids),"win"+str(i));assert changes[0]["delta"]==5;db.commit()
    pair=relations_for(db,a.id,ids)[0]
    assert pair["affinity"]==15 and pair["together"]==3 and relationship_type(pair)=="Friends"
    assert record_battle(db,a,snapshot(ids),"win2")==[]
    assert record_battle(db,a,snapshot(ids,mode="sandbox"),"practice")==[]
    assert record_battle(db,a,snapshot(ids,mode="survival",waves=3),"intermediate")==[]
    assert record_battle(db,a,snapshot(ids,mode="tower"),"repeat")==[]
    assert record_battle(db,a,snapshot(ids,mode="tower"),"first",first_clear=True)[0]["affinity"]==20
    # Losses develop rivalry rather than allowing manual/gameplay-stat edits.
    rivals=[c.id for c in chars[2:4]]
    for i in range(4):record_battle(db,a,snapshot(rivals,"B"),"loss"+str(i))
    db.commit()
    pair=relations_for(db,a.id,rivals)[0]
    assert pair["affinity"]==-16 and relationship_type(pair)=="Rivals"
    assert not relations_for(db,other.id,ids)
    assert record_battle(db,a,snapshot([chars[0].id,outside.id]),"foreign")==[]
    remove_character_relations(db,a.id,ids[0]);db.commit()
    assert not relations_for(db,a.id,ids)

def test_bonds_change_real_combat_and_cap_stacking():
    left=[recruit(i) for i in range(1,6)];right=[recruit(7)]
    # Isolate established relationship math on legacy-neutral recruits.
    # New trait-based synergy/support effects are tested separately.
    for c in left+right:
        for k in ("individualization_version","traits","attribute_potential"):c["state"].pop(k,None)
    pairs=[{"members":[left[0]["id"],other["id"]],"affinity":15,"together":3} for other in left[1:]]
    base=make_battle(left,right,100)
    bonded=make_battle(left,right,100,relationship_pairs=pairs)
    # First recruit has four friends, capped at +6% defense / initiative.
    assert bonded["units"][0]["synergy_mods"]=={"defense":.06,"initiative":.06}
    assert val(bonded,bonded["units"][0],"defense")==pytest.approx(val(base,base["units"][0],"defense")*1.06)
    assert val(bonded,bonded["units"][1],"initiative")==pytest.approx(val(base,base["units"][1],"initiative")*1.02)
    assert "relationship_pairs" not in public_state(bonded)
    assert len(public_state(bonded)["synergies"]["A"]["relationships"]["pairs"])==4
    # Old snapshot with no relationship state is unchanged.
    assert not base["units"][0]["synergy_mods"]
    opposing=make_battle([left[0]],[left[1]],100,relationship_pairs=pairs)
    assert not opposing["units"][0]["synergy_mods"] and not opposing["units"][1]["synergy_mods"]
    rival={"members":[left[0]["id"],left[1]["id"]],"affinity":-16,"together":4}
    s=make_battle(left[:2],right,100,relationship_pairs=[rival])
    assert s["units"][0]["synergy_mods"]=={"attack":.03}

def test_api_lore_and_owner_isolation(fixture):
    db,a,other,chars,outside,_=fixture
    app=FastAPI();app.include_router(router);app.include_router(synergy_router)
    app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
    client=TestClient(app);ids=[c.id for c in chars[:2]]
    made=client.post("/api/relationships",json={"members":ids});assert made.status_code==200
    rel=made.json();rid=rel["id"]
    assert rel["affinity"]==0 and rel["type"]=="Acquaintances"
    assert client.post("/api/relationships",json={"members":ids[::-1]}).json()["id"]==rid
    assert client.post("/api/relationships",json={"members":[ids[0],outside.id]}).status_code==404
    assert client.post("/api/relationships",json={"members":[ids[0],ids[0]]}).status_code==422
    changed=client.patch("/api/relationships/"+rid,json={"lore":"A shared past.","affinity":100}).json()
    assert changed["lore"]=="A shared past." and changed["affinity"]==0
    assert client.get("/api/relationships",params={"character":outside.id}).status_code==404
    for i in range(3):record_battle(db,a,snapshot(ids),"win:"+str(i))
    db.commit()
    preview=client.post("/api/synergies/preview",json={"ids":ids}).json()
    assert preview["relationships"]["pairs"][0]["type"]=="Friends"
    assert preview["modifiers"][ids[0]]=={"defense":.03,"initiative":.02}
    app.dependency_overrides[account]=lambda:other
    assert client.patch("/api/relationships/"+rid,json={"lore":"forbidden"}).status_code==404
    assert client.post("/api/relationships/"+rid+"/generate").status_code==404

def test_portable_validation_rejects_bad_pairs_and_affinity():
    d=initial_pair("a","b");assert validate_relation(d,{"a","b"})==d
    with pytest.raises(ValueError):validate_relation(d,{"a"})
    for changes in ({"members":["a","a"]},{"affinity":100},{"wins":1},{"together":2,"wins":2,"affinity":50},{"wins":True}):
        with pytest.raises(ValueError):validate_relation({**d,**changes})
    valid={**d,"together":3,"wins":3,"affinity":15,"generated_story":"Actual story.",
           "generation":{"status":"running","settings":{"private":"x"},"prompt_id":"old"}}
    clean=validate_relation(valid,{"a","b"});assert clean["generation"]=={"status":"complete"}
    assert clean["affinity"]==15

def test_story_worker_uses_real_workflow_shape_and_keeps_stats(fixture,monkeypatch):
    from ud import relationship_lore as lore
    db,a,other,chars,outside,maker=fixture
    ids=[x.id for x in chars[:2]]
    row=Entry(owner=a.id,kind="relationship",name=pair_key(*ids),data=initial_pair(*ids))
    db.add(row);db.commit();rid=row.id
    a.settings={**a.settings,"comfy_mode":"mock"};db.commit()
    queued=lore.request_story(db,a,rid)
    assert queued["generation"]["status"]=="queued" and "settings" not in queued["generation"]
    monkeypatch.setattr(lore,"Session",maker)
    class Fake:
        def __init__(self,url):self.graph=None
        async def objects(self):
            from ud.mock import schema
            return schema()
        async def submit(self,g):self.graph=g;return "known-prompt"
        async def wait(self,pid):
            prompt=next(n["inputs"]["user_prompt"] for n in self.graph.values() if n["class_type"]=="UDLocalGGUF")
            out=next(id for id,n in self.graph.items() if n["class_type"]=="UDTextOutput")
            return {out:{"text":[json.dumps(mock_relationship_story(prompt))]}}
    # ComfyClient.wait returns the resolved node outputs, not the history wrapper.
    monkeypatch.setattr(lore,"ComfyClient",Fake)
    assert lore.claim_relationship()==rid
    asyncio.run(lore.execute_relationship(rid))
    db.expire_all();d=db.get(Entry,rid).data
    assert d["generation"]["status"]=="complete",d["generation"].get("error")
    assert d["affinity"]==0 and d["together"]==0 and d["lore"]==""
    assert all(c.name in d["generated_story"] for c in chars[:2])
