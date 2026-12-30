"""Training has no durable progression; tactical preferences use legal combat actions."""
import copy
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Battle
from ud.generation_settings import default_generation_settings
from ud import arena,combat
from ud.roster import edit,Edit,display
from ud.rpg import foundation,finalize,local_bio
from ud.progression import starter_tokens
from ud.tactics import ranked_actions,validate_priority

def fixture_char(db,a,seed,cls="medic",rank=6,level=80):
    base=foundation(seed,overrides={"rank":rank,"archetype":cls,"level":level});base["level"]=level
    st=finalize(base,local_bio(base))
    c=Character(owner=a.id,name=f"Fixture {seed}",rank=rank,level=level,archetype=cls,state=st)
    db.add(c);db.commit();return c

@pytest.fixture
def store(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'tactics.sqlite'}")
    Base.metadata.create_all(e)
    with sessionmaker(e,expire_on_commit=False)() as db:
        a=Account(username="player",password="test",display="Player",game_mode="progression",settings=default_generation_settings(),recruit_tokens=starter_tokens())
        outsider=Account(username="other",password="test",display="Other",game_mode="sandbox",settings=default_generation_settings())
        db.add_all([a,outsider]);db.commit()
        yield db,a,outsider
    e.dispose()

def test_training_complete_exact_state_no_hooks_or_progress(store,monkeypatch):
    from ud import factions,quests,mastery,relationships
    db,a,outsider=store
    char=fixture_char(db,a,5);other=fixture_char(db,a,6,"marksman");foreign=fixture_char(db,outsider,9)
    original={c.id:copy.deepcopy(c.state) for c in [char,other]}
    wallet=(a.points,a.training,copy.deepcopy(a.recruit_tokens))
    entries_before={e.id:copy.deepcopy(e.data) for e in db.scalars(select(Entry).where(Entry.owner==a.id))}
    req=arena.Start(mode="training",members=[char.id,other.id],rank=1,level=1,size=1,seed=10,control="auto",initial={"A0":{"hp_fraction":.7}})
    for kwargs in ({"free_progress":True},{"mission":"roses_1"},{"initial":{"A0":{"hp_fraction":-1}}},{"members":[foreign.id]}):
        with pytest.raises(HTTPException):arena.start(arena.Start(**{**req.model_dump(),**kwargs}),db,a)
    def unexpected(*args,**kw):pytest.fail("Training must bypass progress hook")
    monkeypatch.setattr(factions,"record_battle",unexpected)
    monkeypatch.setattr(quests,"record_battle",unexpected)
    monkeypatch.setattr(mastery,"record_mastery",unexpected)
    monkeypatch.setattr(arena,"record_relationship_battle",unexpected)
    battle=arena.start(req,db,a)
    result=arena.move(battle["id"],arena.Move(auto=True,steps=1000),db,a)
    assert result["status"]=="complete" and result["winner"]=="A"
    assert result["rewards"]=={"promotion":0,"training":0,"xp":0,"tokens":{},"loot":[],"practice":True}
    assert arena.move(battle["id"],arena.Move(auto=True,steps=1000),db,a)["rewards"]==result["rewards"]
    db.expire_all()
    assert wallet==(a.points,a.training,a.recruit_tokens)
    assert all(db.get(Character,cid).state==old for cid,old in original.items())
    assert {e.id:e.data for e in db.scalars(select(Entry).where(Entry.owner==a.id))}==entries_before
    assert db.get(Battle,battle["id"]).status=="complete"
    req2=arena.Start(mode="training",members=[char.id],opponents=[other.id],control="both")
    b=arena.start(req2,db,a);assert arena.abandon(b["id"],db,a)["status"]=="abandoned"

