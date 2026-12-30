"""Public HTTP smoke for a real installed Arcane Realms module (isolated server)."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18087")
def ok(r):
    assert r.is_success,(r.status_code,r.text[:1000]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"arcane-summon-http","password":"testing-password","game_mode":"sandbox","module_id":"arcane-realms"}));c.headers["X-UD-Profile"]=a["id"]
    defs=ok(c.get("/api/content"))["abilities"]
    summon_skills=[a for a in defs if "summoner" in a.get("classes",[]) and any(e["op"]=="summon" for e in a["effects"])]
    assert summon_skills
    ch=ok(c.post("/api/characters",json={"seed":871,"overrides":{"rank":6,"archetype":"summoner","faction_id":"humans"}}))
    id=ch["id"];ch=ok(c.patch("/api/characters/"+id,json={"level":120}))
    # Earn training through the regular sandbox battle loop if the selected summon skill isn't already learned.
    choices=[x for x in summon_skills if x["rank"]<=ch["rank"] and x["level"]<=ch["level"] and not x.get("factions") and not x.get("species")]
    assert choices
    skill=next((x for x in choices if x["id"] in ch["state"]["abilities"]),choices[0])
    if skill["id"] not in ch["state"]["abilities"]:
        b=ok(c.post("/api/battles",json={"members":[id],"rank":1,"level":1,"size":1,"control":"auto"}))
        assert move(c,b,auto=True,steps=1000)["winner"]=="A"
        ch=ok(c.post("/api/characters/"+id+"/learn",json={"ability":skill["id"]}))
    ch=ok(c.patch("/api/characters/"+id,json={"loadout":[skill["id"]]}))
    b=ok(c.post("/api/battles",json={"members":[id],"rank":4,"level":40,"size":3,"control":"A"}))
    assert next(u for u in b["units"] if u["character"]==id)["resources"]
    for _ in range(10):
        if b["active"]=="A0" and any(a["id"]==skill["id"] for a in b["available"]):break
        b=move(c,b,auto=True,steps=1)
    else:raise AssertionError("Summon skill did not become available")
    b=move(c,b,ability=skill["id"],target="A0")
    created=[u for u in b["units"] if u.get("summon")]
    assert created and all(u["character"] is None and u["duration_remaining"]>0 for u in created)
    assert all(any(a.startswith("summon_skill_") for a in u["abilities"]) for u in created if u["side"]=="A")
    assert any(e["kind"]=="resource" for e in b["log"]) and any(e["kind"]=="summon" for e in b["log"])
    end=move(c,b,auto=True,steps=1000)
    assert end["status"]=="complete" and end["combat_report"]
    assert ok(c.get("/api/characters"))["total"]==1
    print("PASS Arcane actual HTTP: parallel pools, paid summon skill, temporary companion signature ability, completed combat and no roster creation.")
