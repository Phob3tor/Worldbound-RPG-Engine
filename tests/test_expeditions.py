import pytest
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Battle
from ud.rpg import foundation,finalize,local_bio
from ud.progression import starter_tokens,balances
from ud.expeditions import start,claim,cancel,catalog,Start,portable_data
from ud.arena import start as battle_start,Start as BattleStart,abandon
from ud.gear import materials_balance

@pytest.fixture
def store(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'exp.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(e);S=sessionmaker(e,expire_on_commit=False)
    with S() as db:
        a=Account(username="exp",password="x",display="Excursion",settings={},game_mode="progression",recruit_tokens=starter_tokens())
        b=Account(username="other",password="x",display="Other",settings={})
        db.add_all([a,b]);db.flush();ids=[]
        for i in range(5):
            f=foundation(i+9,"mythic");f["level"]=60;state=finalize(f,local_bio(f))
            c=Character(owner=a.id,name=f"Fixture {i}",rank=6,level=60,archetype=state["archetype"],state=state);db.add(c);db.flush();ids.append(c.id)
        db.commit()
        yield S,a.id,b.id,ids

def test_time_reservations_reward_and_cancel(store,monkeypatch):
    S,aid,other,ids=store
    clock=[1000000.0]
    monkeypatch.setattr("ud.expeditions.now",lambda:clock[0])
    with S() as db:
        a=db.get(Account,aid)
        assert not catalog(db,a)["active"]
        assert not list(db.scalars(select(Entry).where(Entry.kind=="expedition")))
        e=start(Start(route="recovery",members=ids[:2]),db,a)
        assert e["remaining"]==2700 and not e["ready"]
        with pytest.raises(HTTPException):start(Start(route="courier",members=[ids[0]]),db,a)
        with pytest.raises(HTTPException):battle_start(BattleStart(members=[ids[0]],mode="arena"),db,a)
        with pytest.raises(HTTPException):claim(e["id"],db,a)
        with pytest.raises(HTTPException):claim(e["id"],db,db.get(Account,other))
        # Unassigned characters may fight; active battle participants cannot be dispatched.
        battle=battle_start(BattleStart(members=[ids[2]],mode="arena"),db,a)
        with pytest.raises(HTTPException):start(Start(route="courier",members=[ids[2]]),db,a)
        abandon(battle["id"],db,a)
        e2=start(Start(route="courier",members=[ids[2]]),db,a)
        cancel(e2["id"],db,a)
        assert balances(a)==starter_tokens()
        assert a.points==0
        clock[0]+=2700
        assert catalog(db,a)["active"][0]["ready"]
        result=claim(e["id"],db,a)
        assert result["status"]=="claimed" and balances(a)["standard"]==11
        from ud.gear_rules import empty_materials
        assert a.points==8 and a.training==12 and materials_balance(db,aid)=={**empty_materials(),"components":8,"alloy":1,"cores":0}
        with pytest.raises(HTTPException):claim(e["id"],db,a)
        assert battle_start(BattleStart(members=[ids[0]],mode="arena"),db,a)["status"]=="active"
        # Canonical portable validation includes timing, status and IDs.
        d=portable_data(db.get(Entry,e["id"]).data,set(ids));assert d["status"]=="claimed"

def test_concurrent_claim_and_slot_limit(store,monkeypatch):
    S,aid,_,ids=store
    clock=[2000000.]
    monkeypatch.setattr("ud.expeditions.now",lambda:clock[0])
    with S() as db:
        a=db.get(Account,aid)
        es=[start(Start(route="courier",members=[i]),db,a) for i in ids[:3]]
        with pytest.raises(HTTPException):start(Start(route="courier",members=[ids[3]]),db,a)
    clock[0]+=900
    def call():
        with S() as db:
            try:claim(es[0]["id"],db,db.get(Account,aid));return True
            except HTTPException as e:assert e.status_code==409;return False
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _:call(),range(2)))==[False,True]
    with S() as db:assert db.get(Account,aid).training==5
