"""Actual HTTP game/mocked local ComfyUI workshop integration (isolated servers)."""
import os,time,httpx
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18083")

@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
        r=c.post("/api/auth/register",json={"username":name,"password":"test-password-123"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=r["id"]
        yield c

def get(c,path):return c.get("/api"+path).raise_for_status().json()
def post(c,path,body=None):return c.post("/api"+path,json=body).raise_for_status().json()
def wait(c,id):
    until=time.monotonic()+80
    while time.monotonic()<until:
        x=get(c,"/gear/"+id)
        if x["generation"]["status"]=="complete":return x
        if x["generation"]["status"]=="failed":raise AssertionError(x["generation"])
        time.sleep(.25)
    raise AssertionError("gear image/lore timeout")

with client("workshop-http") as c:
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    post(c,"/examples")
    roster=get(c,"/characters?sort=power&limit=5")["characters"]
    members=[r["id"] for r in roster]
    drops=[]
    for seed in range(500,505):
        b=post(c,"/battles",{"members":members,"mode":"arena","size":1,"rank":1,"level":1,"seed":seed,"control":"auto"})
        r=post(c,"/battles/"+b["id"]+"/move",{"auto":True,"steps":1000,"revision":0})
        assert r["status"]=="complete" and r["winner"]=="A"
        drops+=r["rewards"]["loot"]
    target=min(drops,key=lambda x:x["rarity"])
    id=target["id"]
    for d in drops:
        if d["id"]==id:continue
        # The worker may start this item between GET and dismantle, so wait
        # briefly and retry only if a running-generation guard blocked us.
        for _ in range(80):
            x=get(c,"/gear/"+d["id"])
            if x["generation"]["status"]!="running":
                response=c.post("/api/gear/"+d["id"]+"/dismantle",json={"confirm":True,"revision":0})
                if response.is_success:
                    assert response.json()["materials"]["components"]==x["salvage"]["materials"]["components"]
                    break
                assert response.status_code==409,response.text
            time.sleep(.25)
        else:raise AssertionError("Could not dismantle")
    before=wait(c,id)
    assert before["image"] and before["description"].startswith("[MOCK]")
    post(c,"/gear/equip",{"character":members[0],"item":id})
    p=get(c,"/gear/"+id+"/workshop")["preview"]
    assert p["upgrade"]["affordable"] and p["revision"]==0
    up=post(c,"/gear/"+id+"/upgrade",{"revision":p["revision"]})
    assert up["item"]["bonuses"]==p["upgrade"]["next_bonuses"] and up["item"]["upgrade_level"]==1
    assert c.post("/api/gear/"+id+"/upgrade",json={"revision":0}).status_code==409
    p=up["preview"];affix=p["reroll"]["options"][0];assert p["reroll"]["affordable"]
    rr=post(c,"/gear/"+id+"/reroll",{"revision":p["revision"],"affix":affix["affix"],"confirm":True})
    new=rr["item"]
    assert new["workshop_revision"]==2 and new["reroll_count"]==1
    assert new["name"]==before["name"] and new["image"]==before["image"] and new["description"]==before["description"]
    char=get(c,"/characters/"+members[0]);eq=char["state"]["equipment"][new["slot"]]
    assert eq["id"]==id and eq["bonuses"]==new["bonuses"] and eq["upgrade_level"]==1
    assert c.get("/api/media/"+new["image"]+"?thumb=true").raise_for_status().headers["content-type"]=="image/jpeg"
    new_balance=rr["preview"]["balance"]
    assert get(c,"/gear")["balance"]==new_balance
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with client("workshop-http-other") as other:
        assert other.get("/api/gear/"+id+"/workshop").status_code==404
        assert other.post("/api/gear/"+id+"/upgrade",json={"revision":2}).status_code==404
        other.post("/api/portable/import",files={"file":("workshop.zip",archive,"application/zip")}).raise_for_status()
        imported=get(other,"/gear")
        assert imported["total"]==1 and imported["items"][0]["id"]!=id
        ni=imported["items"][0]
        assert ni["bonuses"]==new["bonuses"] and ni["workshop_revision"]==2
        assert ni["image"]!=new["image"] and ni["description"]==new["description"]
        assert imported["balance"]["materials"]==new_balance["materials"]
    print("PASS real HTTP: arena loot, mocked local item art/lore, dismantle materials, equipped enhancement, stale revision, affix reroll, unchanged art/identity, portable upgraded gear/materials, owner isolation")
