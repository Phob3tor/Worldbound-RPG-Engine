"""Fluid Experience's real preview/apply paths, ownership and compatibility."""
from copy import deepcopy
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Character,Entry,uid
from ud import gear
from ud.content import classes,ranks,module_scope
from ud.rpg import foundation,finalize,local_bio,stats
from ud.gear_rules import roll_gear,compatible_gear,valid_loadout,eligible_equipment,occupied_slots
from ud.module_registry import discover

MODULES=["underworld-dynasty","arena-of-empires","arcane-realms","modern-horror","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming","midnight-society","celestial-bureaucracy","the-grand-debate","embers_of_resistance","great_expedition","last_broadcast","carnival_of_shadows","neon_divide"]
def make_character(db,a,seed=12):
    rank=max(ranks());cl=next(iter(classes()))
    base=foundation(seed,overrides={"archetype":cl,"rank":rank});base["level"]=ranks()[rank]["max_level"]
    st=finalize(base,local_bio(base));c=Character(owner=a.id,name="Recruit "+str(seed),archetype=cl,state=st,rank=rank,level=base["level"])
    db.add(c);db.flush();return c
def item(db,a,c,seed,slot=None,low=False):
    st=c.state
    for i in range(seed,seed+100):
        try:
            d=roll_gear(i,1 if low else c.rank,1 if low else c.level,force_slot=slot,force_rarity=1 if low else None,wearers=[st])
        except ValueError:continue
        if compatible_gear(d,st) and d["rank"]<=c.rank and d["required_level"]<=c.level:
            id_=uid();d.update(id=id_);r=Entry(id=id_,owner=a.id,kind="gear",name=d["name"],data=d);db.add(r);db.flush();return r
    raise AssertionError("No compatible gear found")

@pytest.mark.parametrize("module",MODULES)
def test_module_native_auto_equip(module,tmp_path):
    found=discover()[module];assert found["valid"],found["errors"]
    eng=create_engine("sqlite://");Base.metadata.create_all(eng)
    with module_scope(module),sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username="equipment",password="test",display="Equipment",module_id=module);db.add(a);db.flush()
        c=make_character(db,a)
        for i in range(10):item(db,a,c,seed=200+i*101)
        db.commit()
        old=deepcopy(c.state);n=len(list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear"))))
        plan=gear.auto_equip(gear.AutoEquip(character=c.id,strategy="balanced"),db,a)
        assert c.state==old and plan["can_apply"] and plan["after_score"]>=plan["before_score"]
        result=gear.auto_equip(gear.AutoEquip(character=c.id,strategy="balanced",confirm=True,preview_token=plan["preview_token"]),db,a)
        assert result["character_data"]["stats"]["power"]==plan["after_power"]
        assert valid_loadout(c.state["equipment"]) and len(c.state["equipment"])==len(eligible_equipment(c.state))
        assert len(list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear"))))==n
        for anchor,x in c.state["equipment"].items():
            assert compatible_gear(x,c.state,anchor)
            if x.get("generated"):
                row=db.get(Entry,x["id"]);assert row.data["equipped_to"]==c.id and row.data["equipped_slot"]==anchor
    eng.dispose()

def test_strategies_protection_keep_choices_and_atomic_preview(tmp_path):
    eng=create_engine("sqlite://");Base.metadata.create_all(eng)
    with sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username="owner",password="test",display="Owner")
        b=Account(username="other",password="test",display="Other")
        db.add_all([a,b]);db.flush();c=make_character(db,a);ally=make_character(db,a,13);foreign=make_character(db,b,14)
        locked=item(db,a,c,1,low=True);gear.equip(gear.GearEquip(character=c.id,item=locked.id),db,a)
        gear.flags(locked.id,gear.GearFlags(locked=True),db,a)
        fav=item(db,a,c,110,low=True)
        for slot in gear.allowed_slots(fav.data):
            if not set(occupied_slots(fav.data,slot)).intersection(occupied_slots(locked.data,gear.equipped_anchor(locked.data))):
                gear.equip(gear.GearEquip(character=c.id,item=fav.id,slot=slot),db,a);gear.flags(fav.id,gear.GearFlags(favorite=True),db,a);break
        else:fav=None
        other=item(db,a,ally,201);gear.equip(gear.GearEquip(character=ally.id,item=other.id),db,a)
        foreign_item=item(db,b,foreign,301)
        for i in range(28):item(db,a,c,401+i*101)
        db.commit()
        lock_anchor=gear.equipped_anchor(locked.data);old=deepcopy(c.state);ally_old=deepcopy(ally.state)
        for strategy in gear.STRATEGIES:
            opts={"weights":{"attack":1,"hp":.2}} if strategy=="custom" else {}
            p=gear.auto_equip(gear.AutoEquip(character=c.id,strategy=strategy,**opts),db,a)
            assert p["after_score"]>=p["before_score"]
            assert p["protected"][lock_anchor]=="Locked equipment"
            if fav:assert p["protected"][gear.equipped_anchor(fav.data)]=="Favorite equipment"
            assert all(x["slot"]!=lock_anchor for x in p["changes"])
            ids={x["desired_item"]["id"] for x in p["changes"] if x.get("desired_item")}
            assert other.id not in ids and foreign_item.id not in ids
            assert c.state==old and ally.state==ally_old
        with pytest.raises(HTTPException):gear.auto_equip(gear.AutoEquip(character=c.id,strategy="custom",weights={"not_a_real_stat":10}),db,a)
        first=gear.auto_equip(gear.AutoEquip(character=c.id),db,a);assert first["can_apply"]
        keep=first["changes"][0]["slot"]
        refined=gear.auto_equip(gear.AutoEquip(character=c.id,keep_slots=[keep]),db,a)
        assert all(x["slot"]!=keep for x in refined["changes"])
        with pytest.raises(HTTPException):gear.auto_equip(gear.AutoEquip(character=c.id,keep_slots=[keep],confirm=True,preview_token=first["preview_token"]),db,a)
        assert c.state==old
        result=gear.auto_equip(gear.AutoEquip(character=c.id,keep_slots=[keep],confirm=True,preview_token=refined["preview_token"]),db,a)
        assert c.state["equipment"].get(keep)==old["equipment"].get(keep)
        assert c.state["equipment"][lock_anchor]==old["equipment"][lock_anchor]
        assert ally.state==ally_old and other.data["equipped_to"]==ally.id
        assert locked.data["equipped_to"]==c.id and locked.data["locked"]
        # Single inventory item against actual equipment includes rank/level and
        # exact affected stats and set/passive deltas, without modifying state.
        candidate=next(x for x in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")) if x.data.get("equipped_to") is None)
        cmp=gear.compare(gear.GearCompare(ids=[candidate.id],character=c.id),db,a)["items"][0]
        if cmp["can_equip"]:assert "sets_before" in cmp and "sets_after" in cmp and "replaced_items" in cmp
        with pytest.raises(HTTPException):gear.compare(gear.GearCompare(ids=[foreign_item.id],character=c.id),db,a)
    eng.dispose()
