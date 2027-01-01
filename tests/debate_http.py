"""Actual profile, validated chain actions, replay persistence and practice receipts."""
import os,httpx
URL=os.environ.get("UD_TEST_URL","http://127.0.0.1:18742")
def ok(r):assert r.is_success,(r.status_code,r.text[:1300]);return r.json()
def move(c,b,ability):return ok(c.post("/api/battles/"+b["id"]+"/move",json={"revision":b.get("revision",0),"ability":ability}))
def avail(b):return {x["id"] for x in b["available"]}
def wallet(c):
    a=ok(c.get("/api/auth/me"));return {k:a[k] for k in ("points","training","recruit_tokens")}
with httpx.Client(base_url=URL,timeout=120,trust_env=False) as c:
    p=ok(c.post("/api/auth/register",json={"username":"grand-debate-http","password":"testing-password","game_mode":"sandbox","module_id":"the-grand-debate"}));c.headers["X-UD-Profile"]=p["id"]
    roster=[]
    for i,cl in enumerate(("logician","teacher","skeptic","orator")):
        x=ok(c.post("/api/characters",json={"seed":4061+i,"overrides":{"rank":4,"archetype":cl}}));roster.append(x["id"])
    payload={"members":roster[:2],"opponents":roster[2:],"mode":"roster","control":"both"}
    before=wallet(c);b=ok(c.post("/api/battles",json=payload))
    # Start any authored thesis, then attempt the actual premature-conclusion
    # option. The receiving side identifies it once, the author corrects it.
    while not b["active"].startswith("A"):b=move(c,b,"wait")
    a=next(x for x in avail(b) if x.startswith("debate_begin_"));b=move(c,b,a);assert b["debate"]["sides"]["A"]["chain"]["stage"]==1
    while not b["active"].startswith("A"):b=move(c,b,"wait")
    assert "debate_flaw_unsupported" in avail(b);b=move(c,b,"debate_flaw_unsupported");assert b["debate"]["sides"]["A"]["chain"]["flaw"]["id"]=="unsupported_assumption"
    while not b["active"].startswith("B"):b=move(c,b,"wait")
    b=move(c,b,"debate_review");assert b["debate"]["sides"]["B"]["identified"]==1
    while not b["active"].startswith("A"):b=move(c,b,"wait")
    b=move(c,b,"debate_correct");assert b["debate"]["sides"]["A"]["corrected"]==1 and not b["debate"]["sides"]["A"]["chain"].get("flaw")
    for i in range(24):
        if b["debate"]["sides"]["A"]["completed"]:break
        if b["active"].startswith("B"):b=move(c,b,"wait");continue
        d=b["debate"];q=d["sides"]["A"]["chain"];arg=next(x for x in d["argument_types"] if x["id"]==q["type"]);a="debate_"+arg["stages"][q["stage"]]["id"]
        b=move(c,b,a if a in avail(b) else "debate_reflect")
    assert b["debate"]["sides"]["A"]["completed"]==1
    z=ok(c.get("/api/battles/"+b["id"]));assert z["debate"]==b["debate"]
    b=ok(c.post("/api/battles/"+b["id"]+"/abandon",json={}));assert b["status"]=="abandoned" and wallet(c)==before
    invalid=c.post("/api/battles",json={**payload,"mode":"negotiation"});assert invalid.status_code==422
    d=ok(c.post("/api/battles",json={"members":roster[:1],"opponents":roster[2:3],"mode":"negotiation","control":"both"}));assert d["debate"]["format"]=="dialogue" and len(d["units"])==2 and not d["operation"].get("negotiation")
    d=ok(c.post("/api/battles/"+d["id"]+"/move",json={"revision":d.get("revision",0),"auto":True,"steps":1000}));assert d["status"]=="complete" and d["rewards"]["practice"] and wallet(c)==before
    assert ok(c.post("/api/battles/"+d["id"]+"/move",json={"revision":d.get("revision",0),"auto":True,"steps":1000}))["rewards"]==d["rewards"] and wallet(c)==before
    print("PASS real HTTP: thesis, deterministic actual flaw, examine and correct, validate full paid chain, saved snapshot, one-to-one dialogue, practice receipts unchanged and repeated move idempotent.")
