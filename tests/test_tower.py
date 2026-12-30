"""Fixed tower floors, progression-only milestone tokens and first-clear idempotence."""
import copy
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle,Entry
from ud import tower
from ud.arena import Start,build,settle,Sim,simulations
from ud.combat import make_battle,simulate
from ud.progression import starter_tokens,balances
from ud.rpg import foundation,finalize,local_bio

def party():
    chars=[]
    for i,cl in enumerate(("brawler","medic","hacker","marksman","bodyguard")):
        b=foundation(500+i,"custom",{"rank":6,"archetype":cl});b["level"]=90
        st=finalize(b,local_bio(b))
        chars.append({"id":f"char-{i}","name":f"Recruit {i}","state":st,"portrait":None})
    return chars

@pytest.fixture
def database(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'tower.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="tower-a",display="A",password="test",game_mode="progression",recruit_tokens=starter_tokens())
        other=Account(username="tower-b",display="B",password="test",game_mode="sandbox")
        db.add_all([a,other]);db.flush()
        ids=[];other_ids=[]
        for c in party():
            for owner,target_ids in ((a,ids),(other,other_ids)):
                st=copy.deepcopy(c["state"])
                row=Character(owner=owner.id,name=c["name"],rank=st["rank"],level=st["level"],archetype=st["archetype"],state=st)
                db.add(row);db.flush();target_ids.append(row.id)
        db.commit()
        yield db,a,other,ids,other_ids
    engine.dispose()

def test_catalog_fixed_floors_and_valid_progress(database):
    db,a,other,*_=database
    catalog=tower.available(db,a)
    assert catalog["total"]==40 and catalog["highest_floor"]==0 and len(catalog["floors"])==40
    assert [f["floor"] for f in catalog["floors"] if f["unlocked"]]==[1]
    assert [f["floor"] for f in catalog["floors"] if f["milestone"]]==list(range(5,41,5))
    assert all(f["reward"]["gear_count"]==(1 if f["floor"]<=20 else 2) for f in catalog["floors"] if f["milestone"])
    previous=None
    for f in catalog["floors"]:
        assert 1<=f["rank"]<=6 and 1<=f["level"]<=150 and 3<=f["size"]<=5
        if previous:
            for k in ("rank","level","size","multiplier"):assert f[k]>=previous[k]
        previous=f
    assert previous["rank"]==6 and previous["level"]==150 and previous["multiplier"]==1.35
    for bad in ({"highest_floor":-1},{"highest_floor":41},{"highest_floor":False},{"highest_floor":1.1},{"highest_floor":1,"extra":2}):
        with pytest.raises(ValueError):tower.validate_progress(bad)
    assert tower.complete(db,a,1) and not tower.complete(db,a,1) and not tower.complete(db,a,3)
    db.flush()
    assert [f["floor"] for f in tower.available(db,a)["floors"] if f["unlocked"]]==[1,2]
    assert tower.available(db,other)["highest_floor"]==0
    assert all(not f["reward"]["tokens"] for f in tower.available(db,other)["floors"])

def test_fixed_opponents_and_last_floor_scaling():
    f=tower.floor_spec(40)
    r=tower.opponents(f)
    assert r==tower.opponents(f) and r!=tower.opponents(tower.floor_spec(39))
    base=make_battle(party(),r,tower.seed_for(40),"tower",f["difficulty"],control="auto")
    scaled=make_battle(party(),r,tower.seed_for(40),"tower",f["difficulty"],control="auto",tower_setup=f)
    assert scaled["tower_floor"]==40 and scaled["tower"]["multiplier"]==1.35
    for b,s in zip(base["units"],scaled["units"]):
        if b["side"]=="A":
            assert b["max_hp"]==s["max_hp"] and b["stats"]==s["stats"]
        else:
            assert s["max_hp"]==round(b["max_hp"]*1.35)
            assert s["stats"]["attack"]==round(b["stats"]["attack"]*1.35)
            assert s["stats"]["defense"]==round(b["stats"]["defense"]*1.35)

def new_battle(db,a,ids,floor,**kw):
    req=Start(mode="tower",tower_floor=floor,members=ids,control="auto",**kw)
    state=build(db,a,req)
    row=Battle(owner=a.id,mode="tower",state=state);db.add(row);db.flush()
    return row,state

def finish(db,a,row,s):
    simulate(s)
    assert s["status"]=="complete" and s["winner"]=="A"
    settle(db,a,row,s);row.state=s;db.flush()
    return s["rewards"]

def test_first_clear_race_replays_and_milestone_progression(database):
    db,a,_,ids,_=database
    # Two unfinished runs can target the same available floor; only one can ever award it.
    row1,s1=new_battle(db,a,ids,1);row2,s2=new_battle(db,a,ids,1)
    assert s1["tower"]["first_attempt"] and s2["tower"]["first_attempt"]
    assert s1["seed"]==s2["seed"]==tower.seed_for(1)
    initial=balances(a).copy()
    r1=finish(db,a,row1,s1)
    assert r1["first_clear"] and r1["promotion"]==tower.floor_spec(1)["reward"]["promotion"]
    assert a.points==r1["promotion"] and balances(a)==initial
    before_points=a.points;before_training=a.training
    before_chars={c.id:copy.deepcopy(c.state) for c in db.scalars(select(Character).where(Character.owner==a.id))}
    r2=finish(db,a,row2,s2)
    assert not r2["first_clear"] and r2["practice"] and not s2["tower_eligible"]
    assert r2["promotion"]==r2["training"]==r2["xp"]==0 and not r2["loot"] and not r2["tokens"]
    assert a.points==before_points and a.training==before_training and balances(a)==initial
    assert before_chars=={c.id:c.state for c in db.scalars(select(Character).where(Character.owner==a.id))}
    for floor in range(2,6):
        row,s=new_battle(db,a,ids,floor)
        r=finish(db,a,row,s)
        assert r["first_clear"]
    assert tower.available(db,a)["highest_floor"]==5
    assert r["tokens"]=={"elite":1} and balances(a)["elite"]==1
    assert len(r["loot"])==1 and r["loot"][0]["set_id"]=="summit_vanguard" and r["loot"][0]["slot"]=="armor"
    assert r["loot"][0]["source"]["tower_floor"]==5
    before=balances(a).copy();points=a.points
    settle(db,a,row,s);db.flush()
    replay,state=new_battle(db,a,ids,5)
    assert not state["tower"]["first_attempt"]
    rr=finish(db,a,replay,state)
    assert rr["practice"] and not rr["first_clear"] and not rr["loot"] and not rr["tokens"]
    assert a.points==points and balances(a)==before
    assert len(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all())==1

def test_invalid_overrides_and_loss_and_sandbox_tokens(database):
    db,a,other,ids,other_ids=database
    req=Start(mode="tower",tower_floor=1,members=ids,control="A")
    for bad in ({"tower_floor":2},{"control":"both"},{"seed":123},{"opponents":[ids[-1]]},{"opponents_formation":{ids[1]:"front"}},{"initial":{"A0":{}}},{"background_media":"fake"},{"free_progress":True}):
        with pytest.raises(HTTPException):build(db,a,req.model_copy(update=bad))
    row,s=new_battle(db,a,ids,1)
    s["status"]="complete";s["winner"]="B"
    settle(db,a,row,s);db.flush()
    assert tower.available(db,a)["highest_floor"]==0 and not s["tower_eligible"]
    assert s["rewards"]["xp"]==s["rewards"]["promotion"]==s["rewards"]["training"]==0
    assert not s["rewards"]["tokens"] and not s["rewards"]["loot"] and balances(a)==starter_tokens()
    # Sandbox milestones award equipment but do not mutate recruitment token balances.
    for f in range(1,5):assert tower.complete(db,other,f)
    db.flush()
    row,s=new_battle(db,other,other_ids,5)
    r=finish(db,other,row,s)
    assert r["first_clear"] and r["tokens"]=={} and len(r["loot"])==1

def test_tower_simulation_readonly(database):
    db,a,_,ids,_=database
    req=Sim(mode="tower",tower_floor=1,members=ids,control="auto",count=2)
    result=simulations(req,db,a)
    assert result["count"]==2 and result["wins"]["A"]==2 and not result["rewards"]
    assert a.points==a.training==0 and balances(a)==starter_tokens()
    assert tower.available(db,a)["highest_floor"]==0
    assert not db.scalars(select(Battle).where(Battle.owner==a.id)).all()
