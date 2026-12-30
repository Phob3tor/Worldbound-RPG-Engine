"""Actual HTTP entry points: earned-currency market, daily bounties, portable receipts."""
import copy
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
import httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18081")

def ok(r):
    r.raise_for_status()
    return r.json()

def profile(c,name,mode="sandbox"):
    a=ok(c.post("/api/auth/register",json={"username":name,"password":"testing-password","game_mode":mode}))
    c.headers["X-UD-Profile"]=a["id"]
    ok(c.patch("/api/settings",json={"comfy_mode":"mock"}))
    return a

def finish(c,b):
    b=ok(c.post("/api/battles/"+b["id"]+"/move",json={"auto":True,"steps":1000,"revision":b.get("revision",0)}))
    assert b["status"]=="complete" and b["winner"]=="A",b.get("winner")
    return b

def fight(c,members,id):
    return ok(c.post("/api/battles",json={"members":members,"mode":"bounty","bounty_id":id,"control":"auto"}))

with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=profile(c,"daily-http-sandbox")
    ok(c.post("/api/examples"))
    roster=ok(c.get("/api/characters?sort=power&limit=5"))["characters"]
    members=[]
    for char in roster:
        cid=char["id"];members.append(cid)
        ok(c.patch("/api/characters/"+cid,json={"rank":6,"level":120}))
    catalog=ok(c.get("/api/market"));day=catalog["day"]
    assert len(catalog["offers"])==4 and not any(o["kind"]=="token" for o in catalog["offers"])
    basic=next(o for o in catalog["offers"] if o["slot"]=="gear_basic")
    assert c.post("/api/market/buy",json={"offer_id":basic["id"]}).status_code==409
    assert c.post("/api/market/buy",json={"offer_id":day+":token_standard"}).status_code==409
    # Earn the displayed cost by winning ordinary fights, not manual wallet mutation.
    for _ in range(8):
        me=ok(c.get("/api/auth/me"))
        if me["points"]>=basic["cost"]["promotion"] and me["training"]>=basic["cost"]["training"]:break
        finish(c,ok(c.post("/api/battles",json={"members":members,"mode":"arena","rank":4,"level":35,"size":3,"control":"auto","difficulty":"hard"})))
    before=ok(c.get("/api/auth/me"))
    gear_before=ok(c.get("/api/gear"))["total"]
    # Two simultaneous clicks cannot both buy a stock-one offer.
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses=list(pool.map(lambda _:c.post("/api/market/buy",json={"offer_id":basic["id"]}),range(2)))
    assert sorted(r.status_code for r in responses)==[200,409]
    receipt=next(r.json() for r in responses if r.status_code==200)
    item=receipt["reward"]["gear"]
    assert item["bonuses"]==basic["item"]["bonuses"] and item["source"]["market_day"]==day
    after=ok(c.get("/api/auth/me"))
    assert after["points"]==before["points"]-basic["cost"]["promotion"]
    assert after["training"]==before["training"]-basic["cost"]["training"]
    assert ok(c.get("/api/gear"))["total"]==gear_before+1
    assert next(o for o in ok(c.get("/api/market"))["offers"] if o["slot"]=="gear_basic")["remaining"]==0
    yesterday=(date.fromisoformat(day)-timedelta(days=1)).isoformat()
    assert c.post("/api/market/buy",json={"offer_id":yesterday+":gear_basic"}).status_code==409
    cat=ok(c.get("/api/bounties"))
    assert cat["day"]==day and len(cat["bounties"])==3 and cat["completed"]==0
    street=cat["bounties"][0]
    base={"members":members,"mode":"bounty","bounty_id":street["id"],"control":"auto"}
    assert c.post("/api/battles",json={**base,"control":"both"}).status_code==422
    assert c.post("/api/battles",json={**base,"seed":123}).status_code==422
    assert c.post("/api/battles",json={**base,"bounty_id":yesterday+":street"}).status_code==409
    one=fight(c,members,street["id"]);duplicate=fight(c,members,street["id"])
    assert one["seed"]==duplicate["seed"] and one["bounty"]["archetypes"]==street["archetypes"]
    assert c.post("/api/battles/"+one["id"]+"/move",json={"ability":"wait"}).status_code==422
    won=finish(c,one)
    assert won["bounty_eligible"] and won["rewards"]["first_clear"] and won["rewards"]["loot"][0]["set_id"]=="rivals_mark"
    before=ok(c.get("/api/auth/me"));replay=finish(c,duplicate)
    assert replay["rewards"]["practice"] and not replay["bounty_eligible"] and not replay["rewards"]["loot"]
    after=ok(c.get("/api/auth/me"));assert before["points"]==after["points"] and before["training"]==after["training"]
    assert ok(c.get("/api/bounties"))["completed"]==1
    assert not finish(c,fight(c,members,street["id"]))["rewards"]["first_clear"]
    sim=ok(c.post("/api/simulate",json={**base,"count":2}))
    assert not sim["rewards"] and ok(c.get("/api/bounties"))["completed"]==1
    export=c.post("/api/portable/export",json={"kind":"profile"});export.raise_for_status()
    with httpx.Client(base_url=URL,timeout=60,trust_env=False) as other:
        profile(other,"daily-http-portable")
        assert ok(other.get("/api/bounties"))["completed"]==0
        assert next(o for o in ok(other.get("/api/market"))["offers"] if o["slot"]=="gear_basic")["remaining"]==1
        imported=other.post("/api/portable/import",files={"file":("daily-profile.zip",export.content,"application/zip")});imported.raise_for_status()
        assert ok(other.get("/api/bounties"))["completed"]==1
        assert next(o for o in ok(other.get("/api/market"))["offers"] if o["slot"]=="gear_basic")["remaining"]==0
        assert other.get("/api/battles/"+won["id"]).status_code==404
    print("PASS Sandbox HTTP: earned market cost, concurrent one-stock purchase, exact stats, stale offer, deterministic bounty and first-clear race, portable receipts")

