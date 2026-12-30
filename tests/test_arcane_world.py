"""Arcane Realms: validate authored encounters, new phases and genuine mode settlement."""
import copy
from datetime import date,timedelta
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.content import module_scope,read,classes
from ud.module_registry import discover
from ud.world_validation import validate_world
from ud.db import Base,Account,Character,Battle,Entry
from ud.rpg import foundation,finalize,local_bio
from ud import arena,bosses,raids,tower,bounties,challenges,expeditions,quests,relationships,campaign_elites
from ud.progression import starter_tokens,balances
from ud.combat import make_battle,simulate,damage_raw,heal_raw
from ud.gear_rules import valid_loadout,compatible_gear
from ud.gear import loot_plan

MODULE="arcane-realms"

@pytest.fixture
def roster(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'arcane.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db,module_scope(MODULE):
        a=Account(username="arcane",display="Arcane",password="test",module_id=MODULE,game_mode="progression",recruit_tokens=starter_tokens())
        other=Account(username="other",display="Other",password="test",module_id=MODULE,game_mode="progression",recruit_tokens=starter_tokens())
        sandbox=Account(username="sandbox",display="Sandbox",password="test",module_id=MODULE,game_mode="sandbox",recruit_tokens={})
        db.add_all([a,other,sandbox]);db.flush();ids=[];low=[];sids=[]
        choices=[("warrior","orcs"),("paladin","dwarves"),("mage","high_elves"),("priest","celestials"),("bard","fae")]
        def one(owner,i,cl,nation,rank,level,container):
            base=foundation(9561+i,"custom",{"rank":rank,"archetype":cl,"faction_id":nation,"gender":("female","male")[i%2]})
            base["level"]=level;state=finalize(base,local_bio(base))
            row=Character(owner=owner.id,name=f"Adventurer {i}",rank=rank,level=level,archetype=state["archetype"],state=state)
            db.add(row);db.flush();container.append(row.id)
        for i,(cl,nation) in enumerate(choices):
            one(a,i,cl,nation,6,150,ids)
            one(a,i+50,cl,nation,4,75,low)
            one(sandbox,i+100,cl,nation,6,150,sids)
        db.commit()
        yield db,a,other,sandbox,ids,low,sids
    engine.dispose()

def test_arcane_authored_world_registry_and_refs():
    rec=discover(force=True)[MODULE]
    assert rec["valid"],rec["errors"]
    assert validate_world(rec["data"])=={"bosses":12,"raids":7,"authored_enemies":162,"expeditions":7}
    with module_scope(MODULE):
        missions=[m for c in read("campaign") for m in c["missions"]]
        assert len(missions)==36 and len(read("campaign"))==12
        nations={e["faction_id"] for m in missions for e in m["encounter"]}
        assert len(nations)==16
        for m in missions:
            assert campaign_elites.elite_mission(m["id"])
            # All 162 authored opponents must be legal; test actual generation,
            # including explicit elemental form and gear compatibility.
            rows=campaign_elites.opponents(m)
            for e,row in zip(m["encounter"],rows):
                st=row["state"]
                assert row["name"]==e["name"]
                assert st["archetype"]==e["archetype"] and st["faction_id"]==e["faction_id"]
                assert st["gender"]==e["gender"]
                if "subtype" in e:assert st["subtype"]==e["subtype"]
                assert valid_loadout(st["equipment"])
                assert all(compatible_gear(item,st,anchor) for anchor,item in st["equipment"].items())
        defs=bosses.definitions()
        for b in defs:
            rows=bosses.opponents(b,{"id":"street","rank":b["rank"],"level":b["level"],"size":2},120)
            state=rows[0]["state"]
            assert state["faction_id"]==b["faction_id"] and state["archetype"]==b["archetype"]
            if b.get("subtype"):assert state["subtype"]==b["subtype"]
            assert all(state["resistances"][k]==v for k,v in b["resistances"].items())
        assert len([b for b in defs if any(x["mechanic"]=="summon" for x in b["phases"])])==8
        for r in raids.definitions():
            sel=raids.selection(r,len(r["stages"])-1,867)
            assert raids.boss_setup(sel)[0]["set_id"] in read("gear_rules")["sets"]
    # Broken mechanics and illegal subtypes fail discovery validation.
    for mutate in (
        lambda d:d["bosses"][4]["phases"][1].update(summon="unknown"),
        lambda d:d["bosses"][7]["phases"][0].update(resource="unknown"),
        lambda d:d["bosses"][7].update(subtype="nonexistent"),
        lambda d:d["bosses"][7]["resistances"].update(nonexistent=.25),
        lambda d:d["campaign"][0]["missions"][0]["encounter"][0].update(subtype="nonexistent")):
        bad=copy.deepcopy(rec["data"]);mutate(bad)
        with pytest.raises(ValueError,match="World rules"):validate_world(bad)

def test_arcane_boss_signature_summons_and_resources(roster):
    db,a,other,sandbox,ids,low,sids=roster
    left=[arena.display(db.get(Character,i)) for i in ids]
    definition=next(x for x in bosses.definitions() if x["id"]=="dungeon_ember_wanderer")
    tier={"id":"street","rank":4,"level":40,"size":2,"label":"Trial"}
    right=bosses.opponents(definition,tier,987)
    st=make_battle(left,right,987,"boss","hard",control="auto",boss_setup=(definition,tier))
    u=next(x for x in st["units"] if x.get("boss"))
    bosses._set_phase(st,st["boss"],u,1);st["boss"]["countdown"]=1
    bosses.boss_turn(st,u,damage_raw,heal_raw)
    created=[x for x in st["units"] if x.get("summon") and x["side"]=="B"]
    assert len(created)==1 and created[0]["summon_id"]=="drake_whelp"
    for _ in range(8):
        st["boss"]["countdown"]=1;bosses.boss_turn(st,u,damage_raw,heal_raw)
    assert len([x for x in st["units"] if x.get("summon") and x["hp"]>0 and x["side"]=="B"])<=2
    # Resource-drain phase changes the intended mana pool, not unrelated pools.
    definition=next(x for x in bosses.definitions() if x["id"]=="dungeon_primal_crown")
    right=bosses.opponents(definition,tier,987)
    st=make_battle(left,right,987,"boss","hard",control="auto",boss_setup=(definition,tier))
    u=next(x for x in st["units"] if x.get("boss"))
    mage=next(x for x in st["units"] if x["side"]=="A" and "mana" in x.get("resources",{}))
    before=mage["resources"]["mana"]["current"]
    st["boss"]["countdown"]=1;bosses.boss_turn(st,u,damage_raw,heal_raw)
    assert mage["resources"]["mana"]["current"]==max(0,before-2)
    assert any(e.get("resource")=="mana" and e.get("delta",-1)<0 for e in st["log"])

def test_arcane_core_modes_and_progression(roster,monkeypatch):
    db,a,other,sandbox,ids,low,sids=roster
    day="2026-12-30"
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:day)
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:day)
    def battle(ids,owner=a,**params):
        req=arena.Start(members=ids,control="auto",**params)
        st=arena.build(db,owner,req)
        for i in range(st["waves"]):
            simulate(st);assert st["status"]=="complete"
            if st["winner"]!="A" or i==st["waves"]-1:break
            st=arena.wave(st,db,owner)
        row=Battle(owner=owner.id,mode=st["mode"],state=st,status="active")
        db.add(row);db.flush();arena.settle(db,owner,row,st);db.commit()
        assert row.status=="complete" and "rewards" in st
        return st
    s=battle(ids,mode="campaign",mission="banner_reclaimed")
    assert s["winner"]=="A" and s["rewards"]["first_clear"] and arena.campaign(db,a)["completed"]==["banner_reclaimed"]
    assert arena.campaign(db,other)["completed"]==[]
    s=battle(ids,mode="arena",rank=1,level=1,size=2)
    assert s["winner"]=="A" and s["background"]=="vanguard_ruins"
    # Early random material rolls may legitimately both miss.
    assert all(v>=0 for v in s["rewards"].get("materials",{}).values())
    s=battle(ids,mode="survival",waves=3,rank=1,level=1,size=2);assert s["winner"]=="A" and s["wave"]==3
    s=battle(ids,mode="boss",boss_id="dungeon_vanguard_oath",boss_tier="street")
    assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="vanguard_ward"
    s=battle(ids,mode="raid",raid_id="dragonfall")
    assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="dragonfall_reliquary"
    assert all(x["surviving"]<=5 for x in s["raid"]["stage_results"])
    s=battle(ids,mode="tower",tower_floor=1);assert s["winner"]=="A" and s["rewards"]["first_clear"]
    s=battle(ids,mode="bounty",bounty_id=day+":street");assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="wayfarer_mark"
    s=battle(ids,mode="daily_boss",challenge_id="daily_boss:"+day+":boss")
    assert s["winner"]=="A" and s["rewards"]["first_clear"]
    assert s["rewards"]["materials"]["elemental_essence"]>=4
    repeat=battle(ids,mode="daily_boss",challenge_id="daily_boss:"+day+":boss")
    assert repeat["rewards"]["practice"] and not repeat["rewards"].get("materials")
    week=challenges.week(day);info=challenges.spec("weekly_challenge",week,"limited")
    party=low if info["restriction"].get("max_rank") else ids
    if "priest" in info["restriction"].get("excluded_classes",[]):party=[x for x in party if db.get(Character,x).archetype!="priest"]
    s=battle(party,mode="weekly_challenge",challenge_id=info["id"])
    assert s["winner"]=="A" and s["rewards"]["first_clear"]
    assert s["rewards"]["materials"]["dragon_scales"]>=5
    s=battle(ids,mode="training",rank=1,level=1,size=2)
    assert s["rewards"]["practice"] and not s["rewards"]["loot"] and not s["rewards"].get("materials")
    s=battle(sids,owner=sandbox,mode="arena",rank=1,level=1,size=2)
    assert s["winner"]=="A" and not s["rewards"].get("tokens")

