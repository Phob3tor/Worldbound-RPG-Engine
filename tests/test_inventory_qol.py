"""Protected gear, atomic batches, comparisons, presets and bulk claims."""
import asyncio,copy,io
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException,UploadFile
from ud.db import Base,Account,Character,Entry,uid
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,finalize,local_bio,stats
from ud.gear_rules import roll_gear,validate_gear
from ud.gear import (flags,GearFlags,gear_row,gear_view,list_gear,batch_preview,batch,GearBatch,compare,GearCompare,
                     equip,unequip,GearEquip,dismantle,GearDelete,reroll,RerollAction,materials_balance)
from ud.equipment_presets import (create,preview,apply,delete,overwrite,PresetCreate,PresetApply,Confirm,list_presets,preset_refs,validate_preset)
from ud.inventory import buy,Purchase,equip as legacy_equip,Equip,inv
from ud import quests,portable

@pytest.fixture
def db_fixture(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'qol.sqlite'}")
    Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db:
        a=Account(username="qol-a",password="test",display="QOL",training=1000,settings=default_generation_settings())
        b=Account(username="qol-b",password="test",display="Other",training=10,settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        chars=[]
        for i in range(3):
            base=foundation(500+i,overrides={"rank":6})
            st=finalize(base,local_bio(base));st["level"]=100
            c=Character(owner=a.id if i<2 else b.id,name=f"Hero {i}",rank=6,level=100,archetype=st["archetype"],state=st)
            db.add(c);chars.append(c)
        db.commit()
        yield db,a,b,chars
    e.dispose()
def item(db,a,seed,slot="armor"):
    d=roll_gear(seed,1,1,force_slot=slot);d.update(id=uid(),source={"mode":"campaign"},generation={"status":"failed"})
    row=Entry(id=d["id"],owner=a.id,kind="gear",name=d["name"],data=d);db.add(row);db.commit();return row

def test_marks_and_atomic_batch_dismantle(db_fixture):
    db,a,b,(hero,other,outsider)=db_fixture
    items=[item(db,a,i) for i in range(1,5)];ids=[x.id for x in items]
    foreign=item(db,b,11)
    assert flags(ids[0],GearFlags(favorite=True),db,a)["favorite"]
    assert flags(ids[1],GearFlags(locked=True),db,a)["locked"]
    assert list_gear(db=db,a=a,page=1,limit=20,favorite="yes")["total"]==1
    assert list_gear(db=db,a=a,page=1,limit=20,locked="yes")["total"]==1
    with pytest.raises(HTTPException):dismantle(ids[0],GearDelete(confirm=True),db,a)
    with pytest.raises(HTTPException):dismantle(ids[1],GearDelete(confirm=True),db,a)
    with pytest.raises(HTTPException):reroll(ids[1],RerollAction(revision=0,affix=next(iter(items[1].data["bonuses"])),confirm=True),db,a)
    equip(GearEquip(character=hero.id,item=ids[1]),db,a) # locked gear can equip
    equip(GearEquip(character=other.id,item=ids[1]),db,a)
    assert items[1].data["equipped_to"]==other.id
    unequip(GearEquip(character=other.id,item=ids[1]),db,a)
    p=batch_preview(GearBatch(ids=ids,action="dismantle"),db,a)
    assert len(p["blocked"])==2 and set(p["eligible"])==set(ids[2:])
    before=a.training
    with pytest.raises(HTTPException):batch(GearBatch(ids=ids,action="dismantle",confirm=True,preview_token=p["preview_token"]),db,a)
    assert a.training==before and all(db.get(Entry,i) for i in ids)
    with pytest.raises(HTTPException):batch(GearBatch(ids=[ids[2],foreign.id],action="lock"),db,a)
    assert not items[2].data.get("locked")
    with pytest.raises(HTTPException):batch(GearBatch(ids=[ids[2],ids[2]],action="lock"),db,a)
    good=batch_preview(GearBatch(ids=ids[2:],action="dismantle"),db,a)
    flags(ids[2],GearFlags(locked=True),db,a)
    with pytest.raises(HTTPException):batch(GearBatch(ids=ids[2:],action="dismantle",confirm=True,preview_token=good["preview_token"]),db,a)
    assert db.get(Entry,ids[3]) is not None
    batch(GearBatch(ids=[ids[2]],action="unlock"),db,a)
    good=batch_preview(GearBatch(ids=ids[2:],action="dismantle"),db,a)
    result=batch(GearBatch(ids=ids[2:],action="dismantle",confirm=True,preview_token=good["preview_token"]),db,a)
    assert result["count"]==2 and a.training==before+good["reward"]["training"] and materials_balance(db,a.id)==good["reward"]["materials"]
    assert all(db.get(Entry,i) is None for i in ids[2:])
    with pytest.raises(HTTPException):batch(GearBatch(ids=ids[2:],action="dismantle",confirm=True,preview_token=good["preview_token"]),db,a)
    assert validate_gear(items[0].data,ids[0])
    d=copy.deepcopy(items[0].data);d["locked"]="yes"
    with pytest.raises(ValueError):validate_gear(d,ids[0])

def test_presets_atomic_transfer_legacy_and_compare(db_fixture):
    db,a,b,(hero,other,outsider)=db_fixture
    armor=item(db,a,42,"armor");accessory=item(db,a,43,"accessory");replacement=item(db,a,44,"armor")
    equip(GearEquip(character=hero.id,item=armor.id),db,a)
    equip(GearEquip(character=hero.id,item=accessory.id),db,a)
    buy(Purchase(item="precision_kit"),db,a);legacy_equip(Equip(character=hero.id,item="precision_kit"),db,a)
    assert inv(db,a)["owned"]["precision_kit"]==0
    p=create(PresetCreate(character=hero.id,name="Balanced"),db,a);pid=p["id"]
    assert p["slots"]["tool"]=={"kind":"legacy","id":"precision_kit"}
    assert p["slots"]["armor"]["id"]==armor.id
    # Change current loadout and move both saved unique pieces to the same other recruit.
    equip(GearEquip(character=other.id,item=armor.id),db,a)
    equip(GearEquip(character=other.id,item=accessory.id),db,a)
    equip(GearEquip(character=hero.id,item=replacement.id),db,a)
    legacy_equip(Equip(character=hero.id,slot="tool"),db,a)
    assert inv(db,a)["owned"]["precision_kit"]==1
    # Dismantle protection applies even when a preset item is in the inventory.
    unequip(GearEquip(character=other.id,item=armor.id),db,a)
    with pytest.raises(HTTPException) as exc:dismantle(armor.id,GearDelete(confirm=True),db,a)
    assert exc.value.status_code==409 and "preset" in exc.value.detail.lower()
    equip(GearEquip(character=other.id,item=armor.id),db,a)
    v=preview(pid,db,a)
    assert v["can_apply"] and len(v["transfers"])==2
    old_hero=copy.deepcopy(hero.state);old_other=copy.deepcopy(other.state)
    with pytest.raises(HTTPException):apply(pid,PresetApply(confirm=True,preview_token=v["preview_token"]),db,a)
    assert hero.state==old_hero and other.state==old_other
    # Stale ownership preview must not transfer from an unexpected holder.
    unequip(GearEquip(character=other.id,item=accessory.id),db,a)
    with pytest.raises(HTTPException):apply(pid,PresetApply(confirm=True,preview_token=v["preview_token"],allow_transfer=True),db,a)
    equip(GearEquip(character=other.id,item=accessory.id),db,a)
    v=preview(pid,db,a);result=apply(pid,PresetApply(confirm=True,preview_token=v["preview_token"],allow_transfer=True),db,a)
    assert result["character"]["stats"]["power"]==v["after_power"]
    assert hero.state["equipment"]["armor"]["id"]==armor.id and hero.state["equipment"]["accessory"]["id"]==accessory.id
    assert hero.state["equipment"]["tool"]["id"]=="precision_kit" and inv(db,a)["owned"]["precision_kit"]==0
    assert other.state["equipment"]=={} and replacement.data["equipped_to"] is None
    # Comparison uses the real stat calculation without moving or copying gear.
    before=copy.deepcopy(hero.state)
    comp=compare(GearCompare(ids=[armor.id,replacement.id],character=hero.id),db,a)
    row=next(x for x in comp["items"] if x["item"]["id"]==replacement.id)
    trial=copy.deepcopy(hero.state);from ud.gear_rules import equipment_snapshot;trial["equipment"]["armor"]=equipment_snapshot(replacement.data)
    assert row["delta"]["power"]==stats(trial)["power"]-stats(hero.state)["power"] and hero.state==before
    with pytest.raises(HTTPException):preview(pid,db,b)
    # Legacy stack not available blocks the full preset, leaving current gear intact.
    legacy_equip(Equip(character=hero.id,slot="tool"),db,a)
    legacy_equip(Equip(character=other.id,item="precision_kit"),db,a)
    v=preview(pid,db,a)
    assert not v["can_apply"] and any(x["slot"]=="tool" for x in v["blockers"])
    old=copy.deepcopy(hero.state)
    with pytest.raises(HTTPException):apply(pid,PresetApply(confirm=True,preview_token=v["preview_token"],allow_transfer=True),db,a)
    assert hero.state==old
    delete(pid,db,a);assert armor.id not in preset_refs(db,a.id)

def test_profile_presets_flags_remap_and_purge(db_fixture):
    db,a,b,(hero,other,outsider)=db_fixture
    gear=item(db,a,21);equip(GearEquip(character=hero.id,item=gear.id),db,a)
    flags(gear.id,GearFlags(favorite=True,locked=True),db,a)
    p=create(PresetCreate(character=hero.id,name="Keep"),db,a)
    # Profile backup includes even an unequipped referenced unique item.
    unequip(GearEquip(character=hero.id,item=gear.id),db,a)
    out=portable.export(portable.Export(kind="profile"),db,a)
    imported=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(out.body),filename="profile.zip"),db,b))
    assert imported["characters"]==2
    saved=db.scalar(select(Entry).where(Entry.owner==b.id,Entry.kind=="equipment_preset"))
    new_gear=db.get(Entry,saved.data["slots"]["armor"]["id"])
    assert new_gear.id!=gear.id and new_gear.owner==b.id and new_gear.data["favorite"] and new_gear.data["locked"]
    assert saved.data["character_id"]!=hero.id and validate_preset(saved.data,set(imported["new_ids"]),{new_gear.id})
    v=preview(saved.id,db,b);apply(saved.id,PresetApply(confirm=True,preview_token=v["preview_token"]),db,b)
    assert new_gear.data["equipped_to"]==saved.data["character_id"]
    # Character purge removes its stale preset references.
    from ud.roster import purge,Remove
    hero.deleted=True;db.commit();purge(hero.id,Remove(confirm=True),db,a)
    assert db.get(Entry,p["id"]) is None and gear.id not in preset_refs(db,a.id)

