"""Both worlds use the same authoritative gear, factions, market and progression."""
import copy
from collections import Counter
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.module_economy import validate_economy
from ud.faction_rules import FACTIONS,FACTION_IDS,faction_for,faction_id_for_seed,shop_offers,attach_allegiances
from ud.gear_rules import (roll_gear,validate_gear,active_set_bonuses,equipment_snapshot,slot_catalog,SETS,BASES,SLOTS,
                           compatible_gear,gear_restrictions,rarity_odds)
from ud.progression import starter_tokens,catalog,grant
from ud.market import offers,buy as buy_market,Purchase
from ud.factions import record_battle,validate_progress,blank_progress,catalog as faction_catalog
from ud.gear import grant_loot,equip,GearEquip,list_gear,gear_row,workshop,upgrade,WorkshopAction
from ud.collection_gallery import equipment_types,type_key
from ud.db import Base,Account,Character,Entry,uid
from ud.generation_settings import default_generation_settings
from ud.rpg import foundation,finalize,local_bio

@pytest.mark.parametrize("module",["underworld-dynasty","modern-horror"])
def test_declared_economy_rolls(module):
    with module_scope(module):
        assert validate_economy(get_module(module)["data"])
        assert len(FACTIONS)==8
        assert {faction_id_for_seed(i) for i in range(len(FACTION_IDS))}==set(FACTIONS)
        assert len(slot_catalog())==3
        assert starter_tokens()["standard"]==10
        assert len(catalog())==6
        assert all(sum(x["chances"].values())+x["none"]==10000 for x in catalog())
        counts=Counter()
        for i in range(120):
            item=roll_gear(i,enemy_rank=6,level=i+1,difficulty="expert")
            counts[item["base_id"]]+=1
            item["id"]="sample";validate_gear(item,"sample")
            assert item["base_id"] in equipment_types() and type_key(item)==item["base_id"]
            assert item["slot"] in SLOTS
            assert item["set_id"] is None or not SETS[item["set_id"]].get("boss_only")
        assert len(counts)>12
        assert sum(rarity_odds(4,"hard").values())==pytest.approx(1)
        offered=offers("2026-01-03",True)
        assert {x["kind"] for x in offered}=={"gear","token","materials"}
        assert all(x["item"]["base_id"] in equipment_types() for x in offered if x["kind"]=="gear")
        for faction in FACTIONS:
            for offer in shop_offers(faction):
                if offer["kind"]=="gear":assert SETS[offer["set_id"]]["faction_id"]==faction
        equip={}
        sid=next(k for k,v in SETS.items() if not v.get("boss_only"))
        for i,slot in enumerate(SLOTS):
            item=roll_gear(10+i,4,50,boss_set=sid,force_slot=slot);item["id"]=str(i)
            equip[slot]=equipment_snapshot(item)
        assert [x["pieces"] for x in active_set_bonuses(equip)]==[2,3]

def test_content_context_and_legacy_seed():
    with module_scope("underworld-dynasty"):
        legacy=roll_gear(42);legacy_id=faction_id_for_seed(0)
        assert legacy["name"]=="Neon Circuit Street Shell"
        assert legacy_id=="velvet_circuit"
        assert faction_for({"seed":0,"faction_id":"iron_harbor"})==legacy_id
        with module_scope("modern-horror"):
            horror=roll_gear(42);assert horror["name"]!="Neon Circuit Street Shell"
            assert "neon" not in SETS and "silver_sigil" in SETS
            assert "velvet_circuit" not in FACTIONS
            assert faction_for({"seed":0,"faction_id":"spirits"})=="spirits"
            restricted=next(x for x in BASES["armor"] if x.get("factions"))
            item={"generated":True,"slot":"armor","base_id":"armor:"+restricted["id"]}
            allowed=gear_restrictions(item)
            assert "spirits" in allowed and "hunters" not in allowed
            assert compatible_gear(item,{"seed":0,"faction_id":"spirits"})
            assert not compatible_gear(item,{"seed":0,"faction_id":"hunters"})
            team={"modifiers":{"a":{},"b":{}}}
            attach_allegiances(team,[{"id":"a","faction_id":"spirits"},{"id":"b","faction_id":"spirits"}])
            assert team["modifiers"]["a"]["status_accuracy"]==.03
        assert roll_gear(42)==legacy and faction_id_for_seed(0)==legacy_id

