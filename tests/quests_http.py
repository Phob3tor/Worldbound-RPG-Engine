"""Actual HTTP settlement and quest/login/achievement reward integration."""
import os,time,httpx
from contextlib import contextmanager
from datetime import datetime,timezone,timedelta
from sqlalchemy import select
from ud.db import Session,Entry
from ud.quests import blank_journal,JOURNAL_KIND
BASE=os.getenv("UD_TEST_URL","http://127.0.0.1:18096")
@contextmanager
def client(name,mode):
    with httpx.Client(base_url=BASE,timeout=30,trust_env=False) as c:
        result=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","game_mode":mode}).raise_for_status().json()
        c.headers["X-UD-Profile"]=result["id"]
        c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
        yield c,result["id"]
def get(c,path):return c.get("/api"+path).raise_for_status().json()
def post(c,path,body=None):return c.post("/api"+path,json=body).raise_for_status().json()
def task_progress(data):return {x["id"]:x["progress"] for p in ("daily","weekly") for x in data[p]["tasks"]}
def battle(c,body):
    b=post(c,"/battles",body)
    r=post(c,"/battles/"+b["id"]+"/move",{"auto":True,"steps":1000,"revision":0})
    assert r["status"]=="complete" and r["winner"]=="A",r.get("winner")
    return b,r
with client("contracts-http-sandbox","sandbox") as (c,owner):
    post(c,"/examples")
    members=[x["id"] for x in get(c,"/characters?sort=power&limit=5")["characters"]]
    before=get(c,"/contracts")
    assert all(v==0 for v in task_progress(before).values())
    with Session() as db:assert db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==JOURNAL_KIND)) is None
    opts={"members":members,"rank":1,"level":1,"size":1,"control":"auto","difficulty":"hard"}
    # Even sandbox practice with optional ordinary XP/PP does not earn contract rewards.
    battle(c,{**opts,"mode":"sandbox","free_progress":True})
    post(c,"/simulate",{**opts,"mode":"arena","count":2})
    assert task_progress(get(c,"/contracts"))==task_progress(before)
    for i in range(5):b,r=battle(c,{**opts,"mode":"arena"})
    after=get(c,"/contracts")
    assert any(v>0 for v in task_progress(after).values())
    ready=next(x for x in after["daily"]["tasks"] if x["claimable"])
    request={"period":"daily","period_key":after["daily"]["key"],"id":ready["id"]}
    profile=get(c,"/auth/me");got=post(c,"/contracts/claim",request)
    assert got["claimed"]==ready["id"] and get(c,"/auth/me")["training"]==profile["training"]+got["reward"]["training"]
    assert c.post("/api/contracts/claim",json=request).status_code==409
    # Repeated final move cannot grant another drop or increment contract journal.
    progress=task_progress(get(c,"/contracts"))
    post(c,"/battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
    assert task_progress(get(c,"/contracts"))==progress
    got=post(c,"/contracts/achievements/wins_1/claim",{})
    assert got["reward"]["training"]>0 and not got["reward"]["tokens"] # Sandbox token conversion
    assert c.post("/api/contracts/achievements/wins_1/claim",json={}).status_code==409
with client("contracts-http-progression","progression") as (c,owner):
    login=get(c,"/contracts/login")
    assert login["claimable"] and login["next_step"]==1
    before=get(c,"/auth/me")
    with Session() as db:assert db.scalar(select(Entry).where(Entry.owner==owner,Entry.kind==JOURNAL_KIND)) is None
    got=post(c,"/contracts/login/claim",{"day":login["key"]})
    assert got["reward"]["tokens"]=={"standard":1}
    assert get(c,"/auth/me")["recruit_tokens"]["standard"]==before["recruit_tokens"]["standard"]+1
    assert c.post("/api/contracts/login/claim",json={"day":login["key"]}).status_code==409
with client("contracts-http-day-five","sandbox") as (c,owner):
    # Isolated fixture simulates a profile that already collected four earlier
    # login days. The HTTP claim and actual shared generation worker are genuine.
    today=get(c,"/contracts/login")["key"]
    j=blank_journal();j["login"]={"count":4,"last_day":(datetime.fromisoformat(today).date()-timedelta(days=1)).isoformat()}
    with Session() as db:
        db.add(Entry(owner=owner,kind=JOURNAL_KIND,name="Quest journal",data=j));db.commit()
    assert get(c,"/contracts/login")["next_step"]==5
    got=post(c,"/contracts/login/claim",{"day":today})
    item,=got["reward"]["gear"]
    assert item["source"]["mode"]=="login" and item["generation"]["status"]=="queued"
    for _ in range(320):
        g=get(c,"/gear/"+item["id"])
        if g["generation"]["status"]=="complete":break
        assert g["generation"]["status"]!="failed",g["generation"]
        time.sleep(.25)
    else:raise AssertionError("Reward gear generation timed out")
    assert g["image"] and g["description"].startswith("[MOCK]") and g["bonuses"]==item["bonuses"]
    assert c.get("/api/media/"+g["image"]).raise_for_status().headers["content-type"]=="image/jpeg"
    assert c.post("/api/contracts/login/claim",json={"day":today}).status_code==409
print("PASS actual HTTP: practice/simulation exclusion, five real battle settlements, daily contract claim once, repeat final move idempotence, achievement reward, progression login token, sandbox conversion, reward gear through shared local mock image/lore worker")
