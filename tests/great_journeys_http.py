"""Actual owner-scoped HTTP, terminal idempotence, auto unlock and portable restore."""
import os,httpx,json,zipfile,io
from contextlib import contextmanager
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18762")
WORLD="great_expedition"
def ok(r):assert r.is_success,(r.status_code,r.text[:2200]);return r.json()
@contextmanager
def client(name):
    with httpx.Client(base_url=URL,timeout=180,trust_env=False) as c:
        p=ok(c.post("/api/auth/register",json={"username":name,"password":"testing-password","game_mode":"sandbox","module_id":WORLD}));c.headers["X-UD-Profile"]=p["id"];yield c
def choose(c,b,choice):
    return ok(c.post("/api/journeys/"+b["id"]+"/choose",json={"choice":choice,"revision":b["revision"]}))
def complete(c,b):
    while b["status"]=="active":
        ev=b["event"];available=[x for x in ev["choices"] if x["available"]]
        if ev.get("puzzle"):
            # Explicitly solve the invented, visible alternating pattern.
            word=ev["puzzle"]["question"].split(": ",1)[1].split(",")[1].strip()
            a=next(x for x in available if x["name"].casefold()==word.casefold())
        else:a=next((x for x in available if x["id"]=="specialist"),None) or next((x for x in available if x["id"]=="document"),None) or next(x for x in available if x["safe"])
        b=choose(c,b,a["id"])
    return b
def wallet(c):
    p=ok(c.get("/api/auth/me"));return {k:p[k] for k in ("points","training","recruit_tokens")}
def museum(c):
    x=ok(c.get("/api/museum"));return x.get("artifacts",[])
with client("great-journeys-http") as c:
    members=[]
    for i,cl in enumerate(("quartermaster","navigator","archaeologist","linguist","expedition_medic","historian","occult_scholar")):
        x=ok(c.post("/api/characters",json={"seed":4061+i,"overrides":{"rank":5,"archetype":cl}}));members.append(x["id"])
        ok(c.patch("/api/characters/"+x["id"],json={"level":60}))
    cat=ok(c.get("/api/journeys"));assert len(cat["regions"])==12 and len(cat["stages"])==9
    region=next(x for x in cat["regions"] if x["unlocked"])["id"];base={"region":region,"members":members[:5]}
    assert c.post("/api/journeys",json={**base,"auto":True}).status_code==409
    prep=ok(c.post("/api/journeys/prepare",json=base));assert sum(prep["recommended"].values())<=prep["capacity"]
    preset=ok(c.post("/api/journeys/presets/save",json={"name":"Test preparation",**base,"supplies":prep["recommended"]}))
    before=wallet(c);b=ok(c.post("/api/journeys",json={**base,"supplies":prep["recommended"]}))
    assert b["stage"]==0 and "seed" not in b and "itinerary" not in b and all("answer" not in x for x in b["event"]["choices"])
    assert c.post("/api/journeys",json=base).status_code==409
    assert set(members[:5])<=set(ok(c.get("/api/expeditions/busy"))["members"])
    old=b["revision"];b=choose(c,b,"careful");assert b["stage"]==1
    assert c.post("/api/journeys/"+b["id"]+"/choose",json={"choice":"careful","revision":old}).status_code==409
    b=complete(c,b)
    # A finite unsuccessful run can be retried; an initial successful run
    # requires no perfect specialist composition.
    for _ in range(3):
        if b["status"]=="complete":break
        b=complete(c,ok(c.post("/api/journeys",json=base)))
    assert b["status"]=="complete" and b["stage"]==9 and b["reward"]["artifact"]["id"]
    after=wallet(c);assert after!=before
    assert b["reward"]==choose(c,b,"careful")["reward"] and wallet(c)==after
    assert len(museum(c))==1
    cat=ok(c.get("/api/journeys"));assert any(x["id"]==region and x["auto_unlocked"] for x in cat["regions"])
    # Save an active snapshot and leave it mid-stage, then export both
    # completed receipt and preset to a fresh profile.
    active=ok(c.post("/api/journeys",json={"region":region,"members":members[5:]}));active=choose(c,active,"careful")
    archive=c.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    with client("great-journeys-restore") as other:
        assert other.get("/api/journeys/"+active["id"]).status_code==404
        result=ok(other.post("/api/portable/import",files={"file":("great-profile.zip",archive,"application/zip")}))
        d=ok(other.get("/api/journeys"));assert len(d["active"])==1 and len(d["presets"])==1
        copied=d["active"][0];history=next(x for x in d["history"] if x["status"]=="complete")
        assert copied["id"]!=active["id"] and set(copied["members"]).isdisjoint(active["members"]) and copied["stage"]==active["stage"]
        assert [x["id"] for x in copied["party"]]==copied["members"]
        assert copied["history"]==active["history"] and copied["supplies"]==active["supplies"]
        assert history["reward"]["artifact"]["id"]!=b["reward"]["artifact"]["id"] and any(x["id"]==history["reward"]["artifact"]["id"] for x in museum(other))
        assert set(d["presets"][0]["members"]).isdisjoint(preset["members"])
        continued=choose(other,copied,"careful");assert continued["stage"]==2
        ok(other.post("/api/journeys/"+continued["id"]+"/cancel",json={}))
    ok(c.post("/api/journeys/"+active["id"]+"/cancel",json={}))
    auto=ok(c.post("/api/journeys",json={**base,"auto":True}));assert auto["status"] in ("complete","failed") and auto["stage"]==9
    if auto["status"]=="complete":assert auto["reward"]["artifact"]["id"]!=b["reward"]["artifact"]["id"]
    print("PASS real HTTP: first interactive completion + separate artifact, one-time receipt, stale-step conflict, roster assignment, automation unlocked only by clear; portable active/complete/preset and remapped artifact receipt, cross-account isolation and resumed step.")
