"""Both worlds use the same encounter and settlement code under module scope."""
import copy,json
from pathlib import Path
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.content import module_scope,read,ranks,classes
from ud.module_registry import discover
from ud.world_validation import validate_world
from ud.rpg import foundation,finalize,local_bio
from ud.db import Base,Account,Character,Battle,Entry
from ud import arena,bosses,raids,tower,bounties,challenges,expeditions,quests,campaign_elites
from ud.progression import starter_tokens,balances
from ud.combat import simulate,damage_raw
from ud.gear import loot_plan

@pytest.fixture
def accounts(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'world.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        out={}
        for module in ("underworld-dynasty","modern-horror"):
            with module_scope(module):
                a=Account(username=module,display=module,password="test",module_id=module,game_mode="progression",recruit_tokens=starter_tokens())
                db.add(a);db.flush();ids=[]
                for i,cl in enumerate(list(classes())[:5]):
                    base=foundation(9000+i,"custom",{"rank":6,"archetype":cl});base["level"]=150
                    st=finalize(base,local_bio(base))
                    row=Character(owner=a.id,name=f"Test {i}",rank=6,level=150,archetype=st["archetype"],state=st)
                    db.add(row);db.flush();ids.append(row.id)
                out[module]=(a,ids)
        db.commit()
        yield db,out
    engine.dispose()

def test_world_catalogs_and_crossrefs():
    rec=discover(force=True)
    for module,count in (("underworld-dynasty",23),("modern-horror",27)):
        assert rec[module]["valid"],rec[module]["errors"]
        assert validate_world(rec[module]["data"])["bosses"]==(4 if module=="underworld-dynasty" else 9)
        with module_scope(module):
            missions=[m for c in read("campaign") for m in c["missions"]]
            assert len(missions)==count
            assert len(tower.BANDS)==8 and len(tower.COMPOSITIONS)>=5
            assert len(expeditions.ROUTES)==5 and len(quests.achievement_defs())>=40
            assert len(bounties.config()["lead_classes"])>=3
            # One authored horror encounter from every chapter (all are named).
            if module=="modern-horror":
                for m in missions:
                    assert campaign_elites.elite_mission(m["id"])
                    rows=campaign_elites.opponents(m)
                    for e,r in zip(m["encounter"],rows):
                        assert r["name"]==e["name"]
                        assert r["state"]["faction_id"]==e["faction_id"]
                        assert r["state"]["archetype"]==e["archetype"]

def test_world_validation_rejects_references():
    data=discover()["modern-horror"]["data"]
    mutations=[
        lambda d:d["campaign"][0]["missions"][0]["encounter"][0].update(archetype="not_a_class"),
        lambda d:d["bosses"][0]["phases"][2].update(damage_type="wrong"),
        lambda d:d["raids"][0]["stages"][-1].update(boss_id="unknown"),
        lambda d:d["world_rules"]["tower"]["compositions"][0].append("no_class"),
        lambda d:d["world_rules"]["expeditions"][0]["reward"].update(tokens={"bogus":99}),
        lambda d:d["world_rules"]["quests"]["daily_groups"][0][0].update(metric="unbounded"),
    ]
    for mutate in mutations:
        broken=copy.deepcopy(data);mutate(broken)
        with pytest.raises(ValueError,match="World rules"):validate_world(broken)

def start(db,a,ids,**kw):
    return arena.build(db,a,arena.Start(members=ids,control="auto",**kw))

def finish(db,a,s):
    row=Battle(owner=a.id,mode=s["mode"],state=s,status="active")
    db.add(row);db.flush()
    simulate(s)
    assert s["status"]=="complete"
    arena.settle(db,a,row,s);db.commit();return s["rewards"]

def test_campaign_build_and_settle_scoped(accounts):
    db,rows=accounts
    expected=[("modern-horror","last_train","subway"),("underworld-dynasty","roses_1","courtyard")]
    for module,mission,scene in expected:
        a,ids=rows[module]
        with module_scope(module):
            c=arena.campaign(db,a)
            assert c["chapters"][0]["missions"][0]["id"]==mission
            assert c["chapters"][0]["missions"][0]["unlocked"]
            assert not c["chapters"][0]["missions"][1]["unlocked"]
            s=start(db,a,ids,mode="campaign",mission=mission)
            assert s["background"]==scene
            reward=finish(db,a,s)
            assert s["winner"]=="A" and reward["first_clear"]
            assert arena.campaign(db,a)["completed"]==[mission]
            # Reject the mission and authenticated character IDs of another module.
            other=expected[1] if module==expected[0][0] else expected[0]
            with pytest.raises(HTTPException):start(db,a,ids,mode="campaign",mission=other[1])
            with pytest.raises(HTTPException):start(db,a,rows[other[0]][1],mode="arena")

def test_horror_endgame_catalogs_and_loot(accounts):
    db,rows=accounts;a,ids=rows["modern-horror"]
    with module_scope("modern-horror"):
        b=bosses.available(db,a)
        assert len(b)==9 and b[0]["name"]=="The Echo Keeper"
        s=start(db,a,ids,mode="boss",boss_id=b[0]["id"],boss_tier="street")
        assert s["boss"]["phases"][2]["damage_type"]=="spectral"
        assert loot_plan(s,preview=True)["rolls"][0]["set_id"]=="wardens_oath"
        reward=finish(db,a,s)
        assert s["winner"]=="A" and reward["first_clear"]
        assert reward["loot"][0]["set_id"]=="wardens_oath"
        # All six raid routes have valid stage snapshots and a final boss.
        for r in raids.definitions():
            sel=raids.selection(r,len(r["stages"])-1,867)
            assert raids.boss_setup(sel)[0]["set_id"] in read("gear_rules")["sets"]
        raid=raids.available(db,a)[0]
        s=start(db,a,ids,mode="raid",raid_id=raid["id"])
        assert s["raid"]["name"]=="Catacomb Descent"
        for stage in range(s["raid_total"]):
            simulate(s);assert s["winner"]=="A"
            if stage<s["raid_total"]-1:s=arena.wave(s,db,a)
        reward=finish(db,a,s)
        assert reward["first_clear"] and reward["loot"][0]["set_id"]=="raid_catacomb"
        # Tower and bounty fixed teams must be compatible with horror classes.
        for floor in range(1,41):
            info=tower.floor_spec(floor)
            assert all(x["state"]["archetype"] in classes() for x in tower.opponents(info))
        for slot in bounties.SLOT_IDS:
            info=bounties.spec("2026-12-30",slot)
            assert info["set_id"]=="nightwatch_mark"
            assert all(x["state"]["archetype"] in classes() for x in bounties.opponents(info))
        day=challenges.spec("daily_boss","2026-12-30","boss")
        assert set(day["resistances"])<=set(read("damage_types"))
        assert day["boss_id"] in {x["id"] for x in bosses.definitions()}
        weekly=challenges.spec("weekly_challenge","2026-12-28","limited")
        assert weekly["name"]=="The Mortal's Trial"
        assert weekly["set_id"]=="nightwatch_mark"
        assert len(challenges.encounters(weekly)[0])==4

def test_horror_expedition_and_daily_reward_scoped(accounts,monkeypatch):
    db,rows=accounts;a,ids=rows["modern-horror"];other,_=rows["underworld-dynasty"]
    with module_scope("modern-horror"):
        catalog=expeditions.catalog(db,a)
        assert catalog["routes"][0]["id"]=="lantern_round"
        clock=[1760000000.]
        monkeypatch.setattr(expeditions,"now",lambda:clock[0])
        e=expeditions.start(expeditions.Start(route="lantern_round",members=ids[:1]),db,a)
        clock[0]+=901
        result=expeditions.claim(e["id"],db,a)
        assert result["status"]=="claimed" and result["reward"]["materials"]["components"]==3
        with pytest.raises(HTTPException):expeditions.claim(e["id"],db,other)
        login=quests.get_login(db,a)
        paid=quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)
        assert paid["reward"]["tokens"]=={"standard":1}
        assert quests.get_login(db,a)["count"]==1
        assert quests.get_login(db,other)["count"]==0
        with pytest.raises(HTTPException):quests.claim_login(quests.LoginClaim(day=login["key"]),db,a)
        tasknames=[x["name"] for g in quests.daily_groups() for x in g]
        assert "Silence the Echoes" in tasknames
    with module_scope("underworld-dynasty"):
        assert expeditions.catalog(db,other)["routes"][0]["id"]=="courier"
        assert "Street Sweep" in [x["name"] for g in quests.daily_groups() for x in g]

