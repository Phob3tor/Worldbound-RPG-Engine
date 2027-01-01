"""Actual API regression: HP-free mission, single settlement, no farming."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18752")
WORLD="embers_of_resistance"
def ok(r):assert r.is_success,(r.status_code,r.text[:1300]);return r.json()
def move(c,b,ability=None,auto=False):
    return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),"ability":ability,"auto":auto,"steps":1000 if auto else 1}))
def wallet(c):
    p=ok(c.get("/api/auth/me"));return {k:p[k] for k in ("points","training","recruit_tokens")}
with httpx.Client(base_url=URL,timeout=120,trust_env=False) as c:
    p=ok(c.post("/api/auth/register",json={"username":"embers-support-http","password":"testing-password","game_mode":"sandbox","module_id":WORLD}));c.headers["X-UD-Profile"]=p["id"]
    members=[]
    for i,cl in enumerate(("field_medic","teacher","radio_operator","humanitarian")):
        x=ok(c.post("/api/characters",json={"seed":4061+i,"overrides":{"rank":3,"archetype":cl}}));members.append(x["id"])
    x=ok(c.get("/api/campaign"));mission=next(m for ch in x["chapters"] for m in ch["missions"] if m.get("conditions",{}).get("humanitarian") and m["unlocked"])
    payload={"members":members[:2],"mode":"campaign","mission":mission["id"],"control":"auto"}
    before=wallet(c);a=ok(c.post("/api/battles",json=payload));b=ok(c.post("/api/battles",json={**payload,"members":members[2:]}))
    hp={u["id"]:u["hp"] for u in a["units"]};assert a["operation"]["negotiation"] and a["mission_conditions"]["humanitarian"] and a["team_support"]
    a=move(c,a,auto=True);assert a["status"]=="complete" and a["winner"]=="A" and hp=={u["id"]:u["hp"] for u in a["units"]}
    assert not any(e["kind"] in ("damage","heal","down") for e in a["log"])
    after=wallet(c);assert after!=before and not a["rewards"].get("practice")
    b=move(c,b,auto=True);assert b["status"]=="complete" and b["rewards"]["practice"] and b["humanitarian_repeat"] and wallet(c)==after
    assert move(c,b,auto=True)["rewards"]==b["rewards"] and wallet(c)==after
    assert c.post("/api/battles",json=payload).status_code==409
    assert ok(c.get("/api/farming",params={"mission":mission["id"]}))["cleared"] is False
    assert c.post("/api/farming",json={"mission":mission["id"],"members":members[:2],"count":3}).status_code==409
    assert wallet(c)==after
    print("PASS actual HTTP: humanitarian no HP change, first completion only, pre-existing concurrent snapshot no repeated reward, repeated move idempotent, replay start and farming rejected.")
