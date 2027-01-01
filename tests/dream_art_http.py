"""Real HTTP game/Comfy mock: operator + local compact art and private alternate."""
import io,json,os,time,zipfile
import httpx
from PIL import Image

BASE=os.environ["UD_TEST_URL"]+"/api/"
MID="the-dreaming"
op=httpx.Client(base_url=BASE,timeout=120,trust_env=False,headers={"X-WB-Art-Operator":"1"})
def req(c,method,path,body=None,expected=200):
    r=c.request(method,path,json=body)
    assert r.status_code==expected,(method,path,r.status_code,r.text[:2000])
    return r.json()
def get(c,p):return req(c,"GET",p)
def post(c,p,b):return req(c,"POST",p,b)
def wait(fn,pred,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if pred(v):return v
        time.sleep(.5)
    raise AssertionError(str(v)[:4000])
def jpeg(c,mid):
    r=c.get("media/"+mid);r.raise_for_status()
    im=Image.open(io.BytesIO(r.content));assert im.format=="JPEG"
    return im

worlds=get(op,"modules")["modules"];assert len([x for x in worlds if x["valid"]])==13,worlds
post(op,"global-art/unlock",{"key":os.environ["WB_ART_OPERATOR_KEY"]})
req(op,"PATCH","global-art/settings",{"connection":"mock","background_width":512,"icon_size":128,"enemy_pool_mode":"detailed"})
before=get(op,"global-art/inventory?module_id="+MID)
req(op,"PATCH","global-art/settings",{"enemy_pool_overrides":{MID:"compact"}})
after=get(op,"global-art/inventory?module_id="+MID)
get_count=lambda v:next(x["total"] for x in v["categories"] if x["id"]=="enemy")
assert get_count(before)>get_count(after)
plan=post(op,"global-art/queue",{"module_ids":[MID],"categories":["preview"]})["plan"];assert plan["total"]==1
plan=wait(lambda:get(op,"global-art/queue")["plan"],lambda p:p["status"]=="complete")
assert plan["completed"]==1 and plan["failed"]==0,plan
preview=get(op,"global-art/status")["previews"][MID]
assert Image.open(io.BytesIO(op.get(os.environ["UD_TEST_URL"]+preview).raise_for_status().content)).format=="JPEG"
def client(name):
    c=httpx.Client(base_url=BASE,timeout=120,trust_env=False)
    me=post(c,"auth/register",{"username":name+str(time.time_ns()),"password":"dream-art-integration-password","module_id":MID,"game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=me["id"]
    req(c,"PATCH","settings",{"comfy_mode":"mock"});return c
a=client("dream-art-owner")
b=client("dream-art-other")
assert get(a,"art-direction")["module_default"]=="cinematic-surrealism"
view=req(a,"PUT","enemy-portraits/pool-mode",{"mode":"compact"})
assert view["total"]==get_count(after)
enemy=next(x for x in view["items"] if x["kind"]=="pool" and "living_symbols" in x["key"])
assert post(a,"enemy-portraits/queue",{"keys":[enemy["key"]]})["added"]==1
def enemyrow(c):return next(x for x in get(c,"enemy-portraits")["items"] if x["key"]==enemy["key"])
value=wait(lambda:enemyrow(a),lambda r:r.get("image") or r.get("status")=="failed")
assert value.get("image","").startswith("wb-"),value
assert jpeg(b,value["image"])
keys=["generic:inverted_sea","module-logo:logo","group:primary_symbol:door"]
bg=get(a,"mission-backgrounds")["items"]
keys=[k for k in keys if any(x["key"]==k for x in bg)]
assert len(keys)==3,keys
assert post(a,"mission-backgrounds/queue",{"keys":keys,"width":512,"icon_size":128})["added"]==3
rows=wait(lambda:[x for x in get(a,"mission-backgrounds")["items"] if x["key"] in keys],lambda xs:all(x.get("image") or x.get("status")=="failed" for x in xs))
for r in rows:
    assert r.get("image","").startswith("wb-"),r
    jpeg(b,r["image"])
print("PASS operator cover, compact inventory",get_count(before),"→",get_count(after),"; real mock shared enemy, scene, logo and symbol.",flush=True)
# The actual recruitment queue must pass both stages for nonhumanoid names.
jobid=post(a,"jobs",{"seed":413,"token":"custom","count":1,"overrides":{"rank":1,"faction_id":"living_symbols"}})["ids"][0]
recruit_job=wait(lambda:next(j for j in get(a,"jobs")["jobs"] if j["id"]==jobid),lambda j:j["status"] in ("failed","complete"))
assert recruit_job["status"]=="complete",recruit_job
recruit=get(a,"characters/"+recruit_job["result"]["character"])
assert recruit["portrait"] and recruit["state"]["species"]=="living_symbols" and recruit["state"]["identity"]["last_name"]=="",recruit
assert recruit["state"]["narrative_identity"]["memory_fragment"]
jpeg(a,recruit["portrait"])
print("PASS full nonhumanoid recruitment via actual mock FLUX + LLM HTTP queue, mononym and preserved narrative.",flush=True)
# Existing primary manual image stays distinct from a generated alternative.
png=io.BytesIO();Image.new("RGB",(64,64),"purple").save(png,"PNG")
mid=a.post("media",files={"file":("main.png",png.getvalue(),"image/png")}).raise_for_status().json()["id"]
char=None
for seed in range(1,30):
    row=post(a,"characters",{"seed":seed,"portrait":mid,"overrides":{"rank":1,"faction_id":"living_symbols"}})
    if row["state"]["narrative_identity"]["alternative_form"]:
        char=row;break
assert char
cid=char["id"];path="art-direction/private/alternative-portrait/"+cid
assert get(a,path)["status"]=="missing"
req(b,"POST",path,{},expected=404)
job=post(a,path,{})
assert job["status"]=="queued" and job["id"]
v=wait(lambda:get(a,path),lambda r:r["status"] in ("failed","complete"))
assert v["status"]=="complete" and v["image"] and v["image"]!=mid,v
jpeg(a,v["image"])
assert b.get("media/"+v["image"]).status_code==404
fresh=get(a,"characters/"+cid)
assert fresh["portrait"]==mid and fresh["state"]["form"]==char["state"]["form"] and fresh["state"]["identity"]==char["state"]["identity"]
assert fresh["state"]["alternative_portraits"]=={v["form"]:v["image"]}
assert post(a,path,{})["image"]==v["image"]
archive=a.post("portable/export",json={"kind":"characters","ids":[cid]}).raise_for_status().content
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    data=json.loads(z.read("data.json"))
    assert v["image"] in {m["id"] for m in data["media"]}
imported=b.post("portable/import",files={"file":("characters.zip",archive,"application/zip")});imported.raise_for_status()
other=get(b,"characters")["characters"][0]
record=get(b,"characters/"+other["id"])
alt=record["state"]["alternative_portraits"][v["form"]]
assert alt!=v["image"] and jpeg(b,alt)
print("PASS optional, account-private alternate image; primary identity and portrait retained; character ZIP carries and remaps alternate.",flush=True)
