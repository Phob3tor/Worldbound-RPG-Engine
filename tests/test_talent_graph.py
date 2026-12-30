import copy,json
from pathlib import Path
import pytest
from ud import talent_graph as g
RAW=json.loads((Path(__file__).parents[1]/"modules/arena-of-empires/content/talents.json").read_text())
CL={x["classes"][0] for x in RAW["trees"] if x["classes"]}
def validate(x):return g.validate(x,CL,[],[],["slashing","piercing","blunt","projectile","unarmed","fire","poison","bleeding"],[],gear_categories=["shield","bow"],attributes=["strength","endurance","discipline","agility","charisma"])
def char(**kw):return {"archetype":"murmillo","level":120,"rank":6,"talents":{},**kw}
def test_graph_content_and_points():
    validate(RAW)
    assert len(RAW["trees"])==18 and len(g.trees_for(RAW,char()))==5
    assert g.points_for(RAW,1,1)==1 and g.points_for(RAW,150,6,{"combat":{"wins":100}})==28
    assert all(len(t["nodes"])==7 for t in RAW["trees"])
def test_cycles_and_invalid_refs():
    for target in ("combat_mastery_missing","combat_mastery_foundation"):
        raw=copy.deepcopy(RAW);raw["trees"][0]["nodes"][0]["requires"]=[{"id":target,"ranks":1}]
        with pytest.raises(ValueError):validate(raw)
def test_allocation_dependencies_exclusive_and_refunds():
    t=RAW["trees"][0];prefix=t["id"]+"_"
    ranks={prefix+"foundation":1,prefix+"branch1":2,prefix+"refinement1":2,prefix+"capstone1":1,prefix+"branch2":2,prefix+"refinement2":2,prefix+"capstone2":1}
    b=char(talents=ranks)
    used=g.alloc(RAW,b)
    assert used[prefix+"capstone1"]==1 and prefix+"capstone2" not in used
    b["talents"]=used
    with pytest.raises(ValueError):g.refund(RAW,b,prefix+"foundation")
    assert prefix+"capstone1" not in g.refund(RAW,b,prefix+"capstone1")
    assert g.effects(RAW,b)["attack"]>0
    assert g.spent(RAW,used)<=t["cap"]
    assert g.alloc(RAW,{"archetype":"medicus","level":1,"rank":1,"talents":{prefix+"branch1":3}})=={}

def test_graph_http_refund_cost_and_combat_snapshot(tmp_path,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from ud.db import Base,Account,Character,get_db
    from ud.auth import account
    from ud.roster import router
    from ud.rpg import foundation,finalize,local_bio,stats
    from ud.combat import make_unit
    from ud.content import abilities
    from ud import talents
    config=copy.deepcopy(RAW)
    monkeypatch.setattr(talents,"config",lambda:config)
    base=foundation(500,overrides={"archetype":"brawler","rank":6})
    base["level"]=100
    st=finalize(base,local_bio(base))
    engine=create_engine(f"sqlite:///{tmp_path/'graph.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        a=Account(username="graph-tester",display="Graph",password="test",training=100)
        db.add(a);db.flush()
        ch=Character(owner=a.id,name="Graph recruit",rank=6,level=100,archetype="brawler",state=st)
        db.add(ch);db.commit()
        app=FastAPI();app.include_router(router);app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
        client=TestClient(app);url=f"/api/characters/{ch.id}/talents"
        assert client.get(url).json()["format"]=="graph"
        assert len(client.get(url).json()["trees"])==4
        nid="combat_mastery_foundation";child="combat_mastery_branch1"
        assert client.post(url+"/allocate",json={"id":child}).status_code==409
        before=stats(st)["attack"]
        r=client.post(url+"/allocate",json={"id":nid});assert r.status_code==200,r.text
        actual=r.json();assert actual["stats"]["attack"]>before
        assert make_unit({"state":actual["state"],"name":ch.name,"id":ch.id},"A",0,"mid",abilities())["stats"]["attack"]>before
        assert client.post(url+"/allocate",json={"id":child}).status_code==200
        assert client.post(url+"/refund",json={"id":nid}).status_code==409
        assert a.training==100
        assert client.post(url+"/refund",json={"id":child}).status_code==200
        assert a.training==88
        assert client.post(url+"/refund",json={"id":nid}).status_code==200
        assert a.training==76
        assert client.get(url).json()["spent"]==0
    engine.dispose()


def test_module_rank_and_level_caps_are_variable():
    raw=copy.deepcopy(RAW);raw['trees'][0]['nodes'][0]['rank']=8;raw['trees'][0]['nodes'][0]['level']=200
    with pytest.raises(ValueError):validate(raw)
    g.validate(raw,CL,[],[],['slashing','piercing','blunt','projectile','unarmed','fire','poison','bleeding'],[],gear_categories=['shield','bow'],attributes=['strength','endurance','discipline','agility','charisma'],rank_cap=10,level_cap=300)
