"""Actual battle engine persistence and first-clear reward safety."""
import copy
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle,Entry,uid
from ud.content import module_scope,read,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud import rivalries as R,arena,combat,expeditions

@pytest.fixture
def world():
    pack=copy.deepcopy(get_module("underworld-dynasty")["data"]);scene=next(iter(pack["prompts"]["catalog"]["scenes"]))
    reward={"promotion":4,"training":5,"xp":12,"materials":{},"tokens":{"standard":1}}
    cfg=pack["world_rules"]
    cfg["nemesis"]={"enabled":True,"background":scene,"max_rivals":2,"max_stage":2,"rank":1,"level":1,"stage_levels":2,"ally_count":0,"reward":reward}
    cfg["crises"]={"enabled":True,"max_active":2,"max_stages":4,"templates":[{"id":"test_crisis","name":"Test crisis","description":"An original fictional crisis.","reward":reward,"stages":[{"id":f"stage_{i}","name":f"Stage {i}","description":"Fictional situation","scenes":[scene],"rank":1,"level":1,"size":1,"difficulty":"easy"} for i in [1,2]]}]}
    R.validate(pack)
    with module_scope("underworld-dynasty",pack):
        engine=create_engine("sqlite://");Base.metadata.create_all(engine)
        with Session(engine) as db:
            a=Account(id=uid(),username="test",password="x",display="Test",module_id="underworld-dynasty",game_mode="progression",settings={},points=0,training=0,recruit_tokens={});db.add(a)
            ids=[]
            for i in range(3):
                b=foundation(500+i,"custom",{"rank":6});b["level"]=ranks()[6]["max_level"];s=finalize(b,local_bio(b));cid=uid();ids.append(cid)
                db.add(Character(id=cid,owner=a.id,name=R.rival_name(s),rank=6,level=s["level"],archetype=s["archetype"],state=s))
            db.commit();yield db,a,ids

def finish(db,a,result):
    row=db.get(Battle,result["id"]);s=copy.deepcopy(row.state)
    while s["status"]=="active":combat.simulate(s,100)
    assert s["winner"]=="A",s["winner"]
    arena.settle(db,a,row,s);row.state=s;db.commit()
    assert row.status=="complete"
    return s

def test_real_nemesis_progression_lock_and_adaptation(world):
    db,a,ids=world;r=R.discover(db,a);assert r["stage"]==1
    battle=R.fight_nemesis(r["id"],R.Challenge(members=ids),db,a)
    with pytest.raises(HTTPException):expeditions.assert_available(db,a,ids)
    s=finish(db,a,battle);r=R.nemeses(db,a)["rivals"][0];assert r["stage"]==2
    assert s["rewards"]["promotion"]==4 and r["wins"]==1
    for v in r["adaptations"].values():assert 0<v<=R.ADAPT_STEP+1e-8
    if R.damage_profile(s):assert r["history"][-1]["damage_types"]==R.damage_profile(s)
    finish(db,a,R.fight_nemesis(r["id"],R.Challenge(members=ids),db,a));r=R.nemeses(db,a)["rivals"][0]
    assert r["status"]=="defeated" and r["wins"]==2
    with pytest.raises(HTTPException):R.fight_nemesis(r["id"],R.Challenge(members=ids),db,a)

def test_crisis_reward_once_and_portable_active_reset(world):
    db,a,ids=world
    def create():return R.new_crisis(R.CreateCrisis(template="test_crisis"),db,a)
    run=create()
    before=a.points
    s=finish(db,a,R.fight_crisis(run["id"],R.Challenge(members=ids),db,a));assert s["rewards"]["promotion"]==0
    s=finish(db,a,R.fight_crisis(run["id"],R.Challenge(members=ids),db,a));assert s["rewards"]["promotion"]==4 and a.points==before+4
    replay=create()
    for _ in range(2):s=finish(db,a,R.fight_crisis(replay["id"],R.Challenge(members=ids),db,a))
    assert s["rewards"]["promotion"]==0 and a.points==before+4
    active=create();b=R.fight_crisis(active["id"],R.Challenge(members=ids),db,a)
    records=[{"id":x.id,"kind":x.kind,"name":x.name,"data":x.data} for k in R.KINDS for x in R.rows(db,a,k)]
    battles={row.id for row in db.query(Battle).all()};canon=R.portable_records(records,set(ids),set(),battles,fresh=True)
    assert canon[active["id"]]["current_battle"] is None and canon[active["id"]]["stage_index"]==0 and canon[active["id"]]["status"]=="active"
    sandbox=R.portable_records(records,set(ids),set(),battles,fresh=False);assert sandbox[active["id"]]["status"]=="cancelled"
    fresh=Account(id=uid(),username="fresh",password="x",display="fresh",module_id=a.module_id);db.add(fresh);db.flush()
    mapping={x["id"]:uid() for x in records}
    for x in records:R.restore_record(db,fresh,x["id"],x["kind"],x["name"],canon[x["id"]],mapping)
    db.commit();assert R.ledger(db,fresh)[1]=={"test_crisis"}
    for x in records:R.restore_record(db,fresh,x["id"],x["kind"],x["name"],sandbox[x["id"]],mapping)
    db.commit();assert len(R.rows(db,fresh,R.CRISIS))==3 and R.ledger(db,fresh)[1]=={"test_crisis"}
    with pytest.raises(ValueError):R.portable_records([x for x in records if x["kind"]!=R.LEDGER],set(ids),set(),battles,fresh=True)
