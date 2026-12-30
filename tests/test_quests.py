"""UTC rotation, server settlement, exact-once rewards, sandbox compatibility and portfolio migration."""
import asyncio
import copy
import io
from datetime import datetime,timezone,timedelta
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException,UploadFile
import pytest
from ud.db import Base,Account,Character,Entry,Battle,Job
from ud.progression import starter_tokens,balances
from ud.rpg import foundation,finalize,local_bio
from ud.generation_settings import default_generation_settings
from ud.gear import materials_balance
from ud import quests,portable

def stamp(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()

@pytest.fixture
def quest_db(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'quest.sqlite'}")
    Base.metadata.create_all(eng)
    clock=[stamp("2026-12-30T12:15:00")]
    monkeypatch.setattr(quests,"now",lambda:clock[0])
    with sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username="quest-progress",password="test",display="Progress",game_mode="progression",recruit_tokens=starter_tokens(),settings=default_generation_settings())
        b=Account(username="quest-sandbox",password="test",display="Sandbox",game_mode="sandbox",recruit_tokens={},settings=default_generation_settings())
        db.add_all([a,b]);db.flush()
        for owner in (a,b):
            st=finalize(foundation(11,overrides={"rank":6}),local_bio(foundation(11,overrides={"rank":6})))
            st["level"]=40;st["training"]["strength"]=15;st["original_rank"]=5
            c=Character(owner=owner.id,name="Quest hero",rank=6,level=40,archetype=st["archetype"],state=st)
            db.add(c)
        db.commit()
        yield db,a,b,clock
    eng.dispose()

def snapshot(mode="arena",winner="A",**kw):
    return {"status":"complete","winner":winner,"mode":mode,"difficulty":"hard",
            "wave":1,"waves":1,"units":[{"side":"A","record":{"kills":5,"damage":1200,"healing":300,"uses":{"basic":15}}},
                                     {"side":"B","record":{"kills":100,"damage":10000,"healing":9000,"uses":{"basic":999}}}],
            "rewards":{"loot":[{"id":"loot"}]} ,**kw}

def settle(db,a,s,ts=None):
    row=Battle(owner=a.id,mode=s["mode"],status="complete",state=copy.deepcopy(s))
    db.add(row);db.flush();quests.record_battle(db,a,row,s,ts);row.state=copy.deepcopy(s);db.commit();return row

def journal(db,a):
    return db.scalar(select(Entry).where(Entry.owner==a.id,Entry.kind==quests.JOURNAL_KIND))

def test_rotation_utc_and_no_journal_on_get(quest_db):
    db,a,b,clock=quest_db
    d=quests.get_contracts(db,a)
    assert journal(db,a) is None
    assert len(d["daily"]["tasks"])==3 and len(d["weekly"]["tasks"])==4
    assert d["daily"]["key"]=="2026-12-30" and d["daily"]["resets_at"].startswith("2026-12-31T00:00")
    assert d["weekly"]["key"]=="2026-12-28" and d["weekly"]["resets_at"].startswith("2027-01-04T00:00")
    assert [t["id"] for t in d["daily"]["tasks"]]==[t["id"] for t in quests.get_contracts(db,b)["daily"]["tasks"]]
    rotations={tuple(t["id"] for t in quests.rotation("daily",(datetime(2026,1,1)+timedelta(days=i)).date().isoformat())) for i in range(60)}
    assert len(rotations)>15
    with pytest.raises(HTTPException):quests.claim_contract(quests.ContractClaim(period="daily",period_key=d["daily"]["key"],id=d["daily"]["tasks"][0]["id"]),db,a)
    assert journal(db,a) is None
    assert not quests.eligible_win(snapshot("sandbox")) and not quests.eligible_win(snapshot("arena","B"))
    assert not quests.eligible_win(snapshot("raid",raid_stage=1,raid_total=3))
    assert not quests.eligible_win(snapshot("survival",wave=2,waves=4))
    assert not quests.eligible_win(snapshot("tower",tower_floor=5,tower_eligible=False))
    assert quests.eligible_win(snapshot("tower",tower_floor=1,tower_eligible=True))

