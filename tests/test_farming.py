"""Transactional campaign auto-farming, reservations, stops and restore."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Battle
from ud import farming,arena,progression
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture
def farm_db(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'farm.sqlite'}",connect_args={"check_same_thread":False})
    Base.metadata.create_all(eng)
    Session=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(farming,"Session",Session)
    ids={}
    with Session() as db:
        for index,mode in enumerate(("sandbox","progression")):
            a=Account(username=mode,password="test",display=mode,game_mode=mode,
                      recruit_tokens=progression.starter_tokens() if mode=="progression" else {})
            db.add(a);db.flush();chars=[]
            for i,cl in enumerate(("marksman","brawler","hacker","medic")):
                strong=i<3
                base=foundation(500+index*10+i,overrides={"archetype":cl,"rank":6 if strong else 1})
                if strong:base["level"]=100
                s=finalize(base,local_bio(base))
                c=Character(owner=a.id,name=f"{mode} {cl}",rank=s["rank"],level=s["level"],archetype=cl,state=s)
                db.add(c);db.flush();chars.append(c.id)
            ids[mode]=(a.id,chars)
        db.commit()
    yield Session,ids
    eng.dispose()

def clear(db,a):
    db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":["roses_1"]}));db.commit()

def launch(Session,aid,chars,**kw):
    with Session() as db:
        a=db.get(Account,aid)
        return farming.start(farming.FarmRequest(mission="roses_1",members=chars,**kw),db,a)

def get_row(Session,id):
    with Session() as db:return deepcopy(db.get(Entry,id).data)

def state(Session,aid):
    with Session() as db:
        a=db.get(Account,aid)
        return {"points":a.points,"training":a.training,"tokens":deepcopy(a.recruit_tokens),
                "gear":[e.id for e in db.scalars(select(Entry).where(Entry.owner==aid,Entry.kind=="gear"))],
                "battles":{b.id:deepcopy(b.state) for b in db.scalars(select(Battle).where(Battle.owner==aid))},
                "roster":{c.id:deepcopy(c.state) for c in db.scalars(select(Character).where(Character.owner==aid))}}

def test_farm_requires_clear_and_reserves_recruits(farm_db):
    Session,ids=farm_db;aid,chars=ids["sandbox"]
    with pytest.raises(HTTPException) as e:launch(Session,aid,chars[:3])
    assert e.value.status_code==409
    with Session() as db:
        a=db.get(Account,aid);clear(db,a)
        b=Battle(owner=aid,mode="arena",status="active",state={"units":[{"character":chars[0]}]})
        db.add(b);db.commit();bid=b.id
    with pytest.raises(HTTPException) as e:launch(Session,aid,chars[:3])
    assert e.value.status_code==409
    with Session() as db:
        db.get(Battle,bid).status="abandoned"
        ex=Entry(owner=aid,kind="expedition",name="away",data={"status":"active","members":[chars[0]]})
        db.add(ex);db.commit();eid=ex.id
    with pytest.raises(HTTPException) as e:launch(Session,aid,chars[:3])
    assert e.value.status_code==409
    with Session() as db:
        ex=db.get(Entry,eid);ex.data={**ex.data,"status":"cancelled"};db.commit()
    with pytest.raises(ValidationError):farming.FarmRequest(mission="roses_1",members=chars[:3],count=101)
    farm=launch(Session,aid,chars[:3],count=3)
    with pytest.raises(HTTPException) as e:launch(Session,aid,[chars[3]])
    assert e.value.status_code==409
    with Session() as db:
        a=db.get(Account,aid)
        assert farming.farm_busy(db,a)==set(chars[:3])
        with pytest.raises(HTTPException):farming.assert_available(db,a,[chars[1]])
        farming.assert_available(db,a,[chars[1]],farm_id=farm["id"])
        farming.assert_available(db,a,[chars[3]])
        with pytest.raises(HTTPException) as e:farming.detail(farm["id"],db,db.get(Account,ids["progression"][0]))
        assert e.value.status_code==404
        assert farming.catalog(db=db,a=db.get(Account,ids["progression"][0]),limit=20)["active"] is None
        stopped=farming.cancel(farm["id"],db,a)
        assert stopped["status"]=="cancelled" and not farming.farm_busy(db,a)
        assert farming.cancel(farm["id"],db,a)==stopped
    assert not farming.run_once()


def test_farm_real_battles_and_settlement_resume_exactly_once(farm_db,monkeypatch):
    Session,ids=farm_db;aid,chars=ids["progression"]
    with Session() as db:clear(db,db.get(Account,aid))
    # Deterministic token fixture; uses the normal grant function, not simulated currency.
    monkeypatch.setattr(arena,"grant",lambda a,odds,first_clear=False:progression.grant(a,odds,first_clear,roll=0))
    farm=launch(Session,aid,chars[:3],count=3)
    assert farm["status"]=="queued" and farm["completed"]==0
    assert farming.run_once()
    partial=get_row(Session,farm["id"])
    assert partial["status"]=="running" and partial["completed"]==1
    assert partial["rewards"]["wins"]==1
    # A portable import keeps the completed history but does not restart the job.
    portable=farming.portable_data(partial,set(chars),{partial["history"][0]["battle_id"]})
    assert portable["status"]=="cancelled" and portable["stop_reason"]=="restored"
    assert portable["rewards"]==partial["rewards"]
    # New independent DB sessions resume queued/running state. Multiple worker
    # calls cannot race because settlement and farm count share the arena lock.
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda _:farming.run_once(),range(2)))==[True,True]
    final=get_row(Session,farm["id"])
    assert final["status"]=="complete" and final["stop_reason"]=="count"
    assert final["completed"]==3 and final["rewards"]["wins"]==3
    assert final["rewards"]["loot_count"]==3
    assert final["rewards"]["tokens"]["standard"]==3
    actual=state(Session,aid)
    assert actual["points"]==final["rewards"]["promotion"]
    assert actual["training"]==final["rewards"]["training"]
    assert actual["tokens"]["standard"]==progression.STARTER+3
    assert set(actual["gear"])=={i["id"] for r in final["history"] for i in r["loot"]}
    assert set(actual["battles"])=={r["battle_id"] for r in final["history"]}
    for i,r in enumerate(final["history"],1):
        b=actual["battles"][r["battle_id"]]
        assert b["farm_id"]==farm["id"] and b["farm_iteration"]==i
        assert b["status"]=="complete" and b["rewards"]["promotion"]==r["promotion"]
    assert all(actual["roster"][i]["combat"]["battles"]==3 for i in chars[:3])
    assert not farming.run_once() and state(Session,aid)==actual


def test_farm_stop_conditions_and_cancel(farm_db,monkeypatch):
    Session,ids=farm_db
    aid,chars=ids["sandbox"]
    pid,pchars=ids["progression"]
    with Session() as db:
        clear(db,db.get(Account,aid));clear(db,db.get(Account,pid))
    loot=launch(Session,aid,chars[:3],count=5,stop_on_loot=1)
    assert farming.run_once()
    stopped=get_row(Session,loot["id"])
    assert stopped["completed"]==1 and stopped["stop_reason"]=="loot" and stopped["status"]=="stopped"
    monkeypatch.setattr(arena,"grant",lambda a,odds,first_clear=False:progression.grant(a,odds,first_clear,roll=0))
    token=launch(Session,pid,pchars[:3],count=5,stop_on_token=1)
    assert farming.run_once()
    stopped=get_row(Session,token["id"])
    assert stopped["completed"]==1 and stopped["stop_reason"]=="token"
    loss=launch(Session,aid,[chars[3]],count=5,max_rounds=1,stop_on_loss=True)
    assert farming.run_once()
    stopped=get_row(Session,loss["id"])
    assert stopped["completed"]==1 and stopped["stop_reason"]=="loss"
    assert stopped["rewards"]["losses"]+stopped["rewards"]["draws"]==1
    pending=launch(Session,aid,chars[:3],count=4)
    assert farming.run_once()
    before=state(Session,aid)
    with Session() as db:farming.cancel(pending["id"],db,db.get(Account,aid))
    assert get_row(Session,pending["id"])["completed"]==1
    assert not farming.run_once()
    assert state(Session,aid)==before


def test_farm_rolls_back_battle_settlement_on_failure(farm_db,monkeypatch):
    Session,ids=farm_db;aid,chars=ids["progression"]
    with Session() as db:clear(db,db.get(Account,aid))
    farm=launch(Session,aid,chars[:3],count=2)
    before=state(Session,aid)
    def broken(*args):raise RuntimeError("Injected post-settlement failure")
    monkeypatch.setattr(farming,"_result_record",broken)
    assert farming.run_once()
    row=get_row(Session,farm["id"])
    assert row["status"]=="failed" and row["completed"]==0
    assert state(Session,aid)==before
    assert not farming.run_once()

def test_mark_daily_claim_reserve_refund_and_utc(farm_db,monkeypatch):
    from ud import farm_marks as marks
    from datetime import datetime,timezone
    Session,ids=farm_db;aid,chars=ids["progression"]
    ts=datetime(2027,1,1,23,59,tzinfo=timezone.utc).timestamp()
    monkeypatch.setattr(marks,"now",lambda:ts)
    with Session() as db:
        a=db.get(Account,aid);clear(db,a)
        assert farming.catalog(db=db,a=a,limit=20)["marks"]["balance"]==5
        assert marks.wallet(db,a)[0] is None
        assert farming.claim_marks(db,a)["balance"]==5
        assert farming.claim_marks(db,a)["balance"]==5
    with pytest.raises(HTTPException):launch(Session,aid,chars[:3],count=6)
    farm=launch(Session,aid,chars[:3],count=5)
    assert farm["marks_reserved"]==5
    with Session() as db:assert marks.view(db,db.get(Account,aid))["balance"]==0
    assert farming.run_once()
    partial=get_row(Session,farm["id"])
    assert (partial["marks_reserved"],partial["marks_used"])==(4,1)
    with Session() as db:
        a=db.get(Account,aid)
        cancelled=farming.cancel(farm["id"],db,a)
        assert cancelled["marks_refunded"]==4 and cancelled["marks_reserved"]==0
        assert farming.cancel(farm["id"],db,a)==cancelled
        assert marks.view(db,a)["balance"]==4
    ts+=120
    with Session() as db:
        a=db.get(Account,aid)
        assert marks.view(db,a)["balance"]==9
        assert farming.claim_marks(db,a)["balance"]==9
        assert farming.claim_marks(db,a)["balance"]==9
    ts-=120
    with Session() as db:
        a=db.get(Account,aid);assert not marks.view(db,a)["claimable"]
        assert farming.claim_marks(db,a)["balance"]==9
        assert marks.wallet(db,a)[1]["last_day"]=="2027-01-02"

def test_mark_legacy_failure_and_reward_guards(farm_db,monkeypatch):
    from ud import farm_marks as marks
    from types import SimpleNamespace
    Session,ids=farm_db;aid,chars=ids["progression"]
    with Session() as db:clear(db,db.get(Account,aid))
    farm=launch(Session,aid,chars[:3],count=5)
    # Simulate a pre-v1.7 job with no mark fields or wallet.
    with Session() as db:
        a=db.get(Account,aid);row=db.get(Entry,farm["id"])
        row.data={k:v for k,v in row.data.items() if not k.startswith("marks_")}
        db.delete(marks.wallet(db,a)[0]);db.commit()
    assert farming.run_once()
    row=get_row(Session,farm["id"])
    assert row["completed"]==1 and row["marks_reserved"]==4 and row["marks_used"]==1
    def fail(*args):raise RuntimeError("Injected failure")
    monkeypatch.setattr(farming,"_result_record",fail)
    assert farming.run_once()
    row=get_row(Session,farm["id"])
    assert row["status"]=="failed" and row["marks_refunded"]==4 and row["marks_used"]==1
    with Session() as db:
        a=db.get(Account,aid)
        assert marks.view(db,a)["balance"]==4
        # Find deterministic eligible battle ID with the known stable roll.
        import hashlib
        bid=next(str(i) for i in range(1000) if int.from_bytes(hashlib.sha256(f"farm-mark-v1:{a.id}:{i}".encode()).digest()[:8],"big")%10000<500)
        battle=SimpleNamespace(id=bid)
        normal={"mode":"arena","winner":"A","enemy_params":{"rank":1,"level":1,"size":1},"difficulty":"easy"}
        assert marks.reward_battle(db,a,battle,{**normal,"winner":"B"})==0
        assert marks.reward_battle(db,a,battle,{**normal,"mode":"sandbox"})==0
        assert marks.reward_battle(db,a,battle,{**normal,"farm_id":"farm"})==0
        assert marks.reward_battle(db,a,battle,{**normal,"rewards":{"practice":True}})==0
        assert marks.reward_battle(db,a,battle,normal)==1
        assert marks.view(db,a)["balance"]==5
        assert marks.reward_chance({**normal,"enemy_params":{"rank":6,"level":100,"size":5},"difficulty":"expert"})>marks.reward_chance(normal)
        db.rollback()

def test_module_configured_mark_cost_and_snapshot(farm_db,monkeypatch):
    from ud import farm_marks as marks
    Session,ids=farm_db;aid,chars=ids["progression"]
    with Session() as db:clear(db,db.get(Account,aid))
    monkeypatch.setattr(marks,"cost_per_run",lambda:2)
    with pytest.raises(HTTPException):launch(Session,aid,chars[:3],count=3)
    farm=launch(Session,aid,chars[:3],count=2)
    assert farm["marks_cost_per_run"]==2 and farm["marks_reserved"]==4
    # Module price changes only affect newly queued reservations.
    monkeypatch.setattr(marks,"cost_per_run",lambda:3)
    assert farming.run_once()
    partial=get_row(Session,farm["id"])
    assert partial["marks_reserved"]==2 and partial["marks_used"]==2
    with Session() as db:
        a=db.get(Account,aid)
        cancelled=farming.cancel(farm["id"],db,a)
        assert cancelled["marks_refunded"]==2 and cancelled["marks_used"]==2
        assert marks.view(db,a)["balance"]==3
        assert marks.view(db,a)["cost_per_run"]==3
    canonical=farming.portable_data(cancelled,set(chars),{x["battle_id"] for x in cancelled["history"]})
    assert canonical["marks_cost_per_run"]==2 and canonical["marks_used"]==2 and canonical["marks_refunded"]==2
    # Genuine pre-Worldbound reservations omit cost metadata and are charged one.
    monkeypatch.setattr(marks,"cost_per_run",lambda:1)
    legacy=launch(Session,aid,chars[:3],count=2)
    with Session() as db:
        row=db.get(Entry,legacy["id"]);row.data={k:v for k,v in row.data.items() if k!="marks_cost_per_run"};db.commit()
    monkeypatch.setattr(marks,"cost_per_run",lambda:3)
    assert farming.run_once()
    assert get_row(Session,legacy["id"])["marks_used"]==1
