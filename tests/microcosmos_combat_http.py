"""Public HTTP integration for authored abstract resource and token rules."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18695")
def ok(r):
    assert r.is_success,(r.status_code,r.text[:1200]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"micro-combat-http","password":"testing-password","game_mode":"sandbox","module_id":"microcosmos"}));c.headers["X-UD-Profile"]=a["id"]
    defs=ok(c.get("/api/content"))["abilities"]
    skills=[a for a in defs if "replicator" in a.get("classes",[]) and any(e["op"]=="summon" for e in a["effects"])]
    assert skills
    ch=ok(c.post("/api/characters",json={"seed":871,"overrides":{"rank":6,"archetype":"replicator"}}))
    id=ch["id"];ch=ok(c.patch("/api/characters/"+id,json={"level":120}))
    choices=[x for x in skills if x["rank"]<=ch["rank"] and x["level"]<=ch["level"] and not x.get("factions") and not x.get("species")]
    assert choices
    skill=next((x for x in choices if x["id"] in ch["state"]["abilities"]),choices[0])
    if skill["id"] not in ch["state"]["abilities"]:
        b=ok(c.post("/api/battles",json={"members":[id],"rank":1,"level":1,"size":1,"control":"auto"}))
        assert move(c,b,auto=True,steps=1000)["winner"]=="A"
        ch=ok(c.post("/api/characters/"+id+"/learn",json={"ability":skill["id"]}))
    ch=ok(c.patch("/api/characters/"+id,json={"loadout":[skill["id"]]}))
    b=ok(c.post("/api/battles",json={"members":[id],"rank":3,"level":35,"size":3,"control":"A"}))
    u=next(u for u in b["units"] if u["character"]==id);assert u.get("resource_ap_mode")=="both" and all(p["regen_timing"]=="round" for p in u["resources"].values())
    for _ in range(10):
        if b["active"]=="A0" and any(a["id"]==skill["id"] for a in b["available"]):break
        b=move(c,b,auto=True,steps=1)
    else:raise AssertionError("Support skill not available")
    b=move(c,b,ability=skill["id"],target="A0")
    created=[u for u in b["units"] if u.get("summon") and u["side"]=="A"]
    assert created and all(u["character"] is None and u["duration_remaining"]>0 and u["lifetime"]=="rounds" and u["summon_order"]=="after_owner" for u in created)
    assert b["summon_limits"]["max_total_per_owner"]==3
    assert any(e["kind"]=="resource" and e.get("delta",0)<0 for e in b["log"]) and any(e["kind"]=="summon" for e in b["log"])
    end=move(c,b,auto=True,steps=1000)
    assert end["status"]=="complete" and end["combat_report"]
    assert ok(c.get("/api/characters"))["total"]==1
    print("PASS Microcosmos actual HTTP: round resources, dual payment, bounded support creation/order/lifetime, settlement and no roster creation.")
