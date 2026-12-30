"""Actual HTTP profile, battle loot, protected gear, presets and claim-all."""
import os,time,httpx
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18097")
@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
        r=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","game_mode":"sandbox"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=r["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        yield c
def get(c,p):return c.get("/api"+p).raise_for_status().json()
def post(c,p,b=None):return c.post("/api"+p,json=b).raise_for_status().json()
def wait(c,ids):
    for _ in range(360):
        out=[get(c,"/gear/"+i) for i in ids]
        if all(x["generation"]["status"]=="complete" for x in out):return out
        assert all(x["generation"]["status"]!="failed" for x in out),out
        time.sleep(.25)
    raise AssertionError("gear generation timeout")
with client("qol-http") as c:
    post(c,"/examples")
    ready=get(c,"/contracts");result=post(c,"/contracts/claim-all",{"daily_key":ready["daily"]["key"],"weekly_key":ready["weekly"]["key"]})
    assert result["count"]>1 and any(x["kind"]=="login" for x in result["claimed"])
    assert post(c,"/contracts/claim-all",{})["count"]==0
    chars=get(c,"/characters?sort=power&limit=5")["characters"];members=[x["id"] for x in chars]
    drops=[]
    for i in range(4):
        b=post(c,"/battles",{"members":members,"mode":"arena","rank":1,"level":1,"size":1,"control":"auto"})
        r=post(c,"/battles/"+b["id"]+"/move",{"auto":True,"steps":1000,"revision":0})
        assert r["winner"]=="A" and r["status"]=="complete"
        drops+=r["rewards"]["loot"]
    ids=[x["id"] for x in drops];out=wait(c,ids)
    target=out[0];id=target["id"]
    result=post(c,"/gear/"+id+"/flags",{"favorite":True,"locked":True})
    assert result["favorite"] and result["locked"]
    assert get(c,"/gear?favorite=yes&locked=yes")["items"][0]["id"]==id
    assert c.post("/api/gear/"+id+"/dismantle",json={"confirm":True}).status_code==409
    post(c,"/gear/equip",{"character":members[0],"item":id})
    preset=post(c,"/equipment-presets",{"character":members[0],"name":"My combat kit"})
    assert preset["slots"][target["slot"]]["id"]==id
    gear=get(c,"/gear/"+id);assert gear["preset_count"]==1 and gear["equipped_to"]==members[0] and gear["image"]==target["image"]
    assert c.get("/api/media/"+gear["image"]+"?thumb=true").raise_for_status().headers["content-type"]=="image/jpeg"
    post(c,"/gear/equip",{"character":members[1],"item":id})
    p=get(c,"/equipment-presets/"+preset["id"]+"/preview")
    assert p["can_apply"] and p["transfers"][0]["character"]==members[1]
    assert c.post("/api/equipment-presets/"+preset["id"]+"/apply",json={"confirm":True,"preview_token":p["preview_token"],"allow_transfer":False}).status_code==409
    r=post(c,"/equipment-presets/"+preset["id"]+"/apply",{"confirm":True,"preview_token":p["preview_token"],"allow_transfer":True})
    assert r["character"]["state"]["equipment"][target["slot"]]["id"]==id
    comp=post(c,"/gear/compare",{"ids":ids[:2],"character":members[0]})
    assert len(comp["items"])==2 and all(x["can_equip"] for x in comp["items"])
    assert any(x["item"]["id"]==id and x["delta"]["power"]==0 for x in comp["items"])
    # Preset protects its referenced item from salvage even after removing marks.
    post(c,"/gear/unequip",{"character":members[0],"item":id})
    post(c,"/gear/"+id+"/flags",{"favorite":False,"locked":False})
    p=post(c,"/gear/batch-preview",{"ids":ids,"action":"dismantle"})
    assert p["blocked"][0]["id"]==id and "preset" in p["blocked"][0]["reason"]
    assert c.post("/api/gear/batch",json={"ids":ids,"action":"dismantle","confirm":True,"preview_token":p["preview_token"]}).status_code==409
    p=post(c,"/gear/batch-preview",{"ids":ids[1:],"action":"dismantle"})
    assert not p["blocked"] and len(p["eligible"])==3
    before=get(c,"/auth/me")["training"]
    r=post(c,"/gear/batch",{"ids":ids[1:],"action":"dismantle","confirm":True,"preview_token":p["preview_token"]})
    assert r["count"]==3 and get(c,"/auth/me")["training"]==before+p["reward"]["training"]
    assert get(c,"/gear")["total"]==1
    post(c,"/gear/"+id+"/flags",{"favorite":True,"locked":True})
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with client("qol-http-restore") as other:
        assert other.get("/api/equipment-presets/"+preset["id"]+"/preview").status_code==404
        assert other.post("/api/gear/"+id+"/flags",json={"locked":False}).status_code==404
        r=other.post("/api/portable/import",files={"file":("qol.zip",archive,"application/zip")}).raise_for_status().json()
        new=get(other,"/gear")["items"][0]
        assert new["id"]!=id and new["image"]!=target["image"] and new["locked"] and new["favorite"] and new["preset_count"]==1
        found=[]
        for cid in r["new_ids"]:
            p=get(other,"/equipment-presets?character="+cid)["presets"]
            if p:found.extend(p)
        assert len(found)==1 and found[0]["slots"][target["slot"]]["id"]==new["id"]
    print("PASS actual HTTP: claim all once, real arena loot and image/lore, marks and filters, locked equip/explicit transfer preset, comparison, preset-protected batch atomic salvage, profile remap and owner isolation")
