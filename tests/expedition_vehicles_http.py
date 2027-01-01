"""Portable expedition vehicles through public HTTP with actual separate Comfy mock."""
import io,json,os,sqlite3,time
from pathlib import Path
import httpx
from PIL import Image

BASE=os.environ["UD_TEST_URL"]
MODULE=os.getenv("WB_TEST_MODULE","tides-of-fortune")

def req(c,method,path,body=None):
    r=c.request(method,"/api/"+path,json=body)
    assert r.is_success,(method,path,r.status_code,r.text[:2500])
    return r.json()
def get(c,path):return req(c,"GET",path)
def post(c,path,body=None):return req(c,"POST",path,body)
def register(name,module=MODULE,mode="progression"):
    c=httpx.Client(base_url=BASE,timeout=90,trust_env=False)
    m=post(c,"auth/register",{"username":name,"password":"vehicle-http-password","module_id":module,"game_mode":mode})
    c.headers["X-UD-Profile"]=m["id"]
    req(c,"PATCH","settings",{"comfy_mode":"mock"})
    return c,m["id"]
def wait(fn,condition,timeout=180):
    stop=time.monotonic()+timeout
    while time.monotonic()<stop:
        obj=fn()
        if condition(obj):return obj
        time.sleep(.5)
    raise AssertionError(str(obj)[:10000])
def vehicle(c,id):
    return next(v for v in get(c,"expedition-vehicles")["vehicles"] if v["id"]==id)

src,owner=register("vehicle-http-source")
dst,other=register("vehicle-http-target")
old,_=register("vehicle-http-legacy","underworld-dynasty","sandbox")
assert get(old,"expedition-vehicles")=={"enabled":False,"vehicles":[]}
assert not get(old,"expeditions")["vehicles_enabled"]
assert "vehicle_portrait" not in get(old,"art-direction")["categories"]
cfg=get(src,"expedition-vehicles")["config"];assert "vehicle_portrait" in get(src,"art-direction")["categories"]
if MODULE=="tides-of-fortune":assert len(cfg["types"])==8 and len(cfg["roles"])==9 and len(cfg["slots"])==9
route=next(r for r in get(src,"expeditions")["routes"] if r.get("vehicle") and r["level"]==1 and r["rank"]==1 and r["size"]==1)
role=route["vehicle"]["required_roles"][0]
id=post(src,"jobs",{"count":1,"token":"standard"})["ids"][0]
j=wait(lambda:next(x for x in get(src,"jobs")["jobs"] if x["id"]==id),lambda x:x["status"] in ("failed","complete"))
assert j["status"]=="complete",j
cid=j["result"]["character"]
s=post(src,"expedition-vehicles",{"name":"The Lantern Current"})
vid=s["id"];assert s["level"]==1 and s["type"]==cfg["starter_type"]
assert dst.get("/api/expedition-vehicles/"+vid+"/preview",params={"route_id":route["id"]}).status_code==404
assert src.patch("/api/expedition-vehicles/"+vid+"/crew",json={"role":role,"character":"unowned"}).status_code==404
s=req(src,"PATCH","expedition-vehicles/"+vid+"/crew",{"role":role,"character":cid})
assert s["crew"][role]==cid
p=get(src,"expedition-vehicles/"+vid+"/preview?route_id="+route["id"]+"&risk=balanced")
assert p["duration_seconds"]<=route["seconds"] and p["reward"]["promotion"]>=0 and "seed" not in p["snapshot"]

# Worker-rendered portrait, visible job status and native media access.
post(src,"expedition-vehicles/"+vid+"/portrait",{"prompt":"Warm sunset over the harbor","seed":123})
s=wait(lambda:vehicle(src,vid),lambda x:x.get("image_job",{}).get("status") in ("complete","failed"))
assert s["image_job"]["status"]=="complete" and s["image_job"]["applied"] and s["image"],s
generated=s["image"]
assert src.get("/api/media/"+generated).is_success and dst.get("/api/media/"+generated).status_code==404
t=wait(lambda:get(src,"generation/timing?namespace=private"),lambda x:x["complete"]==1 and x["produced_images"]==1)
assert any(x["category"]=="vehicle_portrait" for x in t["categories"]),t