def test_arcane_rewards_journeys_and_conditions(roster,monkeypatch):
    db,a,other,sandbox,ids,low,sids=roster
    clock=[1760000000.]
    monkeypatch.setattr(expeditions,"now",lambda:clock[0])
    route=next(x for x in expeditions.catalog(db,a)["routes"] if x["id"]=="aetherglass_library")
    e=expeditions.start(expeditions.Start(route=route["id"],members=ids[:route["size"]]),db,a)
    clock[0]+=route["seconds"]+1
    result=expeditions.claim(e["id"],db,a)
    assert result["status"]=="claimed" and result["relationships"]
    assert result["reward"]["materials"]["mana_crystals"]==5
    pair=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==relationships.KIND))
    d=relationships.validate_relation(pair.data)
    assert d["training"]==1 and d["affinity"]==1
    view=relationships.edit_lore(pair.id,relationships.LoreEdit(lore="They study.",context="mentor"),db,a)
    assert view["context_name"]=="Mentor and Apprentice"
    with pytest.raises(HTTPException):expeditions.claim(e["id"],db,a)
    with pytest.raises(HTTPException):expeditions.claim(e["id"],db,other)
    login=quests.get_login(db,a)
    assert quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)["reward"]["materials"]["rare_herbs"]==2
    with pytest.raises(HTTPException):quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)
    # Authored terrain effects are symmetric and absent from manually chosen scenes.
    missions=[m for ch in read("campaign") for m in ch["missions"]]
    mid="root_and_river";i=next(i for i,m in enumerate(missions) if m["id"]==mid)
    db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":[m["id"] for m in missions[:i]]}));db.commit()
    s=arena.build(db,a,arena.Start(mode="campaign",mission=mid,members=ids,control="auto"))
    assert s["scene_condition"]["scene"]=="enchanted_grove"
    assert s["scene_condition"]["status"]=="regenerating"
    practice=arena.build(db,a,arena.Start(mode="training",members=ids,background="enchanted_grove",control="auto"))
    assert "scene_condition" not in practice