with httpx.Client(base_url=URL,timeout=60,trust_env=False) as c:
    a=profile(c,"daily-http-progression","progression")
    # Isolated fixture: developed roster, not a bypass of the live Progression editor.
    from ud.db import Session,Character
    from ud.rpg import foundation,finalize,local_bio
    ids=[]
    with Session() as db:
        for i,cl in enumerate(("brawler","medic","hacker","marksman","bodyguard")):
            b=foundation(500+i,"custom",{"rank":6,"archetype":cl});b["level"]=120
            st=finalize(b,local_bio(b))
            row=Character(owner=a["id"],name=f"Fixture {i}",rank=6,level=120,archetype=cl,state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
    assert a["recruit_tokens"]["standard"]==10
    cat=ok(c.get("/api/bounties"));street=cat["bounties"][0];veteran=cat["bounties"][1]
    result=finish(c,fight(c,ids,street["id"]))
    assert result["rewards"]["tokens"]=={"standard":1}
    m=ok(c.get("/api/market"));assert len(m["offers"])==7
    standard=next(o for o in m["offers"] if o["slot"]=="token_standard")
    result=ok(c.post("/api/market/buy",json={"offer_id":standard["id"]}))
    assert result["reward"]["tokens"]=={"standard":2} and result["market"]["balances"]["tokens"]["standard"]==13
    result=finish(c,fight(c,ids,veteran["id"]))
    assert result["rewards"]["tokens"]=={"elite":1} and len(result["rewards"]["loot"])==2
    result=ok(c.post("/api/market/buy",json={"offer_id":standard["id"]}))
    assert result["market"]["balances"]["tokens"]["standard"]==15
    assert c.post("/api/market/buy",json={"offer_id":standard["id"]}).status_code==409
    before=ok(c.get("/api/auth/me"))["recruit_tokens"]
    assert before["standard"]==15 and before["elite"]==1 and sum(before.values())==16
    assert not finish(c,fight(c,ids,veteran["id"]))["rewards"]["tokens"]
    assert ok(c.get("/api/auth/me"))["recruit_tokens"]==before
    print("PASS Progression HTTP: earned resources buy limited Standard bundles; daily bounty tokens exact and non-repeatable")
