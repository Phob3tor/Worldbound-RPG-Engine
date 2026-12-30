"""Equipment workshop: legacy compatibility, authoritative costs, bounded rerolls, portability."""
import asyncio
import copy
import io
import random
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException,UploadFile
from ud.db import Base,Account,Character,Entry,uid
from ud.gear_rules import (roll_gear,validate_gear,workshop_fields,enhanced_bonuses,reroll_options,
                           MAX_UPGRADE,MAX_REROLLS,empty_materials)
from ud.gear import (GearEquip,GearDelete,WorkshopAction,RerollAction,equip,dismantle,
                     list_gear,workshop,upgrade,reroll,materials_balance,grant_loot,RAID_SETS)
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,finalize,local_bio,stats
from ud import portable

@pytest.fixture()
def workshop_db(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'workshop.sqlite3'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="workshop-a",password="test",display="Workshop",training=1000,settings=default_generation_settings())
        b=Account(username="workshop-b",password="test",display="Other",training=1000,settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        st=finalize(foundation(11,overrides={"rank":6}),local_bio(foundation(11,overrides={"rank":6})));st["level"]=100
        hero=Character(owner=a.id,name="Workshop Hero",rank=6,level=100,archetype=st["archetype"],state=st)
        db.add(hero);db.commit()
        yield db,a,b,hero
    engine.dispose()

def item(db,a,seed,slot="armor",legacy=False,boss_set=None,rank=1,level=1):
    g=roll_gear(seed,rank,level,boss_set=boss_set,force_slot=slot)
    g.update(id=uid(),source={"mode":"campaign"},description="Saved item description.",generation={"status":"failed","error":"test"})
    if legacy:
        for key in ("base_bonuses","upgrade_level","reroll_count","workshop_revision"):g.pop(key)
    row=Entry(id=g["id"],owner=a.id,kind="gear",name=g["name"],data=g)
    db.add(row);db.commit();return row

def test_workshop_costs_preview_stale_revision_and_equipped_snapshot(workshop_db,monkeypatch):
    db,a,b,hero=workshop_db
    target=item(db,a,8,legacy=True)
    identity={k:copy.deepcopy(target.data[k]) for k in ("id","name","visual","description","image","set_id","generation","rarity","rank","level","required_level","seed")}
    assert "base_bonuses" not in target.data
    p=workshop(target.id,db,a)["preview"]
    assert p["revision"]==0 and p["upgrade"]["level"]==0 and not p["upgrade"]["affordable"]
    old_training=a.training
    with pytest.raises(HTTPException) as exc:upgrade(target.id,WorkshopAction(revision=0),db,a)
    assert exc.value.status_code==409 and a.training==old_training
    for i in range(5):
        scrap=item(db,a,20+i,boss_set="wardens_guard",rank=6,level=10)
        before=materials_balance(db,a.id);preview=workshop(scrap.id,db,a)["preview"]["dismantle"]
        reward=dismantle(scrap.id,GearDelete(confirm=True,revision=0),db,a)
        assert reward["earned"]==preview["training"] and reward["materials"]==preview["materials"]
        assert materials_balance(db,a.id)=={k:before[k]+preview["materials"][k] for k in before}
    equip(GearEquip(character=hero.id,item=target.id),db,a)
    power=stats(hero.state)["power"];p=workshop(target.id,db,a)["preview"];assert p["upgrade"]["affordable"]
    balance_before=copy.deepcopy(p["balance"]);cost=p["upgrade"]["cost"]
    upgraded=upgrade(target.id,WorkshopAction(revision=0),db,a)
    g=upgraded["item"]
    assert g["upgrade_level"]==1 and g["workshop_revision"]==1
    assert g["bonuses"]==p["upgrade"]["next_bonuses"]==hero.state["equipment"]["armor"]["bonuses"]
    assert hero.state["equipment"]["armor"]["upgrade_level"]==1
    assert g["base_bonuses"]==target.data["base_bonuses"] and stats(hero.state)["power"]>=power
    assert a.training==balance_before["training"]-cost["training"]
    assert materials_balance(db,a.id)=={k:balance_before["materials"][k]-cost["materials"][k] for k in cost["materials"]}
    spent=copy.deepcopy(upgraded["preview"]["balance"])
    with pytest.raises(HTTPException) as exc:upgrade(target.id,WorkshopAction(revision=0),db,a)
    assert exc.value.status_code==409 and workshop(target.id,db,a)["preview"]["balance"]==spent
    with pytest.raises(HTTPException) as exc:workshop(target.id,db,b)
    assert exc.value.status_code==404
    with pytest.raises(HTTPException) as exc:reroll(target.id,RerollAction(revision=1,affix="not-a-stat",confirm=True),db,a)
    assert exc.value.status_code==422
    with pytest.raises(HTTPException):reroll(target.id,RerollAction(revision=1,affix=next(iter(g["bonuses"]))),db,a)
    prior=copy.deepcopy(g);preview=upgraded["preview"];selected=preview["reroll"]["options"][0];cost=preview["reroll"]["cost"]
    monkeypatch.setattr("ud.gear.secrets.randbelow",lambda n:123)
    x=reroll(target.id,RerollAction(revision=1,affix=selected["affix"],confirm=True),db,a)
    assert x["item"]["workshop_revision"]==2 and x["item"]["reroll_count"]==1 and x["item"]["upgrade_level"]==1
    for k,v in prior["base_bonuses"].items():
        if k!=selected["affix"]:assert x["item"]["base_bonuses"][k]==v
    chosen=x["affix_result"]["stat"];poss=next(o for o in selected["possible"] if o["stat"]==chosen)
    assert poss["min"]<=x["affix_result"]["value"]<=poss["max"]
    assert hero.state["equipment"]["armor"]["bonuses"]==x["item"]["bonuses"]
    assert a.training==spent["training"]-cost["training"]
    assert materials_balance(db,a.id)=={k:spent["materials"][k]-cost["materials"][k] for k in cost["materials"]}
    for k,v in identity.items():assert target.data[k]==v
    assert validate_gear(target.data,target.id)
    with pytest.raises(HTTPException):dismantle(target.id,GearDelete(confirm=True,revision=2),db,a)

def test_caps_and_invalid_revision_tampering(workshop_db):
    db,a,b,hero=workshop_db
    target=item(db,a,17,slot="accessory",boss_set="oracle_focus",rank=6,level=50)
    db.add(Entry(owner=a.id,kind="gear_materials",name="Materials",data={"components":1000,"alloy":1000,"cores":1000}));db.commit()
    for i in range(MAX_UPGRADE):
        x=upgrade(target.id,WorkshopAction(revision=i),db,a)
        assert x["item"]["upgrade_level"]==i+1
    before=workshop(target.id,db,a)["preview"]["balance"]
    assert workshop(target.id,db,a)["preview"]["upgrade"]["cost"] is None
    with pytest.raises(HTTPException):upgrade(target.id,WorkshopAction(revision=MAX_UPGRADE),db,a)
    assert workshop(target.id,db,a)["preview"]["balance"]==before
    for i in range(MAX_REROLLS):
        x=reroll(target.id,RerollAction(revision=MAX_UPGRADE+i,affix=next(iter(target.data["bonuses"])),confirm=True),db,a)
        assert x["item"]["reroll_count"]==i+1
    assert workshop(target.id,db,a)["preview"]["reroll"]["cost"] is None
    with pytest.raises(HTTPException):reroll(target.id,RerollAction(revision=MAX_UPGRADE+MAX_REROLLS,affix=next(iter(target.data["bonuses"])),confirm=True),db,a)
    assert len(set(target.data["bonuses"]))==len(target.data["bonuses"])
    # User-imported enhancement numbers must match validated base affix values.
    bad=copy.deepcopy(target.data);k=next(iter(bad["bonuses"]));bad["bonuses"][k]*=1.1
    with pytest.raises(ValueError):validate_gear(bad,target.id)
    bad=copy.deepcopy(target.data);bad["workshop_revision"]+=1
    with pytest.raises(ValueError):validate_gear(bad,target.id)
    bad=copy.deepcopy(target.data);bad["base_bonuses"][k]*=20;bad["bonuses"]=enhanced_bonuses(bad["base_bonuses"],bad["upgrade_level"])
    with pytest.raises(ValueError):validate_gear(bad,target.id)

def test_portable_enhanced_gear_materials_and_raid_progress(workshop_db):
    db,a,b,hero=workshop_db
    target=item(db,a,17)
    db.add_all([Entry(owner=a.id,kind="gear_materials",name="Materials",data={"components":1000,"alloy":50,"cores":7}),
                Entry(owner=b.id,kind="gear_materials",name="Materials",data={"components":5,"alloy":2,"cores":1}),
                Entry(owner=a.id,kind="raid_progress",name="Raids",data={"completed":["relay_labyrinth"]}),
                Entry(owner=b.id,kind="raid_progress",name="Raids",data={"completed":["fractured_museum"]})]);db.commit()
    equip(GearEquip(character=hero.id,item=target.id),db,a)
    upgrade(target.id,WorkshopAction(revision=0),db,a)
    reroll(target.id,RerollAction(revision=1,affix=next(iter(target.data["bonuses"])),confirm=True),db,a)
    original=copy.deepcopy(target.data);before=materials_balance(db,a.id)
    response=portable.export(portable.Export(kind="profile"),db,a)
    imported=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(response.body),filename="profile.zip"),db,b))
    c=db.get(Character,imported["new_ids"][0]);new=db.get(Entry,c.state["equipment"]["armor"]["id"])
    assert new.id!=target.id and new.data["equipped_to"]==c.id
    for k in ("base_bonuses","bonuses","workshop_revision","upgrade_level","reroll_count","description"):
        assert new.data[k]==original[k]
    assert c.state["equipment"]["armor"]["bonuses"]==original["bonuses"] and stats(c.state)==stats(hero.state)
    existing={"components":5,"alloy":2,"cores":1}
    assert materials_balance(db,b.id)=={k:before[k]+existing.get(k,0) for k in before}
    progress=db.scalar(select(Entry).where(Entry.owner==b.id,Entry.kind=="raid_progress"))
    assert set(progress.data["completed"])=={"fractured_museum","relay_labyrinth"}

def test_raid_loot_only_on_final_stage(workshop_db):
    db,a,b,hero=workshop_db
    for rid,sid in RAID_SETS.items():
        state={"status":"complete","winner":"A","mode":"raid","raid_id":rid,"raid_stage":1,"raid_total":3,"units":[{"side":"B","rank":4,"level":40}]}
        assert grant_loot(db,a,state)==[]
        state["raid_stage"]=3;state["winner"]="B";assert grant_loot(db,a,state)==[]
        state["winner"]="A";drops=grant_loot(db,a,state);db.commit()
        assert len(drops)==3 and drops[0]["set_id"]==sid and drops[0]["source"]["raid_id"]==rid
        assert drops[0]["rarity"]>=5 and all(x["workshop_revision"]==0 for x in drops)
        assert grant_loot(db,a,state)==drops
    assert list_gear(db=db,a=a,page=1,limit=20)["total"]==12
