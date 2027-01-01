"""Actual mock API for all sixteen animal groups and shared visual asset paths."""
import os,time,httpx
from PIL import Image
from io import BytesIO
URL=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=URL+"/api/",timeout=180,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:1200]);return r
def get(path,params=None):return req("GET",path,params=params).json()
def post(path,body):return req("POST",path,json=body).json()
def wait(fn,predicate,timeout=300):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        x=fn()
        if predicate(x):return x
        time.sleep(.5)
    raise AssertionError(str(x)[:2000])
a=post("auth/register",{"username":"wild-visuals-http-"+str(time.time_ns()),"password":"integration-password","module_id":"wild-dominion","game_mode":"sandbox"})
c.headers["X-UD-Profile"]=a["id"]
req("PATCH","settings",json={"comfy_mode":"mock","bio_language":"en"})
data=get("content");assert len(data["species"])==16
jobs={}
for i,(gid,p) in enumerate(data["species"].items()):
    sub=next(s for s in p["subtypes"] if s["name"]=="Beagle") if gid=="canids" else p["subtypes"][0]
    cls=data["compatibility_matrix"][gid]["subtypes"][sub["id"]][0]
    opts={"faction_id":gid,"subtype":sub["id"],"form":sub["forms"][0]["value"],"archetype":cls,"gender":"female","rank":3}
    id=post("jobs",{"count":1,"token":"custom","seed":810+i,"overrides":opts})["ids"][0]
    jobs[id]=sub
def job_rows():return {j["id"]:j for j in get("jobs")["jobs"] if j["id"] in jobs}
rows=wait(job_rows,lambda r:len(r)==len(jobs) and all(j["status"] in ("complete","failed") for j in r.values()),timeout=600)
assert all(j["status"]=="complete" for j in rows.values()),{k:j.get("error") for k,j in rows.items() if j["status"]!="complete"}
beagle=None
for id,j in rows.items():
    expected=jobs[id];state=get("characters/"+j["result"]["character"])["state"]
    assert state["taxon_id"]==expected["taxon_id"] and state["subtype"]==expected["id"]
    assert state["identity"]["first_name"] and state["identity"]["last_name"]==""
    assert expected["name"] in state["identity"]["description"]
    meta=j["result"]["metadata"]["portrait"];prompt=meta.get("prompt") or meta["parameters"]["prompt"]
    assert expected["name"] in prompt and expected["scientific_name"] in prompt and "NATURAL ANIMAL STUDY." in prompt
    with Image.open(BytesIO(req("GET","media/"+j["result"]["portrait"]).content)) as im:assert im.format=="JPEG" and im.size==(256,256)
    if expected["name"]=="Beagle":beagle=j["result"]["character"]
print("PASS actual mock portrait and biography jobs across all 16 groups; exact variants, mononyms, JPEG, biology-only facts",flush=True)
diag=post("flux/preview",{"character_id":beagle,"category":"character_portrait","artstyle":"anime","seed":88})
assert "Beagle" in diag["prompt"] and "anime" in diag["prompt"].lower() and "long floppy ears" in diag["prompt"]
assert diag["subject"]["variant"]=="Beagle" and diag["seed"]==88
enemies=get("enemy-portraits")["items"]
pool=next(x for x in enemies if x["kind"]=="pool" and x["label"].startswith("Beagle"))
boss=next(x for x in enemies if x["kind"]=="boss")
assert pool["key"].startswith("pool:animal:")
for row,category in ((pool,"reusable_opponent"),(boss,"boss_portrait")):
    p=post("flux/preview",{"enemy_key":row["key"],"category":category,"seed":123})
    assert "NATURAL ANIMAL STUDY." in p["prompt"] and p["subject"]["variant"]
plan=post("enemy-portraits/regenerate-plan",{"keys":[pool["key"],boss["key"]],"regenerate":True,"seed_mode":"original"})
assert plan["added"]==2
wait(lambda:get("art-direction/regenerate-all")["plans"]["enemy"],lambda x:x["status"]=="complete",timeout=300)
actual={x["key"]:x for x in get("enemy-portraits")["items"]}
assert all(actual[k]["image"].startswith("wb-") for k in (pool["key"],boss["key"]))
assert "Beagle" in actual[pool["key"]]["prompt"]
assets=get("mission-backgrounds")["items"]
selected=[next(x for x in assets if x["category"]==category) for category in ("habitat","module-logo","adaptation","token","ability","status","class","faction")]
keys=[x["key"] for x in selected]
q=post("mission-backgrounds/queue",{"keys":keys,"width":512,"icon_size":128})
def asset_rows():return {x["key"]:x for x in get("mission-backgrounds")["items"] if x["key"] in keys}
got=wait(asset_rows,lambda xs:len(xs)==len(keys) and all(x["status"] in ("complete","failed") for x in xs.values()),timeout=300)
assert all(x["image"].startswith("wb-") for x in got.values()),got
assert "symbolic" in next(v for k,v in got.items() if k.startswith("adaptation:"))["prompt"].lower()
print("PASS shared breed-specific opponent and actual boss generation, habitat/logo/adaptation/token/ability/status/class/group assets",flush=True)