def test_claim_all_atomic_including_login_and_achievement(db_fixture):
    db,a,b,(hero,other,outsider)=db_fixture
    # Actual trusted journal progress fixture (exercise claim atomically).
    j=quests.blank_journal()
    for period in ("daily","weekly"):
        key=quests.period_info(period)["key"]
        j[period]={"key":key,"claimed":[],"progress":{m:100000 for m in quests.METRICS}}
    db.add(Entry(owner=a.id,kind=quests.JOURNAL_KIND,name="Quest journal",data=j));db.commit()
    ready=quests.get_contracts(db,a)
    expected=sum(x["claimable"] for x in ready["daily"]["tasks"]+ready["weekly"]["tasks"]+ready["achievements"])+int(ready["login"]["claimable"])
    before=a.training
    result=quests.claim_all(quests.ClaimAll(daily_key=ready["daily"]["key"],weekly_key=ready["weekly"]["key"]),db,a)
    assert result["count"]==expected and any(x["kind"]=="login" for x in result["claimed"])
    assert all(p in {x["kind"] for x in result["claimed"]} for p in ("daily","weekly","achievement"))
    assert a.training==before+result["reward"]["training"]
    # Nothing can be collected twice; a gear reward could unlock a fresh future
    # achievement only if it genuinely changes a measured milestone.
    after=quests.get_contracts(db,a)
    assert not after["login"]["claimable"]
    assert all(x["claimed"] for p in ("daily","weekly") for x in after[p]["tasks"])
    again=quests.claim_all(None,db,a)
    assert again["count"]==0
    assert quests.get_contracts(db,b)["login"]["claimable"]
    with pytest.raises(HTTPException):quests.claim_all(quests.ClaimAll(daily_key="2000-01-01"),db,a)
