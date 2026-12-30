"""Boss phase gates, telegraphs, and progression are authoritative and bounded."""
import copy
import math
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from ud.db import Base,Account,Character,Battle,Entry
from ud import bosses
from ud.rpg import foundation,finalize,local_bio
from ud.combat import make_battle,damage_raw,heal_raw,simulate,valid_targets
from ud.arena import Start,build,settle,Move,move
from fastapi import HTTPException


def recruit(seed,rank=6,level=50,archetype="brawler"):
    b=foundation(seed,"custom",{"rank":rank,"archetype":archetype})
    b["level"]=level
    st=finalize(b,local_bio(b))
    return {"id":None,"name":f"Recruit {seed}","state":st,"portrait":None}

def boss_battle(bid="glass_warden",tid="street",seed=99):
    d=next(x for x in bosses.definitions() if x["id"]==bid)
    td=bosses.TIERS[tid]
    from ud.content import ranks
    rank=min(6,d["rank"]+td["rank_bonus"])
    level=min(ranks()[rank]["max_level"],d["level"]+td["level_bonus"])
    tier={"id":tid,"rank":rank,"level":level,"size":td["minions"]+1,"label":td["label"]}
    left=[recruit(i+1,archetype=a) for i,a in enumerate(("brawler","medic","hacker","marksman","bodyguard"))]
    return make_battle(left,bosses.opponents(d,tier,seed),seed,"boss","normal",control="auto",boss_setup=(d,tier))

def force_phase(s,index):
    boss=next(u for u in s["units"] if u["id"]=="B0")
    while s["boss"]["phase"]<index:
        damage_raw(s,s["units"][0],boss,100000000,"technology")
    return boss


