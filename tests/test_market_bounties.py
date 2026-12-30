"""UTC rotation, server-priced stock, first-clear-only daily bounty rewards."""
import copy
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle,Entry
from ud import market,bounties
from ud.arena import Start,build,settle,Sim,simulations
from ud.combat import simulate
from ud.gear import materials_balance,loot_plan
from ud.progression import starter_tokens,balances
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture
def database(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'daily.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="daily-a",display="A",password="test",game_mode="progression",recruit_tokens=starter_tokens(),points=1000,training=1000)
        other=Account(username="daily-b",display="B",password="test",game_mode="sandbox",points=1000,training=1000)
        db.add_all([a,other]);db.flush()
        aids=[];oids=[]
        for i,cl in enumerate(("brawler","medic","hacker","marksman","bodyguard")):
            b=foundation(500+i,"custom",{"rank":6,"archetype":cl});b["level"]=120
            state=finalize(b,local_bio(b))
            for owner,ids in ((a,aids),(other,oids)):
                row=Character(owner=owner.id,name=f"Fixture {i}",rank=6,level=120,archetype=cl,state=copy.deepcopy(state))
                db.add(row);db.flush();ids.append(row.id)
        db.commit()
        yield db,a,other,aids,oids
    engine.dispose()

DAY="2026-12-30"
NEXT="2026-12-31"

def test_market_rotation_and_profile_stock(database,monkeypatch):
    db,a,other,*_=database
    monkeypatch.setattr(market,"day_key",lambda ts=None:DAY)
    c=market.get_market(db,a)
    assert c["day"]==DAY and len(c["offers"])==7
    assert len(market.get_market(db,other)["offers"])==4
    assert market.offers(DAY,True)==market.offers(DAY,True)
    assert market.offers(DAY,True)!=market.offers(NEXT,True)
    gear=next(o for o in c["offers"] if o["slot"]=="gear_basic")
    points=a.points;training=a.training
    bought=market.buy(market.Purchase(offer_id=gear["id"]),db,a)
    item=bought["reward"]["gear"]
    assert item["bonuses"]==gear["item"]["bonuses"] and item["rarity"]==gear["item"]["rarity"]
    assert item["generation"]["status"]=="queued" and item["source"]["market_day"]==DAY
    assert a.points==points-gear["cost"]["promotion"] and a.training==training-gear["cost"]["training"]
    assert next(o for o in bought["market"]["offers"] if o["id"]==gear["id"])["remaining"]==0
    before=(a.points,a.training)
    with pytest.raises(HTTPException):market.buy(market.Purchase(offer_id=gear["id"]),db,a)
    assert (a.points,a.training)==before
    assert next(o for o in market.get_market(db,other)["offers"] if o["id"]==gear["id"])["remaining"]==1
    monkeypatch.setattr(market,"day_key",lambda ts=None:NEXT)
    with pytest.raises(HTTPException):market.buy(market.Purchase(offer_id=gear["id"]),db,a)
    assert market.get_market(db,a)["day"]==NEXT
    assert next(o for o in market.get_market(db,a)["offers"] if o["slot"]=="gear_basic")["remaining"]==1
    # Previous date receipts persist; importing or going back to that date cannot refill stock.
    assert market.catalog(db,a,DAY)["offers"][0]["remaining"]==0

def test_tokens_materials_and_insufficient_resources(database,monkeypatch):
    db,a,other,*_=database
    monkeypatch.setattr(market,"day_key",lambda ts=None:DAY)
    token=next(o for o in market.get_market(db,a)["offers"] if o["slot"]=="token_standard")
    for remaining in (1,0):
        result=market.buy(market.Purchase(offer_id=token["id"]),db,a)
        assert result["reward"]["tokens"]=={"standard":2}
        assert next(o for o in result["market"]["offers"] if o["id"]==token["id"])["remaining"]==remaining
    assert balances(a)["standard"]==14
    with pytest.raises(HTTPException):market.buy(market.Purchase(offer_id=token["id"]),db,a)
    with pytest.raises(HTTPException):market.buy(market.Purchase(offer_id=token["id"]),db,other)
    mat=next(o for o in market.get_market(db,a)["offers"] if o["slot"]=="supplies")
    result=market.buy(market.Purchase(offer_id=mat["id"]),db,a)
    from ud.gear_rules import empty_materials
    assert result["reward"]["materials"]=={**empty_materials(),"components":8,"alloy":3,"cores":1}
    assert materials_balance(db,a.id)==result["reward"]["materials"]
    # No stock or item side effect on an unaffordable attempt.
    other.points=other.training=0;db.commit()
    before=market.get_market(db,other)
    with pytest.raises(HTTPException):market.buy(market.Purchase(offer_id=mat["id"]),db,other)
    assert market.get_market(db,other)["offers"]==before["offers"]
    assert materials_balance(db,other.id)==empty_materials()

def test_daily_validators_and_merge():
    assert market.merge_stock({"day":DAY,"purchases":{"supplies":1}},{"day":DAY,"purchases":{"supplies":2,"token_mid":1}})=={"day":DAY,"purchases":{"supplies":2,"token_mid":1}}
    assert bounties.merge_progress({"day":DAY,"completed":["legendary"]},{"day":DAY,"completed":["street"]})=={"day":DAY,"completed":["street","legendary"]}
    for bad in ({"day":"20261230","purchases":{}},{"day":DAY,"purchases":{"gear_basic":2}},{"day":DAY,"purchases":{"token_mid":True}},{"day":DAY,"purchases":{"fake":1}}):
        with pytest.raises(ValueError):market.validate_stock(bad)
    for bad in ({"day":DAY,"completed":["street","street"]},{"day":DAY,"completed":["fake"]},{"day":"2026-02-31","completed":[]},{"day":DAY,"completed":[{}]}):
        with pytest.raises(ValueError):bounties.validate_progress(bad)
    with pytest.raises(ValueError):market.merge_stock({"day":DAY,"purchases":{}},{"day":NEXT,"purchases":{}})

def new_bounty(db,a,ids,slot="street",day=DAY,**kw):
    req=Start(mode="bounty",bounty_id=day+":"+slot,members=ids,control="auto",**kw)
    s=build(db,a,req);row=Battle(owner=a.id,mode="bounty",state=s);db.add(row);db.flush()
    return row,s

def finish(db,a,row,s):
    simulate(s);assert s["status"]=="complete" and s["winner"]=="A"
    settle(db,a,row,s);row.state=s;db.flush()
    return s["rewards"]

def test_bounty_seed_rotation_and_opponents(database,monkeypatch):
    db,a,other,ids,_=database
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:DAY)
    catalog=bounties.available(db,a)
    assert len(catalog["bounties"])==3 and catalog["completed"]==0
    assert [b["size"] for b in catalog["bounties"]]==[3,4,5]
    assert bounties.spec(DAY,"street")==bounties.spec(DAY,"street")
    assert bounties.opponents(bounties.spec(DAY,"street"))!=bounties.opponents(bounties.spec(NEXT,"street"))
    assert not any(b["reward"]["tokens"] for b in bounties.available(db,other)["bounties"])
    req=Start(mode="bounty",bounty_id=DAY+":street",members=ids,control="A")
    s=build(db,a,req)
    assert s["bounty"]["first_attempt"] and s["bounty_slot"]=="street" and s["seed"]==bounties.seed_for(DAY,"street")
    assert s["mode"]=="bounty" and len([u for u in s["units"] if u["side"]=="B"])==3
    assert loot_plan(s,preview=True)["count"]==1
    for bad in ({"seed":1},{"opponents":[ids[-1]]},{"control":"both"},{"bounty_id":NEXT+":street"},{"free_progress":True}):
        with pytest.raises(HTTPException):build(db,a,req.model_copy(update=bad))

