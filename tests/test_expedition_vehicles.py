"""Optional vehicle configuration, separate crew/equipment progression and timers."""
from copy import deepcopy
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
import pytest
from ud.content import read,module_scope
from ud.db import Account,Base,Character,Entry,Job,Battle,Media
from ud.rpg import foundation,finalize,local_bio
from ud.generation_settings import default_generation_settings
from ud.progression import starter_tokens
from ud import expedition_vehicles as v,expeditions as ex
from ud.gear import _change_materials

CFG={
 "enabled":True,"name":"Ships","singular":"Ship","starter_type":"sloop","max_level":10,"max_owned":3,
 "stats_labels":{"durability":"Hull","speed":"Speed","crew":"Crew"},
 "types":[{"id":"sloop","name":"Sloop","description":"Quick small vessel","portrait_prompt":"Small sloop with full sails","quality":1,"min_level":1,"cost":{"promotion":10,"materials":{"components":1}},
           "stats":{"durability":30,"speed":65,"maneuver":60,"cargo":30,"crew":3,"armament":20}},
          {"id":"brig","name":"Brig","description":"Larger ship","portrait_prompt":"Broad brig with two masts","quality":2,"min_level":2,"cost":{"promotion":40,"materials":{"components":2}},
           "stats":{"durability":50,"speed":50,"maneuver":45,"cargo":60,"crew":5,"armament":50}}],
 "slots":[{"id":"sails","name":"Sails"},{"id":"rudd","name":"Rudder"}],
 "equipment":[{"id":"silk-sails","name":"Silk sails","description":"Lightweight sailcloth.","slot":"sails","cost":{"promotion":5,"materials":{"components":1}},"bonuses":{"speed":10}},
              {"id":"sturdy-sails","name":"Sturdy sails","description":"Reinforced sailcloth.","slot":"sails","cost":{"promotion":6,"materials":{"components":1}},"bonuses":{"durability":15}},
              {"id":"silver-rudd","name":"Silver rudder","description":"Balanced rudder.","slot":"rudd","cost":{"promotion":4,"materials":{}},"bonuses":{"maneuver":7}}],
 "roles":[{"id":"captain","name":"Captain","attributes":["charisma"],"benefit":"success","weight":.1},
          {"id":"navigator","name":"Navigator","attributes":["intelligence","perception"],"benefit":"duration","weight":.12},
          {"id":"quartermaster","name":"Quartermaster","attributes":["intelligence"],"benefit":"reward","weight":.15}],
 "events":[{"id":"calm-seas","name":"Calm seas","description":"A calm sea.","kind":"bonus","reward_bonus":.1,"material_bonus":.1,"success_bonus":0,"weight":1}]
}
def world():
    w=deepcopy(read("world_rules"));w["expedition_vehicles"]=deepcopy(CFG)
    r=deepcopy(w["expeditions"][0])
    r.update(id="vehicle-test",name="A Sea Journey",rank=1,level=1,size=2,seconds=900,
             reward={"promotion":20,"training":10,"materials":{"components":5,"alloy":1,"cores":0},"tokens":{"standard":1}},
             vehicle={"required_roles":["captain","navigator"],"min_vehicle_level":1,"min_quality":1,"success_chance":1.0,"xp":260,"member_xp":50,"events":["calm-seas"]})
    w["expeditions"].append(r)
    return w

@pytest.fixture
def store(tmp_path):
    e=create_engine(f"sqlite:///{tmp_path/'vehicle.sqlite'}",connect_args={"check_same_thread":False});Base.metadata.create_all(e)
    S=sessionmaker(e,expire_on_commit=False)
    w=world()
    with module_scope("underworld-dynasty",{"world_rules":w}),S() as db:
        a=Account(username="ship-test",display="Ship test",password="x",settings={**default_generation_settings(),"comfy_mode":"mock"},game_mode="progression",recruit_tokens=starter_tokens(),points=1000)
        b=Account(username="other-ship-test",display="Other",password="x",settings={})
        db.add_all([a,b]);db.flush();ids=[]
        _change_materials(db,a,{"components":100})
        for i in range(5):
            f=foundation(i+200,"mythic");state=finalize(f,local_bio(f))
            c=Character(owner=a.id,name=f"Crew {i}",rank=state["rank"],level=state["level"],archetype=state["archetype"],state=state);db.add(c);db.flush();ids.append(c.id)
        db.commit()
        yield S,a.id,b.id,ids,w
    e.dispose()

