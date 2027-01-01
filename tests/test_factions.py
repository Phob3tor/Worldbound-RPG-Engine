"""Stable faction assignments, actual bonuses, earned economy and portable rules."""
import copy
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session
from fastapi import FastAPI
from fastapi.testclient import TestClient
from ud.db import Base,Account,Character,Entry,get_db
from ud.auth import account
from ud.rpg import foundation,finalize,local_bio,stats
from ud.combat import make_battle,val,public_state
from ud.faction_rules import FACTIONS,FACTION_IDS,FACTION_SETS,faction_id_for_seed,faction_for,tier_for
from ud.factions import router,record_battle,validate_progress,blank_progress,merge_progress,period_key
from ud.gear_rules import SETS,roll_gear,validate_gear
from ud.roster import router as roster_router
from ud.synergies import router as synergy_router

def state(seed):
    base=foundation(seed,overrides={"archetype":"medic","rank":3})
    s=finalize(base,local_bio(base));s["passives"]=[];s["loadout"]=[]
    return s

def unit(seed):
    return {"id":f"char{seed}","name":f"Recruit {seed}","state":state(seed)}

def snapshot(chars,mode="arena",winner="A",**kw):
    return {"status":"complete","winner":winner,"mode":mode,
            "original_a":[{"id":c.id,"state":c.state} for c in chars],"units":[{"side":"B","rank":1}],
            "wave":1,"waves":1,**kw}

@pytest.fixture
def fixture(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'factions.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        a=Account(username="one",display="One",password="test");other=Account(username="two",display="Two",password="test")
        db.add_all([a,other]);db.flush()
        chars=[]
        for i in [1,9,17,2]:
            s=state(i);s.pop("faction_id",None);s.pop("compatibility_version",None) # genuine old save format
            c=Character(owner=a.id,name=f"Recruit {i}",rank=3,level=1,archetype="medic",state=s)
            db.add(c);chars.append(c)
        c=Character(owner=other.id,name="Foreign",rank=3,level=1,archetype="medic",state=state(1));db.add(c);db.commit()
        yield db,a,other,chars,c
    engine.dispose()

def test_stable_seed_membership_and_exclusive_sets():
    assert len(FACTIONS)==8 and len(FACTION_SETS)==8
    assert {faction_id_for_seed(i) for i in range(8)}==set(FACTIONS)
    for i in range(16):
        s=state(i);f=faction_for(s);assert s["faction_id"]==f
        s.pop("faction_id");s["faction"]="Custom family";assert faction_for(s)==f
        s["faction_id"]="invalid";assert faction_for(s)==f
    assert set(FACTION_SETS)<=set(SETS)
    assert all(SETS[k]["boss_only"] and SETS[k]["faction_only"] for k in FACTION_SETS)
    assert all(roll_gear(i,4,50)["set_id"] not in FACTION_SETS for i in range(100))

def test_faction_synergy_actual_damage_stats_and_legacy_snapshot():
    a=[unit(1),unit(9),unit(17),unit(2)];b=[unit(3)]
    # Exercise exact legacy faction bonus without additional trait amplification.
    for c in a+b:
        for k in ("individualization_version","traits","attribute_potential"):c["state"].pop(k,None)
    unbonded=make_battle(a,b,100,builtin_factions_enabled=False)
    bonded=make_battle(a,b,100)
    assert "builtin_factions_version" not in unbonded and bonded["builtin_factions_version"]==1
    faction=FACTIONS[faction_id_for_seed(1)]
    stat=faction["bonus_stat"]
    assert bonded["synergies"]["A"]["allegiances"][0]["id"]==faction["id"]
    assert bonded["units"][0]["synergy_mods"][stat]==.05
    assert bonded["units"][3]["synergy_mods"].get(stat,0)==unbonded["units"][3]["synergy_mods"].get(stat,0)
    assert val(bonded,bonded["units"][0],stat)==pytest.approx(val(unbonded,unbonded["units"][0],stat)*1.05)
    assert make_battle(a[:2],b,100)["units"][0]["synergy_mods"][stat]==.03
    assert public_state(bonded)["synergies"]["A"]["allegiances"][0]["power"]==.05

def test_record_only_rewarded_wins_and_first_clears(fixture):
    db,a,other,chars,outside=fixture
    d=snapshot(chars[:2]);changes=record_battle(db,a,d,ts=1798646400)
    assert len(changes)==1 and changes[0]["reputation"]==7 and changes[0]["credits"]==4
    assert record_battle(db,a,d,ts=1798646400)==[]
    for s in (snapshot(chars[:2],"sandbox"),snapshot(chars[:2],winner="B"),
              snapshot(chars[:2],"survival",waves=3),snapshot(chars[:2],"raid",raid_total=2,raid_stage=1),
              snapshot(chars[:2],"tower",tower_eligible=False),snapshot(chars[:2],"bounty",bounty_eligible=False)):
        assert record_battle(db,a,s)==[]
    assert record_battle(db,a,snapshot(chars[:2],"tower",tower_eligible=True),ts=1798646400)
    assert record_battle(db,a,snapshot(chars[:2],"bounty",bounty_eligible=True),ts=1798646400)
    assert record_battle(db,other,snapshot(chars[:2]))==[]
    db.commit();row=db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind=="faction_progress"))
    assert validate_progress(row.data)==row.data
    f=row.data["factions"][faction_for(chars[0].state)]
    assert f["wins"]==3 and f["daily"]["progress"]==3 and f["weekly"]["progress"]==3

