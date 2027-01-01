"""Real engine HTTP and separate Comfy mock: variant identity and master plan."""
import io, os, time
from contextlib import ExitStack, contextmanager
import httpx
from PIL import Image
BASE=os.environ["UD_TEST_URL"]

@contextmanager
def client(name,module="underworld-dynasty"):
    c=httpx.Client(base_url=BASE,timeout=120,trust_env=False)
    me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","module_id":module,"game_mode":"sandbox"}).raise_for_status().json()
    c.headers["X-UD-Profile"]=me["id"]
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    try:yield c
    finally:c.close()
def req(c,method,path,body=None):
    r=c.request(method,"/api/"+path,json=body)
    if not r.is_success:raise AssertionError((method,path,r.status_code,r.text[:2000]))
    return r.json()
def get(c,p):return req(c,"GET",p)
def post(c,p,b):return req(c,"POST",p,b)
def put(c,p,b):return req(c,"PUT",p,b)
def wait(c,f,ok,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=f(c)
        if ok(v):return v
        time.sleep(.25)
    raise AssertionError(str(v)[:4000])
def asset(c,key):
    return next(x for x in get(c,"mission-backgrounds")["items"] if x["key"]==key)
def style(c,id):
    data=get(c,"art-direction");assert len(data["defaults"]["styles"])>=22
    return put(c,"art-direction/settings",{**data["config"],"category_styles":{"class_icon":id}})
key="class:brawler"
with ExitStack() as stack:
    a=stack.enter_context(client("art-style-a"));b=stack.enter_context(client("art-style-b"));c=stack.enter_context(client("art-style-c"))
    other=stack.enter_context(client("art-style-other","modern-horror"))
    style(a,"anime");style(b,"anime");style(c,"oil-painting")
    p=post(a,"art-direction/preview",{"category":"class_icon","content":"Underworld Dynasty class icon of a brawler. Centered silhouette."})
    assert p["style_id"]=="anime" and "anime-style" in p["prompt"] and "Underworld Dynasty" in p["prompt"]
    assert c.put("/api/art-direction/settings",json={"module_templates":{"underworld-dynasty":{"class_icon":"missing subject"}}}).status_code==422
    opts={"keys":[key],"width":512,"icon_size":128}
    assert post(a,"mission-backgrounds/queue",opts)["added"]==1
    assert post(b,"mission-backgrounds/queue",opts)["added"]==0
    assert post(c,"mission-backgrounds/queue",opts)["added"]==1
    va=wait(a,lambda q:asset(q,key),lambda r:r["status"]=="complete")
    vb=wait(b,lambda q:asset(q,key),lambda r:r["status"]=="complete")
    vc=wait(c,lambda q:asset(q,key),lambda r:r["status"]=="complete")
    assert va["image"]==vb["image"] and va["image"]!=vc["image"],(va,vb,vc)
    assert va["style_id"]=="anime" and vc["style_id"]=="oil-painting"
    assert other.get("/api/media/"+va["image"]).status_code==404
    assert len(get(a,"art-direction/variants?namespace=background&key="+key)["variants"])==2
    # Change style without hiding the old art, then explicitly regenerate it.
    style(a,"pixel-art")
    assert asset(a,key)["image"]==va["image"]
    estimation=post(a,"art-direction/estimate",{"namespace":"background","regenerate":True,"include_missing":False,"shared_only":True})
    assert estimation["count"]==1,estimation
    started=post(a,"art-direction/regenerate-all",{"include_missing":False,"include_enemies":False,"include_private":False})
    assert started["plans"]["background"]["total"]==1,started
    finished=wait(a,lambda q:get(q,"art-direction/regenerate-all"),lambda p:not p["active"])
    assert finished["plans"]["background"]["complete"]==1,finished
    new=asset(a,key);assert new["image"]!=va["image"] and new["style_id"]=="pixel-art",new
    assert asset(c,key)["image"]==vc["image"] and asset(b,key)["image"]==vb["image"]
    assert a.get("/api/media/"+va["image"]).is_success
    variants=get(a,"art-direction/variants?namespace=background&key="+key)
    assert len(variants["variants"])==3
    put(a,"art-direction/variant",{"namespace":"background","key":key,"id":va["image"]})
    assert asset(a,key)["image"]==va["image"]
    # Preserve manual art, including after another explicit style change.
    raw=io.BytesIO();Image.new("RGB",(64,64),(140,70,20)).save(raw,"PNG")
    media=a.post("/api/media",files={"file":("custom.png",raw.getvalue(),"image/png")}).raise_for_status().json()["id"]
    put(a,"mission-backgrounds/image",{"key":key,"media_id":media})
    assert post(a,"mission-backgrounds/queue",{**opts,"regenerate":True})["added"]==0
    assert a.put("/api/art-direction/variant",json={"namespace":"background","key":key,"id":new["image"]}).status_code==409
    put(a,"art-direction/variant",{"namespace":"background","key":key,"id":new["image"],"replace_manual":True})
    assert asset(a,key)["image"]==new["image"]
    assert a.get("/api/media/"+media).is_success
    assert len(get(a,"art-direction/variants?namespace=background&key="+key)["variants"])==4
    # Generated private portrait uses the same durable master plan; identity
    # and stats must survive and former private media must remain selectable.
    jid=post(a,"jobs",{"seed":71,"token":"standard","count":1})["ids"][0]
    job=wait(a,lambda q:next(j for j in get(q,"jobs")["jobs"] if j["id"]==jid),lambda j:j["status"] in ("failed","complete"))
    assert job["status"]=="complete",job
    cid=job["result"]["character"];portrait=job["result"]["portrait"]
    char=get(a,"characters/"+cid)
    config=get(a,"art-direction")["config"];config["category_styles"]["character_portrait"]="anime"
    put(a,"art-direction/settings",config)
    plan=post(a,"art-direction/regenerate-all",{"include_missing":False,"include_backgrounds":False,"include_enemies":False,"include_private":True})
    assert plan["plans"]["private"]["total"]==1,plan
    done=wait(a,lambda q:get(q,"art-direction/regenerate-all"),lambda p:not p["active"])
    assert done["plans"]["private"]["complete"]==1,done
    after=get(a,"characters/"+cid)
    assert after["portrait"]!=portrait and after["state"]["identity"]==char["state"]["identity"]
    path="art-direction/private/private_character/"+cid
    assert {v["id"] for v in get(a,path)["variants"]}=={portrait,after["portrait"]}
    assert b.get("/api/"+path).status_code==404
    post(a,path+"/select",{"id":portrait});assert get(a,"characters/"+cid)["portrait"]==portrait
    print("PASS private master regeneration, identity preservation, old private variant selection and account privacy")
    print("PASS built-in artstyles, prompt validation/preview, matching style shared deduplication, separate variants, style-switch preservation, persistent master regeneration, rollback, profile/module privacy and manual override confirmation")
