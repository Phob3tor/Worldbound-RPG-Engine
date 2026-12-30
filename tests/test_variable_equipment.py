"""Variable equipment categories and occupied-slot behavior in Worldbound 1.1."""
import copy,io,asyncio
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session
from fastapi import HTTPException,UploadFile
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.module_economy import validate_economy
from ud.gear_rules import (roll_gear,validate_gear,allowed_slots,occupied_slots,layout_view,
    equipment_snapshot,legacy_snapshot,valid_loadout,loadout_occupancy,eligible_equipment,
    compatible_gear,active_set_bonuses,equipment_passives,equip_enemy,category_catalog,slot_catalog,empty_materials,validate_materials,salvage_yield)
from ud.db import Base,Account,Character,Entry,uid
from ud.inventory import buy,Purchase,equip as legacy_equip,Equip,inv,items
from ud.gear import equip,GearEquip,unequip,workshop,upgrade,WorkshopAction,auto_equip,AutoEquip,_change_materials
from ud.equipment_presets import create,PresetCreate,preview,apply,PresetApply,validate_preset

def test_arena_categories_gear_compatibility_and_set_thresholds():
    with module_scope("arena-of-empires"):
        data=get_module("arena-of-empires")["data"]
        assert validate_economy(data)
        assert len(category_catalog())>=22 and len(slot_catalog())==10
        seen=set();two_handed=0
        for seed in range(120):
            item=roll_gear(seed,6,40);item["id"]=str(seed);validate_gear(item,item["id"])
            seen.add(item["slot"]);two_handed+=len(item["occupied_slots"])>1
            assert item["category"] in {x["id"] for x in category_catalog()}
        assert len(seen)==10 and two_handed
        bow=items()["practice_bow"];sword=items()["bronze_gladius"];shield=items()["arena_parma"]
        assert occupied_slots(bow,"main_hand")==["main_hand","off_hand"]
        assert compatible_gear(bow,{"archetype":"sagittarius"},"main_hand")
        assert not compatible_gear(bow,{"archetype":"murmillo"},"main_hand")
        assert compatible_gear(sword,{"archetype":"dimachaerus"},"off_hand")
        assert not compatible_gear(sword,{"archetype":"murmillo"},"off_hand")
        valid={"main_hand":legacy_snapshot(sword,"main_hand"),"off_hand":legacy_snapshot(shield)}
        assert valid_loadout(valid)
        assert not valid_loadout({**valid,"main_hand":legacy_snapshot(bow)})
        assert loadout_occupancy({"main_hand":legacy_snapshot(bow)})=={"main_hand":"main_hand","off_hand":"main_hand"}
        gear={}
        for i,slot in enumerate(["helmet","body_armor","arm_guards","leg_guards","footwear","belt"]):
            item=roll_gear(40+i,4,50,boss_set="champion_rome",force_slot=slot);item["id"]=str(i)
            gear[slot]=equipment_snapshot(item,slot)
        assert [x["pieces"] for x in active_set_bonuses(gear)]==[2,4,6]

def test_variable_extra_slots_and_materials():
    with module_scope("arena-of-empires"):
        rules=read("gear_rules");rules["slots"].append("ring_2");rules["slot_labels"]["ring_2"]="Second Ring";rules["slot_metadata"]["ring_2"]={"type":"ring"}
        rules["categories"]["ring"]["slots"].append("ring_2")
        rules["bases"]["ring_2"]=copy.deepcopy(rules["bases"]["ring"])
        rules["affixes"]["ring_2"]=copy.deepcopy(rules["affixes"]["ring"])
        rules["material_definitions"]=[{"id":k,"name":k.title()} for k in ("scrap","bronze","stamp","cloth")]
        rules["workshop_materials"]={"components":"scrap","alloy":"bronze","cores":"stamp"};rules["workshop_extra"]={"salvage":{"cloth":2}}
        with module_scope("arena-of-empires",{"gear_rules":rules}):
            ring=next(x for x in items().values() if x["slot"]=="ring")
            assert set(allowed_slots(ring))=={"ring","ring_2"}
            layout={"ring":legacy_snapshot(ring,"ring"),"ring_2":legacy_snapshot(ring,"ring_2")}
            assert valid_loadout(layout) and len(eligible_equipment({"rank":6,"level":90,"archetype":"murmillo","equipment":layout}))==2
            assert set(empty_materials())=={"scrap","bronze","stamp","cloth"}
            assert validate_materials({"scrap":2})=={"scrap":2,"bronze":0,"stamp":0,"cloth":0}
            item=roll_gear(17);assert salvage_yield(item)["materials"]["cloth"]==2
            assert set(salvage_yield(item)["materials"])==set(empty_materials())

