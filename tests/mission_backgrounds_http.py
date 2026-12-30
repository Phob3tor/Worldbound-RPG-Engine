"""Actual HTTP scenes, distinct media and backwards-compatible archive import."""
import os,time,httpx,io,zipfile,json,hashlib
from PIL import Image
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18069")

@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=60,trust_env=False) as c:
        me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","game_mode":"sandbox"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=me["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        yield c

def entries(c):
    return {i["key"]:i for i in c.get("/api/mission-backgrounds").raise_for_status().json()["items"]}

def wait(c,keys,status="complete"):
    deadline=time.monotonic()+70
    while time.monotonic()<deadline:
        rows=entries(c)
        if all(rows[k]["status"]==status for k in keys):return rows
        if status=="complete" and any(rows[k]["status"]=="failed" for k in keys):raise AssertionError({k:rows[k] for k in keys})
        time.sleep(.25)
    raise AssertionError({k:rows[k] for k in keys})

def legacy_archive(new):
    # Reconstruct a representative pre-v1.5 ZIP using genuine WebP media,
    # verifying that the new importer migrates those bytes to real JPEG.
    with zipfile.ZipFile(io.BytesIO(new)) as z:
        manifest=json.loads(z.read("manifest.json"));files={}
        for name in z.namelist():
            if name=="manifest.json":continue
            raw=z.read(name)
            if name.startswith("media/") and name.endswith(".jpg"):
                with Image.open(io.BytesIO(raw)) as im:
                    b=io.BytesIO();im.save(b,format="WEBP",quality=86)
                raw=b.getvalue();name=name[:-4]+".webp"
            if name=="data.json":
                d=json.loads(raw)
                for m in d["media"]:m.pop("format",None)
                raw=json.dumps(d).encode()
            files[name]=raw
        manifest["files"]={name:{"sha256":hashlib.sha256(raw).hexdigest(),"size":len(raw)} for name,raw in files.items()}
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",json.dumps(manifest))
        for name,raw in files.items():z.writestr(name,raw)
    return out.getvalue()

with client("scene-art-http") as c:
    initial=c.get("/api/mission-backgrounds").raise_for_status().json()
    assert initial["total"]>=399 and initial["ready"]==0
    assert sum(initial["categories"][k]["total"] for k in ("generic","campaign","boss","raid"))==53
    assert initial["categories"]["ability"]["total"]==202 and initial["categories"]["reward"]["total"]==77
    scene_keys=["generic:warehouse","campaign:roses_1","boss:glass_warden","raid:fractured_museum:cover","raid:fractured_museum:entrance"]
    reward_keys=["reward:login:1","reward:daily:d_victories","reward:weekly:w_victories","reward:achievements:first_recruit"]
    icon_keys=["token:standard","currency:training","material:components","class:brawler","ability:basic","status:focused","faction:velvet_circuit"]
    keys=scene_keys+reward_keys+icon_keys
    out=c.post("/api/mission-backgrounds/queue",json={"keys":keys,"width":512,"icon_size":128}).raise_for_status().json()
    assert out["added"]==len(keys)
    assert c.post("/api/mission-backgrounds/queue",json={"keys":keys,"width":512,"icon_size":128}).raise_for_status().json()["added"]==0
    rows=wait(c,keys);ids={k:rows[k]["image"] for k in keys}
    assert len(set(ids.values()))==len(keys)
    for key,id in ids.items():
        r=c.get("/api/media/"+id).raise_for_status();assert r.headers["content-type"]=="image/jpeg"
        with Image.open(io.BytesIO(r.content)) as im:assert im.format=="JPEG" and im.size==((128,128) if key in icon_keys else (512,288))
    assert c.get("/api/mission-backgrounds/map").raise_for_status().json()["assets"]==ids
    campaign=c.get("/api/campaign").raise_for_status().json()
    assert campaign["chapters"][0]["missions"][0]["background_media"]==ids[keys[1]]
    boss=c.get("/api/bosses").raise_for_status().json()["bosses"][0];assert boss["background_media"]==ids[keys[2]]
    raid=c.get("/api/raids").raise_for_status().json()["raids"][0]
    assert raid["background_media"]==ids[keys[3]] and raid["stages"][0]["background_media"]==ids[keys[4]]
    c.post("/api/examples").raise_for_status()
    roster=c.get("/api/characters?sort=power&limit=5").raise_for_status().json()["characters"]
    members=[r["id"] for r in roster]
    battle=c.post("/api/battles",json={"mode":"campaign","mission":"roses_1","members":members}).raise_for_status().json()
    assert battle["background_media"]==ids[keys[1]]
    arena=c.post("/api/battles",json={"mode":"arena","members":members,"background":"warehouse"}).raise_for_status().json()
    assert arena["background_media"]==ids[keys[0]]
    # New scene failure retains the old art; user may retry after changing settings.
    c.patch("/api/settings",json={"model":"MOCK_FAIL"}).raise_for_status()
    r=c.post("/api/mission-backgrounds/queue",json={"keys":[keys[1]],"regenerate":True,"width":512}).raise_for_status().json()
    assert r["added"]==1 and next(x for x in r["items"] if x["key"]==keys[1])["image"]==ids[keys[1]]
    failed=wait(c,[keys[1]],"failed");assert failed[keys[1]]["image"]==ids[keys[1]]
    c.patch("/api/settings",json={"model":"flux1-schnell-Q6_K.gguf"}).raise_for_status()
    c.post("/api/mission-backgrounds/queue",json={"keys":[keys[1]],"retry_failed":True,"width":512}).raise_for_status()
    newer=wait(c,[keys[1]])[keys[1]]["image"]
    assert newer!=ids[keys[1]] and c.get("/api/media/"+ids[keys[1]]).is_success
    assert c.get("/api/battles/"+battle["id"]).raise_for_status().json()["background_media"]==ids[keys[1]]
    assert c.get("/api/campaign").raise_for_status().json()["chapters"][0]["missions"][0]["background_media"]==newer
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        assert all(n.endswith(".jpg") for n in z.namelist() if n.startswith("media/"))
        data=json.loads(z.read("data.json"));cache=[e for e in data["entries"] if e["kind"]=="mission_background"]
        assert len(cache)==len(keys) and all("settings" not in e["data"]["generation"] and "prompt_id" not in e["data"]["generation"] for e in cache)
    for index,raw in enumerate((archive,legacy_archive(archive))):
        with client("scene-import-"+str(index)) as other:
            assert other.get("/api/media/"+newer).status_code==200
            assert other.get("/api/mission-backgrounds/map").raise_for_status().json()["assets"][keys[1]]==newer
            other.post("/api/portable/import",files={"file":("profile.zip",raw,"application/zip")}).raise_for_status()
            imported=entries(other);assert all(imported[k]["image"]==(newer if k==keys[1] else ids[k]) for k in keys)
            r=other.get("/api/media/"+imported[keys[1]]["image"]).raise_for_status();assert r.headers["content-type"]=="image/jpeg"
            assert imported[keys[1]]["status"]=="complete"
    print("PASS expanded asset catalog, actual landscape and square icon JPEGs, reward/ability/status/class/faction/token/material/currency assets, module-shared UI map, unique scene imagery, regeneration recovery, old snapshot preservation, JPEG and legacy WebP portable imports")
