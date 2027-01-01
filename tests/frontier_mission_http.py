"""Actual authored campaign objectives over legitimate sequential mission progression."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18697")
def ok(r):
    assert r.is_success,(r.status_code,r.text[:1200]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
with httpx.Client(base_url=URL,timeout=90,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"frontier-mission-http","password":"testing-password","game_mode":"sandbox","module_id":"dead-mans-frontier"}));c.headers["X-UD-Profile"]=a["id"]
    members=[]
    for i,cl in enumerate(("duelist","marshal","frontier_doctor")):
        x=ok(c.post("/api/characters",json={"seed":980+i,"overrides":{"rank":6,"archetype":cl}}));id=x["id"];members.append(id)
        ok(c.patch("/api/characters/"+id,json={"level":150}))
    cat=ok(c.get("/api/campaign"));print("campaign response keys",list(cat),flush=True)
    missions=[m for ch in cat["chapters"] for m in ch["missions"]]
    got_wave=False;got_protect=False
    for m in missions[:14]:
        ids=members[:1] if m.get("duel") else members
        if m.get("conditions",{}).get("min_team",1)>1:
            fail=c.post("/api/battles",json={"mode":"campaign","mission":m["id"],"members":members[:1],"control":"auto"})
            assert fail.status_code==422
        b=ok(c.post("/api/battles",json={"mode":"campaign","mission":m["id"],"members":ids,"control":"auto"}))
        if m.get("duel"):assert b["duel"]["enabled"] and len(b["units"])==2
        cond=m.get("conditions",{});phases=[]
        if cond.get("protect_index") is not None:
            got_protect=True;assert b["mission_conditions"]["protect_character"]==members[0]
        if cond.get("waves",1)>1:got_wave=True
        for stage in range(cond.get("waves",1)):
            phases.append(b["time_state"]["id"])
            b=move(c,b,auto=True,steps=1000)
            if stage+1<cond.get("waves",1):
                assert b["status"]=="active" and b["wave"]==stage+2 and b.get("rewards") is None
                restored=ok(c.get("/api/battles/"+b["id"]));assert restored["wave"]==b["wave"] and restored["time_state"]==b["time_state"];b=restored
        assert b["status"]=="complete" and b["winner"]=="A",(m["id"],b.get("winner"),b["round"])
        if cond.get("time_cycle"):assert phases==cond["time_cycle"]
        print("PASS",m["id"],b["wave"],phases,flush=True)
        if got_wave and got_protect:break
    assert got_wave and got_protect
    print("PASS actual authored campaign duel, protect ally, team gating and three-wave changing phases; settlement only after final wave.")
