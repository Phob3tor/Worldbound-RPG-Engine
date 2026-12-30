"""Exact shared loot previews and durable original recruitment history."""
import copy
import random
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Job,Character,Entry,Battle
from ud import arena,bounties,progression
from ud.daily import day_key
from ud.gear import loot_plan,grant_loot
from ud.gear_rules import rarity_odds,_roll_rarity
from ud.generation_settings import default_generation_settings
from ud.jobs import Recruit,recruit
from ud.qol import recruitment_history,preview_loot
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture
def db(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'qol.sqlite'}")
    Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db:yield db
    e.dispose()

def account(db,name,mode="sandbox"):
    a=Account(username=name,password="test",display=name,game_mode=mode,settings=default_generation_settings(),
              recruit_tokens=progression.starter_tokens() if mode=="progression" else {})
    db.add(a);db.commit();return a
def character(db,a,rank=6):
    b=foundation(500,overrides={"archetype":"marksman","rank":rank});s=finalize(b,local_bio(b))
    c=Character(owner=a.id,name="Fixture recruit",rank=rank,level=1,archetype="marksman",state=s)
    db.add(c);db.commit();return c
def history(db,a,**kw):
    return recruitment_history(db=db,a=a,rank=kw.pop("rank",None),page=kw.pop("page",1),limit=kw.pop("limit",48),**kw)

def test_recruitment_history_includes_hidden_and_original_rolls_owner_scoped(db):
    a=account(db,"alice");other=account(db,"bob")
    first=recruit(Recruit(count=2,token="custom",overrides={"rank":3},seed=123),db,a)["ids"]
    assert db.get(Job,first[0]).payload["recruit_token"]=="custom"
    complete=db.get(Job,first[0]);complete.status="complete"
    complete.payload={**complete.payload,"queue_hidden":True}
    promoted=character(db,a,6)
    complete.result={"identity":{"first_name":"Élodie","last_name":"Voss","alias":"Echo"},"character":promoted.id}
    failed=db.get(Job,first[1]);failed.status="failed";failed.error="Fixture error"
    manual=Job(owner=a.id,status="cancelled",payload={"base":{"rank":5,"archetype":"medic","gender":"female","assigned_name":{"first_name":"Legacy","last_name":"Draw"}}},result={})
    paid=Job(owner=a.id,status="cancelled",payload={"base":{"rank":6,"archetype":"medic","gender":"female","assigned_name":{"first_name":"Paid","last_name":"Draw"}}, "paid_token":"standard","pity_guaranteed":True},result={})
    db.add_all([manual,paid,Job(owner=a.id,status="complete",payload={"base":{"rank":6},"test":True},result={}),
                Job(owner=a.id,status="complete",payload={"base":{"rank":6},"target":"regen"},result={}),
                Job(owner=a.id,status="complete",payload={"base":{"rank":6},"enemy":True},result={}),
                Job(owner=other.id,status="complete",payload={"base":{"rank":6}},result={})])
    db.commit()
    data=history(db,a)
    assert data["total"]==4 and data["overall"]["draws"]==4
    assert data["overall"]["completed"]==1 and data["overall"]["rarities"]=={"1":0,"2":0,"3":2,"4":0,"5":1,"6":1}
    assert data["overall"]["paid"]==1 and data["overall"]["pity_guaranteed"]==1
    assert data["overall"]["statuses"]["cancelled"]==2
    hx=history(db,a,q="Echo",rank=3,token="custom",status="complete")
    assert hx["total"]==1 and hx["records"][0]["id"]==complete.id
    item=hx["records"][0]
    assert item["rank"]==3 and item["current_rank"]==6 and item["queue_hidden"] is True
    assert item["name"]=="Élodie Voss" and item["alias"]=="Echo"
    assert hx["filtered"]["draws"]==1 and hx["overall"]["draws"]==4
    assert history(db,a,token="unknown")["records"][0]["id"]==manual.id
    assert history(db,a,pity_only=True)["records"][0]["id"]==paid.id
    assert history(db,a,archetype="medic",gender="female")["total"]==2
    assert history(db,other)["total"]==1
    assert history(db,a,q="%")["total"]==0
    paged=[history(db,a,sort="rank",limit=1,page=i)["records"][0]["id"] for i in range(1,5)]
    assert len(set(paged))==4 and paged[:2]==[paid.id,manual.id]

def test_rarity_odds_exact_and_seeded_roll_unchanged():
    # Compare against the previous formula for every challenge and a sample
    # of deterministic seeds. Preview must not perturb actual RNG outcomes.
    for rank in range(1,7):
        for difficulty in ("easy","normal","hard","expert"):
            for special in (True,False):
                bonus={"easy":-.3,"normal":0,"hard":.4,"expert":.8}[difficulty]
                weights=[max(.02,v*(1+max(-.4,(rank-1+bonus)*.35*(i-1)))) for i,v in enumerate((58,27,11,3.2,.7,.1))]
                lo=max(1,min(5,rank+1)) if special else 1;hi=min(6,rank+2+int(special))
                prior=weights[lo-1:hi]
                odds=rarity_odds(rank,difficulty,special)
                assert sum(odds.values())==pytest.approx(1)
                for k,v in odds.items():assert v==pytest.approx(weights[k-1]/sum(prior) if lo<=k<=hi else 0)
                for seed in range(30):
                    assert _roll_rarity(random.Random(seed),rank,difficulty,special)==random.Random(seed).choices(list(range(lo,hi+1)),weights=prior,k=1)[0]

