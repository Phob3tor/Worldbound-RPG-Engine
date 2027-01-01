"""Settlement invariants using real DB, authored fixture, and controlled clock."""
import copy,math
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi import HTTPException
import pytest
from ud.db import Base,Account,Character,Entry,Battle,uid,now
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud import settlement as S,expeditions,gear

@pytest.fixture
def world(monkeypatch):
    pack=copy.deepcopy(get_module("underworld-dynasty")["data"]);cls=pack["classes"][0]["id"]
    def b(id,start,production,cost,effects,req=None):
        return {"id":id,"name":id.title(),"description":"Test settlement building","art_prompt":"Original compact shelter", "initial_level":start,"max_level":5,
                "assignment_capacity":3,"preferred_classes":[cls],"attribute":"strength","production":production,"cost":{"materials":cost},"requirements":req or {},"effects":effects}
    pack["settlement"]={"enabled":True,"name":"Fixture refuge","description":"Optional settlement","offline_cap_hours":24,"buildings":[
        b("command_center",1,{},{"components":1},{"production_bonus":.01}),
        b("salvage_yard",1,{"components":4.0},{"components":2},{}, {"command_center":{"base":1,"every":2}}),
        b("workshop",0,{"alloy":1.0},{"components":3},{"craft_duration":.03,"expedition_duration":.05,"training_cost":.20},{"command_center":{"base":1,"every":2}}),
    ]}
    pack["world_rules"]["expeditions"][1]["settlement_requirement"]={"building":"workshop","level":1}
    S.validate(pack);clock=[now()];monkeypatch.setattr(S,"now",lambda:clock[0])
    with module_scope("underworld-dynasty",pack):
        eng=create_engine("sqlite://");Base.metadata.create_all(eng)
        with Session(eng) as db:
            a=Account(id=uid(),username="test",password="x",display="Test",module_id="underworld-dynasty",game_mode="progression",settings={},points=10,training=10,recruit_tokens={},created=clock[0]);db.add(a)
            ids=[]
            for i in range(3):
                b_=foundation(500+i,"custom",{"rank":2,"archetype":cls});b_["level"]=10;s=finalize(b_,local_bio(b_));id=uid();ids.append(id)
                db.add(Character(id=id,owner=a.id,name=f"Worker {i}",rank=2,level=10,archetype=cls,state=s))
            db.commit();yield db,a,ids,clock,pack["settlement"]

def test_bounded_offline_and_exactly_once(world):
    db,a,ids,clock,cfg=world
    assert S.overview(db,a)["enabled"] and S.row_for(db,a) is None
    clock[0]+=6*3600
    before=S.overview(db,a);assert before["pending"]["components"]==24
    r=S.claim(S.Claim(),db,a);assert r["last_action"]["claimed"]["components"]==24
    assert S.claim(S.Claim(),db,a)["last_action"]["claimed"]=={}
    assert gear.materials_balance(db,a.id)["components"]==24
    clock[0]+=500*3600
    r=S.claim(S.Claim(),db,a);assert 96<=r["last_action"]["claimed"]["components"]<=98
    bal=gear.materials_balance(db,a.id)["components"]
    assert S.claim(S.Claim(),db,a)["last_action"]["claimed"]=={} and gear.materials_balance(db,a.id)["components"]==bal
    clock[0]-=3600
    assert S.claim(S.Claim(),db,a)["last_action"]["claimed"]=={}