def test_bounty_first_clear_race_and_day_rollover(database,monkeypatch):
    db,a,other,ids,other_ids=database
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:DAY)
    row1,s1=new_bounty(db,a,ids);row2,s2=new_bounty(db,a,ids)
    before=a.points;initial=balances(a).copy()
    first=finish(db,a,row1,s1)
    assert first["first_clear"] and first["tokens"]=={"standard":1} and s1["bounty_eligible"]
    assert a.points-before==35 and balances(a)["standard"]==initial["standard"]+1
    assert len(first["loot"])==1 and first["loot"][0]["set_id"]=="rivals_mark"
    assert first["loot"][0]["source"]["bounty_day"]==DAY and first["loot"][0]["source"]["bounty_slot"]=="street"
    before_chars={c.id:copy.deepcopy(c.state) for c in db.scalars(select(Character).where(Character.owner==a.id))}
    before=(a.points,a.training,balances(a))
    repeat=finish(db,a,row2,s2)
    assert repeat["practice"] and not repeat["first_clear"] and repeat["promotion"]==repeat["training"]==repeat["xp"]==0
    assert not repeat["loot"] and not repeat["tokens"] and not s2["bounty_eligible"]
    assert before==(a.points,a.training,balances(a)) and before_chars=={c.id:c.state for c in db.scalars(select(Character).where(Character.owner==a.id))}
    assert bounties.available(db,a)["completed"]==1 and bounties.available(db,other)["completed"]==0
    # A legitimate battle started before reset can finish once, not every replay of that day.
    old,old_state=new_bounty(db,a,ids,"veteran")
    stale,stale_state=new_bounty(db,a,ids,"veteran")
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:NEXT)
    assert bounties.available(db,a)["completed"]==0
    old_result=finish(db,a,old,old_state);assert old_result["first_clear"] and len(old_result["loot"])==2 and old_result["tokens"]=={"elite":1}
    assert not finish(db,a,stale,stale_state)["first_clear"]
    assert bounties.available(db,a,DAY)["completed"]==2
    new,new_state=new_bounty(db,a,ids,"street",NEXT)
    assert finish(db,a,new,new_state)["first_clear"] and bounties.available(db,a)["completed"]==1
    # Sandbox bounty grants gear, never recruitment tokens.
    other_row,other_state=new_bounty(db,other,other_ids,"street",NEXT)
    other_reward=finish(db,other,other_row,other_state)
    assert other_reward["first_clear"] and other_reward["tokens"]=={} and len(other_reward["loot"])==1

def test_bounty_simulation_readonly(database,monkeypatch):
    db,a,_,ids,_=database
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:DAY)
    result=simulations(Sim(mode="bounty",bounty_id=DAY+":street",members=ids,count=2,control="auto"),db,a)
    assert result["wins"]["A"]==2 and not result["rewards"]
    assert bounties.available(db,a)["completed"]==0 and balances(a)==starter_tokens()
    assert a.points==a.training==1000
    assert not db.scalars(select(Battle).where(Battle.owner==a.id)).all()
