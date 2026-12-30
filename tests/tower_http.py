"""Real API smoke: fixed tower progression, duplicate wins, tokens and portable profile."""
import os
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18071")
def ok(response):
    response.raise_for_status()
    return response.json()
def profile(c,name,mode="sandbox"):
    a=ok(c.post("/api/auth/register",json={"username":name,"password":"testing-password","game_mode":mode}))
    c.headers["X-UD-Profile"]=a["id"]
    ok(c.patch("/api/settings",json={"comfy_mode":"mock"}))
    return a
def battle(c,members,floor):
    return ok(c.post("/api/battles",json={"members":members,"mode":"tower","tower_floor":floor,"control":"auto"}))
def finish(c,b):
    b=ok(c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":b.get("revision",0)}))
    assert b["status"]=="complete" and b["winner"]=="A"
    return b
with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=profile(c,"tower-http-sandbox")
    ok(c.post("/api/examples"))
    roster=ok(c.get("/api/characters?sort=power&limit=5"))["characters"]
    members=[]
    for char in roster:
        cid=char["id"];members.append(cid)
        ok(c.patch("/api/characters/"+cid,json={"rank":6,"level":90}))
    cat=ok(c.get("/api/tower"))
    assert cat["highest_floor"]==0 and cat["total"]==40
    base={"members":members,"mode":"tower","tower_floor":1,"control":"auto"}
    assert c.post("/api/battles",json={**base,"tower_floor":2}).status_code==409
    assert c.post("/api/battles",json={**base,"seed":12}).status_code==422
    assert c.post("/api/battles",json={**base,"control":"both"}).status_code==422
    one=battle(c,members,1);duplicate=battle(c,members,1)
    assert one["seed"]==duplicate["seed"] and one["tower"]["first_attempt"]
    assert c.post("/api/battles/"+one["id"]+"/move",json={"ability":"wait"}).status_code==422
    won=finish(c,one)
    assert won["rewards"]["first_clear"] and won["tower_eligible"]
    after=ok(c.get("/api/auth/me"))["points"]
    replay=finish(c,duplicate)
    assert replay["rewards"]["practice"] and not replay["rewards"]["first_clear"] and not replay["tower_eligible"]
    assert replay["rewards"]["promotion"]==replay["rewards"]["training"]==replay["rewards"]["xp"]==0
    assert ok(c.get("/api/auth/me"))["points"]==after
    for floor in range(2,6):won=finish(c,battle(c,members,floor))
    assert won["tower_floor"]==5 and len(won["rewards"]["loot"])==1
    assert won["rewards"]["loot"][0]["set_id"]=="summit_vanguard" and not won["rewards"]["tokens"]
    assert ok(c.get("/api/tower"))["highest_floor"]==5
    assert ok(c.post("/api/battles/"+won["id"]+"/move",json={"auto":True,"steps":1000}))["rewards"]==won["rewards"]
    replay=finish(c,battle(c,members,5))
    assert replay["rewards"]["practice"] and not replay["rewards"]["loot"]
    assert len(ok(c.get("/api/gear"))["items"])==1
    # Another profile cannot view tower progress or battles. User-owned portable import preserves unlocked floors.
    export=c.post("/api/portable/export",json={"kind":"profile"});export.raise_for_status()
    with httpx.Client(base_url=URL,timeout=60,trust_env=False) as other:
        profile(other,"tower-http-portable")
        assert ok(other.get("/api/tower"))["highest_floor"]==0 and other.get("/api/battles/"+won["id"]).status_code==404
        imported=other.post("/api/portable/import",files={"file":("tower-profile.zip",export.content,"application/zip")});imported.raise_for_status()
        assert ok(other.get("/api/tower"))["highest_floor"]==5 and len(ok(other.get("/api/gear"))["items"])==1
    print("PASS Sandbox Tower HTTP: locks, fixed seed, first-clear race, five floors, exclusive gear, no replay payout, portable unlocks/account isolation")

with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=profile(c,"tower-http-progression","progression")
    # Test fixture only: seed a developed roster directly in the isolated test DB
    # instead of circumventing the real Progression API's manual-editor restriction.
    from ud.db import Session,Character
    from ud.rpg import foundation,finalize,local_bio
    ids=[]
    with Session() as db:
        for i,cl in enumerate(("brawler","medic","hacker","marksman","bodyguard")):
            b=foundation(500+i,"custom",{"rank":6,"archetype":cl});b["level"]=90
            st=finalize(b,local_bio(b))
            row=Character(owner=a["id"],name=f"Fixture {i}",rank=6,level=90,archetype=cl,state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
    assert a["recruit_tokens"]["standard"]==10
    odds=ok(c.post("/api/battles/token-odds",json={"members":ids,"mode":"tower","tower_floor":1,"control":"auto"}))
    assert odds["odds"] is None
    for f in range(1,6):won=finish(c,battle(c,ids,f))
    assert won["rewards"]["tokens"]=={"elite":1}
    wallet=ok(c.get("/api/auth/me"))["recruit_tokens"]
    assert wallet["standard"]==10 and wallet["elite"]==1 and sum(wallet.values())==11
    replay=finish(c,battle(c,ids,5))
    assert replay["rewards"]["practice"] and not replay["rewards"]["tokens"]
    assert ok(c.get("/api/auth/me"))["recruit_tokens"]==wallet
    print("PASS Progression Tower HTTP: deterministic milestone token only, no random rolls or repeat rewards")
