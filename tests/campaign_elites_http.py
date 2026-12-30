"""Actual app endpoints with isolated fixture of a late-game v1.6 profile."""
import os,time,httpx
from sqlalchemy import select
from ud.db import Session,Entry,Character
from ud.content import ATTRS,read
from ud.rpg import foundation,finalize,local_bio

BASE=os.environ["UD_TEST_URL"]
with httpx.Client(base_url=BASE,timeout=60,trust_env=False) as c:
    profile=c.post("/api/auth/register",json={"username":"campaign-expansion","password":"test-password-123","game_mode":"sandbox"}).raise_for_status().json()
    owner=profile["id"];c.headers["X-UD-Profile"]=owner
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    # Existing level-cap trained characters and old campaign completion are fixture data only.
    with Session() as db:
        ids=[]
        for i,cl in enumerate(["bodyguard","medic","marksman","hacker","brawler"]):
            b=foundation(5000+i,"custom",{"rank":6,"archetype":cl});b["level"]=150;b["training"]={a:25 for a in ATTRS}
            s=finalize(b,local_bio(b))
            row=Character(owner=owner,name=cl,rank=6,level=150,archetype=cl,state=s)
            db.add(row);db.flush();ids.append(row.id)
        legacy=[m["id"] for ch in read("campaign")[:5] for m in ch["missions"]]
        db.add(Entry(owner=owner,kind="progress",name="Campaign progress",data={"completed":legacy[:-1]}));db.commit()
    def payload(mid,**extra):return {"members":ids,"mode":"campaign","mission":mid,"control":"auto",**extra}
    assert c.post("/api/battles",json=payload("ivory_1")).status_code==409
    # Simulate the existence of an old final mission clear, rather than retest legacy progression.
    with Session() as db:
        p=db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind=="progress"));p.data={"completed":legacy};db.commit()
    fs=c.get("/api/campaign").raise_for_status().json()
    assert len(fs["chapters"])==7 and fs["completed"]==legacy and fs["chapters"][5]["missions"][0]["unlocked"]
    assert c.post("/api/battles",json=payload("ivory_2")).status_code==409
    assert c.post("/api/farming",json={"mission":"ivory_1","members":ids,"count":1}).status_code==409
    assert c.post("/api/battles",json=payload("ivory_1",control="both")).status_code==422
    assert c.post("/api/mission-backgrounds/queue",json={"keys":["campaign:ivory_1"],"width":512}).raise_for_status().json()["added"]==1
    for _ in range(160):
        scenes=c.get("/api/mission-backgrounds/map").raise_for_status().json()["assets"]
        if scenes.get("campaign:ivory_1"):break
        time.sleep(.25)
    assert scenes.get("campaign:ivory_1")
    assert c.post("/api/enemy-portraits/queue",json={}).raise_for_status().json()["added"]>0
    with Session() as db:
        from ud.enemy_portraits import KIND
        queued=list(db.scalars(select(Entry).where(Entry.owner==owner,Entry.kind==KIND)))
        row=next(x for x in queued if x.data["key"]=="campaign:ivory_1:0")
        assert "cream tailored coat and silver brooch" in row.data["prompt"] and row.data["label"]=="Edda Marlow"
    c.post("/api/enemy-portraits/cancel").raise_for_status()
    for ch in fs["chapters"][5:]:
        for m in ch["missions"]:
            body=payload(m["id"],difficulty="easy",max_rounds=1)
            loot=c.post("/api/battles/loot-odds",json=body).raise_for_status().json()
            b=c.post("/api/battles",json=body).raise_for_status().json()
            assert b["difficulty"]==m["difficulty"] and b["round_limit"]==m["round_limit"] and b["campaign_elite"]
            assert not b.get("boss_id") and [x["name"] for x in b["units"] if x["side"]=="B"]==[x["name"] for x in m["encounter"]]
            if m["id"]=="ivory_1":assert b["background_media"]==scenes["campaign:ivory_1"]
            if m.get("boss"):assert b["boss"]["phase"]==1
            r=c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000}).raise_for_status().json()
            assert r["winner"]=="A" and r["status"]=="complete", (m["id"],r["winner"],r["round"])
            assert r["rewards"]["promotion"]==m["reward"] and r["rewards"]["loot"] and loot
            if m.get("boss"):assert r["boss"]["phase"]==3 and r["boss"]["defeated"]
            print(m["id"],r["round"],"rounds",flush=True)
    state=c.get("/api/campaign").raise_for_status().json()
    assert len(state["completed"])==23
    farm=c.post("/api/farming",json={"mission":"ivory_1","members":ids,"count":1,"max_rounds":1,"difficulty":"easy"}).raise_for_status().json()
    for _ in range(160):
        farm=c.get("/api/farming/"+farm["id"]).raise_for_status().json()
        if farm["status"] not in ("queued","running"):break
        time.sleep(.25)
    assert farm["completed"]==1 and farm["rewards"]["wins"]==1,farm
    print("PASS 8 elite campaigns unlocked sequentially, fixed enemies/AI/difficulty/rounds, two phased bosses, real loot preview and grant, mock scene and queued matching portrait, real farming clear-gate and victory")
