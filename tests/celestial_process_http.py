"""Actual public HTTP: finite process persistence, expedited stages, abandonment."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18734")
def ok(r):assert r.is_success,(r.status_code,r.text[:1300]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
def wallet(c):
    a=ok(c.get("/api/auth/me"));return {k:a[k] for k in ("points","training","recruit_tokens")}
def ready(c,b,ability="wait"):
    while b["status"]=="active" and not b["active"].startswith("A"):
        b=move(c,b,ability=ability,target=b["active"])
    return b
with httpx.Client(base_url=URL,timeout=120,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"celestial-process-http","password":"testing-password","game_mode":"sandbox","module_id":"celestial-bureaucracy"}));c.headers["X-UD-Profile"]=a["id"]
    ids=[]
    for i,cl in enumerate(("clerk","stamp_master","process_optimizer","reaper")):
        x=ok(c.post("/api/characters",json={"seed":871+i,"overrides":{"rank":4,"archetype":cl}}));ids.append(x["id"])
        ok(c.patch("/api/characters/"+x["id"],json={"level":35}))
    before=wallet(c)
    b=ok(c.post("/api/battles",json={"members":ids[:3],"opponents":[ids[3]],"mode":"roster","control":"both"}));b=ready(c,b)
    assert b["processes"]["queue"]==[] and any(x["id"]=="process_file" for x in b["available"])
    cost=next(x for x in b["available"] if x["id"]=="process_file")["process_approval_cost"]
    actor=next(u for u in b["units"] if u["id"]==b["active"]);assert cost>=1
    b=move(c,b,ability="process_file")
    p=b["processes"]["queue"][0];pid=p["id"]
    assert p["state"]=="processing" and p["stage"]==0 and p["remaining"]>=1
    assert b["processes"]["sides"]["A"]["submitted"]==1
    b=ok(c.get("/api/battles/"+b["id"]));assert b["processes"]["queue"][0]["id"]==pid
    # Another team representative can expedite even a one-round stage;
    # every transition is visible and the final one waits for a new round.
    b=ready(c,b);assert any(x["id"]=="process_expedite" for x in b["available"])
    prior=b["processes"]["queue"][0]["stage"]
    b=move(c,b,ability="process_expedite")
    p=b["processes"]["queue"][0]
    assert p["stage"]>prior and p["expedited"]<=2
    for _ in range(24):
        p=b["processes"]["queue"][0]
        if p["state"]=="executed":break
        assert b["status"]=="active"
        b=move(c,b,ability="wait",target=b["active"])
    assert b["processes"]["queue"][0]["state"]=="executed" and b["processes"]["sides"]["A"]["executed"]==1
    b=ok(c.post("/api/battles/"+b["id"]+"/abandon",json={}));assert b["status"]=="abandoned"
    # Abandoned pending applications become terminal rather than waiting
    # forever in the historical record.
    b=ok(c.post("/api/battles",json={"members":ids[:2],"opponents":[ids[3]],"mode":"roster","control":"both"}));b=ready(c,b)
    b=move(c,b,ability="process_file");assert b["processes"]["queue"][0]["state"]=="processing"
    b=ok(c.post("/api/battles/"+b["id"]+"/abandon",json={}));assert b["processes"]["queue"][0]["state"]=="cancelled"
    assert wallet(c)==before
    # Administrative consultation uses persuasion turns and real process
    # checkpoints without affecting hit points.
    b=ok(c.post("/api/battles",json={"members":ids[:2],"opponents":[ids[3]],"mode":"negotiation","control":"both"}));b=ready(c,b,"negotiation_argument")
    hp={u["id"]:u["hp"] for u in b["units"]}
    b=move(c,b,ability="negotiation_process_file");assert b["processes"]["queue"][0]["state"]=="processing"
    for _ in range(20):
        if b["status"]!="active":break
        p=b["processes"]["queue"][0]
        active=b["active"].startswith("A")
        action="negotiation_process_expedite" if active and any(x["id"]=="negotiation_process_expedite" for x in b["available"]) and p["state"]=="processing" else "negotiation_argument"
        b=move(c,b,ability=action)
    if b["status"]=="active":b=move(c,b,auto=True,steps=1000)
    assert b["status"]=="complete" and b["rewards"]["practice"] and hp=={u["id"]:u["hp"] for u in b["units"]}
    assert b["processes"]["sides"]["A"]["executed"]>=1 and wallet(c)==before
    assert move(c,b,auto=True,steps=1000)["rewards"]==b["rewards"] and wallet(c)==before
    print("PASS Celestial HTTP: actual approval price, persistent stages, early expedite and terminal execution, pending forms cancelled on abandonment, HP-free administrative negotiation, practice wallet unchanged and no double settlement.")
