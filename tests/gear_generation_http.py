"""Integration with actual game + mock ComfyUI. Requires isolated servers."""
import os,time,httpx
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18067")

def wait_for(c,id,state,timeout=40):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        d=c.get("/api/gear/"+id).raise_for_status().json()
        if d["generation"]["status"]==state:return d
        if d["generation"]["status"]=="failed" and state!="failed":raise AssertionError(d)
        time.sleep(.25)
    raise AssertionError(d)

@contextmanager
def client(username):
    with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
        r=c.post("/api/auth/register",json={"username":username,"password":"test-password-123"}).raise_for_status()
        c.headers["X-UD-Profile"]=r.json()["id"]
        yield c

with client("gear-art-http") as c:
    settings=c.patch("/api/settings",json={"comfy_mode":"mock","llm_model":"MOCK_FAIL","bio_language":"de"}).raise_for_status().json()
    c.post("/api/examples").raise_for_status()
    roster=c.get("/api/characters?sort=power&limit=6").raise_for_status().json()["characters"]
    members=[r["id"] for r in roster[:5]]
    b=c.post("/api/battles",json={"members":members,"mode":"arena","size":1,"rank":1,"level":1,"seed":170,"control":"auto"}).raise_for_status().json()
    b=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":0}).raise_for_status().json()
    assert b["status"]=="complete" and b["winner"]=="A",b.get("winner")
    loot=b["rewards"]["loot"];assert len(loot)==1
    item=loot[0];id=item["id"]
    assert item["generation"]["status"]=="queued" and item["image"] is None
    d=wait_for(c,id,"failed")
    assert d["image"] and d["generation"]["mode"]=="mock"
    assert c.get("/api/media/"+d["image"]+"?thumb=true").raise_for_status().headers["content-type"]=="image/jpeg"
    assert d["bonuses"]==item["bonuses"] and d["name"]==item["name"]
    # Battle settlement is already complete and retrying loot inference must
    # not cause a second drop or a second equipment instance.
    assert c.get("/api/gear").raise_for_status().json()["total"]==1
    second=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000}).raise_for_status().json()
    assert second["rewards"]["loot"][0]["id"]==id
    assert c.get("/api/gear").raise_for_status().json()["total"]==1
    with client("gear-art-other") as other:
        assert other.get("/api/gear/"+id).status_code==404
        assert other.post("/api/gear/"+id+"/retry").status_code==404
        assert other.get("/api/media/"+d["image"]).status_code==404
    # Equip before retry (all selected recruits meet rank/item level at arena rank 1).
    hero=roster[0]["id"]
    c.post("/api/gear/equip",json={"character":hero,"item":id}).raise_for_status()
    before=c.get("/api/characters/"+hero).raise_for_status().json()
    c.patch("/api/settings",json={"llm_model":"qwen2.5-3b-instruct-q4_k_m.gguf"}).raise_for_status()
    c.post("/api/gear/"+id+"/retry").raise_for_status()
    out=wait_for(c,id,"complete")
    assert out["image"]==d["image"]
    assert out["generation"]["description_generated"] is True
    assert out["description"].startswith("[MOCK]") and "fiktives" in out["description"]
    assert out["equipped_to"]==hero
    assert out["bonuses"]==item["bonuses"] and out["name"]==item["name"]
    after=c.get("/api/characters/"+hero).raise_for_status().json()
    assert before["stats"]==after["stats"]
    assert c.get("/api/gear").raise_for_status().json()["total"]==1
    print("PASS real HTTP arena loot, asynchronous mock image, failed description, explicit retry preserving media/gear/equipment/stats, German mock text, owner isolation, reward idempotence")
