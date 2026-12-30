"""Actual HTTP entrypoint: daily boss phases/affinities, weekly restrictions/receipt."""
import os
from datetime import date,timedelta
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18083")
def ok(r):
    r.raise_for_status();return r.json()
def profile(c,name):
    a=ok(c.post("/api/auth/register",json={"username":name,"password":"testing-password","game_mode":"sandbox"}))
    c.headers["X-UD-Profile"]=a["id"]
    ok(c.patch("/api/settings",json={"comfy_mode":"mock"}));return a
def finish(c,b):
    b=ok(c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":b.get("revision",0)}))
    assert b["status"]=="complete" and b["winner"]=="A",b.get("winner")
    return b
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    profile(c,"challenge-http")
    ok(c.post("/api/examples"))
    members=[]
    for char in ok(c.get("/api/characters?sort=power&limit=5"))["characters"]:
        members.append(char["id"]);ok(c.patch("/api/characters/"+char["id"],json={"rank":6,"level":120}))
    catalog=ok(c.get("/api/challenges"))
    daily,weekly=catalog["groups"];d=daily["challenges"][0];limited,affiliation=weekly["challenges"]
    assert daily["completed"]==weekly["completed"]==0 and weekly["expires"]>=daily["expires"]
    base={"members":members,"control":"auto","mode":d["mode"],"challenge_id":d["id"]}
    assert c.post("/api/battles",json={**base,"control":"both"}).status_code==422
    assert c.post("/api/battles",json={**base,"seed":123}).status_code==422
    yesterday=(date.fromisoformat(daily["period"])-timedelta(days=1)).isoformat()
    assert c.post("/api/battles",json={**base,"challenge_id":"daily_boss:"+yesterday+":boss"}).status_code==409
    assert c.post("/api/battles",json={**base,"mode":"weekly_challenge","challenge_id":limited["id"]}).status_code==422
    assert c.post("/api/battles",json={**base,"members":members[:1],"mode":"weekly_challenge","challenge_id":affiliation["id"]}).status_code==422
    first=ok(c.post("/api/battles",json=base));duplicate=ok(c.post("/api/battles",json=base))
    assert first["boss"]["phase"]==1 and first["challenge"]["resistances"]==d["resistances"]
    assert first["seed"]==duplicate["seed"]
    won=finish(c,first);assert won["boss"]["defeated"] and won["challenge_eligible"]
    assert won["rewards"]["first_clear"] and len(won["rewards"]["loot"])==2 and won["rewards"]["loot"][0]["set_id"]==d["set_id"]
    assert not won["rewards"]["tokens"]
    before=ok(c.get("/api/auth/me"));replay=finish(c,duplicate)
    assert replay["rewards"]["practice"] and not replay["challenge_eligible"] and not replay["rewards"]["loot"]
    after=ok(c.get("/api/auth/me"));assert before["points"]==after["points"] and before["training"]==after["training"]
    assert ok(c.get("/api/challenges"))["groups"][0]["completed"]==1
    # Export receipt as part of normal profile; importing into a new account should preserve it.
    export=c.post("/api/portable/export",json={"kind":"profile"});export.raise_for_status()
    with httpx.Client(base_url=URL,timeout=60,trust_env=False) as other:
        profile(other,"challenge-http-import")
        assert ok(other.get("/api/challenges"))["groups"][0]["completed"]==0
        imported=other.post("/api/portable/import",files={"file":("challenge-profile.zip",export.content,"application/zip")});imported.raise_for_status()
        assert ok(other.get("/api/challenges"))["groups"][0]["completed"]==1
    print("PASS Challenge HTTP: actual daily boss phases, fixed resistances, weekly roster rule rejection, idempotent first clear, portable receipt.")