def test_optional_config_validation():
    with module_scope("underworld-dynasty"):
        data={k:read(k,{}) for k in ("world_rules","classes","gear_rules","character_rules")}
        assert not v.configuration()
        v.validate(data)
        data["world_rules"]=world();v.validate(data)
        invalid=deepcopy(data);invalid["world_rules"]["expedition_vehicles"]["roles"][0]["attributes"]=["missing"]
        with pytest.raises(ValueError):v.validate(invalid)
        invalid=deepcopy(data);invalid["world_rules"]["expeditions"][-1]["vehicle"]["required_roles"]=["missing"]
        with pytest.raises(ValueError):v.validate(invalid)
        invalid=deepcopy(data);invalid["world_rules"]["expedition_vehicles"]["equipment"][0]["slot"]="missing"
        with pytest.raises(ValueError):v.validate(invalid)

def test_vehicle_crew_parts_progression_timers_and_portable(store,monkeypatch):
    S,aid,other,ids,w=store;clock=[1000000.]
    monkeypatch.setattr(ex,"now",lambda:clock[0])
    with S() as db:
        a=db.get(Account,aid);other_a=db.get(Account,other)
        vessel=v.create(v.Create(name="Seafarer"),db,a);sid=vessel["id"];assert a.points==1000
        second=v.create(v.Create(name="Corsair"),db,a);assert a.points==990
        with pytest.raises(HTTPException):v.refit(sid,v.Refit(type="brig"),db,a)
        v.assign(sid,v.Crew(role="captain",character=ids[0]),db,a)
        with pytest.raises(HTTPException):v.assign(second["id"],v.Crew(role="captain",character=ids[0]),db,a)
        with pytest.raises(HTTPException):v.assign(sid,v.Crew(role="navigator",character=ids[1]),db,other_a)
        with pytest.raises(HTTPException):ex.start(ex.Start(route="vehicle-test",vehicle_id=sid),db,a)
        with pytest.raises(HTTPException):ex.start(ex.Start(route="vehicle-test",members=ids[:2]),db,a)
        v.assign(sid,v.Crew(role="navigator",character=ids[1]),db,a)
        v.assign(sid,v.Crew(role="quartermaster",character=ids[2]),db,a)
        with pytest.raises(HTTPException):v.equip(sid,v.Part(slot="rudd",part="silk-sails"),db,a)
        v.equip(sid,v.Part(slot="sails",part="silk-sails"),db,a)
        v.upgrade_part(sid,"silk-sails",db,a)
        v.equip(sid,v.Part(slot="sails",part="sturdy-sails"),db,a)
        a_before=a.points
        m=v.equip(sid,v.Part(slot="sails",part="silk-sails"),db,a)
        assert a.points==a_before and m["parts"]["silk-sails"]==2
        assert m["stats"]["speed"]>65 and m["role_bonuses"]["duration"]>0
        # A ship assigned in port does not reserve recruits until departure.
        dummy=Battle(owner=aid,mode="arena",status="active",state={"units":[{"character":ids[1]}]});db.add(dummy);db.commit()
        with pytest.raises(HTTPException):ex.start(ex.Start(route="vehicle-test",vehicle_id=sid),db,a)
        dummy.status="cancelled";db.commit()
        pv=v.preview(sid,"vehicle-test","balanced",db,a)
        assert pv["duration_seconds"]<900 and pv["reward"]["promotion"]>=20 and "seed" not in pv["snapshot"]
        journey=ex.start(ex.Start(route="vehicle-test",vehicle_id=sid),db,a)
        assert set(journey["members"])==set(ids[:3]) and journey["remaining"]==pv["duration_seconds"]
        assert "seed" not in journey["vehicle_snapshot"] and ex.expedition_busy(db,a)==set(ids[:3])
        for fn in (lambda:v.refit(sid,v.Refit(type="brig"),db,a),lambda:v.assign(sid,v.Crew(role="captain",character=None),db,a),
                   lambda:v.equip(sid,v.Part(slot="sails",part=None),db,a),lambda:ex.start(ex.Start(route="vehicle-test",vehicle_id=sid),db,a),
                   lambda:ex.start(ex.Start(route="courier",members=[ids[0]]),db,a),lambda:ex.claim(journey["id"],db,a)):
            with pytest.raises(HTTPException):fn()
        raw=db.get(Entry,journey["id"]).data
        cleaned=ex.portable_data(raw,set(ids))
        assert cleaned["vehicle_id"]==sid and cleaned["members"]==journey["members"]
        invalid=deepcopy(raw);invalid["vehicle_snapshot"]["reward_factor"]=99
        with pytest.raises(ValueError):ex.portable_data(invalid,set(ids))
        invalid=deepcopy(raw);invalid["ends"]-=10
        with pytest.raises(ValueError):ex.portable_data(invalid,set(ids))
        clock[0]+=pv["duration_seconds"]
        result=ex.claim(journey["id"],db,a)
        assert result["status"]=="claimed" and result["vehicle_outcome"]["success"] and result["vehicle_outcome"]["vehicle_xp"]==260
        assert set(result["vehicle_outcome"]["crew_xp"])==set(ids[:3]) and not ex.expedition_busy(db,a)
        assert ex.portable_data(db.get(Entry,journey["id"]).data,set(ids))["vehicle_outcome"]["success"]
        with pytest.raises(HTTPException):ex.claim(journey["id"],db,a)
        upgraded=v.refit(sid,v.Refit(type="brig"),db,a)
        assert upgraded["quality"]==2 and upgraded["level"]>=2 and upgraded["parts"]["silk-sails"]==2 and upgraded["equipment"]["sails"]=="silk-sails"
        assert not list(db.scalars(select(Entry).where(Entry.kind=="gear"))) # no mixed inventory
        data=db.get(Entry,sid).data
        clean=v.portable_vehicle(data,set(ids),set());assert clean["type"]=="brig" and clean["crew"]["captain"]==ids[0]
        invalid=deepcopy(data);invalid["equipment"]["rudd"]="silk-sails"
        with pytest.raises(ValueError):v.portable_vehicle(invalid,set(ids),set())

