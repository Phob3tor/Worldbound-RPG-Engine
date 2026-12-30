"""Rotating daily boss and restricted weekly challenge receipts and actual combat."""
import copy
import pytest
from sqlalchemy import select
from fastapi import HTTPException
from ud import challenges
from ud.arena import Start,build
from ud.bosses import boss_damage
from ud.db import Character
from ud.gear import loot_plan
from ud.progression import balances
from test_market_bounties import database,finish
from ud.db import Battle

DAY="2026-12-30"
WEEK="2026-12-28"

def new(db,a,ids,mode="daily_boss",slot="boss",period=DAY,**kw):
    req=Start(mode=mode,challenge_id=f"{mode}:{period}:{slot}",members=ids,control="auto",**kw)
    s=build(db,a,req);row=Battle(owner=a.id,mode=mode,state=s);db.add(row);db.flush()
    return row,s

def test_periods_and_receipt_validation():
    assert challenges.week(DAY)==WEEK
    assert challenges.week("2027-01-03")==WEEK
    assert challenges.week("2027-01-04")=="2027-01-04"
    a={"mode":"weekly_challenge","period":WEEK,"completed":["limited"]}
    b={**a,"completed":["allegiance"]}
    assert challenges.merge_progress(a,b)["completed"]==["limited","allegiance"]
    for bad in ({**a,"period":DAY},{**a,"completed":[{}]},{**a,"completed":["boss"]},{**a,"completed":["limited","limited"]}):
        with pytest.raises(ValueError):challenges.validate_progress(bad)
    assert challenges.spec("daily_boss",DAY,"boss")==challenges.spec("daily_boss",DAY,"boss")
    choices={tuple(challenges.spec("daily_boss",f"2026-12-{i:02}","boss")["resistances"].items()) for i in range(1,20)}
    assert len(choices)>4
    assert challenges.spec("daily_boss",DAY,"boss")["boss_id"]!=challenges.spec("daily_boss","2026-12-31","boss")["boss_id"]
    assert challenges.spec("weekly_challenge",WEEK,"allegiance")["restriction"]["faction_id"]!=challenges.spec("weekly_challenge","2027-01-04","allegiance")["restriction"]["faction_id"]

def test_daily_boss_phase_and_repeat_safety(database,monkeypatch):
    db,a,other,ids,_=database
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:DAY)
    row,s=new(db,a,ids);second,s2=new(db,a,ids)
    b=s["challenge"];boss=next(u for u in s["units"] if u["id"]=="B0")
    assert s["boss"]["phase"]==1 and b["first_attempt"]
    assert all(boss["resistances"][k]==v for k,v in b["resistances"].items())
    assert boss_damage(s,None,boss,10**9)<boss["hp"]
    assert loot_plan(s,preview=True)["rolls"][0]["set_id"]==b["set_id"]
    before=(a.points,balances(a))
    result=finish(db,a,row,s)
    assert result["first_clear"] and len(result["loot"])==2 and result["tokens"]=={"elite":1}
    assert result["loot"][0]["source"]["challenge_id"]==b["id"]
    assert s["boss"]["defeated"] and a.points-before[0]==85
    before=(a.points,a.training,balances(a))
    # Concurrent same-date start cannot pay again even across rollover.
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:"2026-12-31")
    result=finish(db,a,second,s2)
    assert result["practice"] and not result["first_clear"] and not result["loot"] and not result["tokens"]
    assert (a.points,a.training,balances(a))==before
    with pytest.raises(HTTPException):new(db,a,ids)
    assert challenges.catalog(db,a)["groups"][0]["completed"]==0
    assert challenges.catalog(db,other)["groups"][0]["completed"]==0

def test_weekly_team_rules(database,monkeypatch):
    db,a,other,ids,_=database
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:DAY)
    info=challenges.spec("weekly_challenge",WEEK,"allegiance")
    with pytest.raises(HTTPException):new(db,a,ids,mode="weekly_challenge",slot="limited",period=WEEK)
    with pytest.raises(HTTPException):new(db,a,ids[:1],mode="weekly_challenge",slot="allegiance",period=WEEK)
    for cid in ids[:2]:
        c=db.get(Character,cid);st=copy.deepcopy(c.state)
        from ud.faction_rules import FACTION_IDS
        st["faction_id"]=info["restriction"]["faction_id"]
        c.state=st
    db.flush()
    row,s=new(db,a,ids,mode="weekly_challenge",slot="allegiance",period=WEEK)
    result=finish(db,a,row,s)
    assert result["first_clear"] and result["tokens"]=={"rare":1} and result["loot"][0]["set_id"]==info["set_id"]
    _,p=challenges.progress(db,a.id,"weekly_challenge",WEEK);assert p["completed"]==["allegiance"]
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:"2027-01-04")
    assert challenges.catalog(db,a)["groups"][1]["completed"]==0

def test_restricted_config_and_sandbox(database,monkeypatch):
    db,a,other,ids,oids=database
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:DAY)
    req=Start(mode="daily_boss",challenge_id="daily_boss:"+DAY+":boss",members=ids)
    for bad in ({"control":"both"},{"seed":2},{"opponents":[ids[0]]},{"free_progress":True},{"challenge_id":"weekly_challenge:"+WEEK+":limited"}):
        with pytest.raises(HTTPException):build(db,a,req.model_copy(update=bad))
    row,s=new(db,other,oids)
    result=finish(db,other,row,s)
    assert result["first_clear"] and result["tokens"]=={} and len(result["loot"])==2
