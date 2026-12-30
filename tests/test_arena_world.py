"""Arena of Empires: authored content through unchanged battle/settlement paths."""
import copy
from datetime import date,timedelta
from pathlib import Path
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
from ud.combat import simulate
from ud.gear_rules import valid_loadout,equip_enemy,layout_view,compatible_gear
from ud.gear import loot_plan

MODULE="arena-of-empires"

@pytest.fixture
def roster(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'arena.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db,module_scope(MODULE):
        a=Account(username="arena",display="Arena",password="test",module_id=MODULE,game_mode="progression",recruit_tokens=starter_tokens())
        other=Account(username="other",display="Other",password="test",module_id=MODULE,game_mode="progression",recruit_tokens=starter_tokens())
        db.add_all([a,other]);db.flush();ids=[];low=[]
        def one(i,cl,nation,rank,level,container):
            base=foundation(9561+i,"custom",{"rank":rank,"archetype":cl,"faction_id":nation,"gender":("female","male")[i%2]})
            base["level"]=level;state=finalize(base,local_bio(base))
            row=Character(owner=a.id,name=f"Gladiator {i}",rank=rank,level=level,archetype=state["archetype"],state=state)
            db.add(row);db.flush();container.append(row.id)
        choices=[("murmillo","romans"),("medicus","egyptians"),("sagittarius","numidians"),("thraex","thracians"),("tactician","greeks")]
        for i,(cl,nation) in enumerate(choices):
            one(i,cl,nation,6,150,ids)
            one(i+50,cl,nation,4,75,low)
        db.commit()
        yield db,a,other,ids,low
    engine.dispose()

def test_authored_world_registry_and_refs():
    rec=discover(force=True)[MODULE]
    assert rec["valid"],rec["errors"]
    assert validate_world(rec["data"])=={"bosses":9,"raids":6,"authored_enemies":117,"expeditions":6}
    with module_scope(MODULE):
        missions=[m for c in read("campaign") for m in c["missions"]]
        assert len(missions)==27 and len(read("campaign"))==9
        genders=set();nations=set();equipped=0
        for m in missions:
            assert campaign_elites.elite_mission(m["id"])
            rows=campaign_elites.opponents(m)
            for e,row in zip(m["encounter"],rows):
                st=row["state"]
                assert row["name"]==e["name"]
                assert st["archetype"]==e["archetype"] and st["faction_id"]==e["faction_id"] and st["gender"]==e["gender"]
                assert valid_loadout(st["equipment"])
                assert all(compatible_gear(item,st,anchor) for anchor,item in st["equipment"].items())
                equipped+=bool(st["equipment"]);genders.add(st["gender"]);nations.add(st["faction_id"])
        assert len(nations)==12 and genders=={"female","male"} and equipped>20
        d=bosses.definitions()[0];bs={"id":"street","rank":2,"size":2,"level":5}
        assert bosses.opponents(d,bs,123)[0]["state"]["gender"]==d["gender"]

def test_rotating_weekly_restrictions_and_exclusion_validation():
    with module_scope(MODULE):
        seen={}
        for i in range(24):
            period=(date(2026,1,5)+timedelta(days=i*7)).isoformat()
            for s in ("limited","allegiance"):
                info=challenges.spec("weekly_challenge",period,s)
                seen[info["name"]]=info
        assert set(seen)=={"The Four-Star Exhibition","No Physicians' Contest","Light-Equipment Exhibition","Duelists' Cup","The Nations' Cup","One Banner","United Banners"}
        def char(cl,nation,rank=4,gear=None):
            st=foundation(5+rank,"custom",{"rank":rank,"archetype":cl,"faction_id":nation})
            st["equipment"]=gear or {}
            return {"state":st}
        a=char("thraex","thracians");b=char("medicus","egyptians");c=char("murmillo","romans")
        challenges.check_team(seen["The Four-Star Exhibition"],[a,b,c])
        with pytest.raises(HTTPException):challenges.check_team(seen["The Four-Star Exhibition"],[char("murmillo","romans",5)])
        challenges.check_team(seen["No Physicians' Contest"],[a,c])
        with pytest.raises(HTTPException):challenges.check_team(seen["No Physicians' Contest"],[a,b])
        challenges.check_team(seen["Duelists' Cup"],[a,b])
        with pytest.raises(HTTPException):challenges.check_team(seen["Duelists' Cup"],[b,c])
        challenges.check_team(seen["United Banners"],[a,b,c])
        with pytest.raises(HTTPException):challenges.check_team(seen["United Banners"],[a,b])
        featured=seen["One Banner"]["restriction"]["faction_id"]
        challenges.check_team(seen["One Banner"],[char("murmillo",featured)])
        with pytest.raises(HTTPException):challenges.check_team(seen["One Banner"],[char("murmillo",next(k for k in read("factions")["factions"] if k!=featured))])
        featured=seen["The Nations' Cup"]["restriction"]["faction_id"]
        challenges.check_team(seen["The Nations' Cup"],[char("murmillo",featured),char("thraex",featured)])
        with pytest.raises(HTTPException):challenges.check_team(seen["The Nations' Cup"],[char("murmillo",featured)])
        heavy=next(x for x in read("equipment") if x.get("category")=="heavy_armor")
        gear={heavy["slot"]:{"id":heavy["id"],"slot":heavy["slot"],"generated":False}}
        with pytest.raises(HTTPException):challenges.check_team(seen["Light-Equipment Exhibition"],[char("murmillo","romans",gear=gear)])
        challenges.check_team(seen["Light-Equipment Exhibition"],[a,b,c])
        bad=copy.deepcopy(discover()[MODULE]["data"])
        bad["world_rules"]["challenges"]["weekly"]["rotations"]["limited"][1]["restriction"]={"excluded_classes":["imaginary"]}
        with pytest.raises(ValueError,match="World rules"):validate_world(bad)

def test_arena_core_modes_settlement(roster,monkeypatch):
    db,a,other,ids,low=roster
    day="2026-12-30"
    monkeypatch.setattr(challenges,"day_key",lambda ts=None:day)
    monkeypatch.setattr(bounties,"day_key",lambda ts=None:day)
    def battle(ids,**params):
        req=arena.Start(members=ids,control="auto",**params)
        st=arena.build(db,a,req)
        for i in range(st["waves"]):
            simulate(st);assert st["status"]=="complete"
            if st["winner"]!="A" or i==st["waves"]-1:break
            st=arena.wave(st,db,a)
        row=Battle(owner=a.id,mode=st["mode"],state=st,status="active")
        db.add(row);db.flush();arena.settle(db,a,row,st);db.commit()
        assert row.status=="complete" and "rewards" in st
        return st
    s=battle(ids,mode="campaign",mission="first_sand")
    assert s["winner"]=="A" and s["rewards"]["first_clear"] and arena.campaign(db,a)["completed"]==["first_sand"]
    assert arena.campaign(db,other)["completed"]==[]
    s=battle(ids,mode="arena",rank=1,level=1,size=2)
    assert s["winner"]=="A" and s["background"]=="province"
    s=battle(ids,mode="survival",waves=3,rank=1,level=1,size=2);assert s["winner"]=="A" and s["wave"]==3
    s=battle(ids,mode="boss",boss_id="trial_patrons_seal",boss_tier="street")
    assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="local_ring"
    s=battle(ids,mode="raid",raid_id="circuit_championship")
    assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="circuit_cup"
    s=battle(ids,mode="tower",tower_floor=1);assert s["winner"]=="A" and s["rewards"]["first_clear"]
    s=battle(ids,mode="bounty",bounty_id=day+":street");assert s["winner"]=="A" and s["rewards"]["loot"][0]["set_id"]=="rival_standard"
    s=battle(ids,mode="daily_boss",challenge_id="daily_boss:"+day+":boss")
    assert s["winner"]=="A" and s["rewards"]["first_clear"]
    week=challenges.week(day);info=challenges.spec("weekly_challenge",week,"limited")
    party=low if info["restriction"].get("max_rank") else ids
    if "medicus" in info["restriction"].get("excluded_classes",[]):party=[x for x in party if db.get(Character,x).archetype!="medicus"]
    s=battle(party,mode="weekly_challenge",challenge_id=info["id"])
    assert s["winner"]=="A" and s["rewards"]["first_clear"]
    s=battle(ids,mode="training",rank=1,level=1,size=2)
    assert s["rewards"]["practice"] and not s["rewards"]["loot"]
    assert db.get(Character,ids[0]).state["fame"]>0

def test_training_journey_relationship_and_receipt(roster,monkeypatch):
    db,a,other,ids,low=roster
    clock=[1760000000.]
    monkeypatch.setattr(expeditions,"now",lambda:clock[0])
    routes=expeditions.catalog(db,a)["routes"]
    route=next(x for x in routes if x["id"]=="training_exchange")
    e=expeditions.start(expeditions.Start(route=route["id"],members=ids[:route["size"]]),db,a)
    clock[0]+=route["seconds"]+1
    result=expeditions.claim(e["id"],db,a)
    assert result["status"]=="claimed" and result["relationships"]
    pair=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==relationships.KIND))
    d=relationships.validate_relation(pair.data)
    assert d["training"]==1 and d["affinity"]==1 and d["history"][-1]["outcome"]=="training"
    view=relationships.edit_lore(pair.id,relationships.LoreEdit(lore="They trained together.",context="mentor"),db,a)
    assert view["context_name"]=="Mentor and Student" and view["type_label"]=="Training Partners"
    assert relationships.validate_relation(pair.data)["context"]=="mentor"
    with pytest.raises(HTTPException):relationships.edit_lore(pair.id,relationships.LoreEdit(lore="Unknown",context="invalid"),db,a)
    with pytest.raises(HTTPException):expeditions.claim(e["id"],db,a)
    with pytest.raises(HTTPException):expeditions.claim(e["id"],db,other)
    login=quests.get_login(db,a)
    assert quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)["reward"]["tokens"]=={"standard":1}
    with pytest.raises(HTTPException):quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)

def test_fixed_scene_conditions_not_player_selected(roster):
    db,a,other,ids,low=roster
    campaign=read("campaign");missions=[m for ch in campaign for m in ch["missions"]]
    mid="circuit_standard";i=next(i for i,m in enumerate(missions) if m["id"]==mid)
    db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":[m["id"] for m in missions[:i]]}));db.commit()
    s=arena.build(db,a,arena.Start(mode="campaign",mission=mid,members=ids,control="auto"))
    assert s["scene_condition"]["scene"]=="rain_arena"
    assert s["scene_condition"]["status"]=="off_balance"
    assert all(any(e["id"]=="off_balance" and e["turns"]==2 for e in u["effects"]) for u in s["units"])
    assert any(e["kind"]=="scene_condition" for e in s["log"])
    # User-selected backgrounds remain cosmetic in arbitrary battles.
    practice=arena.build(db,a,arena.Start(mode="training",members=ids,background="sandstorm",control="auto"))
    assert "scene_condition" not in practice
    assert not any(e["kind"]=="scene_condition" for e in practice["log"])