def test_invalid_category_slot_and_impossible_set_rejected():
    with module_scope("arena-of-empires"):
        data=get_module("arena-of-empires")["data"]
        for alter in (
            lambda d:d["gear_rules"]["categories"]["bow"].__setitem__("occupies",{"main_hand":["imaginary"]}),
            lambda d:d["gear_rules"]["categories"]["bow"].__setitem__("slots",["not_a_slot"]),
            lambda d:d["gear_rules"]["categories"]["bow"].__setitem__("requirements",{"classes":["no_class"]}),
            lambda d:d["gear_rules"]["sets"]["champion_rome"].__setitem__("requirements",{"classes":["medicus"]}),
        ):
            bad=copy.deepcopy(data);alter(bad)
            with pytest.raises(ValueError):validate_economy(bad)

@pytest.fixture
def arena_db(tmp_path):
    from ud.rpg import foundation,finalize,local_bio
    engine=create_engine(f"sqlite:///{tmp_path/'arena_equipment.sqlite'}");Base.metadata.create_all(engine)
    with module_scope("arena-of-empires"), Session(engine,expire_on_commit=False) as db:
        a=Account(username="arena-equip",display="Arena",password="test",module_id="arena-of-empires",training=1500)
        b=Account(username="arena-other",display="Other",password="test",module_id="arena-of-empires",training=1500)
        db.add_all([a,b]);db.flush();chars=[]
        for i,(owner,cl) in enumerate([(a,"skirmisher"),(a,"dimachaerus"),(a,"murmillo"),(b,"skirmisher")]):
            base=foundation(500+i,overrides={"archetype":cl,"rank":6,"faction_id":"romans"});base["level"]=100
            state=finalize(base,local_bio(base))
            c=Character(owner=owner.id,name=cl,rank=6,level=100,archetype=cl,state=state);db.add(c);chars.append(c)
        db.commit()
        yield db,a,b,chars
    engine.dispose()

def _new_gear(db,a,category,slot):
    item=next(x for i in range(1000) if (x:=roll_gear(i,enemy_rank=1,level=5,force_slot=slot))["category"]==category)
    id_=uid();item.update(id=id_,source={"mode":"campaign"});row=Entry(id=id_,owner=a.id,kind="gear",name=item["name"],data=item)
    db.add(row);db.commit();return row

def test_dual_wield_two_hand_legacy_refunds_and_presets(arena_db):
    db,a,b,(hero,dual,tank,outsider)=arena_db
    for _ in range(2):buy(Purchase(item="bronze_gladius"),db,a)
    legacy_equip(Equip(character=hero.id,item="bronze_gladius",slot="main_hand"),db,a)
    legacy_equip(Equip(character=hero.id,item="bronze_gladius",slot="off_hand"),db,a)
    assert inv(db,a)["owned"]["bronze_gladius"]==0 and set(hero.state["equipment"])=={"main_hand","off_hand"}
    dual_preset=create(PresetCreate(character=hero.id,name="Two blades"),db,a)
    buy(Purchase(item="practice_bow"),db,a)
    legacy_equip(Equip(character=hero.id,item="practice_bow",slot="main_hand"),db,a)
    assert set(hero.state["equipment"])=={"main_hand"} and inv(db,a)["owned"]["bronze_gladius"]==2
    assert loadout_occupancy(hero.state["equipment"])["off_hand"]=="main_hand"
    bow_preset=create(PresetCreate(character=hero.id,name="Two handed"),db,a)
    buy(Purchase(item="arena_parma"),db,a)
    legacy_equip(Equip(character=hero.id,item="arena_parma",slot="off_hand"),db,a)
    assert inv(db,a)["owned"]["practice_bow"]==1 and set(hero.state["equipment"])=={"off_hand"}
    v=preview(dual_preset["id"],db,a);assert v["can_apply"]
    apply(dual_preset["id"],PresetApply(confirm=True,preview_token=v["preview_token"]),db,a)
    assert set(hero.state["equipment"])=={"main_hand","off_hand"} and inv(db,a)["owned"]["bronze_gladius"]==0
    v=preview(bow_preset["id"],db,a);assert v["slots"]["off_hand"]["occupied_by"]=="main_hand"
    apply(bow_preset["id"],PresetApply(confirm=True,preview_token=v["preview_token"]),db,a)
    assert set(hero.state["equipment"])=={"main_hand"} and inv(db,a)["owned"]["bronze_gladius"]==2
    with pytest.raises(HTTPException):legacy_equip(Equip(character=tank.id,item="bronze_gladius",slot="off_hand"),db,a)
    with pytest.raises(HTTPException):legacy_equip(Equip(character=outsider.id,item="bronze_gladius"),db,a)
    legacy_equip(Equip(character=hero.id,slot="off_hand"),db,a)
    assert hero.state["equipment"]=={} and inv(db,a)["owned"]["practice_bow"]==1

