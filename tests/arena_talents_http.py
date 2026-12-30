"""Full Arena of Empires API smoke, against a supplied running isolated instance."""
import os
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18083")
def ok(r):
    assert r.is_success,(r.status_code,r.text[:1000]);return r.json()
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"arena-talent-http","password":"testing-password","game_mode":"sandbox","module_id":"arena-of-empires"}))
    c.headers["X-UD-Profile"]=a["id"]
    char=ok(c.post("/api/characters",json={"seed":638,"overrides":{"rank":6,"archetype":"murmillo"}}))
    cid=char["id"];ok(c.patch("/api/characters/"+cid,json={"level":120}))
    path="/api/characters/"+cid+"/talents"
    graph=ok(c.get(path));assert graph["format"]=="graph" and len(graph["trees"])==5
    assert {t["id"] for t in graph["trees"]}=={"combat_mastery","endurance","tactics","arena_legend","specialization_murmillo"}
    foundation="combat_mastery_foundation";child="combat_mastery_branch1"
    assert c.post(path+"/allocate",json={"id":child}).status_code==409
    before=ok(c.get("/api/characters/"+cid))["stats"]["attack"]
    res=ok(c.post(path+"/allocate",json={"id":foundation}));assert res["stats"]["attack"]>before
    assert res["talents"]["spent"]==1
    ok(c.post(path+"/allocate",json={"id":child}))
    assert c.post(path+"/refund",json={"id":foundation}).status_code==409
    assert c.post(path+"/refund",json={"id":child}).status_code==409 # insufficient training points
    battle=ok(c.post("/api/battles",json={"members":[cid],"mode":"arena","rank":1,"level":1,"size":1,"control":"auto"}))
    assert next(u for u in battle["units"] if u["character"]==cid)["stats"]["attack"]>before
    won=ok(c.post("/api/battles/"+battle["id"]+"/move",json={"auto":True,"steps":1000,"revision":0}));assert won["winner"]=="A"
    before=ok(c.get("/api/auth/me"))["training"]
    res=ok(c.post(path+"/refund",json={"id":child}));assert res["talents"]["spent"]==1
    assert ok(c.get("/api/auth/me"))["training"]==before-graph["refund_cost"]
    print("PASS Arena talent HTTP: 5 graph trees, prerequisites, real battle stats, earned training payment and node refund.")