def test_arcane_auto_farming_respects_scope_and_receipt(roster,monkeypatch):
    from ud import farming
    db,a,other,sandbox,ids,low,sids=roster
    Session=sessionmaker(db.bind,expire_on_commit=False)
    monkeypatch.setattr(farming,"Session",Session)
    db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":["banner_reclaimed"]}));db.commit()
    job=farming.start(farming.FarmRequest(mission="banner_reclaimed",members=ids[:3],count=1),db,a)
    assert job["status"]=="queued"
    assert farming.run_once()
    db.expire_all();row=db.get(Entry,job["id"])
    assert row.data["status"]=="complete",row.data.get("error")
    assert row.data["completed"]==1 and row.data["rewards"]["wins"]==1
    assert row.data["marks_used"]==1 and row.data["marks_reserved"]==0
    assert db.get(Battle,row.data["history"][0]["battle_id"]).state["mode"]=="campaign"
    assert not farming.run_once()

def test_arcane_farm_material_history_portable():
    from types import SimpleNamespace
    from ud import farming
    with module_scope(MODULE):
        battle=SimpleNamespace(id="battle1")
        run=farming._result_record(battle,{"winner":"A","round":3,"rewards":{"materials":{"dragon_scales":2,"components":1}}})
        legacy=farming._result_record(SimpleNamespace(id="battle2"),{"winner":"A","round":4,"rewards":{}})
        assert "materials" not in legacy and "materials" not in farming._aggregate([legacy])
        assert farming._aggregate([legacy,run])["materials"]=={"dragon_scales":2,"components":1}
        data={"mission":"banner_reclaimed","mission_name":"Banner Reclaimed","members":["hero1"],"member_names":["Hero"],"count":2,"completed":2,"status":"complete","stop_reason":"count","history":[run,legacy],"updated":0}
        clean=farming.portable_data(data,{"hero1"},{"battle1","battle2"})
        assert clean["history"]==data["history"]
        assert clean["rewards"]["materials"]=={"dragon_scales":2,"components":1}
        invalid=copy.deepcopy(data);invalid["history"][0]["materials"]["dragon_scales"]=-1
        with pytest.raises(ValueError):farming.portable_data(invalid,{"hero1"},{"battle1","battle2"})
        invalid=copy.deepcopy(data);invalid["history"][0]["materials"]["outside_module"]=2
        with pytest.raises(ValueError):farming.portable_data(invalid,{"hero1"},{"battle1","battle2"})
