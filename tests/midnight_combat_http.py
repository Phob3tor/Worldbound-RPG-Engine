"""Public HTTP negotiation practice, real objective reward and secret fields."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18724")
def ok(r):assert r.is_success,(r.status_code,r.text[:1300]);return r.json()
def move(c,b,**kw):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),**kw}))
def wallet(c):
    a=ok(c.get("/api/auth/me"));return {k:a[k] for k in ("points","training","recruit_tokens")}
def ready(c,b):
    while b["status"]=="active" and not b["active"].startswith("A"):b=move(c,b,auto=True,steps=1)
    return b
with httpx.Client(base_url=URL,timeout=120,trust_env=False) as c:
    a=ok(c.post("/api/auth/register",json={"username":"midnight-combat-http","password":"testing-password","game_mode":"sandbox","module_id":"midnight-society"}));c.headers["X-UD-Profile"]=a["id"]
    ids=[]
    for i,cl in enumerate(("intelligence_analyst","diplomat","scientist","marksman")):
        x=ok(c.post("/api/characters",json={"seed":871+i,"overrides":{"rank":4,"archetype":cl}}));ids.append(x["id"])
        ok(c.patch("/api/characters/"+x["id"],json={"level":35}))
    before=wallet(c)
    assert c.post("/api/battles",json={"members":ids[:2],"mode":"negotiation","free_progress":True}).status_code==422
    b=ok(c.post("/api/battles",json={"members":ids[:2],"opponents":[ids[3]],"mode":"negotiation","control":"A"}))
    assert b["operation"]["negotiation"]["scores"]=={"A":0,"B":0}
    hp={u["id"]:u["hp"] for u in b["units"]}
    if b["active"].startswith("B"):
        assert c.post("/api/battles/"+b["id"]+"/move",json={"ability":"negotiation_argument","revision":b.get("revision",0)}).status_code==422
    b=ready(c,b);b=move(c,b,ability="negotiation_trust")
    b=ok(c.get("/api/battles/"+b["id"]));assert b["operation"]["sides"]["A"]["influence"]>=2
    b=move(c,b,auto=True,steps=1000)
    assert b["status"]=="complete" and b["round"]<=12 and b["rewards"]["practice"]
    assert hp=={u["id"]:u["hp"] for u in b["units"]} and wallet(c)==before
    assert move(c,b,auto=True,steps=1000)["rewards"]==b["rewards"] and wallet(c)==before
    # True hidden resistance fields before paid reveal; actual authoritative
    # disclosed values become visible only in the Intel record.
    b=ok(c.post("/api/battles",json={"members":[ids[0]],"opponents":[ids[3]],"mode":"roster","control":"A"}));b=ready(c,b)
    enemy=next(u for u in b["units"] if u["side"]=="B")
    assert "resistances" not in enemy and "abilities" not in enemy and not b["operation"]["sides"]["A"].get("revealed")
    b=move(c,b,ability="operation_analyze");b=ready(c,b)
    assert b["status"]=="active" and b["operation"]["sides"]["A"]["intel"]>=2
    b=move(c,b,ability="operation_reveal_resistance",target=enemy["id"])
    assert "resistances" in b["operation"]["sides"]["A"]["revealed"][enemy["id"]]
    b=ok(c.post("/api/battles/"+b["id"]+"/abandon",json={}));assert b["status"]=="abandoned"
    # Campaign unlock remains authoritative; advanced nonoffensive team
    # wins the second mission through real Intel instead of enemy HP.
    b=ok(c.post("/api/battles",json={"members":ids[:3],"mode":"campaign","mission":"an_invitation_at_noon","control":"auto"}))
    b=move(c,b,auto=True,steps=1000);assert b["status"]=="complete" and b["winner"]=="A"
    before=wallet(c)
    b=ok(c.post("/api/battles",json={"members":ids[:3],"mode":"campaign","mission":"the_unfinished_ledger","control":"A"}))
    while b["status"]=="active":
        b=ready(c,b)
        if b["status"]=="active":b=move(c,b,ability="operation_analyze")
    assert b["winner"]=="A" and b["operation"]["reason"]=="objective_completed"
    assert any(u["side"]=="B" and u["hp"]>0 for u in b["units"])
    assert "the_unfinished_ledger" in ok(c.get("/api/campaign"))["completed"]
    after=wallet(c);assert after["points"]>before["points"]
    assert move(c,b,auto=True,steps=1000)["rewards"]==b["rewards"] and wallet(c)==after
    print("PASS Midnight HTTP: practice negotiation and repeated settlement no rewards, HP unchanged, control enforced, paid actual reveal, nonoffensive Intel campaign victory with living opponents, first reward once.")