def test_horror_farm_worker_tower_and_daily_battle(accounts,monkeypatch):
    from ud import farming, farm_marks
    db,rows=accounts;a,ids=rows['modern-horror'];other,_=rows['underworld-dynasty']
    monkeypatch.setattr(farming,'Session',sessionmaker(db.get_bind(),expire_on_commit=False))
    with module_scope('modern-horror'):
        s=start(db,a,ids,mode='campaign',mission='last_train');finish(db,a,s)
        assert s['winner']=='A'
        farm=farming.start(farming.FarmRequest(mission='last_train',members=ids,count=2),db,a)
        assert farm['marks_reserved']==2*farm_marks.cost_per_run()
    # Worker starts in default world; resolves persistent module from owner.
    with module_scope('underworld-dynasty'):
        assert farming.run_once();assert farming.run_once()
    db.expire_all();record=db.get(Entry,farm['id']).data
    assert record['status']=='complete' and record['completed']==2 and record['marks_reserved']==0
    assert record['rewards']['wins']==2 and not list(db.scalars(select(Battle).where(Battle.owner==other.id)))
    with module_scope('modern-horror'):
        s=start(db,a,ids,mode='tower',tower_floor=1);reward=finish(db,a,s)
        assert s['winner']=='A' and s['tower_floor']==1
        info=challenges.spec('daily_boss',challenges.current('daily_boss'),'boss')
        s=start(db,a,ids,mode='daily_boss',challenge_id=info['id']);finish(db,a,s)
        assert s['status']=='complete' and s['challenge']['boss_id']==info['boss_id']
        assert set(s['challenge']['resistances'])<=set(read('damage_types'))