def test_invalid_module_economy_rejected():
    data=get_module("modern-horror")["data"]
    for change in (
        lambda d:d["progression"]["drop_table"][0].__setitem__(0,10000),
        lambda d:d["gear_rules"]["sets"]["veil_summit"]["bonuses"].__setitem__("9",{"attack":1}),
        lambda d:d["gear_rules"]["bases"]["armor"][0].__setitem__("factions",["nonexistent"]),
        lambda d:d["factions"]["factions"]["spirits"].__setitem__("set_id","nonexistent"),
        lambda d:d["market"]["token_bundles"]["token_mid"].__setitem__("weights",[0,0]),
        lambda d:d["gear_rules"]["sets"]["silver_sigil"].__setitem__("requirements",{"factions":["hunters"]}),
    ):
        bad=copy.deepcopy(data);change(bad)
        with pytest.raises(ValueError):validate_economy(bad)

@pytest.mark.parametrize("module",["underworld-dynasty","modern-horror"])
def test_persistent_equipment_and_earned_faction_loot(tmp_path,module):
    engine=create_engine(f"sqlite:///{tmp_path/'economy.db'}")
    Base.metadata.create_all(engine)
    with module_scope(module), Session(engine,expire_on_commit=False) as db:
        a=Account(username="one",display="One",password="test",settings=default_generation_settings(),module_id=module,game_mode="progression",recruit_tokens=starter_tokens(),points=1000,training=1000)
        b=Account(username="other",display="Other",password="test",settings=default_generation_settings(),module_id=module)
        db.add_all([a,b]);db.flush()
        base=foundation(30,overrides={"rank":6});state=finalize(base,local_bio(base));state["level"]=100
        hero=Character(owner=a.id,name="Hero",rank=6,level=100,archetype=state["archetype"],state=state)
        db.add(hero);db.commit()
        # Boss loot uses actual content set ID, not an Underworld hardcoded fallback.
        boss=read("bosses")[0]
        snap={"status":"complete","winner":"A","mode":"boss","boss_id":boss["id"],"boss_tier":"elite",
              "units":[{"side":"B","rank":3,"level":20}],
              "original_a":[{"id":hero.id,"state":hero.state}]}
        got=grant_loot(db,a,snap)
        assert len(got)==2
        expected=boss.get("set_id") or read("gear_rules")["boss_sets"][boss["id"]]
        assert got[0]["set_id"]==expected
        changes=record_battle(db,a,snap);db.commit()
        assert len(changes)==1 and changes[0]["id"]==faction_for(hero.state)
        assert any(x["reputation"]>0 for x in faction_catalog(db,a)["factions"])
        assert all(x["reputation"]==0 for x in faction_catalog(db,b)["factions"])
        item=next((x for x in got if compatible_gear(x,hero.state)),None)
        if item is None:
            # Generated restrictions intentionally apply only to a few manifestations;
            # choose a compatible fixed fixture to test mechanics deterministically.
            item=next(x for i in range(80) if compatible_gear(x:=roll_gear(i),hero.state))
            item.update(id=uid(),source={"mode":"campaign"});db.add(Entry(id=item["id"],owner=a.id,kind="gear",name=item["name"],data=item));db.commit()
        equip(GearEquip(character=hero.id,item=item["id"]),db,a)
        assert hero.state["equipment"][item["slot"]]["id"]==item["id"]
        assert list_gear(db=db,a=a,page=1,limit=20)["total"]>=2
        assert list_gear(db=db,a=b,page=1,limit=20)["total"]==0
        with pytest.raises(HTTPException):gear_row(db,item["id"],b.id)
        budget=a.recruit_tokens["standard"]
        earned=grant(a,catalog()[0],first_clear=True,roll=0)
        assert earned["standard"]==2 and a.recruit_tokens["standard"]==budget+2
    engine.dispose()

def test_collection_hook_keeps_multiple_modules_separate_in_single_flush(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'multimodule.db'}")
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        accounts={}
        for module in ("underworld-dynasty","modern-horror"):
            a=Account(username=module,display=module,password="test",module_id=module);db.add(a);accounts[module]=a
        db.flush()
        expected={}
        for module,a in accounts.items():
            with module_scope(module):
                gear=roll_gear(42);gear.update(id=uid(),source={"mode":"campaign"});expected[module]=gear
                db.add(Entry(id=gear["id"],owner=a.id,kind="gear",name=gear["name"],data=gear))
        # One flush outside either explicit module scope (instance restore).
        db.commit()
        for module,a in accounts.items():
            entry=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind=="collection_loot"))
            assert entry.data["type_id"]==expected[module]["base_id"]
            assert entry.data["set_id"]==expected[module]["set_id"]
    engine.dispose()

