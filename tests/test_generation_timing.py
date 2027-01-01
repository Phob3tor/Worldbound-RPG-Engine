"""Comparable timing samples, persisted worker state, plans and owner isolation."""
import asyncio
import copy
import time
from sqlalchemy import create_engine,event,select
from sqlalchemy.orm import sessionmaker
import pytest

from ud import generation_timing as eta
from ud.db import Base,Account,Job,Entry,GenerationTiming,uid
from ud.generation_settings import default_generation_settings
from ud.content import module_scope

@pytest.fixture
def local(tmp_path,monkeypatch):
    eng=create_engine(f"sqlite:///{tmp_path/'timing.sqlite3'}")
    Base.metadata.create_all(eng)
    factory=sessionmaker(eng,expire_on_commit=False)
    event.listen(factory,"before_flush",eta._queue_metadata)
    monkeypatch.setattr(eta,"Session",factory)
    with factory() as db:
        with module_scope("underworld-dynasty"):
            settings={**default_generation_settings(),"comfy_mode":"mock"}
        a=Account(username="eta-a",display="A",password="test",settings=settings)
        b=Account(username="eta-b",display="B",password="test",settings=settings)
        db.add_all([a,b]);db.commit()
        yield factory,a.id,b.id,settings
    eng.dispose()

def add_sample(db,owner,category,phase,settings,seconds=5,units=1,status="complete"):
    with module_scope("underworld-dynasty"):key,_=eta.fingerprint(settings,category,phase)
    db.add(GenerationTiming(id=uid(),owner=owner,resource=uid(),batch=uid(),namespace="recruit",status=status,
                            data={"phases":{category:{"key":key,"status":status,"seconds":seconds,"outputs":units,"phase":phase}}}))

def enqueue(db,a,settings,count=1,**p):
    jobs=[Job(owner=a,id=uid(),payload={"settings":copy.deepcopy(settings),"generation":"full","base":{"assigned_name":{"first_name":"Example","last_name":"Person"}},"module_id":"underworld-dynasty",**p},result={}) for _ in range(count)]
    db.add_all(jobs);db.commit();return jobs

def test_fingerprint_robustness_and_unknown_then_measured_eta(local):
    factory,owner,other,settings=local
    with module_scope("underworld-dynasty"):
        key,units=eta.fingerprint(settings,"character_portrait","image")
        assert units==1
        for change in ({"comfy_mode":"live"},{"width":512},{"steps":10},{"model":"other.gguf"},
                       {"flux_config":{"parameters":{"batch_size":2}}},{"portrait_profile":"flux_fp8"},
                       {"flux_config":{"loras":[{"id":"style","model":"test.safetensors","model_strength":0.8}]}}):
            assert eta.fingerprint({**settings,**change},"character_portrait","image")[0]!=key
        assert eta.fingerprint(settings,"ability_icon","image")[0]!=key
        assert eta.fingerprint({**settings,"comfy_mode":"live","comfy_url":"http://192.168.10.3:8188"},"ability_icon","image")[0]!=eta.fingerprint({**settings,"comfy_mode":"live","comfy_url":"http://192.168.10.4:8188"},"ability_icon","image")[0]
    assert eta.robust_average([(5,1),(4,1)]) is None
    assert 4<eta.robust_average([(5,1),(4.5,1),(10000,1),(5,1)])<8
    with factory() as db:
        a=db.get(Account,owner)
        jobs=enqueue(db,owner,settings,4)
        assert len({j.payload[eta.META]["batch"] for j in jobs})==1
        for _ in range(3):
            add_sample(db,other,"character_portrait","image",settings)
            add_sample(db,owner,"character_portrait","image",{**settings,"width":512})
            add_sample(db,owner,"character_portrait","image",settings,status="failed")
            add_sample(db,owner,"biography","text",settings,seconds=2)
        db.commit()
        r=eta.timing("recruit",db,a)
        assert r["total"]==4 and r["remaining"]==4 and r["estimating"]
        assert r["estimated_remaining_seconds"] is None
        for _ in range(3):add_sample(db,owner,"character_portrait","image",settings)
        db.commit()
        r=eta.timing("recruit",db,a)
        assert r["estimated_remaining_seconds"]==28 and not r["estimating"]
        assert r["estimated_completion_at"]>=time.time()+26
        assert {x["category"]:x["estimated_remaining_seconds"] for x in r["categories"]}=={"character_portrait":20,"biography":8}
        # A completed member of the same request remains in the denominator.
        jobs[0].status="complete";jobs[0].result={"portrait":"image","identity":{"first_name":"A","last_name":"B"}};db.commit()
        r=eta.timing("recruit",db,a)
        assert r["total"]==4 and r["complete"]==1 and r["remaining"]==3 and r["percent"]==25
        assert r["estimated_remaining_seconds"]==21
        # Another owner's historical timings or queue detail never leak.
        enqueue(db,other,settings)
        r=eta.timing("recruit",db,a)
        assert r["contending_tasks"]==1 and r["shared_worker_busy"] and r["estimated_completion_at"] is None
        assert set(r["categories"][0])=={"category","total","running","queued","complete","failed","cancelled","paused","skipped","sample_count","remaining","percent","average_seconds","estimated_remaining_seconds"}