def test_legacy_optout_and_vehicle_art_snapshot(store):
    S,aid,other,ids,w=store
    with S() as db:
        a=db.get(Account,aid);b=db.get(Account,other)
        vessel=v.create(v.Create(name="Art test"),db,a)
        sid=vessel["id"]
        v.queue_art(sid,v.ArtRequest(prompt="Warm sunset",seed=123),db,a)
        j=v.latest_art(db,a.id,sid)
        assert j.payload["vehicle_art"] and j.payload["vehicle_id"]==sid and j.payload["settings"]["_category"]=="vehicle_portrait"
        assert j.payload["settings"]["seed"]==123 and j.payload["queue_hidden"] and "Warm sunset" in j.payload["prompt"]
        with pytest.raises(HTTPException):v.queue_art(sid,v.ArtRequest(),db,b)
        m=Media(owner=a.id,filename="ship.jpg",width=128,height=128);db.add(m);db.commit()
        v.upload_art(sid,v.UploadArt(media_id=m.id),db,a)
        assert v.catalog(db,a)["vehicles"][0]["image"]==m.id
        assert v.portable_vehicle(db.get(Entry,sid).data,set(ids),{m.id})["image"]==m.id
        assert v.cancel_art(sid,db,a)["image"]==m.id
        with module_scope("underworld-dynasty"):
            assert v.catalog(db,a)=={"enabled":False,"vehicles":[]}
            with pytest.raises(HTTPException):v.create(v.Create(name="No ship"),db,a)
