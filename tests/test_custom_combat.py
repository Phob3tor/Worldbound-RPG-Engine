"""Creative Freedom: real battle entry points and frozen transactional rewards."""
from copy import deepcopy
from types import SimpleNamespace
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud import arena,combat,custom_game,custom_combat_rules as rules,progression,gear,farming
from ud.db import Base,Account,Character,Battle,Entry
from ud.content import module_scope,classes,ranks
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio

def recruit(seed,rank=1,cl=None):
    k=cl or next(iter(classes()))
    b=foundation(seed,"custom",{"archetype":k,"rank":rank});b["level"]=ranks()[rank]["max_level"]
    s=finalize(b,local_bio(b));return {"name":s["identity"].get("name","Test"),"state":s,"id":str(seed)}

def snap(rev=1,**change):
    v=rules.defaults();v["difficulty"].update({"preset":"custom",**change})
    return {"revision":rev,"rules":rules.validate(v)}

def test_validated_probabilities_presets_and_bounds():
    v=rules.defaults();v["rewards"]["default"]["token_chances"]=dict.fromkeys(progression.TOKENS,0)
    v["rewards"]["default"]["token_chances"][progression.TOKENS[-1]]=100
    v["rewards"]["activities"]["arena"]={"loot_chance":25.25}
    v["difficulty"]["preset"]="nightmare";r=rules.validate(v)
    assert r["difficulty"]["enemy_hp"]==1.6
    s={"mode":"arena","custom_game_rules":{"revision":1,"rules":r}}
    assert rules.optional_chance(s,"loot_chance",10000)==2525
    assert rules.token_odds(s,{"chances":{},"none":10000})["none"]==0
    v["rewards"]["default"]["token_chances"][progression.TOKENS[0]]=0.01
    with pytest.raises(ValueError):rules.validate(v)
    v=rules.defaults();v["difficulty"]["enemy_hp"]=0
    with pytest.raises(ValueError):rules.validate(v)

@pytest.mark.parametrize("module,abstract",[
    ("underworld-dynasty",False),("neon_divide",False),
    ("the-grand-debate",True),("celestial-bureaucracy",True),("embers_of_resistance",True)])
def test_actual_difficulty_and_nonviolent(module,abstract):
    m=get_module(module);assert m and m["valid"],m and m.get("errors")
    with module_scope(module,m["data"]):
        left,right=[recruit(11)],[recruit(12)]
        base=combat.make_battle(left,right,17,control="auto",max_rounds=4,synergy_enabled=False)
        custom=combat.make_battle(left,right,17,control="auto",max_rounds=4,synergy_enabled=False,
           custom_snapshot=snap(enemy_hp=3,enemy_damage=3,enemy_defense=.25,enemy_initiative=1,enemy_healing=0.25,enemy_regen=0))
        assert custom["custom_game_difficulty_applied"]["abstract"] is abstract
        assert custom["units"][0]["max_hp"]==base["units"][0]["max_hp"]
        assert custom["units"][1]["max_hp"]==base["units"][1]["max_hp"]*(1 if abstract else 3)
        assert custom["units"][1]["stats"]["attack"]==base["units"][1]["stats"]["attack"]*(1 if abstract else 3)
        assert "custom_game_rules" not in base
        combat.simulate(custom,1000);assert custom["status"]=="complete"
        assert custom["round"]<=4

@pytest.fixture
def db_cases(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'custom.sqlite'}")
    Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(farming,"Session",session)
    with session() as db:
        cfg=custom_game.defaults();row=cfg["rewards"]["default"]
        row.update({"token_chances":{k:100 if k==progression.TOKENS[-1] else 0 for k in progression.TOKENS},"token_amount":3,
                    "loot_chance":100,"loot_amount":2,"loot_rarity_weights":{k:100 if k==rules.rarity_keys()[-1] else 0 for k in rules.rarity_keys()},
                    "xp":2,"points":2,"training":3,"material_chance":100,"material_amount":2,"farm_mark_chance":100,"farm_marks":3})
        cfg["progression"].update({"daily_farm_marks":15,"relationship_points":{"win":17,"loss":-7,"draw":0}})
        a=Account(username="custom",password="test",display="Custom",game_mode="custom",
            recruit_tokens=progression.starter_tokens(),settings={"custom_game":custom_game.make_record(cfg)})
        db.add(a);db.flush();ids=[]
        for i,k in enumerate(("marksman","brawler","medic")):
            z=recruit(24+i,6,k);s=z["state"]
            c=Character(owner=a.id,name="Recruit "+str(i),rank=s["rank"],level=s["level"],archetype=k,state=s)
            db.add(c);db.flush();ids.append(c.id)
        db.commit();aid=a.id
    yield session,aid,ids
    eng.dispose()