def test_catalog_unlock_scoped_to_account(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'boss.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine)() as db:
        a=Account(username="boss-a",display="A",password="test")
        other=Account(username="boss-b",display="B",password="test")
        db.add_all([a,other]);db.flush()
        data=bosses.available(db,a)
        assert len(data)==4 and all(len(x["tiers"])==3 and len(x["phases"])==3 for x in data)
        assert data[0]["tiers"][0]["unlocked"]
        assert not data[0]["tiers"][1]["unlocked"] and not data[1]["tiers"][0]["unlocked"]
        assert bosses.complete(db,a,"glass_warden","street") is True
        db.flush()
        assert bosses.complete(db,a,"glass_warden","street") is False
        data=bosses.available(db,a)
        assert data[0]["tiers"][1]["unlocked"] and data[1]["tiers"][0]["unlocked"]
        assert not bosses.available(db,other)[0]["tiers"][1]["unlocked"]
        assert not bosses.available(db,other)[1]["tiers"][0]["unlocked"]
        with pytest.raises(HTTPException) as locked:bosses.resolve(db,a,"glass_warden","legendary")
        assert locked.value.status_code==409
    engine.dispose()


@pytest.mark.parametrize("bid",["glass_warden","signal_ghost","black_vault","midnight_oracle"])
def test_damage_floors_all_bosses_with_dot_counter(bid):
    s=boss_battle(bid)
    u=next(x for x in s["units"] if x["id"]=="B0")
    src=s["units"][0]
    max_hp=u["max_hp"]
    assert s["boss"]["phase"]==1
    for i,typ in enumerate(("burning","melee","technology"),start=1):
        damage_raw(s,src,u,10**8,typ,counter=(i==2))
        if i<3:
            assert u["hp"]==math.ceil(max_hp*s["boss"]["phases"][i]["threshold"])
            assert u["hp"]>0 and s["boss"]["phase"]==i+1
        else:
            assert u["hp"]==0 and s["boss"]["phase"]==3 and s["boss"]["defeated"] and not s["boss"]["telegraph"]
    assert [e["phase"] for e in s["log"] if e["kind"]=="boss_phase"]==[1,2,3]
    assert sum(e["amount"] for e in s["log"] if e["kind"]=="damage" and e["target"]=="B0")==max_hp
    assert any(e.get("counter") for e in s["log"] if e["kind"]=="damage")
    assert len([e for e in s["log"] if e["kind"]=="down" and e["target"]=="B0"])==1
    # Signature mechanics stop for downed boss; no resurrection from hook.
    before=copy.deepcopy(s["boss"])
    bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert s["boss"]==before and u["hp"]==0


def test_telegraph_shield_pulse_and_resistance():
    s=boss_battle()
    b=s["boss"];u=next(t for t in s["units"] if t["id"]=="B0")
    for _ in range(2):bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert b["countdown"]==1 and u["shield"]==0
    bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert b["countdown"]==3 and 0<u["shield"]<=round(u["max_hp"]*.30)
    assert s["last_events"][-2]["kind"]=="boss_mechanic"
    force_phase(s,3)
    assert b["countdown"]==2
    before={t["id"]:t["hp"]+t["shield"] for t in s["units"] if t["side"]=="A"}
    bosses.boss_turn(s,u,damage_raw,heal_raw);bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert all(t["hp"]+t["shield"]<before[t["id"]] for t in s["units"] if t["side"]=="A")


def test_ghost_drains_and_immunity_preserved():
    s=boss_battle("signal_ghost")
    b=s["boss"];u=next(t for t in s["units"] if t["id"]=="B0")
    challengers=[t for t in s["units"] if t["side"]=="A"]
    before=[t["ap"] for t in challengers]
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert [t["ap"] for t in challengers]==[max(0,x-1) for x in before]
    force_phase(s,2)
    challengers[0]["effects"].append({"id":"temporary_immunity","turns":2,"stacks":1,"source":challengers[0]["id"]})
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert not any(e["id"]=="reduced_accuracy" for e in challengers[0]["effects"])
    assert all(any(e["id"]=="reduced_accuracy" for e in t["effects"]) for t in challengers[1:])


def test_vault_repair_bound_and_focused_strike():
    s=boss_battle("black_vault")
    b=s["boss"];u=force_phase(s,2)
    ceiling=u["hp"]
    # Slightly below the upper boundary: repair cannot climb back to phase 1.
    u["hp"]-=1
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert u["hp"]==ceiling and b["phase"]==2
    heal_raw(s,None,u,10**8);assert u["hp"]==ceiling and b["phase"]==2
    force_phase(s,3)
    living=[t for t in s["units"] if t["side"]=="A"]
    chosen=max(living,key=lambda t:(t["hp"],t["id"]))
    before={t["id"]:t["hp"] for t in living}
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert chosen["hp"]<before[chosen["id"]]
    assert all(t["hp"]==before[t["id"]] for t in living if t is not chosen)


def test_oracle_purges_one_positive_and_exposes():
    s=boss_battle("midnight_oracle")
    u=force_phase(s,2);b=s["boss"]
    a=s["units"][0]
    a["effects"]=[{"id":id,"turns":2,"source":a["id"],"stacks":1} for id in ("focused","increased_attack","burning")]
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert len(a["effects"])==2 and any(e["id"]=="burning" for e in a["effects"])
    force_phase(s,3)
    b["countdown"]=1;bosses.boss_turn(s,u,damage_raw,heal_raw)
    assert any(e["id"]=="exposed" for e in a["effects"])


def test_boss_not_revive_target_but_other_units_are():
    s=boss_battle("glass_warden","elite")
    u=force_phase(s,3)
    damage_raw(s,s["units"][0],u,10**8,"melee")
    enemies=[x for x in s["units"] if x["side"]=="B"]
    enemies[-1]["hp"]=0
    med=enemies[1]
    ability={"target":"ally","effects":[{"op":"revive"}]}
    ids={x["id"] for x in valid_targets(s,med,ability)}
    assert "B0" not in ids and enemies[-1]["id"] in ids


def test_seeded_boss_simulation_and_normal_hooks_passthrough():
    a=boss_battle("signal_ghost","street",seed=333)
    b=copy.deepcopy(a)
    simulate(a);simulate(b)
    assert a["status"]==b["status"]=="complete"
    assert a["winner"]==b["winner"]
    assert a["log"]==b["log"]
    ordinary=make_battle([recruit(1)],[recruit(2)],42)
    assert bosses.boss_damage(ordinary,ordinary["units"][0],ordinary["units"][1],17)==17
    bosses.boss_after_damage(ordinary,ordinary["units"][1])
    bosses.boss_turn(ordinary,ordinary["units"][1],damage_raw,heal_raw)
    assert "boss" not in ordinary


def test_arena_boss_reward_and_progress_once(tmp_path):
    engine=create_engine(f"sqlite:///{tmp_path/'reward.sqlite'}")
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username="boss-a",display="A",password="test")
        db.add(a);db.flush()
        ids=[]
        for i in range(5):
            c=recruit(i+1)["state"]
            row=Character(owner=a.id,name=f"Char {i}",rank=c["rank"],level=c["level"],archetype=c["archetype"],state=c)
            db.add(row);db.flush();ids.append(row.id)
        start=Start(mode="boss",boss_id="glass_warden",boss_tier="street",members=ids,difficulty="easy",control="A")
        state=build(db,a,start)
        assert state["difficulty"]=="normal" and state["boss_id"]=="glass_warden" and state["boss"]["phase"]==1
        row=Battle(owner=a.id,mode="boss",state=state);db.add(row);db.commit()
        simulate(state);assert state["winner"]=="A"
        settle(db,a,row,state);db.flush()
        assert state["rewards"]["first_clear"] and len(state["rewards"]["loot"])>=1
        before=a.points
        gear_count=len(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all())
        settle(db,a,row,state);db.flush()
        assert a.points==before and len(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=="gear")).all())==gear_count
        assert bosses.available(db,a)[1]["tiers"][0]["unlocked"]
        with pytest.raises(HTTPException) as denied:build(db,a,start.model_copy(update={"control":"both"}))
        assert denied.value.status_code==422
    engine.dispose()
