"""Actual HTTP game + independent mock ComfyUI; verify module and owner isolation."""
import io,os,time,json,re
from pathlib import Path
from contextlib import contextmanager
import httpx
from PIL import Image

BASE=os.environ["UD_TEST_URL"]
@contextmanager
def client(name,module):
    c=httpx.Client(base_url=BASE,timeout=60,trust_env=False)
    me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","module_id":module,"game_mode":"sandbox"}).raise_for_status().json()
    c.headers["X-UD-Profile"]=me["id"]
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    try:yield c
    finally:c.close()
def get(c,path):return c.get("/api/"+path).raise_for_status().json()
def post(c,path,body=None):return c.post("/api/"+path,json=body or {}).raise_for_status().json()
def wait(c,func,predicate,timeout=80):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        v=func(c)
        if predicate(v):return v
        time.sleep(.25)
    raise AssertionError(str(v)[:3000])
def job(c,id):
    return next(j for j in get(c,"jobs")["jobs"] if j["id"]==id)
def entries(c,path="mission-backgrounds"):
    return {i["key"]:i for i in get(c,path)["items"]}
def image(c,mid,size):
    raw=c.get("/api/media/"+mid).raise_for_status().content
    with Image.open(io.BytesIO(raw)) as im:
        assert im.format=="JPEG" and im.size==size,(mid,im.size)
with client("gen-city","underworld-dynasty") as city,client("gen-horror-a","modern-horror") as h1,client("gen-horror-b","modern-horror") as h2:
    # Same GPU model defaults but distinct graph inputs and validated biographies.
    ids=[post(c,"jobs",{"seed":29,"count":1})["ids"][0] for c in (city,h1)]
    for c,id,style in ((city,ids[0],"urban noir"),(h1,ids[1],"Modern Horror")):
        j=wait(c,lambda c:job(c,id),lambda j:j["status"] in ("failed","complete"))
        assert j["status"]=="complete",j
        assert style in j["result"]["metadata"]["portrait"]["parameters"]["prompt"]
        if c is h1:
            facts=json.loads(j["result"]["metadata"]["bio"]["parameters"]["user_prompt"].split("Character: ",1)[1])
            assert facts["species"] and facts["faction_id"] and facts["form"],facts
            assert "Modern Horror" in j["result"]["metadata"]["bio"]["parameters"]["system_prompt"]
            assert "[MOCK]" in j["result"]["identity"]["biography"]
        image(c,j["result"]["portrait"],(256,256))
        assert (h2 if c is h1 else h1).get("/api/media/"+j["result"]["portrait"]).status_code==404
    assert get(h2,"characters")["total"]==0 and get(city,"characters")["total"]==1 and get(h1,"characters")["total"]==1
    # Public canonical art shares only in each module; generation happens once.
    key="token:standard";bg="generic:manor";scene_keys=[key,bg]
    initial=entries(h1)
    assert bg in initial and "Modern Horror" in initial[key]["prompt"] and "medium-gray" in initial[key]["prompt"]
    assert post(h1,"mission-backgrounds/queue",{"keys":scene_keys,"width":512,"icon_size":128})["added"]==2
    assert post(h2,"mission-backgrounds/queue",{"keys":scene_keys,"width":512,"icon_size":128})["added"]==0
    ready=wait(h2,entries,lambda rs:all(rs[k]["status"]=="complete" and rs[k]["image"] for k in scene_keys))
    map2=get(h2,"mission-backgrounds/map")["assets"]
    map1=get(h1,"mission-backgrounds/map")["assets"]
    assert map1==map2 and all(map1[k].startswith("wb-") for k in scene_keys)
    for k in scene_keys:
        assert ready[k]["shared"] and ready[k]["bytes"]>0 and ready[k]["seed"] is not None
        image(h2,map2[k],(128,128) if k==key else (512,288))
        assert city.get("/api/media/"+map2[k]).status_code==404
    assert key not in get(city,"mission-backgrounds/map")["assets"]
    assert post(city,"mission-backgrounds/queue",{"keys":[key],"icon_size":128})["added"]==1
    city_icon=wait(city,entries,lambda rs:rs[key]["status"]=="complete")[key]["image"]
    assert city_icon!=map1[key] and h1.get("/api/media/"+city_icon).status_code==404
    # Direct upload is an account-private override, skipped by bulk refresh.
    buf=io.BytesIO();Image.new("RGB",(48,48),(12,32,55)).save(buf,"PNG")
    mid=h2.post("/api/media",files={"file":("custom.png",buf.getvalue(),"image/png")}).raise_for_status().json()["id"]
    h2.put("/api/mission-backgrounds/image",json={"key":key,"media_id":mid}).raise_for_status()
    assert get(h2,"mission-backgrounds/map")["assets"][key]==mid and get(h1,"mission-backgrounds/map")["assets"][key]==map1[key]
    assert post(h2,"mission-backgrounds/queue",{"keys":[key],"regenerate":True})["added"]==0
    assert h1.get("/api/media/"+mid).status_code==404
    # Shared canonical enemy portraits; actual saved private characters still protected.
    ec=entries(h1,"enemy-portraits")
    ek=next(k for k in ec if k.startswith("campaign:"))
    assert post(h1,"enemy-portraits/queue",{"keys":[ek]})["added"]==1
    assert post(h2,"enemy-portraits/queue",{"keys":[ek]})["added"]==0
    er=wait(h2,lambda c:entries(c,"enemy-portraits"),lambda rs:rs[ek]["status"]=="complete" and rs[ek]["image"])[ek]
    assert er["image"].startswith("wb-") and er["shared"] and "Modern Horror" in er["prompt"]
    image(h2,er["image"],(256,256))
    assert city.get("/api/media/"+er["image"]).status_code==404
    # Account-private avatar generated using its module template.
    assert "sanctuary" in get(h1,"profile/avatar/default")["subject"]
    a=post(h1,"profile/avatar",{"prompt":""})
    av=wait(h1,lambda c:get(c,"profile/avatar"),lambda r:r["job"] and r["job"]["status"] in ("failed","complete"))
    assert av["job"]["status"]=="complete" and av["avatar"]
    assert h2.get("/api/media/"+av["avatar"]).status_code==404
    # Verify actual generated JPEGs and manifest/index are in host module tree.
    root=Path(os.environ["WB_MODULES"])
    for module,mid in (("modern-horror",map1[key]),("underworld-dynasty",city_icon)):
        f=root/module/"assets/generated"
        assert (f/(mid+".jpg")).is_file() and (f/(mid+".thumb.jpg")).is_file()
        index=json.loads((f/"index.json").read_text())
        assert index["background|"+key]["id"]==mid and "comfy_url" not in index["background|"+key]["settings"]
    print("PASS two module recruitment prompts, live mock graph submission, canonical shared module assets, same-module deduplication, cross-module and account media isolation, manual protection, enemy art and avatar")
