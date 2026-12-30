"""Real HTTP smoke of boss unlocks, fixed controls, phases and exclusive loot."""
import os
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18051")
def ok(response):
    response.raise_for_status()
    return response.json()
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"boss-http","password":"testing-password"}))
    c.headers["X-UD-Profile"]=a["id"]
    ok(c.patch("/api/settings",json={"comfy_mode":"mock"}))
    ok(c.post("/api/examples"))
    roster=ok(c.get("/api/characters?sort=power&limit=5"))["characters"]
    members=[]
    for char in roster:
        cid=char["id"];members.append(cid)
        ok(c.patch("/api/characters/"+cid,json={"rank":6,"level":90}))
    cat=ok(c.get("/api/bosses"))["bosses"]
    assert len(cat)==4 and all(len(b["tiers"])==3 for b in cat)
    assert cat[0]["tiers"][0]["unlocked"] and not cat[0]["tiers"][1]["unlocked"]
    base={"members":members,"mode":"boss","boss_id":cat[0]["id"],"boss_tier":"street","seed":12839,"control":"auto"}
    assert c.post("/api/battles",json={**base,"boss_tier":"legendary"}).status_code==409
    assert c.post("/api/battles",json={**base,"control":"both"}).status_code==422
    assert c.post("/api/battles",json={**base,"opponents":[members[-1]]}).status_code==422
    before=ok(c.get("/api/auth/me"))["points"]
    b=ok(c.post("/api/battles",json=base))
    assert b["boss"]["phase"]==1 and b["boss"]["telegraph"] and b["boss_tier"]=="street"
    move="/api/battles/"+b["id"]+"/move"
    assert c.post(move,json={"ability":"wait"}).status_code==422
    # Observe real serial combat revisions and authoritative phase transitions.
    for i in range(150):
        if b["status"]=="complete":break
        b=ok(c.post(move,json={"auto":True,"steps":1,"revision":b.get("revision",0)}))
    assert b["status"]=="complete" and b["winner"]=="A",b.get("status")
    assert [e["phase"] for e in b["log"] if e["kind"]=="boss_phase"]==[1,2,3]
    assert b["rewards"]["first_clear"] and len(b["rewards"]["loot"])==2
    assert b["rewards"]["loot"][0]["set_id"]=="wardens_guard"
    after=ok(c.get("/api/auth/me"))["points"];assert after>before
    duplicate=ok(c.post(move,json={"auto":True,"steps":1000}))
    assert duplicate["rewards"]==b["rewards"]
    assert ok(c.get("/api/auth/me"))["points"]==after
    items=ok(c.get("/api/gear"))["items"]
    assert len(items)==2 and {x["id"] for x in items}=={x["id"] for x in b["rewards"]["loot"]}
    cat=ok(c.get("/api/bosses"))["bosses"]
    assert cat[0]["tiers"][0]["cleared"] and cat[0]["tiers"][1]["unlocked"]
    assert cat[1]["tiers"][0]["unlocked"] and not cat[2]["tiers"][0]["unlocked"]
    sim=ok(c.post("/api/simulate",json={**base,"count":3}))
    assert sim["rewards"] is False
    assert len(ok(c.get("/api/gear"))["items"])==2
    # A separate account sees neither progress nor equipment.
    with httpx.Client(base_url=URL,timeout=30,trust_env=False) as other:
        o=ok(other.post("/api/auth/register",json={"username":"boss-other","password":"testing-password"}))
        other.headers["X-UD-Profile"]=o["id"]
        assert not ok(other.get("/api/bosses"))["bosses"][1]["tiers"][0]["unlocked"]
        assert ok(other.get("/api/gear"))["items"]==[]
        assert other.get("/api/battles/"+b["id"]).status_code==404
print("PASS boss HTTP: locks, fixed controls, three phase gates, first-clear progress, exclusive gear, idempotent rewards, simulation no loot, account isolation")
