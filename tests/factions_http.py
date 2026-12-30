"""Real server + mock ComfyUI faction reputation, contracts, shop and transfer."""
import os,time,httpx
from contextlib import contextmanager
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18082")
@contextmanager
def client(username):
    with httpx.Client(base_url=BASE,timeout=40,trust_env=False) as c:
        auth=c.post("/api/auth/register",json={"username":username,"password":"test-password-123","game_mode":"sandbox"}).raise_for_status().json()
        c.headers["X-UD-Profile"]=auth["id"]
        yield c
with client("faction-http") as c:
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    chars=[]
    for seed,name in ((1001,"Alpha"),(1009,"Beta")):
        chars.append(c.post("/api/characters",json={"seed":seed,"overrides":{"archetype":"brawler","rank":6},
            "identity":{"first_name":"Faction","last_name":name,"personality":"Loyal","biography":"Fictional recruit.","motivation":"Build a legacy."}}).raise_for_status().json())
        c.patch("/api/characters/"+chars[-1]["id"],json={"level":25}).raise_for_status()
    ids=[r["id"] for r in chars];fid=chars[0]["faction_id"];url="/api/factions/"+fid
    assert chars[1]["faction_id"]==fid
    assert c.get("/api/characters",params={"faction":fid}).raise_for_status().json()["total"]==2
    assert c.post(url+"/buy",json={"offer":"armor_1"}).status_code==409
    preview=c.post("/api/synergies/preview",json={"ids":ids}).raise_for_status().json()
    assert preview["allegiances"][0]["id"]==fid and preview["allegiances"][0]["power"]==.03
    for i in range(3):
        b=c.post("/api/battles",json={"members":ids,"mode":"arena","size":1,"rank":1,"level":1,"seed":1080+i,"control":"auto"}).raise_for_status().json()
        assert b["synergies"]["A"]["allegiances"][0]["power"]==.03
        result=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":0}).raise_for_status().json()
        assert result["status"]=="complete" and result["winner"]=="A",result.get("winner")
        assert result["rewards"]["factions"][0]["total_reputation"]==7*(i+1)
        repeated=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000}).raise_for_status().json()
        assert repeated["rewards"]["factions"]==result["rewards"]["factions"]
    f=next(x for x in c.get("/api/factions").raise_for_status().json()["factions"] if x["id"]==fid)
    assert f["reputation"]==21 and f["credits"]==12 and f["members"]==2 and f["tier"]["name"]=="Contact"
    daily=next(x for x in f["contracts"] if x["period"]=="daily")
    assert daily["claimable"]
    reward=c.post(url+"/contracts/claim",json={"period":"daily","key":daily["key"]}).raise_for_status().json()
    assert reward["reputation"]==10 and reward["credits"]==5
    assert c.post(url+"/contracts/claim",json={"period":"daily","key":daily["key"]}).status_code==409
    purchase=c.post(url+"/buy",json={"offer":"armor_1","expected_credits":17}).raise_for_status().json()
    item=purchase["item"];iid=item["id"]
    assert item["set_id"]=="faction_"+fid and item["source"]["faction_id"]==fid
    assert purchase["faction"]["credits"]==10 and c.post(url+"/buy",json={"offer":"armor_1","expected_credits":17}).status_code==409
    for _ in range(240):
        gear=c.get("/api/gear/"+iid).raise_for_status().json()
        if gear["generation"]["status"]=="complete":break
        assert gear["generation"]["status"]!="failed",gear["generation"]
        time.sleep(.25)
    assert gear["generation"]["status"]=="complete" and gear["image"] and gear["description"],gear["generation"]
    assert gear["bonuses"]==item["bonuses"] and gear["set_id"]==item["set_id"]
    assert c.get("/api/media/"+gear["image"]+"?thumb=true").raise_for_status().headers["content-type"]=="image/jpeg"
    with client("faction-http-restored") as other:
        assert other.post(url+"/buy",json={"offer":"armor_1"}).status_code==409
        archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status()
        imported=other.post("/api/portable/import",files={"file":("faction-profile.zip",archive.content,"application/zip")}).raise_for_status().json()
        restored=next(x for x in other.get("/api/factions").raise_for_status().json()["factions"] if x["id"]==fid)
        assert restored["reputation"]==31 and restored["credits"]==10 and restored["wins"]==3
        assert other.get("/api/characters",params={"faction":fid}).raise_for_status().json()["total"]==2
        items=other.get("/api/gear").raise_for_status().json()["items"]
        assert any(x["set_id"]=="faction_"+fid and x["source"]["faction_id"]==fid for x in items)
    print("PASS real HTTP: stable faction assignment/filter, actual allegiance synergy, three rewarded wins, duplicate-safe daily contract and exclusive faction shop purchase, asynchronous mock art/lore, profile restore and owner isolation")