def test_frozen_reward_real_settlement_and_duplicate_guard(db_cases):
    session,aid,ids=db_cases
    with session() as db:
        a=db.get(Account,aid)
        request=arena.Start(members=ids,mode="arena",rank=1,level=1,size=1,control="auto")
        s=arena.with_token_odds(arena.build(db,a,request),a)
        assert s["custom_game_rules"]["revision"]==1
        assert s["token_odds"]["chances"][progression.TOKENS[-1]]==10000
        # A concurrent settings change does not alter a begun battle.
        record=custom_game.make_record();record["revision"]=2
        a.settings={**a.settings,"custom_game":record};db.commit()
        combat.simulate(s,1000);assert s["winner"]=="A"
        before=deepcopy(a.recruit_tokens)
        b=Battle(owner=aid,mode="arena",state=s);db.add(b);db.flush()
        arena.settle(db,a,b,s);b.state=s;db.commit()
        r=s["rewards"];assert r["tokens"]=={progression.TOKENS[-1]:3}
        assert len(r["loot"])==2 and all(x["rarity"]==int(rules.rarity_keys()[-1]) for x in r["loot"])
        assert r["farm_marks"]==3 and a.recruit_tokens[progression.TOKENS[-1]]==before[progression.TOKENS[-1]]+3
        assert r["relationships"] and all(x["delta"]==17 for x in r["relationships"])
        wallet=(a.points,a.training,deepcopy(a.recruit_tokens));arena.settle(db,a,b,s);db.commit()
        assert wallet==(a.points,a.training,a.recruit_tokens)
        assert len(list(db.scalars(select(Entry).where(Entry.owner==aid,Entry.kind=="gear"))))==2
        fresh=arena.build(db,a,request);assert fresh["custom_game_rules"]["revision"]==2
        assert rules.reward_config(fresh)["loot_amount"]==1

def test_farming_freezes_custom_rules(db_cases):
    session,aid,ids=db_cases
    with session() as db:
        a=db.get(Account,aid);db.add(Entry(owner=aid,kind="progress",name="Campaign progress",data={"completed":["roses_1"]}));db.commit()
        farm=farming.start(farming.FarmRequest(mission="roses_1",members=ids,count=2),db,a)
        f=db.get(Entry,farm["id"]);assert f.data["custom_game_rules"]["revision"]==1
        record=custom_game.make_record();record["revision"]=2
        a.settings={**a.settings,"custom_game":record};db.commit()
    assert farming.run_once()
    with session() as db:
        f=db.get(Entry,farm["id"]);assert f.data["history"] and f.data["history"][0]["winner"]=="A"
        run=f.data["history"][0];assert run["tokens"]=={progression.TOKENS[-1]:3};assert len(run["loot"])==2
        battle=db.get(Battle,run["battle_id"]);assert battle.state["custom_game_rules"]["revision"]==1
        cleaned=farming.portable_data(f.data,{i:i for i in ids},{run["battle_id"]:run["battle_id"]});assert cleaned["status"]=="cancelled"
    assert farming.run_once()
    with session() as db:
        f=db.get(Entry,farm["id"]);assert len(f.data["history"])==2
        assert all(len(run["loot"])==2 for run in f.data["history"])

def test_zero_rewards_and_effective_buy_costs(db_cases):
    from ud import roster, qol
    session,aid,ids=db_cases
    with session() as db:
        a=db.get(Account,aid);v=custom_game.defaults()
        v["difficulty"]["reward_multiplier"]=0
        v["progression"].update({"training_cost":0,"gear_cost":0})
        a.settings={**a.settings,"custom_game":custom_game.make_record(v)};db.commit()
        c=roster.detail(ids[0],db,a);assert c["custom_costs"]["training_per_attribute"]==0 and set(c["custom_costs"]["learn"].values())=={0}
        attr=next(iter(c["state"]["training"]))
        training=a.training
        changed=roster.train(ids[0],roster.Train(attr=attr),db,a)
        assert a.training==training and changed["state"]["training"][attr]==1
        req=arena.Start(members=ids,mode="arena",rank=1,level=1,size=1,control="auto")
        s=arena.with_token_odds(arena.build(db,a,req),a)
        prev=qol.loot_preview(db,a,s)
        assert prev["loot"]["count"]==0 and prev["tokens"]["odds"]["quantity_multiplier"]==0
        combat.simulate(s,1000);assert s["winner"]=="A"
        before=(a.points,a.training,deepcopy(a.recruit_tokens))
        b=Battle(owner=aid,mode="arena",state=s);db.add(b);db.flush();arena.settle(db,a,b,s);db.commit()
        assert before==(a.points,a.training,a.recruit_tokens)
        assert s["rewards"]["xp"]==0 and s["rewards"]["loot"]==[] and not s["rewards"].get("farm_marks")

def test_raid_and_survival_snapshot_carries_between_waves(db_cases):
    from ud import raids
    session,aid,ids=db_cases
    with session() as db:
        a=db.get(Account,aid);rec=custom_game.make_record()
        rec["rules"]["difficulty"].update({"preset":"custom","enemy_hp":2})
        rec["rules"]=custom_game.validate_rules(rec["rules"]);a.settings={**a.settings,"custom_game":rec};db.commit()
        for req in (arena.Start(members=ids,mode="survival",size=1,waves=2,rank=1,control="auto"),
                    arena.Start(members=ids,mode="raid",raid_id=raids.definitions()[0]["id"],control="auto")):
            s=arena.with_token_odds(arena.build(db,a,req),a)
            snap=deepcopy(s["custom_game_rules"])
            rec2=custom_game.make_record();rec2["revision"]=2;a.settings={**a.settings,"custom_game":rec2};db.commit()
            # Exercise the authoritative transition rather than relying on
            # random combat balance for stage-completion setup.
            s["status"]="complete";s["winner"]="A"
            for u in s["units"]:
                if u["side"]=="B":u["hp"]=0
            next_=arena.wave(s,db,a)
            assert next_ is not s and next_["custom_game_rules"]==snap
            assert next_["custom_game_rules"]["revision"]==1 and next_["units"][-1]["custom_enemy_factors"]["damage"]==1
            a.settings={**a.settings,"custom_game":rec};db.commit()
