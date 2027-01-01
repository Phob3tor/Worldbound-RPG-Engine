"""Actual isolated Custom Game HTTP lifecycle and immutable paid retry."""
import copy,os,time
import httpx
URL=os.environ["UD_TEST_URL"]
def req(c,m,p,data=None):
    r=c.request(m,"/api/"+p,json=data);assert r.is_success,(m,p,r.status_code,r.text[:2000])
    return r.json()
def get(c,p):return req(c,"GET",p)
def post(c,p,data=None):return req(c,"POST",p,data)
def put(c,p,data):return req(c,"PUT",p,data)
def patch(c,p,data):return req(c,"PATCH",p,data)
def register(name,mode,custom=None):
    c=httpx.Client(base_url=URL,trust_env=False,timeout=120)
    data={"username":name,"password":"test-password-123","module_id":"underworld-dynasty","game_mode":mode}
    if custom is not None:data["custom_rules"]=custom
    a=post(c,"auth/register",data);c.headers["X-UD-Profile"]=a["id"]
    patch(c,"settings",{"comfy_mode":"mock","width":128,"height":128})
    return c,a["id"]
def wait(fn,cond,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if cond(v):return v
        time.sleep(.25)
    raise AssertionError(str(v)[:2000])
def job(c,id):return next(x for x in get(c,"jobs")["jobs"] if x["id"]==id)
def pointmass(r,rank):
    r=copy.deepcopy(r)
    r["recruitment"]["rarity_probabilities"]["standard"]={str(i):100 if i==rank else 0 for i in range(1,7)}
    r["recruitment"]["pity"]["standard"].update(enabled=False,rank=rank)
    return r
anon=httpx.Client(base_url=URL,trust_env=False,timeout=120)
d=get(anon,"custom-game/defaults?module_id=underworld-dynasty")
assert d["revision"]==0 and d["schema_version"]==1 and len(d["metadata"]["tokens"])==6 and len(d["metadata"]["ranks"])==6
original=pointmass(d["rules"],6)
original["starter"]["tokens"]["standard"]=8
original["starter"]["points"]=23;original["starter"]["training"]=7
preview=post(anon,"custom-game/preview-registration",{"module_id":"underworld-dynasty","rules":original})
assert preview["valid"] and preview["rules"]==original
invalid=copy.deepcopy(original);invalid["recruitment"]["rarity_probabilities"]["standard"]["6"]=99.9
assert anon.post("/api/custom-game/preview-registration",json={"module_id":"underworld-dynasty","rules":invalid}).status_code==422
assert anon.post("/api/auth/register",json={"username":"invalid-custom","password":"test-password-123","module_id":"underworld-dynasty","game_mode":"custom","custom_rules":invalid}).status_code==422
a,aid=register("custom-120-a","custom",original)
me=get(a,"auth/me");assert me["game_mode"]=="custom" and me["recruit_tokens"]["standard"]==8 and me["points"]==23 and me["training"]==7
assert get(a,"custom-game")["revision"]==1 and get(a,"custom-game")["rules"]==original
assert get(a,"pity")["tokens"]["standard"]["probabilities"]["6"]==100
# Ordinary generic settings API cannot switch mode/edit active rules.
patch(a,"settings",{"game_mode":"sandbox","custom_game":{"revision":999,"rules":invalid}})
assert get(a,"auth/me")["game_mode"]=="custom" and get(a,"custom-game")["revision"]==1
assert a.patch("/api/settings",json={"sandbox_free":True}).status_code==403
assert a.post("/api/jobs",json={"token":"standard","overrides":{"rank":6}}).status_code==403
print("PASS public validated registration, custom starter grant, legal 100% Standard Mythic, permanent earned mode",flush=True)
# Preset save/export/import is a reversible change to the library only.
p=post(a,"custom-game/presets",{"name":"High rarity","rules":original})
pid=p["presets"][0]["id"]
export=get(a,"custom-game/presets/"+pid+"/export")
assert export["rules"]==original and export["module_id"]=="underworld-dynasty"
v=post(a,"custom-game/import",{"preset":export})
assert v["revision"]==1 and v["rules"]==original and len(v["presets"])==2
assert get(a,"auth/me")["recruit_tokens"]["standard"]==8
# Paid draw is accepted at revision 1. Intentionally fail actual mock Comfy
# then edit active rarity and retry; accepted original rank and rule remain.
patch(a,"settings",{"model":"MOCK_FAIL.gguf"})
jid=post(a,"jobs",{"token":"standard","count":1})["ids"][0]
accepted=job(a,jid)["payload"]
assert accepted["base"]["rank"]==6 and accepted["custom_recruitment"]["revision"]==1
assert accepted["custom_recruitment"]["probabilities"]["6"]==100
new=pointmass(original,1)
prev=post(a,"custom-game/preview",{"rules":new})
assert prev["valid"] and "recruitment" in prev["changed"]
assert get(a,"custom-game")["rules"]==original
updated=put(a,"custom-game",{"revision":1,"rules":new})
assert updated["revision"]==2
assert a.put("/api/custom-game",json={"revision":1,"rules":original}).status_code==409
assert get(a,"pity")["tokens"]["standard"]["probabilities"]["1"]==100
failed=wait(lambda:job(a,jid),lambda x:x["status"] in ("failed","complete"))
assert failed["status"]=="failed",failed
assert failed["payload"]["base"]==accepted["base"]
assert failed["payload"]["custom_recruitment"]==accepted["custom_recruitment"]
wallet=get(a,"auth/me")["recruit_tokens"]
assert wallet["standard"]==7
before=get(a,"pity")["rules"]
patch(a,"settings",{"model":me["settings"]["model"]})
post(a,"jobs/"+jid+"/retry",{"use_current_settings":True,"restart_unfinished":True})
finished=wait(lambda:job(a,jid),lambda x:x["status"] in ("failed","complete"))
assert finished["status"]=="complete",finished
assert finished["payload"]["base"]==accepted["base"] and finished["payload"]["custom_recruitment"]==accepted["custom_recruitment"]
assert get(a,"auth/me")["recruit_tokens"]==wallet and get(a,"pity")["rules"]==before
assert a.post("/api/jobs/"+jid+"/retry",json={}).status_code==409
assert next(x for x in get(a,"recruitment-history")["records"] if x["id"]==jid)["custom_rules_revision"]==1
print("PASS preset JSON, revision conflict, preview read-only, real failed paid draw still rank6 on revision2 retry",flush=True)
# Actual new batch uses revised policy, without spending twice.
ids=post(a,"jobs",{"token":"standard","count":2})["ids"]
for id in ids:
    j=job(a,id);assert j["payload"]["base"]["rank"]==1 and j["payload"]["custom_recruitment"]["revision"]==2
assert get(a,"auth/me")["recruit_tokens"]["standard"]==5
# User-defined min rank and zero weights. Protection is enabled at limit 1:
# the next earned draw is 100% legal 6-star despite 95% baseline common.
pity_rules=copy.deepcopy(new)
pity_rules["recruitment"]["rarity_probabilities"]["standard"]={"1":95.25,"2":0,"3":0,"4":0,"5":0,"6":4.75}
pity_rules["recruitment"]["pity"]["standard"].update(enabled=True,limit=1,rank=6,reset_on_success=False)
assert put(a,"custom-game",{"revision":2,"rules":pity_rules})["revision"]==3
odds=get(a,"pity")["tokens"]["standard"];assert odds["probabilities"]["1"]==95.25 and odds["next_probabilities"]["6"]==100 and odds["protection_active"]
pityid=post(a,"jobs",{"token":"standard","count":1})["ids"][0]
assert job(a,pityid)["payload"]["base"]["rank"]==6
assert job(a,pityid)["payload"]["custom_recruitment"]["rule"]["reset_on_success"] is False
bad=copy.deepcopy(pity_rules);bad["recruitment"]["rarity_probabilities"]["standard"]={"1":100,"2":0,"3":0,"4":0,"5":0,"6":0}
assert a.put("/api/custom-game",json={"revision":3,"rules":bad}).status_code==422
assert get(a,"custom-game")["revision"]==3
wallet=get(a,"auth/me")["recruit_tokens"];assert wallet["standard"]==4
now=get(a,"auth/me")
r=post(a,"custom-game/reset",{"revision":3})
assert r["revision"]==4 and r["rules"]==d["rules"] and len(r["presets"])==2
after=get(a,"auth/me")
assert (after["recruit_tokens"],after["points"],after["training"])==(wallet,now["points"],now["training"])
assert after["settings"]["custom_game"]["initial_grant"]["tokens"]["standard"]==8
assert get(a,"pity")["tokens"]["standard"]["probabilities"]["6"]==0
print("PASS new batch revision2, decimal/periodic pity guaranteed draw, invalid rules blocked, reset never grants resources",flush=True)
# Historic earned mode remains unaffected, cannot edit Custom Game.
p,_=register("custom-120-progression","progression")
assert get(p,"pity")["tokens"]["standard"]["max_rank"]==3 and get(p,"auth/me")["recruit_tokens"]["standard"]==10
assert p.get("/api/custom-game").status_code==403
assert p.put("/api/custom-game",json={"revision":1,"rules":original}).status_code==403
assert p.post("/api/custom-game/preview",json={"rules":original}).status_code==403
print("PASS normal Progression probabilities and Custom rule isolation",flush=True)
