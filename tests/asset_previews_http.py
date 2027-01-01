"""Black-box preview gallery + independent mock ComfyUI; isolated test world only."""
import os,time
from contextlib import contextmanager
import httpx
BASE=os.environ["UD_TEST_URL"]

@contextmanager
def client(label):
    c=httpx.Client(base_url=BASE+"/api/",timeout=90,trust_env=False)
    a=c.post("auth/register",json={"username":label+str(time.time_ns()),"password":"integration-password","module_id":"underworld-dynasty","game_mode":"sandbox"}).raise_for_status().json();c.headers["X-UD-Profile"]=a["id"]
    c.patch("settings",json={"comfy_mode":"mock"}).raise_for_status()
    try:yield c
    finally:c.close()

def get(c,path,params=None):return c.get(path,params=params).raise_for_status().json()
def post(c,path,body):return c.post(path,json=body).raise_for_status().json()
def wait(fn,predicate,timeout=100):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        data=fn()
        if predicate(data):return data
        time.sleep(.35)
    raise AssertionError(str(data)[:2600])

with client("preview-owner-") as a,client("preview-other-") as b:
    request={"counts":{"character_per_species":0,"enemy":1,"boss":0,"background":0,"equipment":1,"ability":0,"token":2,"faction":0},"background_width":768,"icon_size":256,"seed":123}
    gallery=post(a,"asset-previews/start",request);assert gallery["plan"]["counts"]["total"]==4
    assert a.post("asset-previews/confirm",json={"confirm":False}).status_code==422
    assert a.post("asset-previews/confirm",json={"confirm":True}).status_code==409
    assert get(a,"generation/timing",{"namespace":"preview"})["total"]==4
    assert get(b,"asset-previews")["plan"] is None
    gallery=wait(lambda:get(a,"asset-previews"),lambda g:g["plan"]["status"]=="review")
    assert gallery["plan"]["counts"]["complete"]==4
    t1,t2=[x for x in gallery["items"] if x["kind"]=="token"]
    gear=next(x for x in gallery["items"] if x["kind"]=="equipment")
    assert "medium-gray" in gear["prompt"] and gear["reusable"] is False
    assert b.get("media/"+t1["image"]).status_code==404
    original=a.get("media/"+t1["image"]).raise_for_status().content
    assert b.post("asset-previews/"+t1["id"]+"/decision",json={"decision":"accepted"}).status_code==404
    assert not get(a,"mission-backgrounds/map")["assets"]
    eta=get(a,"generation/timing",{"namespace":"preview"});assert eta["total"]==4 and eta["complete"]==4 and eta["produced_images"]==4,eta
    post(a,"asset-previews/"+t1["id"]+"/decision",{"decision":"accepted"})
    post(a,"asset-previews/"+gear["id"]+"/decision",{"decision":"accepted"})
    post(a,"asset-previews/"+t2["id"]+"/regenerate",{"seed_mode":"original","style_id":"anime"})
    g=wait(lambda:get(a,"asset-previews"),lambda g:g["plan"]["status"]=="review")
    variant=next(x for x in g["items"] if x["id"]==t2["id"])
    assert variant["image"]!=t2["image"] and variant["seed"]==t2["seed"] and variant["style_id"]=="anime"
    post(a,"asset-previews/"+t2["id"]+"/decision",{"decision":"accepted"})
    assert not get(a,"mission-backgrounds/map")["assets"]
    result=post(a,"asset-previews/confirm",{"confirm":True,"include_backgrounds":True,"include_enemies":False})
    assert result["reused"]==1 and result["skipped"]==2 and result["planned"]["background"]>0,result["reasons"]
    shared=next(x["image"] for x in result["reasons"] if x["status"]=="reused")
    assert a.get("media/"+shared).raise_for_status().content==original
    assert b.get("media/"+shared).raise_for_status().content==original
    assert b.get("media/"+t1["image"]).status_code==404
    assert get(a,"characters")["total"]==0
    assert post(a,"asset-previews/confirm",{"confirm":True,"include_enemies":False})["plans"]==result["plans"]
    a.post("art-direction/queue-control",json={"namespace":"background","action":"pause"})
    print("PASS preview-only isolation, measured queue, fixed seed style variant, exact approved shared bytes, mismatched/synthetic skips, explicit missing-only full generation",flush=True)