# Manual art wins over an in-flight generation and becomes the portable image.
post(src,"expedition-vehicles/"+vid+"/portrait",{"prompt":"Glowing horizon","seed":321})
buf=io.BytesIO();Image.new("RGB",(96,64),(30,155,160)).save(buf,"PNG")
m=src.post("/api/media",files={"file":("custom-vehicle.png",buf.getvalue(),"image/png")}).raise_for_status().json()["id"]
req(src,"PUT","expedition-vehicles/"+vid+"/portrait",{"media_id":m})
s=wait(lambda:vehicle(src,vid),lambda x:x["image_job"]["status"] in ("complete","failed"))
assert s["image_job"]["status"]=="complete" and s["image"]==m,s
assert dst.put("/api/expedition-vehicles/"+vid+"/portrait",json={"media_id":m}).status_code==404

# Timed mission reserves all crew, preventing combat and duplicate departure.
e=post(src,"expeditions",{"route":route["id"],"vehicle_id":vid,"risk":"balanced"})
assert e["members"]==[cid] and e["vehicle_id"]==vid and e["remaining"]>0
assert "seed" not in e["vehicle_snapshot"]
assert vehicle(src,vid)["active"]
assert src.post("/api/expeditions",json={"route":route["id"],"vehicle_id":vid}).status_code==409
assert src.patch("/api/expedition-vehicles/"+vid+"/crew",json={"role":role,"character":None}).status_code==409
assert src.post("/api/battles",json={"members":[cid],"mode":"arena"}).status_code==409
assert src.post("/api/expeditions/"+e["id"]+"/claim").status_code==409

# Full progression profile restore into a fresh profile: IDs must be remapped,
# timer and crew snapshot preserved, original profile remains independent.
archive=src.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
r=dst.post("/api/portable/import",files={"file":("vehicle.zip",archive,"application/zip")})
assert r.is_success,r.text[:3000]
ships=get(dst,"expedition-vehicles")["vehicles"];assert len(ships)==1
vs=ships[0];assert vs["id"]!=vid and vs["name"]==s["name"] and vs["image"]!=m and vs["active"]
target_id=vs["id"];target_crew=vs["crew"][role]
assert target_crew!=cid and dst.get("/api/media/"+vs["image"]).is_success and dst.get("/api/media/"+m).status_code==404
active=get(dst,"expeditions")["active"];assert len(active)==1
restored=active[0];assert restored["vehicle_id"]==target_id and restored["members"]==[target_crew] and restored["ends"]==e["ends"] and restored["started"]==e["started"]
assert dst.post("/api/battles",json={"members":[target_crew],"mode":"arena"}).status_code==409
assert dst.post("/api/expeditions/"+restored["id"]+"/claim").status_code==409

# Fast-forward only this isolated test database timer while retaining its
# original duration: production has no such time manipulation endpoint.
with sqlite3.connect(Path(os.environ["UD_DATA"])/"underworld.sqlite3") as sql:
    d=json.loads(sql.execute("select data from entries where id=? and owner=?",(restored["id"],other)).fetchone()[0]);duration=d["ends"]-d["started"]
    d["ends"]=time.time()-1;d["started"]=d["ends"]-duration
    sql.execute("update entries set data=? where id=? and owner=?",(json.dumps(d),restored["id"],other))
claimed=post(dst,"expeditions/"+restored["id"]+"/claim")
assert claimed["status"]=="claimed" and claimed["vehicle_outcome"]["vehicle_xp"]>0 and target_crew in claimed["vehicle_outcome"]["crew_xp"]
assert dst.post("/api/expeditions/"+restored["id"]+"/claim").status_code==409
assert not vehicle(dst,target_id)["active"] and vehicle(src,vid)["active"]
# Real cross-account character/media IDs cannot be assigned after restoration.
assert dst.patch("/api/expedition-vehicles/"+target_id+"/crew",json={"role":role,"character":cid}).status_code==404
assert dst.put("/api/expedition-vehicles/"+target_id+"/portrait",json={"media_id":m}).status_code==404
print("PASS",MODULE,"vehicle HTTP: mock generation+ETA, manual image protection, role ownership, activity locking, active progression profile ZIP restore, remapped crew and image, claim/XP once, prior worlds opt-out")
