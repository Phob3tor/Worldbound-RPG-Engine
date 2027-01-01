"""Real HTTP game/Comfy mock: operator + local compact art and object recruitment."""
import io,os,time
import httpx
from PIL import Image
BASE=os.environ["UD_TEST_URL"]+"/api/"
MID="celestial-bureaucracy"
op=httpx.Client(base_url=BASE,timeout=180,trust_env=False,headers={"X-WB-Art-Operator":"1"})
def req(c,method,path,body=None,expected=200):
    r=c.request(method,path,json=body)
    assert r.status_code==expected,(method,path,r.status_code,r.text[:2000])
    return r.json()
def get(c,p):return req(c,"GET",p)
def post(c,p,b):return req(c,"POST",p,b)
def wait(fn,pred,seconds=240):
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

worlds=get(op,"modules")["modules"];assert len([x for x in worlds if x["valid"]])==15,[m for m in worlds if not m.get("valid")]
post(op,"global-art/unlock",{"key":os.environ["WB_ART_OPERATOR_KEY"]})
req(op,"PATCH","global-art/settings",{"connection":"mock","background_width":512,"icon_size":128,"enemy_pool_mode":"detailed"})
before=get(op,"global-art/inventory?module_id="+MID)
req(op,"PATCH","global-art/settings",{"enemy_pool_overrides":{MID:"compact"}})
after=get(op,"global-art/inventory?module_id="+MID)
get_count=lambda v:next(x["total"] for x in v["categories"] if x["id"]=="enemy")
assert get_count(before)>get_count(after)
for category,count in (("form",12),("jurisdiction",10),("seal",12),("building",12)):
    assert sum(x["asset_category"]==category for x in after["items"])>=count
plan=post(op,"global-art/queue",{"module_ids":[MID],"categories":["preview"]})["plan"];assert plan["total"]==1
plan=wait(lambda:get(op,"global-art/queue")["plan"],lambda p:p["status"]=="complete")
assert plan["completed"]==1 and plan["failed"]==0,plan
preview=get(op,"global-art/status")["previews"][MID]
assert Image.open(io.BytesIO(op.get(os.environ["UD_TEST_URL"]+preview).raise_for_status().content)).format=="JPEG"
def client(name):
    c=httpx.Client(base_url=BASE,timeout=180,trust_env=False)
    me=post(c,"auth/register",{"username":name+str(time.time_ns()),"password":"celestial-art-integration-password","module_id":MID,"game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=me["id"];req(c,"PATCH","settings",{"comfy_mode":"mock"});return c
a=client("celestial-art-owner");b=client("celestial-art-other")
assert get(a,"art-direction")["module_default"]=="cinematic-bureaucratic-fantasy"
view=req(a,"PUT","enemy-portraits/pool-mode",{"mode":"compact"});assert view["total"]==get_count(after)
enemy=next(x for x in view["items"] if x["kind"]=="pool" and ":living_documents:" in x["key"])
assert ":unspecified:" in enemy["key"]
assert post(a,"enemy-portraits/queue",{"keys":[enemy["key"]]})["added"]==1
def enemyrow(c):return next(x for x in get(c,"enemy-portraits")["items"] if x["key"]==enemy["key"])
value=wait(lambda:enemyrow(a),lambda r:r.get("image") or r.get("status")=="failed")
assert value.get("image","").startswith("wb-"),value
jpeg(b,value["image"])
keys=["generic:infinite_archive","module-logo:logo","form:miraculous_restoration","seal:approved","building:reception","jurisdiction:auditing","resource:approval"]
assert post(a,"mission-backgrounds/queue",{"keys":keys,"width":512,"icon_size":128})["added"]==len(keys)
rows=wait(lambda:[x for x in get(a,"mission-backgrounds")["items"] if x["key"] in keys],lambda xs:all(x.get("image") or x.get("status")=="failed" for x in xs))
for r in rows:
    assert r.get("image","").startswith("wb-"),r
    im=jpeg(b,r["image"])
    if r["category"] in ("form","seal","resource","jurisdiction","module-logo"):assert im.size==(128,128)
    if r["category"] in ("generic","building"):assert im.size==(512,288)
print("PASS operator cover, compact inventory",get_count(before),"→",get_count(after),"; real mock shared nonhuman enemy, scene, logo, forms/seals/jurisdiction/resource icons and department room.",flush=True)
jobid=post(a,"jobs",{"seed":413,"token":"custom","count":1,"overrides":{"rank":1,"faction_id":"living_documents"}})["ids"][0]
j=wait(lambda:next(j for j in get(a,"jobs")["jobs"] if j["id"]==jobid),lambda j:j["status"] in ("failed","complete"))
assert j["status"]=="complete",j
c=get(a,"characters/"+j["result"]["character"]);assert c["portrait"] and c["state"].get("employee_dossier")
assert c["state"]["species"]=="living_documents" and c["state"]["gender"]=="unspecified"
assert c["state"]["employee_dossier"]["employee_number"] and c["state"]["identity"]["last_name"]==""
assert c["state"]["employee_dossier"]["employee_number"] not in c["state"]["identity"]["biography"]
jpeg(a,c["portrait"]);assert b.get("media/"+c["portrait"]).status_code==404
print("PASS full FLUX+LLM mock recruitment of an actual nonhuman document, genderless mononym, unique employee dossier; private portrait access isolated.",flush=True)
