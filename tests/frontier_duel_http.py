"""Public HTTP tactical duel, scene/time snapshot and ordinary battle regression."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18696")
def ok(r):
    assert r.is_success,(r.status_code,r.text[:1000]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"frontier-duel-http","password":"testing-password","game_mode":"sandbox","module_id":"dead-mans-frontier"}));c.headers["X-UD-Profile"]=a["id"]
    ch=ok(c.post("/api/characters",json={"seed":871,"overrides":{"rank":3,"archetype":"duelist"}}));id=ch["id"]
    ch=ok(c.patch("/api/characters/"+id,json={"level":25}))
    other=ok(c.post("/api/characters",json={"seed":872,"overrides":{"rank":3,"archetype":"marshal"}}));oid=other["id"]
    other=ok(c.patch("/api/characters/"+oid,json={"level":25}))
    bad=c.post("/api/battles",json={"members":[id,oid],"mode":"duel"});assert bad.status_code==422
    b=ok(c.post("/api/battles",json={"members":[id],"opponents":[oid],"mode":"duel","control":"both","background":"duel_square"}))
    assert b["duel"]["phase"]=="decision" and b["time_state"]["id"]
    phase=b["time_state"];unit=next(u for u in b["units"] if u["character"]==id)
    assert set(unit["resources"])>={"resolve","dread"}
    act=b["active"];b=move(c,b,ability="duel_focus",target=act)
    assert b["duel"]["stances"][act]["focus"] and b["duel"]["phase"]=="decision"
    assert b["time_state"]==phase
    act=b["active"];b=move(c,b,ability="duel_guard",target=act)
    assert b["duel"]["stances"][act]["guard"]
    b=ok(c.get("/api/battles/"+b["id"]));assert b["duel"]["stances"][act]["guard"] and b["time_state"]==phase
    b=move(c,b,auto=True,steps=1000)
    assert b["status"]=="complete" and b["duel"]["phase"]=="complete" and b["rewards"]["practice"]
    # Conventional team encounters remain standard, temporal state still game-controlled.
    b=ok(c.post("/api/battles",json={"members":[id,oid],"mode":"arena","rank":1,"level":1,"size":2,"control":"auto"}))
    assert len(b["units"])==4 and not b.get("duel") and b["time_state"]["id"]
    end=move(c,b,auto=True,steps=1000);assert end["status"]=="complete"
    bounties=ok(c.get("/api/bounties"))["bounties"]
    duel=next(x for x in bounties if x.get("duel"))
    assert duel["size"]==1
    bad=c.post("/api/battles",json={"members":[id,oid],"mode":"bounty","bounty_id":duel["id"],"control":"auto"})
    assert bad.status_code==422
    b=ok(c.post("/api/battles",json={"members":[id],"mode":"bounty","bounty_id":duel["id"],"control":"auto"}))
    assert b["duel"]["enabled"] and len(b["units"])==2
    end=move(c,b,auto=True,steps=1000);assert end["status"]=="complete"
    if end["winner"]=="A":
        b=ok(c.post("/api/battles",json={"members":[id],"mode":"bounty","bounty_id":duel["id"],"control":"auto"}))
        end2=move(c,b,auto=True,steps=1000)
        assert not end2["rewards"].get("first_clear")
    print("PASS actual Frontier HTTP: invalid team refused, tactical moves persisted, temporal state, duel settlement and ordinary team battle.")