def test_priority_storage_snapshot_wave_and_owner(store):
    db,a,outsider=store
    c=fixture_char(db,a,5);f=fixture_char(db,outsider,7)
    assert "ai_priority" not in c.state
    assert edit(c.id,Edit(ai_priority="healing"),db,a)["state"]["ai_priority"]=="healing"
    with pytest.raises(HTTPException):edit(c.id,Edit(ai_priority="nonsense"),db,a)
    with pytest.raises(HTTPException):edit(f.id,Edit(ai_priority="damage"),db,a)
    db.expire_all();assert c.state["ai_priority"]=="healing"
    b=arena.start(arena.Start(mode="training",members=[c.id],size=1,control="auto"),db,a)
    assert b["tactics_version"]==1 and b["units"][0]["ai_priority"]=="healing"
    edit(c.id,Edit(ai_priority="control"),db,a)
    assert arena.battle(b["id"],db,a)["units"][0]["ai_priority"]=="healing"
    survival=arena.build(db,a,arena.Start(mode="survival",members=[c.id],size=1,waves=2,control="auto"))
    assert survival["units"][0]["ai_priority"]=="control"
    combat.simulate(survival);assert survival["winner"]=="A"
    new=arena.wave(survival,db,a);assert new["wave"]==2 and new["units"][0]["ai_priority"]=="control"
    assert new["tactics_version"]==1
    # Saved in-progress legacy battles continue with original decision logic.
    survival.pop("tactics_version");legacy=arena.wave(survival,db,a)
    assert "tactics_version" not in legacy
    assert validate_priority("balanced")=="balanced"

def skill(id,target,effects,ap=0):
    return {"id":id,"name":id,"target":target,"category":"active","accuracy":1,"critical":False,"ap":ap,"cooldown":1,"effects":effects}

def test_priority_actual_actions_and_no_waste(store):
    db,a,_=store
    medic=fixture_char(db,a,11);other=fixture_char(db,a,12,"bodyguard")
    s=arena.build(db,a,arena.Start(mode="training",members=[medic.id,other.id],rank=2,level=5,size=2,control="auto",seed=123,difficulty="normal"))
    u=s["units"][0];ally=s["units"][1]
    s["order"]=[u["id"],ally["id"],"B0","B1"];s["turn"]=0
    # Controlled but real combat path: shape adversaries/abilities to make
    # the choice meaningful across support, damage, and healing priorities.
    for t in s["units"]:t["hp"]=t["max_hp"]=500;t["shield"]=0;t["effects"]=[]
    u["stats"].update(attack=200,accuracy=1,crit=0)
    for t in s["units"][2:]:t["stats"].update(defense=100,evasion=0)
    s["abilities"].update({
        "mend":skill("mend","ally",[{"op":"heal","power":.23}],2),
        "strike":skill("strike","enemy",[{"op":"damage","power":1.5,"type":"melee"}],2),
        "stun_group":skill("stun_group","all_enemies",[{"op":"status","status":"stunned","chance":1,"duration":2}],1),
        "random_group":skill("random_group","random_enemies",[{"op":"status","status":"stunned","chance":1,"duration":2}],1),
    })
    u["abilities"]=["mend","strike","stun_group","random_group"];u["ap"]=5
    ally["hp"]=100
    def choose(pref):
        snap=copy.deepcopy(s);snap["units"][0]["ai_priority"]=pref;combat.ai(snap)
        return next(x for x in snap["log"] if x["kind"]=="ability")
    heal=choose("healing");assert heal["ability"]=="mend" and heal["targets"]==["A1"]
    assert choose("damage")["ability"]=="strike"
    assert choose("control")["ability"] in ("stun_group","random_group")
    ally["hp"]=500
    assert choose("healing")["ability"]!="mend"
    # Silenced/AP-starved units cannot select custom unavailable actives.
    u["ap"]=0
    assert choose("healing")["ability"]=="basic"
    u["ap"]=5
    pool=ranked_actions(s,u,combat.available,combat.valid_targets,combat.estimate,combat.val,combat.mods,combat.has)
    assert len([x for x in pool if x[1]=="stun_group"])==1
    assert len([x for x in pool if x[1]=="random_group"])==1
