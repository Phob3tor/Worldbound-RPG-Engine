"""Actual mock text/image generation for all twelve Frontier species."""
import os,time,httpx
from PIL import Image
from io import BytesIO
url=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=url+"/api/",timeout=180,trust_env=False)
def req(method,path,**kwargs):
 r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:1000]);return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,json=body).json()
def wait(fn,predicate,timeout=420):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  result=fn()
  if predicate(result):return result
  time.sleep(.6)
 raise AssertionError(str(result)[:1000])
a=post("auth/register",{"username":"frontier-visuals-"+str(time.time_ns()),"password":"integration-password","module_id":"dead-mans-frontier","game_mode":"sandbox"})
c.headers["X-UD-Profile"]=a["id"]
req("PATCH","settings",json={"comfy_mode":"mock","bio_language":"en"})
if not os.environ.get("FRONTIER_ASSETS_ONLY"):
 data=get("content");assert len(data["species"])==12
 jobs={}
 for i,(gid,p) in enumerate(data["species"].items()):
  sub=p["subtypes"][0];cl=data["compatibility_matrix"][gid]["subtypes"][sub["id"]][0]
  opts={"faction_id":gid,"subtype":sub["id"],"form":sub["forms"][0]["value"],"archetype":cl,"gender":"male","rank":3}
  id=post("jobs",{"count":1,"token":"custom","seed":810+i,"overrides":opts})["ids"][0];jobs[id]=(gid,sub)
 def rows():return {j["id"]:j for j in get("jobs")["jobs"] if j["id"] in jobs}
 done=wait(rows,lambda r:len(r)==len(jobs) and all(j["status"] in ("complete","failed") for j in r.values()))
 assert all(j["status"]=="complete" for j in done.values()),{k:j.get("error") for k,j in done.items() if j["status"]!="complete"}
 for id,j in done.items():
  gid,sub=jobs[id];state=get("characters/"+j["result"]["character"])["state"]
  assert state["subtype"]==sub["id"] and state["identity"]["first_name"] and state["identity"]["last_name"]
  assert "Hollow Territories" in state["identity"]["biography"]
  meta=j["result"]["metadata"]["portrait"];prompt=meta.get("prompt") or meta["parameters"]["prompt"]
  assert sub["name"] in prompt and sub["visual"]["anatomy"] in prompt and "Hollow Territories" in prompt
  assert "Vesperbridge" not in prompt
  with Image.open(BytesIO(req("GET","media/"+j["result"]["portrait"]).content)) as im:assert im.format=="JPEG" and im.size==(256,256)
  if gid=="specters":
   assert "translucent" in prompt and "Fictional male appearing" in prompt
   diag=post("flux/preview",{"character_id":j["result"]["character"],"category":"character_portrait","artstyle":"dark-western-comic","seed":88})
   assert "translucent" in diag["prompt"] and "comic" in diag["prompt"].lower()
 print("PASS all 12 Frontier species actual mock image and text phases, exact subtype prompts, visual gender presentation and JPEG",flush=True)
keys=["pact:pale_watcher","relic:mourning_lantern","generic:mercys_end_dusk","generic:mercys_end_black_sundown","generic:wanted_poster"]
post("mission-backgrounds/queue?compact=true",{"keys":keys,"width":512,"icon_size":128})
def asset_rows():return {k:id for k,id in get("mission-backgrounds/map")["assets"].items() if k in keys}
got=wait(asset_rows,lambda xs:len(xs)==len(keys))
assert all(id.startswith("wb-") for id in got.values()),got
print("PASS actual shared pact/relic, dusk/Black Sundown and wanted-notice generation",flush=True)