def test_unique_anchor_workshop_transfer_and_auto_equip(arena_db):
    db,a,b,(hero,dual,tank,outsider)=arena_db
    sword=_new_gear(db,a,"sword","main_hand");shield=_new_gear(db,a,"shield","off_hand")
    equip(GearEquip(character=hero.id,item=sword.id,slot="off_hand"),db,a)
    assert sword.data["slot"]=="main_hand" and sword.data["equipped_slot"]=="off_hand"
    snap=hero.state["equipment"]["off_hand"];assert snap["native_slot"]=="main_hand" and snap["slot"]=="off_hand"
    _change_materials(db,a,{k:100 for k in empty_materials()});db.commit()
    p=workshop(sword.id,db,a)["preview"];upgrade(sword.id,WorkshopAction(revision=p["revision"]),db,a)
    assert hero.state["equipment"]["off_hand"]["upgrade_level"]==1
    equip(GearEquip(character=dual.id,item=sword.id,slot="main_hand"),db,a)
    assert hero.state["equipment"]=={} and sword.data["equipped_slot"]=="main_hand"
    with pytest.raises(HTTPException):equip(GearEquip(character=tank.id,item=sword.id,slot="off_hand"),db,a)
    unequip(GearEquip(character=dual.id,item=sword.id),db,a)
    for slot in ("helmet","body_armor","arm_guards","leg_guards","footwear","belt","ring","amulet"):
        d=roll_gear(42,1,1,force_slot=slot);id_=uid();d.update(id=id_);db.add(Entry(id=id_,owner=a.id,kind="gear",name=d["name"],data=d))
    db.commit()
    p=auto_equip(AutoEquip(character=hero.id),db,a);assert p["can_apply"] and p["after_power"]>=p["before_power"]
    with pytest.raises(HTTPException):auto_equip(AutoEquip(character=hero.id,confirm=True,preview_token="bad"),db,a)
    result=auto_equip(AutoEquip(character=hero.id,confirm=True,preview_token=p["preview_token"]),db,a)
    assert result["character_data"]["stats"]["power"]==p["after_power"]
    assert valid_loadout(hero.state["equipment"]) and len(hero.state["equipment"])>=6
    assert all(x["id"]!=sword.id for x in hero.state["equipment"].values()) or sword.data["equipped_to"]==hero.id

def test_enemy_equipment_and_optional_passives():
    from ud.rpg import foundation,finalize,local_bio
    with module_scope("arena-of-empires"):
        base=foundation(123,overrides={"archetype":"murmillo","rank":6,"faction_id":"romans"});base["level"]=100
        state=finalize(base,local_bio(base));equip_enemy(state)
        assert 1<=len(state["equipment"])<=4 and valid_loadout(state["equipment"])
        assert len(eligible_equipment(state))==len(state["equipment"])
        shield=items()["arena_parma"]
        state["equipment"]={"off_hand":legacy_snapshot(shield)}
        assert equipment_passives(state)==[{"op":"passive_mod","stat":"defense","power":.02}]

def test_portable_alternate_anchor_and_two_hand_occupancy(arena_db):
    from ud import portable
    db,a,b,(hero,dual,tank,outsider)=arena_db
    sword=_new_gear(db,a,"sword","main_hand")
    equip(GearEquip(character=hero.id,item=sword.id,slot="off_hand"),db,a)
    preset=create(PresetCreate(character=hero.id,name="Alternate"),db,a)
    buy(Purchase(item="practice_bow"),db,a);legacy_equip(Equip(character=hero.id,item="practice_bow",slot="main_hand"),db,a)
    # Bow removed the offhand sword, but its saved preset still refers to the instance.
    assert sword.data["equipped_to"] is None
    equip(GearEquip(character=hero.id,item=sword.id,slot="off_hand"),db,a)
    assert hero.state["equipment"]["off_hand"]["native_slot"]=="main_hand"
    exported=portable.export(portable.Export(kind="profile"),db,a)
    imported=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(exported.body),filename="arena.zip"),db,b))
    assert imported["characters"]==3
    target=db.scalar(select(Entry).where(Entry.owner==b.id,Entry.kind=="gear",Entry.data["collection_origin"].as_string()==sword.id))
    assert target and target.data["slot"]=="main_hand" and target.data["equipped_slot"]=="off_hand"
    restored=db.get(Character,target.data["equipped_to"])
    assert restored.owner==b.id and restored.state["equipment"]["off_hand"]["id"]==target.id
    assert valid_loadout(restored.state["equipment"])
