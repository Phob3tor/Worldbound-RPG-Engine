"""Real server integration: paid reservations, forced failure and retry."""
import os,time,httpx
from ud.db import Account,Session
URL=os.environ["UD_TEST_URL"]
def req(c,m,p,data=None):
    r=c.request(m,"/api/"+p,json=data);assert r.is_success,(m,p,r.status_code,r.text[:2000])
    return r.json()
def get(c,p):return req(c,"GET",p)
def post(c,p,data=None):return req(c,"POST",p,data)
def update(c,p,data):return req(c,"PATCH",p,data)
def register(name,module,mode):
    c=httpx.Client(base_url=URL,trust_env=False,timeout=120)
    a=post(c,"auth/register",{"username":name,"password":"test-password-123","module_id":module,"game_mode":mode})
    c.headers["X-UD-Profile"]=a["id"]
    update(c,"settings",{"comfy_mode":"mock","width":128,"height":128})
    return c,a["id"]
def wait(fn,cond,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if cond(v):return v
        time.sleep(.25)
    raise AssertionError(str(v)[:2000])
def job(c,id):
    return next(x for x in get(c,"jobs")["jobs"] if x["id"]==id)
def set_misses(id,value):
    with Session() as db:
        a=db.get(Account,id);a.settings={**a.settings,"pity_counts":value};db.commit()

a,aid=register("recruit-119-progression","underworld-dynasty","progression")
b,bid=register("recruit-119-sandbox","last_broadcast","sandbox")
initial=get(a,"pity")
assert initial["tokens"]["standard"]["probabilities"]=={"1":65,"2":30,"3":5,"4":0,"5":0,"6":0}
assert initial["tokens"]["standard"]["max_rank"]==3 and initial["tokens"]["mythic"]["always_guaranteed"]
assert initial["rules"]["standard"]["limit"]==30
assert get(b,"pity")["tokens"]["standard"]["name"]=="Common Casting Ticket"
assert not get(b,"pity")["tokens"]["standard"]["protection_active"]
# Confirm data-defined protection and separate profile counters.
set_misses(aid,{"standard":29,"elite":24})
view=get(a,"pity")
assert view["tokens"]["standard"]["next_probabilities"]=={"1":0,"2":0,"3":100,"4":0,"5":0,"6":0}
assert get(b,"pity")["rules"]["standard"]["misses"]==0
# Explicitly fail a real mock workflow using the mock's failure sentinel.
original_settings=get(a,"auth/me")["settings"]
update(a,"settings",{"model":"MOCK_FAIL.gguf"})
jid=post(a,"jobs",{"token":"standard","count":1})["ids"][0]
failed=wait(lambda:job(a,jid),lambda x:x["status"] in ("failed","complete"))
assert failed["status"]=="failed",failed
assert failed["payload"]["base"]["rank"]==failed["payload"]["base"]["original_rank"]==3
wallet=get(a,"auth/me")["recruit_tokens"]
assert wallet["standard"]==9 and get(a,"pity")["rules"]["standard"]["misses"]==0
assert get(a,"pity")["rules"]["elite"]["misses"]==24
base=failed["payload"]["base"]
assert b.post("/api/jobs/"+jid+"/retry",json={}).status_code==404
update(a,"settings",{"model":original_settings["model"]})
post(a,"jobs/"+jid+"/retry",{"use_current_settings":True,"restart_unfinished":True})
finished=wait(lambda:job(a,jid),lambda x:x["status"] in ("failed","complete"))
assert finished["status"]=="complete",finished
assert finished["payload"]["base"]==base
assert get(a,"auth/me")["recruit_tokens"]==wallet and get(a,"pity")["rules"]["standard"]["misses"]==0
assert a.post("/api/jobs/"+jid+"/retry",json={}).status_code==409
print("PASS actual paid pity draw, injected mock failure, same-base retry, unchanged wallet/pity and ownership",flush=True)
# Batch and toggle: first guaranteed after 29 misses, sequentially account
# for remaining draws and verify history reports original rank.
set_misses(aid,{"standard":29,"elite":24})
ids=post(a,"jobs",{"token":"standard","count":3})["ids"]
rows={j["id"]:j for j in get(a,"jobs")["jobs"]}
assert len(ids)==len(set(ids))==3
assert rows[ids[0]]["payload"]["base"]["rank"]==3
misses=29
for id in ids:
    row=rows[id]["payload"];rank=row["base"]["rank"]
    assert 1<=rank<=3 and row["paid_token"]=="standard"
    misses=0 if rank==3 else misses+1
assert get(a,"pity")["rules"]["standard"]["misses"]==misses and get(a,"auth/me")["recruit_tokens"]["standard"]==6
for id in ids:assert wait(lambda id=id:job(a,id),lambda j:j["status"] in ("failed","complete"))["status"]=="complete"
history=get(a,"recruitment-history?limit=48")
assert history["overall"]["draws"]==4 and history["overall"]["paid"]==4
assert all(j["rank"]<=3 for j in history["records"])
set_misses(aid,{"standard":29,"elite":24})
assert update(a,"pity",{"enabled":False})["tokens"]["standard"]["next_probabilities"]["3"]==5
disabled=post(a,"jobs",{"token":"standard","count":1})["ids"][0]
assert get(a,"pity")["rules"]["standard"]["misses"]==29
assert update(a,"pity",{"enabled":True})["tokens"]["standard"]["next_probabilities"]["3"]==100
assert 1<=job(a,disabled)["payload"]["base"]["rank"]<=3
assert not job(a,disabled)["payload"]["pity_guaranteed"]
print("PASS three-draw paid batch, exact sequential pity accounting, history and disabled counter pause",flush=True)
# Sandbox rank-token attempts have identical bands. Custom is an explicitly
# different mode, not a way to purchase or label a high-rank standard recruit.
assert b.post("/api/jobs",json={"token":"standard","overrides":{"rank":6}}).status_code==422
assert a.post("/api/jobs",json={"token":"standard","overrides":{"rank":3}}).status_code==403
assert b.post("/api/jobs",json={"token":"invalid"}).status_code==422
assert not get(b,"jobs")["jobs"]
ids=post(b,"jobs",{"token":"standard","count":3,"seed":37})["ids"]
for id in ids:
    j=job(b,id);assert 1<=j["payload"]["base"]["rank"]<=3
custom=post(b,"jobs",{"token":"custom","overrides":{"rank":6},"seed":37})["ids"][0]
assert job(b,custom)["payload"]["base"]["rank"]==6 and job(b,custom)["payload"]["recruit_token"]=="custom"
assert not get(b,"pity")["enabled"]
print("PASS Sandbox band enforcement, explicit Custom separation, invalid request and progression protections",flush=True)
# Invalid distribution cloned module is unavailable and cannot register; no
# silently broadened fallback. Existing two profiles were unaffected.
modules=get(a,"modules")["modules"]
bad=next(x for x in modules if x["id"]=="invalid-recruitment")
assert not bad["valid"] and any("Recruitment:" in x for x in bad["errors"]),bad["errors"]
with httpx.Client(base_url=URL,trust_env=False) as c:
    r=c.post("/api/auth/register",json={"username":"invalid-recruitment","password":"test-password-123","module_id":"invalid-recruitment","game_mode":"progression"})
    assert not r.is_success
print("PASS malformed module rejected before recruitment",flush=True)