def test_class_faction_species_subtype_and_origin_equipment_requirements(tmp_path):
    from ud.gear_rules import gear_requirements,requirement_view
    from ud.inventory import buy as buy_legacy,Purchase as LegacyPurchase,equip as equip_legacy,Equip,inv
    from ud.rpg import stats
    engine=create_engine(f"sqlite:///{tmp_path/'bound.db'}");Base.metadata.create_all(engine)
    with module_scope("underworld-dynasty"), Session(engine,expire_on_commit=False) as db:
        a=Account(username="bound",display="Bound",password="test",module_id="underworld-dynasty",training=1000)
        db.add(a);db.flush()
        heroes=[]
        for i,cl in enumerate(("hacker","medic")):
            base=foundation(500+i,overrides={"archetype":cl,"rank":6});state=finalize(base,local_bio(base));state["level"]=100
            c=Character(owner=a.id,name=cl,rank=6,level=100,archetype=cl,state=state);db.add(c);heroes.append(c)
        db.commit()
        hacker,medic=heroes
        buy_legacy(LegacyPurchase(item="cipher_terminal"),db,a)
        with pytest.raises(HTTPException):equip_legacy(Equip(character=medic.id,item="cipher_terminal"),db,a)
        assert inv(db,a)["owned"]["cipher_terminal"]==1
        equip_legacy(Equip(character=hacker.id,item="cipher_terminal"),db,a)
        assert hacker.state["equipment"]["tool"]["requirements"]["classes"]==["hacker","technician"]
        # A newly bound generated item must deny an incompatible recruit, including transfers.
        sample=next(x for i in range(1000) if compatible_gear(x:=roll_gear(i),hacker.state)
                    and not compatible_gear(x,medic.state) and gear_requirements(x).get("classes"))
        sample.update(id=uid(),source={"mode":"campaign"});db.add(Entry(id=sample["id"],owner=a.id,kind="gear",name=sample["name"],data=sample));db.commit()
        with pytest.raises(HTTPException):equip(GearEquip(character=medic.id,item=sample["id"]),db,a)
        equip(GearEquip(character=hacker.id,item=sample["id"]),db,a)
        equipped=hacker.state["equipment"][sample["slot"]]
        assert equipped["requirements"]==sample["requirements"] and equipped["seed"]==sample["seed"]
        with pytest.raises(HTTPException):equip(GearEquip(character=medic.id,item=sample["id"]),db,a)
        # Class changes do not destroy equipment, but disable its stats and set contribution.
        altered=copy.deepcopy(hacker.state);altered["archetype"]="medic"
        no_item=copy.deepcopy(altered);no_item["equipment"].pop(sample["slot"])
        assert stats(altered)==stats(no_item)
        # Existing 1.7 generated gear had no stable base_id and remains unaffected.
        legacy={k:v for k,v in sample.items() if k not in ("base_id","requirements")}
        assert compatible_gear(legacy,medic.state)
    engine.dispose()
    with module_scope("modern-horror"):
        data=read("equipment")
        special=next(x for x in data if x["id"]=="sealkeeper_ward")
        assert gear_requirements(special)=={"subtypes":["sealkeeper"]}
        assert compatible_gear(special,{"subtype":"sealkeeper"})
        assert not compatible_gear(special,{"subtype":"vigilant"})
        # Third-party modules can independently restrict all five dimensions.
        extra={"id":"test_relic","name":"Test","slot":"tool","requirements":{"classes":["exorcist"],"factions":["hunters"],"species":["human"],"subtypes":["sealkeeper"],"origins":["Vesperbridge"]}}
        with module_scope("modern-horror",{"equipment":[*data,extra]}):
            valid={"archetype":"exorcist","faction_id":"hunters","species":"human","subtype":"sealkeeper","origin":"Vesperbridge"}
            assert compatible_gear(extra,valid)
            assert all(not compatible_gear(extra,{**valid,field:"wrong"}) for field in ("archetype","species","subtype","origin"))
            assert not compatible_gear(extra,{**valid,"faction_id":"demons"})