def test_real_settlement_counters_and_daily_weekly_claim_once(quest_db):
    db,a,b,clock=quest_db
    # Mixed real wins, one practice, partial raid, loss and replay. Only A stats count.
    historic=snapshot("arena");db.add(Battle(owner=a.id,mode="arena",status="complete",state=historic));db.commit()
    assert quests.get_contracts(db,a)["achievements"][next(i for i,t in enumerate(quests.A) if t["id"]=="wins_1")]["claimable"]
    assert all(t["progress"]==0 for t in quests.get_contracts(db,a)["daily"]["tasks"])
    for s in (snapshot("sandbox"),snapshot("arena","B"),snapshot("raid",raid_stage=1,raid_total=2),snapshot("tower",tower_eligible=False)):
        settle(db,a,s)
    assert journal(db,a) is None
    # Enough actual eligible settlements for every possible current contract.
    for mode,count in (("arena",8),("campaign",6),("survival",3),("boss",1),("raid",1),("tower",3)):
        for _ in range(count):
            s=snapshot(mode,**({"raid_stage":3,"raid_total":3} if mode=="raid" else {"tower_eligible":True} if mode=="tower" else {}));row=settle(db,a,s)
            before=copy.deepcopy(journal(db,a).data);quests.record_battle(db,a,row,s);db.commit()
            assert journal(db,a).data==before
    j=journal(db,a).data
    assert j["daily"]["progress"]["wins"]==22 and j["weekly"]["progress"]["wins"]==22
    assert j["daily"]["progress"]["damage"]==22*1200 and j["daily"]["progress"]["kills"]==22*5
    assert quests.validate_journal(j)==j
    d=quests.get_contracts(db,a)
    assert all(t["claimable"] for p in ("daily","weekly") for t in d[p]["tasks"])
    for p in ("daily","weekly"):
        for t in d[p]["tasks"]:
            body=quests.ContractClaim(period=p,period_key=d[p]["key"],id=t["id"])
            before=balances(a).copy();got=quests.claim_contract(body,db,a)["reward"]
            for k,n in got["tokens"].items():assert balances(a)[k]==before[k]+n
            with pytest.raises(HTTPException) as e:quests.claim_contract(body,db,a)
            assert e.value.status_code==409
    assert all(t["claimed"] for p in ("daily","weekly") for t in quests.get_contracts(db,a)[p]["tasks"])
    assert journal(db,b) is None
    # Midnight switches daily only, weekly progress/claims stay intact.
    clock[0]=stamp("2026-12-31T00:00:00")
    fresh=quests.get_contracts(db,a)
    assert all(t["progress"]==0 and not t["claimed"] for t in fresh["daily"]["tasks"])
    assert all(t["claimed"] for t in fresh["weekly"]["tasks"])
    with pytest.raises(HTTPException):quests.claim_contract(quests.ContractClaim(period="daily",period_key=d["daily"]["key"],id=d["daily"]["tasks"][0]["id"]),db,a)
    settle(db,a,snapshot("arena"))
    clock[0]=stamp("2026-12-29T04:30:00")
    assert quests.get_contracts(db,a)["daily"]["clock_blocked"]

def test_login_cycle_reward_claims_missed_day_and_owner_scope(quest_db):
    db,a,b,clock=quest_db
    start=clock[0]
    for i in range(7):
        clock[0]=start+(i*2)*86400  # Missed day between claims, cycling persists.
        d=quests.get_contracts(db,a)["login"]
        assert d["claimable"] and d["next_step"]==i+1
        before=balances(a);result=quests.claim_login(quests.LoginClaim(day=d["key"]),db,a)
        assert result["step"]==i+1
        for k,n in result["reward"]["tokens"].items():assert balances(a)[k]==before[k]+n
        with pytest.raises(HTTPException) as e:quests.claim_login(quests.LoginClaim(day=d["key"]),db,a)
        assert e.value.status_code==409
    row=journal(db,a);assert row.data["login"]["count"]==7
    assert len(list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear"))))==1
    assert quests.get_contracts(db,a)["login"]["next_step"]==1
    clock[0]=start
    assert quests.get_contracts(db,a)["login"]["clock_blocked"]
    assert quests.get_contracts(db,b)["login"]["claimable"] and journal(db,b) is None
    before=b.training;result=quests.claim_login(quests.LoginClaim(day=quests.get_contracts(db,b)["login"]["key"]),db,b)
    assert not result["reward"]["tokens"] and b.training==before+9 and not any(balances(b).values())

def test_achievement_rewards_and_profile_journal_portability(quest_db):
    db,a,b,clock=quest_db
    data=quests.get_contracts(db,a)
    for aid in ("rank_6","train_10","level_20","promote_1"):
        assert next(x for x in data["achievements"] if x["id"]==aid)["claimable"]
        quests.claim_achievement(aid,db,a)
        with pytest.raises(HTTPException):quests.claim_achievement(aid,db,a)
    with pytest.raises(HTTPException):quests.claim_achievement("raid_4",db,a)
    settle(db,a,snapshot("arena"))
    quests.claim_achievement("wins_1",db,a)
    quests.claim_login(quests.LoginClaim(day=quests.get_contracts(db,a)["login"]["key"]),db,a)
    q=copy.deepcopy(journal(db,a).data)
    wallet=balances(a)
    out=portable.export(portable.Export(kind="profile"),db,a)
    # Fresh progression restore: GET alone must not create progress Entry.
    restored=Account(username="restored",password="test",display="Restore",game_mode="progression",recruit_tokens=starter_tokens(),settings=default_generation_settings());db.add(restored);db.commit()
    quests.get_contracts(db,restored);assert journal(db,restored) is None
    result=asyncio.run(portable.import_zip(UploadFile(file=io.BytesIO(out.body),filename="quest.zip"),db,restored))
    assert result["characters"]==1 and journal(db,restored).data==q and balances(restored)==wallet
    with pytest.raises(HTTPException):quests.claim_login(quests.LoginClaim(day=q["login"]["last_day"]),db,restored)
    with pytest.raises(HTTPException):quests.claim_achievement("rank_6",db,restored)
    other=copy.deepcopy(q);other["daily"]["progress"]["wins"]=2
    merged=quests.merge_journal(q,other);assert merged["daily"]["progress"]["wins"]==2
    invalid=copy.deepcopy(q);invalid["login"]["count"]=-1
    with pytest.raises(ValueError):quests.validate_journal(invalid)
    invalid=copy.deepcopy(q);invalid["daily"]["claimed"]=["fake"]
    with pytest.raises(ValueError):quests.validate_journal(invalid)
