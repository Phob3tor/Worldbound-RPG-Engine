"""Real server + mock ComfyUI integration (isolated temporary DB)."""
import os,time,httpx
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18071")
@contextmanager
def client(username):
    with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
        auth=c.post("/api/auth/register",json={"username":username,"password":"test-password-123"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=auth["id"]
        yield c
with client("relationship-http") as c:
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    chars=[]
    for i,name in enumerate(("Alpha","Beta")):
        chars.append(c.post("/api/characters",json={"seed":1000+i,"overrides":{"archetype":"brawler","rank":6},
            "identity":{"first_name":"Relation","last_name":name,"personality":"Loyal","biography":"Fictional recruit.","motivation":"Build a legacy."}}).raise_for_status().json())
        c.patch("/api/characters/"+chars[-1]["id"],json={"level":25}).raise_for_status()
    ids=[r["id"] for r in chars]
    r=c.post("/api/relationships",json={"members":ids}).raise_for_status().json()
    rid=r["id"]
    assert c.patch("/api/relationships/"+rid,json={"lore":"Both worked together in their fictional past."}).raise_for_status().json()["affinity"]==0
    for i in range(3):
        b=c.post("/api/battles",json={"members":ids,"mode":"arena","size":1,"rank":1,"level":1,"seed":1080+i,"control":"auto"}).raise_for_status().json()
        result=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":0}).raise_for_status().json()
        assert result["status"]=="complete" and result["winner"]=="A",result.get("winner")
        assert result["rewards"]["relationships"][0]["affinity"]==5*(i+1)
        repeated=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000}).raise_for_status().json()
        assert repeated["rewards"]["relationships"]==result["rewards"]["relationships"]
    r=c.get("/api/relationships",params={"character":ids[0]}).raise_for_status().json()[0]
    assert r["type"]=="Friends" and r["affinity"]==15 and r["together"]==3
    assert len(r["history"])==3 and r["lore"].startswith("Both")
    preview=c.post("/api/synergies/preview",json={"ids":ids}).raise_for_status().json()
    assert preview["relationships"]["pairs"][0]["type"]=="Friends"
    assert preview["modifiers"][ids[0]]["defense"]==.03
    b=c.post("/api/battles",json={"members":ids,"mode":"arena","rank":1,"level":1,"size":1,"seed":1090,"control":"auto"}).raise_for_status().json()
    assert b["units"][0]["synergy_mods"]["defense"]==.03 and b["units"][0]["synergy_mods"]["initiative"]==.02
    c.post("/api/battles/"+b["id"]+"/abandon").raise_for_status()
    q=c.post("/api/relationships/"+rid+"/generate").raise_for_status().json()
    assert q["generation"]["status"]=="queued" and "settings" not in q["generation"]
    for _ in range(240):
        r=c.get("/api/relationships",params={"character":ids[0]}).raise_for_status().json()[0]
        if r["generation"]["status"]=="complete":break
        assert r["generation"]["status"]!="failed",r["generation"]
        time.sleep(.25)
    assert r["generation"]["status"]=="complete",r["generation"]
    assert r["generated_story"] and r["generation"]["mode"]=="mock"
    assert r["lore"].startswith("Both") and r["affinity"]==15
    with client("relationship-http-import") as other:
        assert other.get("/api/relationships",params={"character":ids[0]}).status_code==404
        assert other.post("/api/relationships/"+rid+"/generate").status_code==404
        archive=c.post("/api/portable/export",json={"kind":"characters","ids":ids}).raise_for_status()
        imported=other.post("/api/portable/import",files={"file":("pair.zip",archive.content,"application/zip")}).raise_for_status().json()
        newids=imported["new_ids"]
        assert set(newids)!=set(ids) and len(newids)==2
        copied=other.get("/api/relationships",params={"character":newids[0]}).raise_for_status().json()[0]
        assert set(copied["members"])==set(newids)
        assert copied["affinity"]==r["affinity"] and copied["generated_story"]==r["generated_story"] and copied["lore"]==r["lore"]
        assert copied["generation"]["status"]=="complete"
    print("PASS real HTTP: rewarded battles earn affinity once, team preview and actual bonus, durable background mock story preserves mechanics and player lore, portable character-pair import and owner isolation")
