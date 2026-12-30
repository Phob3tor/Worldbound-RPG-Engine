"""Regression tests for the server-owned recruitment economy."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Job,Character
from ud.generation_settings import default_generation_settings
from ud.progression import TOKENS,starter_tokens,balances,drop_odds,grant,DROP_TABLE,catalog
from ud.jobs import Recruit,recruit,retry,clear_queue,ClearQueue,save_settings,Config
from ud.roster import create,Create,edit,Edit,examples
from ud.rpg import foundation,finalize,local_bio
from ud.arena import Start,start,move,Move,simulations,Sim,preview_tokens,abandon
from ud.entries import create as create_entry, Data
from ud.packs import activate

@pytest.fixture
def store(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'game.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    S=sessionmaker(engine,expire_on_commit=False)
    with S() as db:
        a=Account(username="player",password="x",display="Player",settings=default_generation_settings(),game_mode="progression",recruit_tokens=starter_tokens())
        s=Account(username="cheat",password="x",display="Sandbox",settings=default_generation_settings())
        db.add_all([a,s]);db.commit()
        yield S,a.id,s.id

def test_drop_table_and_roll_boundaries():
    assert sum(starter_tokens().values())==10
    for i,table in enumerate(DROP_TABLE):
        assert 0<sum(table)<10000
        assert all(x>0 for x in table)
        if i:assert all(table[k]>DROP_TABLE[i-1][k] for k in range(1,6))
    a=Account(game_mode="progression",recruit_tokens=starter_tokens())
    odds=catalog()[0];offset=0
    for key,chance in odds["chances"].items():
        assert grant(a,odds,roll=offset)=={key:1}
        assert grant(a,odds,roll=offset+chance-1)=={key:1}
        offset+=chance
    assert grant(a,odds,roll=9999)=={}
    assert grant(a,odds,True,0)=={"standard":2}
    assert grant(a,odds,True,9999)=={"standard":1}
    def odds_for(rank,level,size,mode="arena",diff="normal",waves=1):
        return drop_odds({"mode":mode,"enemy_params":{"rank":rank,"level":level,"size":size},"difficulty":diff,"waves":waves})
    low=odds_for(1,1,1); high=odds_for(6,125,5)
    assert low["tier"]==1 and high["tier"]==6
    assert high["chances"]["legendary"]>low["chances"]["legendary"]
    assert odds_for(1,1,3,"survival",waves=10)["tier"]>odds_for(1,1,3,"survival",waves=1)["tier"]
    assert odds_for(1,1,1,"sandbox") is None

def test_atomic_paid_queue_concurrency_retries_and_sandbox(store):
    S,aid,sid=store
    with S() as db:
        a=db.get(Account,aid)
        for kwargs in ({"token":"mythic"},{"token":"custom"},{"seed":1},{"overrides":{"rank":6}},{"enemy":True},{"count":11}):
            with pytest.raises(HTTPException):recruit(Recruit(**kwargs),db,a)
            db.rollback()
        assert balances(a)==starter_tokens()
        assert len(recruit(Recruit(test=True,generation="portrait"),db,a)["ids"])==1
        assert balances(a)==starter_tokens()
    def pull():
        with S() as db:
            try:return recruit(Recruit(count=6),db,db.get(Account,aid))["ids"]
            except HTTPException as e:
                assert e.status_code==409
                return []
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:pull(),range(2)))
    assert sorted(map(len,results))==[0,6]
    ids=max(results,key=len)
    with S() as db:
        a=db.get(Account,aid)
        assert balances(a)["standard"]==4
        j=db.get(Job,ids[0]);base=deepcopy(j.payload["base"])
        j.status="failed";db.commit()
        clear_queue(ClearQueue(include_waiting=True),db,a)
        assert not db.get(Job,ids[0]).payload.get("queue_hidden")
        retry(ids[0],{"use_current_settings":True},db,a)
        assert db.get(Job,ids[0]).payload["base"]==base
        assert balances(a)["standard"]==4
        s=db.get(Account,sid)
        assert len(recruit(Recruit(count=12,token="mythic"),db,s)["ids"])==12
        assert balances(s)["standard"]==0

def test_no_manual_bypasses_and_practice_only(store):
    S,aid,sid=store
    with S() as db:
        a=db.get(Account,aid)
        with pytest.raises(HTTPException):create(Create(overrides={"rank":6}),db,a)
        with pytest.raises(HTTPException):examples(db,a)
        with pytest.raises(HTTPException):save_settings(Config(sandbox_free=True),db,a)
        with pytest.raises(HTTPException):activate("default",db,a)
        with pytest.raises(HTTPException):create_entry("chapter",Data(name="Cheat",data={}),db,a)
        # Fixture is strong enough for deterministic battle tests; production
        # Progression accounts can obtain these stats only through play.
        ids=[]
        for i in range(5):
            b=foundation(42+i,"mythic");b["level"]=100
            s=finalize(b,local_bio(b))
            row=Character(owner=aid,name=f"Fixture {i}",rank=6,level=100,archetype=s["archetype"],state=s)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        with pytest.raises(HTTPException):edit(ids[0],Edit(rank=1),db,a)
        for kwargs in ({"control":"both"},{"control":"B"},{"opponents":[ids[1]]},{"seed":1},{"free_progress":True},{"initial":{"B0":{"hp_fraction":0.1}}}):
            with pytest.raises(HTTPException):start(Start(members=ids,**kwargs),db,a)
        initial=balances(a)
        # All practice fights, even against generated foes, award nothing.
        b=start(Start(members=ids,mode="sandbox",control="both",size=1),db,a)
        done=move(b["id"],Move(auto=True,steps=1000),db,a)
        assert done["winner"]=="A" and "tokens" not in done["rewards"] and done["rewards"]["xp"]==0
        assert balances(a)==initial
        simulations(Sim(members=ids,mode="arena",count=2,size=1,control="auto"),db,a)
        assert balances(a)==initial
        req=Start(members=ids,mode="campaign",mission="roses_1",control="auto")
        preview=preview_tokens(req,db,a)["odds"]
        b=start(req,db,a)
        assert b["token_odds"]==preview and preview["tier"]>=1
        abandoned=abandon(b["id"],db,a)
        assert abandoned["status"]=="abandoned" and balances(a)==initial
        b=start(req,db,a)
        assert b["token_odds"]==preview
        done=move(b["id"],Move(auto=True,steps=1000),db,a)
        assert done["winner"]=="A" and done["rewards"]["first_clear"]
        earned=done["rewards"]["tokens"];assert earned["standard"]>=1
        after=balances(a)
        assert after["standard"]>=initial["standard"]+1
        # Sending stale moves to completed battles cannot pay twice.
        again=move(b["id"],Move(auto=True,steps=1000),db,a)
        assert again["rewards"]==done["rewards"] and balances(a)==after
        b2=start(Start(members=ids,mode="campaign",mission="roses_1",control="auto"),db,a)
        done2=move(b2["id"],Move(auto=True,steps=1000),db,a)
        assert not done2["rewards"].get("first_clear")
        assert sum(done2["rewards"]["tokens"].values())<=1
        # Final raid and survival pay only once after the last stage.
        for mode,kw in (("survival",{"waves":3,"size":1}),("raid",{"raid_id":"fractured_museum"})):
            b=start(Start(members=ids,mode=mode,control="auto",**kw),db,a)
            before=balances(a);odds=b["token_odds"]
            for _ in range(b["waves"]-1):
                b=move(b["id"],Move(auto=True,steps=1000),db,a)
                assert b["status"]=="active" and balances(a)==before and b["token_odds"]==odds
            b=move(b["id"],Move(auto=True,steps=1000),db,a)
            assert b["status"]=="complete" and b["winner"]=="A" and "tokens" in b["rewards"]

def test_progression_portable_pending_wallet_and_mode_boundary(store):
    import asyncio,io
    from fastapi import UploadFile
    from ud.portable import export,import_zip,Export
    S,aid,sid=store
    with S() as db:
        a=db.get(Account,aid);sandbox=db.get(Account,sid)
        ids=recruit(Recruit(count=3),db,a)["ids"]
        exported=export(Export(),db,a).body
        fresh=Account(username="fresh",password="x",display="Fresh",settings=default_generation_settings(),game_mode="progression",recruit_tokens=starter_tokens())
        db.add(fresh);db.commit()
        async def restore(raw,who):
            return await import_zip(UploadFile(io.BytesIO(raw),filename="profile.zip"),db,who)
        with pytest.raises(HTTPException):asyncio.run(restore(export(Export(),db,sandbox).body,fresh))
        assert balances(fresh)==starter_tokens()
        assert asyncio.run(restore(exported,fresh))["characters"]==0
        assert balances(fresh)["standard"]==7
        restored=list(db.scalars(select(Job).where(Job.owner==fresh.id)))
        assert len(restored)==3
        assert all(j.status=="cancelled" and j.payload["paid_token"]=="standard" for j in restored)
        original_seeds={db.get(Job,id).payload["base"]["seed"] for id in ids}
        assert {j.payload["base"]["seed"] for j in restored}==original_seeds
        retry(restored[0].id,{"use_current_settings":True},db,fresh)
        assert balances(fresh)["standard"]==7
        with pytest.raises(HTTPException):asyncio.run(restore(exported,fresh))
        assert balances(fresh)["standard"]==7

def test_loss_no_tokens_and_cannot_control_enemies(store):
    S,aid,_=store
    with S() as db:
        a=db.get(Account,aid)
        st=finalize(foundation(99,"custom",{"rank":1}),local_bio(foundation(99,"custom",{"rank":1})))
        c=Character(owner=aid,name="Weak recruit",rank=1,level=1,archetype=st["archetype"],state=st);db.add(c);db.commit()
        b=start(Start(members=[c.id],rank=6,level=150,size=5,difficulty="expert"),db,a)
        initial=balances(a)
        while b["status"]=="active" and not b["active"].startswith("B"):
            b=move(b["id"],Move(auto=True,steps=1),db,a)
        if b["status"]=="active":
            with pytest.raises(HTTPException):move(b["id"],Move(ability="wait"),db,a)
            b=move(b["id"],Move(auto=True,steps=1000),db,a)
        assert b["winner"]=="B" and "tokens" not in b["rewards"] and balances(a)==initial
