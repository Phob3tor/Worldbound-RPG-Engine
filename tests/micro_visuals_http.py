"""Actual mock API for all sixteen microform groups and shared visual asset paths."""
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
a=post("auth/register",{"username":"micro-visuals-http-"+str(time.time_ns()),"password":"integration-password","module_id":"microcosmos","game_mode":"sandbox"})
c.headers["X-UD-Profile"]=a["id"]
req("PATCH","settings",json={"comfy_mode":"mock","bio_language":"en"})
data=get("content");assert len(data["species"])==16
jobs={}
for i,(gid,p) in enumerate(data["species"].items()):
    sub=p["subtypes"][0]
    cls=data["compatibility_matrix"][gid]["subtypes"][sub["id"]][0]
    opts={"faction_id":gid,"subtype":sub["id"],"form":sub["forms"][0]["value"],"archetype":cls,"gender":"nonbinary","rank":3}
    id=post("jobs",{"count":1,"token":"custom","seed":810+i,"overrides":opts})["ids"][0]
    jobs[id]=sub
def job_rows():return {j["id"]:j for j in get("jobs")["jobs"] if j["id"] in jobs}
rows=wait(job_rows,lambda r:len(r)==len(jobs) and all(j["status"] in ("complete","failed") for j in r.values()),timeout=600)
assert all(j["status"]=="complete" for j in rows.values()),{k:j.get("error") for k,j in rows.items() if j["status"]!="complete"}
specimen=None
for id,j in rows.items():
    expected=jobs[id];state=get("characters/"+j["result"]["character"])["state"]
    assert state["taxon_id"]==expected["taxon_id"] and state["subtype"]==expected["id"]
    assert state["identity"]["first_name"] and state["identity"]["last_name"]==""
    assert expected["name"] in state["identity"]["description"]
    meta=j["result"]["metadata"]["portrait"];prompt=meta.get("prompt") or meta["parameters"]["prompt"]
    assert expected["name"] in prompt and "FICTIONAL MICROFORM STUDY." in prompt
    with Image.open(BytesIO(req("GET","media/"+j["result"]["portrait"]).content)) as im:assert im.format=="JPEG" and im.size==(256,256)
    if specimen is None:specimen=j["result"]["character"];variant=expected["name"]
print("PASS actual mock portrait and biography jobs across all 16 groups; exact variants, mononyms, JPEG, fictional morphology facts",flush=True)
diag=post("flux/preview",{"character_id":specimen,"category":"character_portrait","artstyle":"anime","seed":88})
assert variant in diag["prompt"] and "anime" in diag["prompt"].lower()
assert diag["subject"]["variant"]==variant and diag["seed"]==88
enemies=get("enemy-portraits")["items"]
pool=next(x for x in enemies if x["kind"]=="pool" and x["label"].startswith(variant))
boss=next(x for x in enemies if x["kind"]=="boss")
assert pool["key"].startswith("pool:microform:")
for row,category in ((pool,"reusable_opponent"),(boss,"boss_portrait")):
    p=post("flux/preview",{"enemy_key":row["key"],"category":category,"seed":123})
    assert "FICTIONAL MICROFORM STUDY." in p["prompt"] and p["subject"]["variant"]
plan=post("enemy-portraits/regenerate-plan",{"keys":[pool["key"],boss["key"]],"regenerate":True,"seed_mode":"original"})
assert plan["added"]==2
wait(lambda:get("art-direction/regenerate-all")["plans"]["enemy"],lambda x:x["status"]=="complete",timeout=300)
actual={x["key"]:x for x in get("enemy-portraits")["items"]}
assert all(actual[k]["image"].startswith("wb-") for k in (pool["key"],boss["key"]))
assert variant in actual[pool["key"]]["prompt"]
gallery=get("asset-previews")
assert gallery["limits"]["mutation_count"]>=28 and gallery["limits"]["colony_count"]==6
counts={k:0 for k in gallery["defaults"]};counts.update(mutation=1,colony=1)
trial=post("asset-previews/start",{"counts":counts,"icon_size":128,"seed":44})
preview=wait(lambda:get("asset-previews"),lambda x:x["plan"] and x["plan"]["status"] not in ("dispatching","running","paused"),timeout=300)
assert {item["kind"] for item in preview["items"]}=={"mutation","colony"}
assert all(item["status"]=="complete" and item["image"] and not item["image"].startswith("wb-") for item in preview["items"])
print("PASS optional mutation/colony preview gallery renders private trial assets only",flush=True)
assets=get("mission-backgrounds")["items"]
selected=[next(x for x in assets if x["category"]==category) for category in ("habitat","module-logo","adaptation","token","ability","status","class","faction","mutation","colony","resource")]
keys=[x["key"] for x in selected]
q=post("mission-backgrounds/queue",{"keys":keys,"width":512,"icon_size":128})
def asset_rows():return {x["key"]:x for x in get("mission-backgrounds")["items"] if x["key"] in keys}
got=wait(asset_rows,lambda xs:len(xs)==len(keys) and all(x["status"] in ("complete","failed") for x in xs.values()),timeout=300)
assert all(x["image"].startswith("wb-") for x in got.values()),got
assert "symbolic" in next(v for k,v in got.items() if k.startswith("adaptation:"))["prompt"].lower()
print("PASS shared morphology-specific opponent and actual boss generation, habitat/logo/adaptation/token/ability/status/class/group/mutation/colony/resource assets",flush=True)