def test_http_filter_contract_claim_and_earned_shop(fixture):
    db,a,other,chars,outside=fixture
    app=FastAPI();app.include_router(router);app.include_router(roster_router);app.include_router(synergy_router)
    app.dependency_overrides[get_db]=lambda:db;app.dependency_overrides[account]=lambda:a
    client=TestClient(app)
    id=faction_for(chars[0].state);url="/api/factions/"+id
    filtered=client.get("/api/characters",params={"faction":id,"limit":2}).json()
    assert filtered["total"]==3 and len(filtered["characters"])==2 and all(r["faction_id"]==id for r in filtered["characters"])
    assert client.get("/api/characters",params={"faction":"bad"}).status_code==422
    assert client.post(url+"/buy",json={"offer":"armor_1"}).status_code==409
    for _ in range(3):record_battle(db,a,snapshot(chars[:2]));db.commit()
    factions=client.get("/api/factions").json()["factions"]
    f=next(x for x in factions if x["id"]==id)
    assert f["members"]==3 and f["tier"]["name"]=="Contact" and f["credits"]==12
    c=f["contracts"][0];assert c["claimable"]
    claimed=client.post(url+"/contracts/claim",json={"period":"daily","key":c["key"]}).json()
    assert claimed["reputation"]==10 and claimed["credits"]==5
    assert client.post(url+"/contracts/claim",json={"period":"daily","key":c["key"]}).status_code==409
    purchase=client.post(url+"/buy",json={"offer":"armor_1","expected_credits":17});assert purchase.status_code==200,purchase.text
    item=purchase.json()["item"];assert item["set_id"]=="faction_"+id and item["slot"]=="armor"
    validate_gear(item,item["id"])
    assert purchase.json()["faction"]["credits"]==10
    assert client.post(url+"/buy",json={"offer":"armor_1","expected_credits":17}).status_code==409
    assert client.post(url+"/buy",json={"offer":"armor_2"}).status_code==409
    preview=client.post("/api/synergies/preview",json={"ids":[c.id for c in chars[:3]]}).json()
    assert preview["allegiances"][0]["id"]==id and preview["allegiances"][0]["power"]==.05
    app.dependency_overrides[account]=lambda:other
    assert client.post(url+"/buy",json={"offer":"armor_1"}).status_code==409

def test_portable_progress_no_additive_currency():
    a=blank_progress();b=blank_progress();id=FACTION_IDS[0]
    a["factions"][id].update(reputation=30,credits=3,credits_earned=12,wins=4)
    b["factions"][id].update(reputation=25,credits=9,credits_earned=10,wins=3)
    assert validate_progress(a)==a
    f=merge_progress(a,b)["factions"][id]
    assert f["credits"]==9 and f["credits_earned"]==12 and f["reputation"]==30
    bad=copy.deepcopy(a);bad["factions"][id]["credits"]=90000
    with pytest.raises(ValueError):validate_progress(bad)
    bad=copy.deepcopy(a);bad["factions"][id]["reputation"]=90000
    with pytest.raises(ValueError):validate_progress(bad)