def test_preview_is_read_only_and_shared_with_actual_rewards(db):
    a=account(db,"progress","progression");c=character(db,a)
    before=copy.deepcopy(a.recruit_tokens)
    entries_before={e.id:copy.deepcopy(e.data) for e in db.scalars(select(Entry))}
    b=arena.Start(mode="campaign",mission="roses_1",members=[c.id],control="auto")
    s=arena.build(db,a,b)
    preview=preview_loot(b,db,a)
    assert preview["tokens"]["odds"]==progression.drop_odds(s)
    assert preview["tokens"]["guaranteed"]=={"standard":1}
    assert preview["loot"]["count"]==1
    assert preview["loot"]["rolls"][0]["rarity"]==rarity_odds(1,s["difficulty"])
    assert a.recruit_tokens==before and a.points==0 and a.training==0
    assert not list(db.scalars(select(Battle))) and {e.id:e.data for e in db.scalars(select(Entry))}==entries_before
    db.add(Entry(owner=a.id,kind="progress",name="Campaign progress",data={"completed":["roses_1"]}));db.commit()
    assert preview_loot(b,db,a)["tokens"]["guaranteed"]=={}
    state=arena.build(db,a,b);state.update(status="complete",winner="A")
    plan=loot_plan(state)
    assert plan["count"]==preview["loot"]["count"]
    actual=grant_loot(db,a,state)
    assert len(actual)==1 and actual[0]["rarity"] in [r for r,p in preview["loot"]["rolls"][0]["rarity"].items() if p]
    assert actual[0]["level"]==plan["level"]
    assert grant_loot(db,a,state)==actual
    # Simulations/practice do not advertise gear or tokens they cannot award.
    practice=preview_loot(arena.Start(mode="sandbox",members=[c.id]),db,a)
    assert practice["loot"]["count"]==0 and practice["tokens"]=={"odds":None,"guaranteed":{}}

def test_final_wave_stage_and_first_victory_odds_match_actual_plan(db):
    a=account(db,"raider","progression");c=character(db,a)
    survival=arena.Start(mode="survival",members=[c.id],rank=3,level=10,waves=4,control="auto")
    s=arena.build(db,a,survival)
    plan=loot_plan(s,preview=True)
    assert plan["count"]==2 and plan["rank"]==3 and plan["level"]==16
    final={**s,"wave":4,"units":[{"side":"B","rank":3,"level":16}]}
    assert loot_plan(final)==plan
    raid=arena.Start(mode="raid",members=[c.id],raid_id="fractured_museum",control="auto")
    s=arena.build(db,a,raid);plan=loot_plan(s,preview=True)
    stage=s["raid"]["route"]["stages"][-1]
    assert plan["rank"]==stage["rank"] and plan["level"]==stage["level"] and plan["difficulty"]==stage["difficulty"]
    final={**s,"raid_stage":s["raid_total"],"wave":s["raid_total"],"difficulty":stage["difficulty"],
           "units":[{"side":"B","rank":stage["rank"],"level":stage["level"]}]}
    assert loot_plan(final)==plan and plan["count"]==3 and plan["rolls"][0]["set_id"]=="museum_relics"
    preview=preview_loot(raid,db,a)
    assert preview["loot"]["at_least"]["1"]==pytest.approx(1)
    assert preview["tokens"]["odds"]==progression.drop_odds(s)
    # First-clear-only deterministic payouts: a milestone and a daily bounty.
    db.add(Entry(owner=a.id,kind="tower_progress",name="Tower progress",data={"highest_floor":4}));db.commit()
    tower=arena.Start(mode="tower",members=[c.id],tower_floor=5,control="auto")
    s=arena.build(db,a,tower);preview=preview_loot(tower,db,a)
    assert preview["first_victory_only"] and preview["first_clear"]
    assert preview["tokens"]["odds"] is None and preview["tokens"]["guaranteed"]==s["tower"]["reward"]["tokens"]
    assert loot_plan({**s,"tower_eligible":True})==loot_plan(s,preview=True)
    from ud import tower as tower_rules
    assert tower_rules.complete(db,a,5);db.commit()
    replay=preview_loot(tower,db,a)
    assert replay["loot"]["count"]==0 and replay["tokens"]["guaranteed"]=={}
    bounty=arena.Start(mode="bounty",members=[c.id],bounty_id=day_key()+":street",control="auto")
    s=arena.build(db,a,bounty);preview=preview_loot(bounty,db,a)
    assert preview["first_victory_only"] and preview["tokens"]["odds"] is None
    assert preview["tokens"]["guaranteed"]==s["bounty"]["reward"]["tokens"]
    assert preview["loot"]["count"]==1 and preview["loot"]["rolls"][0]["set_id"]=="rivals_mark"
    assert loot_plan({**s,"bounty_eligible":True})==loot_plan(s,preview=True)
    assert bounties.complete(db,a,s["bounty_day"],s["bounty_slot"]);db.commit()
    replay=preview_loot(bounty,db,a)
    assert replay["loot"]["count"]==0 and replay["tokens"]["guaranteed"]=={}
