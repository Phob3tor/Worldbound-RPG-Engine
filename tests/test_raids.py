"""Server-authoritative multi-stage raids, deterministic snapshots and reward boundaries."""
import copy
import math
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle,Entry
from ud import raids
from ud.arena import Start,Sim,_raid_battle,build,wave,settle,simulations
from ud.combat import damage_raw,simulate
from ud.rpg import foundation,finalize,local_bio


def party():
    chars=[]
    for i,cl in enumerate(("brawler","medic","hacker","marksman","bodyguard")):
        b=foundation(500+i,"custom",{"rank":6,"archetype":cl});b["level"]=90
        st=finalize(b,local_bio(b))
        chars.append({"id":f"char-{i}","name":f"Recruit {i}","state":st,"portrait":None})
    return chars

def first(seed=1249):
    route=raids.definitions()[0]
    return _raid_battle(raids.selection(route,0,seed),party(),{},"auto",{})

def victory(s):
    # Exercise exact stage transition with controlled survivors.
    for u in s["units"]:
        if u["side"]=="B":u["hp"]=0
    s["status"]="complete";s["winner"]="A"
    return s

@pytest.fixture
def database(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'raid.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="raid-a",display="A",password="test")
        other=Account(username="raid-b",display="B",password="test")
        db.add_all([a,other]);db.flush()
        ids=[]
        for c in party():
            st=c["state"]
            row=Character(owner=a.id,name=c["name"],rank=st["rank"],level=st["level"],archetype=st["archetype"],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        yield db,a,other,ids
    engine.dispose()

def test_catalog_unlock_scoped_and_definitions(database):
    db,a,other,_=database
    catalog=raids.available(db,a)
    assert len(catalog)==4
    assert [len(r["stages"]) for r in catalog]==[3,3,4,4]
    assert [r["unlocked"] for r in catalog]==[True,False,False,False]
    for r in catalog:
        assert r["stages"][-1]["boss_id"]
        assert all(1<=x["size"]<=5 and 1<=x["round_limit"]<=100 for x in r["stages"])
        assert all(x["modifiers"] and 0<=x["recovery"]<=0.30 for x in r["stages"])
    with pytest.raises(HTTPException) as locked:raids.resolve(db,a,catalog[2]["id"])
    assert locked.value.status_code==409
    assert raids.complete(db,a,catalog[0]["id"])
    db.flush()
    assert not raids.complete(db,a,catalog[0]["id"])
    assert raids.available(db,a)[1]["unlocked"]
    assert not raids.available(db,other)[1]["unlocked"]

def test_stage_modifier_seed_snapshot_independent_of_future_definitions(monkeypatch):
    route=raids.definitions()[0]
    r=raids.selection(route,0,42)
    assert r==raids.selection(route,0,42)
    assert r["modifier"]["id"] in route["stages"][0]["modifiers"]
    assert {raids.selection(route,0,i)["modifier"]["id"] for i in range(25)}==set(route["stages"][0]["modifiers"])
    # Persisted future stage uses prior modifier and boss rule snapshots.
    next_expected=raids.next_selection(r,[])
    modified=raids.modifier_catalog()
    modified[next_expected["modifier"]["id"]]={"name":"Changed","description":"Changed","side":"A","ap":-5}
    monkeypatch.setattr(raids,"modifier_catalog",lambda:modified)
    next_actual=raids.next_selection(r,[])
    assert next_actual==next_expected
    assert next_actual["modifier"]["id"]!=r["modifier"]["id"]
    assert next_actual["boss_definitions"]==r["boss_definitions"]

def test_stage_carry_survivors_records_and_final_boss():
    s=first()
    assert (s["raid_stage"],s["raid_total"],s["wave"],s["waves"])==(1,3,1,3)
    a=[u for u in s["units"] if u["side"]=="A"]
    a[0]["hp"]=0;a[0]["record"]["damage"]=33
    a[1]["hp"]=round(a[1]["max_hp"]*.5)
    a[1]["record"]["damage"]=76
    a[1]["ap"]=1;a[1]["cooldowns"]={"test":5};a[1]["effects"]=[{"id":"stunned","turns":2,"stacks":1,"source":"B0"}]
    original=copy.deepcopy(s["original_a"])
    hp_ratio=a[1]["hp"]/a[1]["max_hp"]
    s2=wave(victory(s))
    assert s2["status"]=="active" and s2["raid_stage"]==2 and s2["raid_total"]==3
    assert s2["original_a"]==original and s2["prior_records"][a[0]["character"]]["damage"]==33
    assert s2["prior_records"][a[1]["character"]]["damage"]==76
    assert s2["raid"]["stage_results"][0]["surviving"]==4
    survivors=[u for u in s2["units"] if u["side"]=="A"]
    assert len(survivors)==4 and all(u["character"]!=a[0]["character"] for u in survivors)
    carried=next(u for u in survivors if u["character"]==a[1]["character"])
    assert carried["hp"]==min(carried["max_hp"],max(1,round(carried["max_hp"]*(hp_ratio+.16))))
    assert "test" not in carried["cooldowns"] and not any(e["id"]=="stunned" for e in carried["effects"])
    s3=wave(victory(s2))
    assert s3["raid_stage"]==3 and s3["boss"]["id"]=="glass_warden" and s3["boss"]["phase"]==1
    assert len(s3["raid"]["stage_results"])==2 and len([u for u in s3["units"] if u["side"]=="A"])==4
    boss=next(u for u in s3["units"] if u.get("boss"))
    for phase in (2,3):
        damage_raw(s3,s3["units"][0],boss,100000000,"technology")
        assert s3["boss"]["phase"]==phase and boss["hp"]>0
    damage_raw(s3,s3["units"][0],boss,100000000,"technology")
    assert s3["boss"]["defeated"] and boss["hp"]==0

def test_full_raid_reward_boundary_progress_and_once_only(database):
    db,a,other,ids=database
    request=Start(mode="raid",raid_id="fractured_museum",members=ids,control="auto",seed=1234)
    state=build(db,a,request)
    row=Battle(owner=a.id,mode="raid",state=state);db.add(row);db.commit()
    assert state["raid_stage"]==1
    simulate(state);assert state["winner"]=="A"
    before=a.points
    settle(db,a,row,state);db.flush()
    assert a.points==before and row.status=="active" and state["rewards"] is None
    assert not db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all()
    state=wave(state,db,a);simulate(state);assert state["winner"]=="A" and state["raid_stage"]==2
    state=wave(state,db,a);simulate(state);assert state["winner"]=="A" and state["raid_stage"]==3
    assert wave(state,db,a) is state
    settle(db,a,row,state);db.flush()
    assert row.status=="complete" and state["rewards"]["first_clear"]
    assert state["raid"]["cleared_stages"]==3 and len(state["raid"]["stage_results"])==3
    assert a.points-before==raids.definitions()[0]["reward"]
    loot=state["rewards"]["loot"]
    assert len(loot)==3 and loot[0]["set_id"]=="museum_relics" and loot[0]["source"]["raid_id"]=="fractured_museum"
    gear_count=len(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all())
    settle(db,a,row,state);db.flush()
    assert a.points-before==raids.definitions()[0]["reward"]
    assert len(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all())==gear_count==3
    assert raids.available(db,a)[1]["unlocked"] and not raids.available(db,other)[1]["unlocked"]
    row.state=state;db.flush()
    from ud.analytics import statistics
    stats=statistics(db,a)["combat"]
    assert stats["total"]==1 and stats["mean_rounds"]==state["raid"]["total_rounds"]
    assert stats["mean_damage"]==sum(sum(r["damage"].values()) for r in state["raid"]["stage_results"])
    assert stats["mean_healing"]==sum(sum(r["healing"].values()) for r in state["raid"]["stage_results"])
    assert stats["abilities"] and stats["damage_types"]
    for bad in ({"control":"both"},{"opponents":[ids[0]]},{"free_progress":True},{"raid_id":"eclipse_spire"}):
        with pytest.raises(HTTPException):build(db,a,request.model_copy(update=bad))

def test_failed_raid_no_rewards_or_unlock(database):
    db,a,other,ids=database
    s=build(db,a,Start(mode="raid",raid_id="fractured_museum",members=ids,seed=128))
    row=Battle(owner=a.id,mode="raid",state=s);db.add(row);db.flush()
    s["status"]="complete";s["winner"]="B"
    assert wave(s) is s
    settle(db,a,row,s);db.flush()
    assert s["rewards"]["xp"]==s["rewards"]["promotion"]==s["rewards"]["training"]==0
    assert not s["rewards"].get("loot") and s["raid"]["cleared_stages"]==0
    assert not raids.available(db,a)[1]["unlocked"]

def test_raid_simulates_whole_route_without_writes(database):
    db,a,_,ids=database
    b=Sim(mode="raid",raid_id="fractured_museum",members=ids,count=2,seed=115,control="auto")
    result=simulations(b,db,a)
    assert result["count"]==2 and result["wins"]["A"]==2 and result["rewards"] is False
    assert result["mean_rounds"]>2
    assert not db.scalars(select(Battle).where(Battle.owner==a.id)).all()
    assert not db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind.in_(["gear","raid_progress"]))).all()
    with pytest.raises(HTTPException):simulations(b.model_copy(update={"count":101}),db,a)
