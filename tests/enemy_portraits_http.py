"""Actual game server and local mock ComfyUI, isolated profiles."""
import os,time,httpx,io,zipfile,json
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18068")

@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=60,trust_env=False) as c:
        me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=me["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        yield c

def ready(c,category,count):
    deadline=time.monotonic()+70
    while time.monotonic()<deadline:
        d=c.get("/api/enemy-portraits").raise_for_status().json()
        if d["categories"][category]["ready"]>=count:return d
        if d["failed"]:raise AssertionError(d)
        time.sleep(.25)
    raise AssertionError(d)

with client("enemy-art-http") as c:
    c.post("/api/examples").raise_for_status()
    recruits=c.get("/api/characters?sort=power&limit=5").raise_for_status().json()["characters"]
    members=[r["id"] for r in recruits]
    custom=c.post("/api/characters",json={"seed":100724,"enemy":True,"overrides":{"rank":1,"archetype":"hacker","gender":"female"}}).raise_for_status().json()
    existing=c.post("/api/characters",json={"seed":100725,"enemy":True,"portrait":recruits[0]["portrait"]}).raise_for_status().json()
    before=c.get("/api/enemy-portraits").raise_for_status().json()
    assert before["categories"]["custom"]=={"total":2,"ready":1,"missing":1,"queued":0,"running":0,"failed":0}
    out=c.post("/api/enemy-portraits/queue",json={}).raise_for_status().json()
    assert 0<out["added"]<=out["max_pending"]==180
    assert c.post("/api/enemy-portraits/queue",json={}).raise_for_status().json()["added"]==0
    ready(c,"custom",2)
    generated=c.get("/api/characters/"+custom["id"]).raise_for_status().json()
    assert generated["portrait"] and generated["state"]==custom["state"]
    assert c.get("/api/characters/"+existing["id"]).raise_for_status().json()["portrait"]==existing["portrait"]
    assert c.get("/api/media/"+generated["portrait"]+"?thumb=true").raise_for_status().headers["content-type"]=="image/jpeg"
    # Both opponents of the deterministic first mission have completed.
    ready(c,"campaign",2)
    c.post("/api/enemy-portraits/cancel").raise_for_status()
    campaign=c.post("/api/battles",json={"members":members,"mode":"campaign","mission":"roses_1"}).raise_for_status().json()
    portraits=[u["portrait"] for u in campaign["units"] if u["side"]=="B"]
    assert len(portraits)==2 and len(set(portraits))==2 and all(portraits)
    repeat=c.post("/api/battles",json={"members":members,"mode":"campaign","mission":"roses_1"}).raise_for_status().json()
    assert [u["portrait"] for u in repeat["units"] if u["side"]=="B"]==portraits
    battle=c.post("/api/battles",json={"members":members,"mode":"sandbox","opponents":[custom["id"]]}).raise_for_status().json()
    assert next(u for u in battle["units"] if u["side"]=="B")["portrait"]==generated["portrait"]
    # A portable profile retains fixed and custom cached media, strips
    # workflow settings, remaps custom IDs and doesn't resume old jobs.
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        data=json.loads(z.read("data.json"))
        cache=[x for x in data["entries"] if x["kind"]=="enemy_portrait"]
        assert cache and all("settings" not in x["data"]["generation"] and "prompt_id" not in x["data"]["generation"] for x in cache)
    with client("enemy-art-other") as other:
        assert other.get("/api/media/"+portraits[0]).status_code==200
        assert other.get("/api/media/"+generated["portrait"]).status_code==404
        assert other.get("/api/enemy-portraits").json()["categories"]["campaign"]["ready"]>=2
        imported=other.post("/api/portable/import",files={"file":("profile.zip",archive,"application/zip")}).raise_for_status().json()
        check=other.get("/api/enemy-portraits").raise_for_status().json()
        assert check["categories"]["campaign"]["ready"]>=2 and check["categories"]["custom"]["ready"]==2
        assert check["queued"]==check["running"]==0
        after=other.get("/api/characters?enemy=true").raise_for_status().json()["characters"]
        assert len(after)==2 and all(r["portrait"] and r["portrait"]!=generated["portrait"] for r in after)
    assert c.get("/api/jobs").raise_for_status().json()["counts"].get("complete",0)==0
    print("PASS enemy portrait preview/de-dupe, persistent local mock queue, fixed and custom portraits in actual battles, no overwrite or stat change, canonical module sharing and private custom isolation, portable cache/media remapping, no recruitment jobs")
