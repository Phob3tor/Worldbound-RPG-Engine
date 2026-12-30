"""Unique generated gear, actual reward settlement, legacy coexistence and portability."""
import asyncio
import copy
import io
from collections import Counter
import pytest
from PIL import Image
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException,UploadFile
from ud.db import Base,Account,Character,Entry,Media,uid
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,finalize,local_bio,stats
from ud.gear_rules import roll_gear,validate_gear,SETS,SLOTS,active_set_bonuses,equipment_snapshot
from ud.gear import grant_loot,equip,unequip,GearEquip,list_gear,get_gear,dismantle,GearDelete,BOSS_SETS
from ud.inventory import buy,Purchase,equip as legacy_equip,Equip,inv
from ud.arena import start,move,Start,Move
from ud.roster import purge,Remove
from ud import portable,media

@pytest.fixture
def gear_db(tmp_path,monkeypatch):
    folder=tmp_path/"media";folder.mkdir()
    monkeypatch.setattr(portable,"MEDIA",folder)
    monkeypatch.setattr(media,"MEDIA",folder)
    engine=create_engine(f"sqlite:///{tmp_path/'gear.sqlite3'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="gear-a",password="test",display="Gear owner",training=1000,settings=default_generation_settings())
        b=Account(username="gear-b",password="test",display="Other",training=100,settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        chars=[]
        for i in range(3):
            base=foundation(500+i,overrides={"rank":6,"level":50})
            st=finalize(base,local_bio(base));st["level"]=50
            c=Character(owner=a.id if i<2 else b.id,name=f"Hero {i}",rank=6,level=50,archetype=st["archetype"],state=st)
            db.add(c);chars.append(c)
        db.commit()
        yield db,a,b,chars
    engine.dispose()

def new_gear(db,a,seed,slot,sid=None,level=1,rank=1):
    item=roll_gear(seed,rank,level,boss_set=sid,force_slot=slot)
    item.update(id=uid(),source={"mode":"campaign"})
    row=Entry(id=item["id"],owner=a.id,kind="gear",name=item["name"],data=item)
    db.add(row);db.commit()
    return row

def test_rolls_bounded_and_set_bonuses():
    rar=Counter()
    for i in range(1500):
        item=roll_gear(i,enemy_rank=6,level=i%150+1,difficulty="expert")
        assert item==roll_gear(i,enemy_rank=6,level=i%150+1,difficulty="expert")
        item["id"]="x";validate_gear(item,"x");rar[item["rarity"]]+=1
        assert item["set_id"] is None or not SETS[item["set_id"]].get("boss_only")
    assert set(rar)==set(range(1,7))
    low=[roll_gear(i,1,1)["rarity"] for i in range(300)]
    high=[roll_gear(i,6,150,"hard")["rarity"] for i in range(300)]
    assert sum(high)>sum(low) and max(low)<=3
    for b,sid in BOSS_SETS.items():
        item=roll_gear(3,3,20,boss_set=sid)
        assert item["rarity"]>=4 and item["set_id"]==sid
    base=foundation(11,overrides={"rank":6});state=finalize(base,local_bio(base));before=stats(state)
    gear={}
    for i,slot in enumerate(SLOTS):
        from ud.gear_rules import compatible_gear
        for seed in range(4+i,100):
            x=roll_gear(seed,1,1,boss_set="nightwatch",force_slot=slot);x["id"]=str(i)
            if compatible_gear(x,state,slot):break
        else:raise AssertionError("No legally equipable set piece")
        gear[slot]=equipment_snapshot(x)
    state["equipment"]=gear
    active=active_set_bonuses(gear)
    assert [b["pieces"] for b in active]==[2,3]
    after=stats(state)
    assert after["defense"]==pytest.approx(before["defense"]+sum(x["bonuses"].get("defense",0) for x in gear.values())+5)
    assert after["hp"]==pytest.approx(before["hp"]+sum(x["bonuses"].get("hp",0) for x in gear.values())+45)
    assert after["power"]>before["power"]
    del gear["tool"];del gear["accessory"]
    assert active_set_bonuses(gear)==[]

def test_actual_win_legacy_equipment_return_and_gear_transfer(gear_db,monkeypatch):
    db,a,b,(hero,other,outsider)=gear_db
    starter={"armor":"padded_jacket","tool":"precision_kit","accessory":"focus_lens"}
    for slot,item in starter.items():
        buy(Purchase(item=item),db,a)
        legacy_equip(Equip(character=hero.id,item=item),db,a)
        assert inv(db,a)["owned"][item]==0
    before=stats(hero.state)
    battle=start(Start(members=[hero.id,other.id],mode="arena",rank=1,level=1,size=1,seed=5,control="auto"),db,a)
    # This transfer test uses an unrestricted deterministic drop; separate tests
    # exercise occasional class/faction-bound drops and denied transfers.
    monkeypatch.setattr("ud.gear.secrets.randbelow",lambda n:42%n)
    result=move(battle["id"],Move(auto=True,steps=1000,revision=battle.get("revision",0)),db,a)
    assert result["winner"]=="A" and result["status"]=="complete"
    item,=result["rewards"]["loot"];item_id=item["id"]
    assert result["loot_awarded"][0]["id"]==item_id
    same=move(battle["id"],Move(auto=True,steps=1000),db,a)
    assert same["rewards"]["loot"][0]["id"]==item_id
    assert list_gear(db=db,a=a,page=1,limit=20)["total"]==1
    row=db.get(Entry,item_id)
    row.data={**row.data,"generation":{"status":"running","portrait_prompt_id":"test"}}
    db.commit()
    chosen_slot=row.data["slot"];old=starter[chosen_slot]
    equip(GearEquip(character=hero.id,item=item_id),db,a)
    assert hero.state["equipment"][chosen_slot]["id"]==item_id
    assert inv(db,a)["owned"][old]==1
    assert row.data["generation"]["portrait_prompt_id"]=="test"
    legacy_equip(Equip(character=hero.id,item=old),db,a)
    assert row.data["equipped_to"] is None and hero.state["equipment"][chosen_slot]["id"]==old
    assert inv(db,a)["owned"][old]==0
    equip(GearEquip(character=hero.id,item=item_id),db,a)
    equip(GearEquip(character=other.id,item=item_id),db,a)
    assert chosen_slot not in hero.state["equipment"] and other.state["equipment"][chosen_slot]["id"]==item_id
    assert row.data["equipped_to"]==other.id and row.data["generation"]["status"]=="running"
    assert inv(db,a)["owned"][old]==1
    with pytest.raises(HTTPException):get_gear(item_id,db,b)
    with pytest.raises(HTTPException):equip(GearEquip(character=outsider.id,item=item_id),db,a)
    with pytest.raises(HTTPException):equip(GearEquip(character=outsider.id,item=item_id),db,b)
    with pytest.raises(HTTPException):dismantle(item_id,GearDelete(confirm=True),db,a)
    unequip(GearEquip(character=other.id,item=item_id),db,a)
    assert row.data["equipped_to"] is None and row.data["generation"]["status"]=="running"
    assert chosen_slot not in other.state["equipment"]
    with pytest.raises(HTTPException):dismantle(item_id,GearDelete(confirm=True),db,a)
    row.data={**row.data,"generation":{"status":"failed"}};db.commit()
    balance=a.training
    credit=dismantle(item_id,GearDelete(confirm=True),db,a)["earned"]
    assert credit>0 and a.training==balance+credit and db.get(Entry,item_id) is None

def test_grant_loot_eligibility_filter_scope_and_purge(gear_db):
    db,a,b,(hero,other,outsider)=gear_db
    dummy={"status":"complete","winner":"A","mode":"sandbox","units":[{"side":"B","rank":3,"level":20}]}
    assert not grant_loot(db,a,dummy)
    dummy["mode"]="roster";assert not grant_loot(db,a,dummy)
    dummy["winner"]="B";dummy["mode"]="arena";assert not grant_loot(db,a,dummy)
    dummy.update(winner="A",mode="boss",boss_id="signal_ghost",boss_tier="elite")
    drops=grant_loot(db,a,dummy);db.commit()
    assert len(drops)==2 and drops[0]["set_id"]=="ghost_protocol" and drops[0]["rarity"]>=4
    assert grant_loot(db,a,dummy)==drops
    assert list_gear(db=db,a=a,page=1,limit=20,query="Ghost Protocol")["total"]==1
    assert list_gear(db=db,a=b,page=1,limit=20)["total"]==0
    row=new_gear(db,a,6,"tool")
    equip(GearEquip(character=hero.id,item=row.id),db,a)
    hero.deleted=True;db.commit()
    purge(hero.id,Remove(confirm=True),db,a)
    assert row.data["equipped_to"] is None and db.get(Character,hero.id) is None

def test_portable_gear_media_and_equipped_ids(gear_db):
    db,a,b,(hero,other,outsider)=gear_db
    row=new_gear(db,a,23,"accessory","safeguard")
    img=Image.new("RGB",(32,32),(60,110,125));buf=io.BytesIO();img.save(buf,"PNG")
    mid=media.store_image(db,a.id,buf.getvalue(),"item.png")
    row.data={**row.data,"image":mid,"description":"Fictional generated item lore.", "generation":{"status":"complete","mode":"live","description_generated":True,"bio_prompt_id":"private-prompt","settings":{"comfy_url":"http://private.local/"}}}
    db.commit();equip(GearEquip(character=hero.id,item=row.id),db,a)
    before=stats(hero.state)
    # Character-only archive must include its equipped instance and art.
    response=portable.export(portable.Export(kind="characters",ids=[hero.id]),db,a)
    manifest,files=portable.unpack(response.body)
    d=__import__("json").loads(files["data.json"])
    assert len(d["entries"])==1 and d["entries"][0]["kind"]=="gear"
    assert d["entries"][0]["data"]["generation"]=={"status":"complete","mode":"live","description_generated":True}
    assert "media/"+mid+".jpg" in files
    imported=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(response.body),filename="gear.zip"),db,b))
    cid=imported["new_ids"][0];c=db.get(Character,cid)
    assert c.id!=hero.id and stats(c.state)==before
    new_id=c.state["equipment"]["accessory"]["id"];new=db.get(Entry,new_id)
    assert new.id!=row.id and new.owner==b.id and new.data["equipped_to"]==cid
    assert new.data["image"]!=mid and db.get(Media,new.data["image"]).owner==b.id
    assert new.data["generation"]["description_generated"] is True and "bio_prompt_id" not in new.data["generation"]
    # Partial queued item keeps finished image but drops remote IDs and settings.
    partial=new_gear(db,a,25,"armor")
    partial.data={**partial.data,"image":mid,"generation":{"status":"running","portrait_prompt_id":"orphan","settings":{"comfy_url":"http://private"}}};db.commit()
    profile=portable.export(portable.Export(kind="profile"),db,a)
    imported2=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(profile.body),filename="profile.zip"),db,b))
    new_partial=[r for r in db.scalars(select(Entry).where(Entry.owner==b.id,Entry.kind=="gear")) if r.data.get("seed")==25][0]
    assert new_partial.id!=partial.id and new_partial.data["generation"]=={"status":"queued","description_generated":False}
    assert new_partial.data["image"] and new_partial.data["image"]!=mid
    with pytest.raises(HTTPException):
        asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(profile.body),filename="repeat.zip"),db,b))
