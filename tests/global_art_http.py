"""Actual installation-only shared artwork API, independent of game profiles."""
import httpx,os,time
from io import BytesIO
from PIL import Image
url=os.environ["UD_TEST_URL"]
secret=os.environ["WB_ART_OPERATOR_KEY"]
c=httpx.Client(base_url=url+"/api/",timeout=180,trust_env=False)
h={"X-WB-Art-Operator":"1"}
def req(method,path,body=None,expected=200,headers=None):
 r=c.request(method,path,json=body,headers=headers or h);assert r.status_code==expected,(path,r.status_code,r.text[:1000]);return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,body).json()
def wait(pred,timeout=420):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  p=get("global-art/queue")["plan"]
  if pred(p):return p
  time.sleep(.5)
 raise AssertionError(str(p)[:1500])
assert get("auth/status")["first"]
mods=[m["id"] for m in get("modules")["modules"] if m["valid"]]
assert len(mods)>=11
assert not get("global-art/status")["authorized"]
req("GET","global-art/settings",expected=401)
req("POST","global-art/unlock",{"key":"wrong"},expected=401)
req("POST","global-art/unlock",{"key":secret},expected=403,headers={"X-WB-Art-Operator":"0"})
post("global-art/unlock",{"key":secret})
assert get("global-art/status")["authorized"]
req("PATCH","global-art/settings",{"connection":"http://example.invalid"},expected=422)
settings=req("PATCH","global-art/settings",{"connection":"mock","background_width":512,"icon_size":128}).json()
assert settings["settings"]["connection"]=="mock"
assert post("global-art/connect",{})["ok"]
plan=post("global-art/queue",{"module_ids":mods,"categories":["preview"]})["plan"]
assert plan["total"]==len(mods)
if plan["status"] in ("queued","running"):
 p=post("global-art/queue/control",{"action":"pause"})["plan"];assert p["status"]=="paused"
 post("global-art/queue/control",{"action":"resume"})
p=wait(lambda x:x["status"]=="complete")
assert p["completed"]==len(mods) and not p["failed"],p
public=get("global-art/status")["previews"];assert set(public)==set(mods)
for mid,asset in public.items():
 r=c.get(url+asset);assert r.is_success
 im=Image.open(BytesIO(r.content));assert im.format=="JPEG" and im.size==(512,288)
assert get("auth/status")["first"]
print("PASS global operator authentication, independent settings, queue and public previews",len(mods),flush=True)
plan=post("global-art/queue",{"module_ids":mods,"categories":["preview"]})["plan"];assert plan["total"]==0 and get("global-art/status")["previews"]==public
mid=mods[0]
req("POST","global-art/queue",{"module_ids":[mid],"categories":["preview"],"replace_existing":True},expected=422)
post("global-art/queue",{"module_ids":[mid],"categories":["preview"],"replace_existing":True,"confirm_replace":True})
p=wait(lambda x:x["status"]=="complete");assert p["completed"]==1 and p["failed"]==0
new=get("global-art/status")["previews"];assert new[mid]!=public[mid] and all(new[k]==public[k] for k in mods if k!=mid)
inventory=get("global-art/inventory?module_id="+mid);cover=next(x for x in inventory["items"] if x["category"]=="preview")
assert cover["ready"] and c.get(url+cover["image"]).is_success
post("global-art/logout",{})
req("GET","global-art/settings",expected=401)
assert c.get(url+cover["image"]).status_code==401 and c.get(url+new[mid]).is_success
print("PASS missing-only preservation, explicit safe replacement and operator-only non-cover media",flush=True)
a=req("POST","auth/register",{"username":"global-test-"+str(time.time_ns()),"password":"integration-password","module_id":mid,"game_mode":"sandbox"}).json()
c.headers["X-UD-Profile"]=a["id"]
assert a["settings"]["comfy_mode"]!="mock" and a["settings"]["width"]==256
assets=get("mission-backgrounds")["items"]
cover=next(x for x in assets if x["key"]=="module-cover:cover")
assert cover["image"].startswith("wb-"),cover
assert c.get(url+"/api/media/"+cover["image"]).is_success
print("PASS previously profile-free canonical generated cover is visible in new unconfigured profile; private settings unchanged",flush=True)