def test_assignment_snapshot_upgrade_portable_and_locks(world):
    db,a,ids,clock,cfg=world
    clock[0]+=3*3600
    r=S.assign(S.Assign(building="salvage_yard",members=[ids[0]]),db,a)
    assert r["pending"]["components"]==12 and ids[0] in S.busy_members(db,a)
    with pytest.raises(HTTPException):S.assert_available(db,a,[ids[0]])
    with pytest.raises(HTTPException):S.assign(S.Assign(building="command_center",members=[ids[0]]),db,a)
    with pytest.raises(HTTPException):S.assign(S.Assign(building="salvage_yard",members=ids[:2]),db,a)
    rate=next(x for x in r["buildings"] if x["id"]=="salvage_yard")["production"]["components"]
    assert rate>4 and rate<7
    clock[0]+=3600
    r=S.claim(S.Claim(),db,a);assert r["last_action"]["claimed"]["components"]==math.floor(3*4.04+rate)
    r=S.upgrade(S.Upgrade(building="workshop"),db,a)
    assert S.effect(db,a,"craft_duration")==.03
    assert S.duration_with_discount(100,.03)==97
    assert r["last_action"]["kind"]=="upgrade"
    with pytest.raises(HTTPException):S.upgrade(S.Upgrade(building="workshop"),db,a) if gear.materials_balance(db,a.id)["components"]<12 else S.assign(S.Assign(building="workshop",members=[ids[0]]),db,a)
    # Active battle recruit must not contribute twice.
    db.add(Battle(id=uid(),owner=a.id,mode="arena",status="active",state={"units":[{"character":ids[1]}],"original_a":[]}));db.commit()
    with pytest.raises(HTTPException):S.assign(S.Assign(building="workshop",members=[ids[1]]),db,a)
    clock[0]+=7200
    row=S.row_for(db,a);archive=S.export_state(row.data)
    canonical=S.portable_state(archive,set(ids),fresh=True)
    assert canonical["pending"]["salvage_yard"]["components"]>0
    broken=copy.deepcopy(archive);broken["assignments"]["workshop"]=[ids[0]]
    with pytest.raises(ValueError):S.portable_state(broken,set(ids))
    broken=copy.deepcopy(archive);broken["pending"]["salvage_yard"]["components"]=10**30
    with pytest.raises(ValueError):S.portable_state(broken,set(ids))
    fresh=Account(id=uid(),username="fresh",password="x",display="fresh",module_id=a.module_id);db.add(fresh);db.flush()
    mapping={id:uid() for id in ids}
    for id in ids:
        c=db.get(Character,id);db.add(Character(id=mapping[id],owner=fresh.id,name=c.name,rank=c.rank,level=c.level,archetype=c.archetype,state=c.state))
    S.restore_record(db,fresh,row.id,canonical,{**mapping,row.id:uid()},fresh=True);db.commit()
    restored=S.row_for(db,fresh).data
    assert restored["assignments"]["salvage_yard"]==[mapping[ids[0]]] and restored["last_tick"]==S.tick()
    assert restored["pending"]==canonical["pending"]
    with pytest.raises(ValueError):S.restore_record(db,fresh,row.id,canonical,mapping)


def test_real_craft_expedition_timer_modifiers_and_training(world):
    from ud import crafting, roster
    from ud.db import Character
    db,a,ids,clock,cfg=world
    gear._change_materials(db,a,{"components":500,"alloy":100});a.training=1000;a.points=1000;db.commit()
    with pytest.raises(HTTPException):expeditions.start(expeditions.Start(route="recovery",members=ids[:2]),db,a)
    S.upgrade(S.Upgrade(building="workshop"),db,a)
    assert S.effect(db,a,"expedition_duration")==.05
    p=crafting.preview(crafting.CraftRequest(recipe="craft_calibration_chip",batch=10),db,a)
    assert p["duration"]==49 and p["can_craft"]
    order=crafting.start(crafting.CraftStart(recipe="craft_calibration_chip",batch=10,preview_token=p["preview_token"]),db,a)
    assert order["settlement_discount"]==.03
    clean=crafting.validate_job(db.get(Entry,order["id"]).data);assert clean["settlement_discount"]==.03
    trip=expeditions.start(expeditions.Start(route="recovery",members=ids[:2]),db,a)
    assert round(trip["ends"]-trip["started"])==2565
    assert expeditions.portable_data(db.get(Entry,trip["id"]).data,set(ids))["settlement_discount"]==.05
    # Worker reservation prevents both directions of simultaneous gameplay.
    with pytest.raises(HTTPException):S.assign(S.Assign(building="salvage_yard",members=[ids[0]]),db,a)
    before=a.training
    from ud.content import settings
    cost=settings()["training_cost"]*10
    roster.train(ids[2],roster.Train(attr="strength",amount=10),db,a)
    assert before-a.training==S.duration_with_discount(cost,.20)


def test_full_wallet_preserves_uncredited_stock(world):
    from ud.gear_rules import MATERIAL_CAP
    db,a,ids,clock,cfg=world
    gear._change_materials(db,a,{"components":MATERIAL_CAP-1});db.commit()
    clock[0]+=3600
    before=S.overview(db,a)["pending"]["components"]
    r=S.claim(S.Claim(),db,a);assert r["last_action"]["claimed"]["components"]==1
    assert r["pending"]["components"]==before-1
    assert S.claim(S.Claim(),db,a)["last_action"]["claimed"]=={}
    gear._change_materials(db,a,{"components":-100});db.commit()
    r=S.claim(S.Claim(),db,a);assert r["last_action"]["claimed"]["components"]==before-1
    assert not r["pending"].get("components")