def test_run_checkpoint_resume_retry_and_actual_batch_output(local):
    factory,owner,other,settings=local
    s={**settings,"flux_config":{"parameters":{"batch_size":3}}}
    with factory() as db:
        j=enqueue(db,owner,s,generation="portrait",flux_test=True)[0]
        id=j.id;token=j.payload[eta.META]["id"];j.status="running";db.commit()
    desc=[{"filename":f"test{i}.png","type":"output","subfolder":""} for i in range(3)]
    outputs={"a":{"images":desc},"b":{"images":desc[:2]}} # same output previews
    async def interrupted(_):
        eta.begin_phase("image",s);eta.submitted()
        await asyncio.sleep(.02);eta.observed_output("remote-prompt",outputs)
        raise asyncio.CancelledError
    with pytest.raises(asyncio.CancelledError):asyncio.run(eta.execute(id,interrupted))
    with factory() as db:
        t=db.get(GenerationTiming,token)
        assert t.status=="interrupted" and t.data["phases"]["character_portrait"]["outputs"]==3
        seconds=t.data["active_seconds"]
        j=db.get(Job,id);j.status="queued";db.commit();assert j.payload[eta.META]["id"]==token
        j.status="running";db.commit()
    # Engine downtime must not be added to actual model runtime.
    time.sleep(.8)
    async def resumed(_):
        eta.begin_phase("image",s)
        await asyncio.sleep(.02)
        eta.observed_output("remote-prompt",outputs)
        with factory() as db:
            j=db.get(Job,id);j.status="complete";j.result={"images":["a","b","c"]};db.commit()
    asyncio.run(eta.execute(id,resumed))
    with factory() as db:
        t=db.get(GenerationTiming,token)
        st=t.data["phases"]["character_portrait"]
        assert st["status"]=="complete" and st["outputs"]==3 and st["attempts"]==1 and st["partial_observation"]
        assert eta._samples(db,owner)[0]=={}
        assert t.data["active_seconds"]>seconds
        assert t.data["active_seconds"]-seconds<.7
        assert eta.timing("lab",db,db.get(Account,owner))["produced_images"]==3
        # Phase metadata includes neither prompt text nor server URL.
        assert "remote-prompt" not in str(t.data) and "http://" not in str(t.data)

def test_master_undispatched_categories_and_pause_persistence(local):
    factory,owner,other,settings=local
    with factory() as db:
        a=db.get(Account,owner)
        plan=Entry(id=uid(),owner=owner,kind=eta.PLAN_KIND,name="background",
                   data={"status":"dispatching","total":4,"remaining":["class:brawler","class:medic","token:standard"],"settings":settings,"dispatched":1})
        db.add(plan);db.commit()
        asset=Entry(owner=owner,kind="mission_background",name="ability:example",data={"key":"ability:example","category":"ability","label":"Example icon","generation":{"status":"queued","batch_id":plan.id,"settings":settings}})
        db.add(asset);db.commit()
        r=eta.timing("master",db,a)
        assert (r["total"],r["remaining"],r["queued"])==(4,4,4)
        assert {c["category"]:c["total"] for c in r["categories"]}=={"class_icon":2,"token":1,"ability_icon":1}
        plan.data={**plan.data,"status":"paused"}
        asset.data={**asset.data,"generation":{**asset.data["generation"],"status":"paused"}}
        db.commit()
        assert plan.data[eta.META]["pause_started"] and asset.data["generation"][eta.META]["pause_started"]
        # Simulate the passage of time without needing to wait in the test.
        plan.data={**plan.data,eta.META:{**plan.data[eta.META],"pause_started":time.time()-7}}
        db.commit()
        r=eta.timing("master",db,a)
        assert r["paused"]==4 and r["paused_seconds"]>=7 and r["estimated_completion_at"] is None
        plan.data={**plan.data,"status":"dispatching"}
        asset.data={**asset.data,"generation":{**asset.data["generation"],"status":"queued"}}
        db.commit()
        assert "pause_started" not in plan.data[eta.META]
        assert eta.timing("master",db,a)["paused_seconds"]>=7
        plan.data={**plan.data,"status":"cancelled","remaining":[],"cancelled_remaining":3}
        asset.data={**asset.data,"generation":{**asset.data["generation"],"status":"cancelled"}}
        db.commit()
        r=eta.timing("master",db,a)
        assert r["cancelled"]==4 and r["remaining"]==0 and r["percent"]==100

def test_preflight_separates_resolution_and_asset_class(local):
    factory,owner,other,settings=local
    with factory() as db,module_scope("underworld-dynasty"):
        a=db.get(Account,owner)
        from ud.mission_backgrounds import _settings
        matching=_settings(a,512,128,"class_icon")
        for _ in range(3):add_sample(db,owner,"class_icon","image",matching,seconds=3)
        db.commit()
        targets=[{"key":"class:brawler","category":"class"}]*2
        assert eta.preflight(db,a,"background",targets,512,128)==(6,3)
        assert eta.preflight(db,a,"background",targets,512,256)==(None,0)
        targets.append({"category":"ability","key":"ability:example"})
        assert eta.preflight(db,a,"background",targets,512,128)==(None,0)
