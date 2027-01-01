"""Actual installed Ashes environment preview/start/resume and old-world opt-out."""
import os,httpx
URL=os.getenv("UD_TEST_URL","http://127.0.0.1:18125")
def ok(r):assert r.is_success,(r.status_code,r.text[:1000]);return r.json()
def move(c,b):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),"auto":True,"steps":1000}))
with httpx.Client(base_url=URL,timeout=120,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"ashes-hazards-http","password":"testing-password","game_mode":"sandbox","module_id":"ashes-of-humanity"}));c.headers["X-UD-Profile"]=a["id"]
    content=ok(c.get("/api/content"));assert content["environment_enabled"]
    char=ok(c.post("/api/characters",json={"seed":871,"overrides":{"rank":6,"faction_id":"radborn"}}))
    id=char["id"];ok(c.patch("/api/characters/"+id,json={"level":char["max_level"]}))
    params={"mode":"arena","background":"irradiated_quarry","members":id}
    preview=ok(c.get("/api/battle-environment",params=params))["conditions"][0]
    assert preview["id"]=="radiation_zone" and preview["team"][0]["character"]==id
    b=ok(c.post("/api/battles",json={"members":[id],"rank":1,"level":1,"size":1,"mode":"arena","control":"auto","background":params["background"]}))
    assert b["scene_condition"]["id"]==preview["id"]
    assert {u["side"] for u in b["units"]}=={"A","B"}
    assert all("environment_protection" in u for u in b["units"])
    assert ok(c.get("/api/battles/"+b["id"]))["scene_condition"]==b["scene_condition"]
    assert move(c,b)["status"]=="complete"
    # Rewarded or authored encounter backgrounds cannot be overridden by client artwork.
    mission=next(m for ch in ok(c.get("/api/campaign"))["chapters"] for m in ch["missions"] if m["unlocked"])
    p=ok(c.get("/api/battle-environment",params={"mode":"campaign","mission":mission["id"],"background":"sanctuary"}))["conditions"][0]
    b=ok(c.post("/api/battles",json={"members":[id],"mode":"campaign","mission":mission["id"],"background":"sanctuary","control":"auto"}))
    assert b["background"]==p["scene"]==mission["background"] and b["scene_condition"]["id"]==p["id"]
    assert move(c,b)["status"]=="complete"
    b=ok(c.post("/api/battles",json={"members":[id],"rank":1,"level":1,"size":1,"mode":"survival","waves":2,"control":"auto","background":"ash_desert"}))
    assert b["scene_condition"]["id"]=="extreme_heat"
    for _ in range(3):
        b=move(c,b)
        assert b["scene_condition"]["id"]=="extreme_heat"
        if b["status"]=="complete":break
    assert b["wave"]==2
    assert c.post("/api/battles",json={"members":[id],"mode":"arena","background":"fake_scene"}).status_code==422
    ok(c.post("/api/auth/logout",json={}));c.headers.pop("X-UD-Profile")
    old=ok(c.post("/api/auth/register",json={"username":"legacy-hazards-http","password":"testing-password","game_mode":"sandbox","module_id":"underworld-dynasty"}));c.headers["X-UD-Profile"]=old["id"]
    assert not ok(c.get("/api/content"))["environment_enabled"] and not ok(c.get("/api/battle-environment"))["enabled"]
    print("PASS Ashes actual HTTP: fixed campaign condition, arena protection preview, wave persistence, snapshot retrieval and old-world opt-out")
