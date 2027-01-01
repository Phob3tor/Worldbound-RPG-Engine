"""Profile and pre-login manager against real HTTP + separate mock ComfyUI."""
import os,time,httpx
from PIL import Image
from io import BytesIO
BASE=os.environ["UD_TEST_URL"]
def req(c,m,p,b=None):
    r=c.request(m,"/api/"+p,json=b)
    assert r.is_success,(m,p,r.status_code,r.text[:2000])
    return r.json()
def wait(f,ok):
    end=time.monotonic()+180
    while time.monotonic()<end:
        o=f()
        if ok(o):return o
        time.sleep(.35)
    raise AssertionError(str(o)[:3000])
def register(name):
    c=httpx.Client(base_url=BASE,timeout=120,trust_env=False)
    me=req(c,"POST","auth/register",{"username":name,"password":"password-1234","module_id":"last_broadcast","game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=me["id"]
    req(c,"PATCH","settings",{"comfy_mode":"mock"})
    return c
a=register("rule-manager-a");b=register("rule-manager-b")
g=httpx.Client(base_url=BASE,headers={"x-wb-art-operator":"1"},timeout=120,trust_env=False)
assert not req(a,"GET","art-direction/rule-settings")["config"].get("rule_mode")
req(g,"PATCH","global-art/settings",{"connection":"mock","width":128,"height":128})
rules={"rule_mode":"global_exceptions","global_style":"anime","rules":[{"id":"static-form","species":"static_entity","style_id":"noir","priority":0}]}
req(g,"PUT","global-art/rule-settings",rules)
assert not req(a,"GET","art-direction/rule-settings")["config"].get("rule_mode")
assert req(g,"GET","global-art/rule-catalog?module_id=last_broadcast")["forms"]
payload={"module_id":"last_broadcast","category":"character_portrait","subject":{"faction_id":"static_entity"},"seed":117,"rule_manager":True,"overrides":{"width":128,"height":128,"batch_size":8}}
p=req(g,"POST","global-art/rule-preview",payload)
assert p["artstyle"]=="noir" and p["rule_decision"]["rule"]["id"]=="static-form"
assert p["parameters"]["batch_size"]==1
iid=req(g,"POST","global-art/rule-tests",payload)["id"]
def global_test():return next(x for x in req(g,"GET","global-art/rule-tests")["tests"] if x["id"]==iid)
t=wait(global_test,lambda x:x["status"] in ("failed","complete"))
assert t["status"]=="complete",t
url="/api/global-art/rule-tests/"+iid+"/image"
r=g.get(url);assert r.is_success and Image.open(BytesIO(r.content)).format=="JPEG"
req(g,"POST","global-art/rule-tests/"+iid+"/decision",{"decision":"saved"})
assert global_test()["decision"]=="saved"
req(g,"POST","global-art/rule-tests/"+iid+"/decision",{"decision":"discarded"})
assert g.get(url).status_code==404
assert not req(g,"GET","global-art/rule-tests")["tests"]
print("PASS installation rule preview, exact one-image test, save and discard, profile-independent policy",flush=True)
plan={"module_ids":["last_broadcast"],"categories":["preview"]}
e=req(g,"POST","global-art/queue/estimate",plan)
assert e["count"]==1
assert g.post("/api/global-art/queue",json={**plan,"confirm_token":"not-current"}).status_code==409
assert req(g,"POST","global-art/queue",{**plan,"confirm_token":e["confirm_token"]})["plan"]["total"]==1
assert wait(lambda:req(g,"GET","global-art/queue")["plan"],lambda x:x["status"]=="complete")["completed"]==1
print("PASS global estimate exact selection and canonical image generation",flush=True)
req(a,"PUT","art-direction/rule-settings",{"rule_mode":"inherit_installation"})
p=req(a,"POST","flux/preview",payload);assert p["artstyle"]=="noir" and p["rule_decision"]["source"]=="rule"
req(a,"PUT","art-direction/rule-settings",{"rule_mode":"uniform_global","global_style":"watercolor"})
p=req(a,"POST","flux/preview",payload);assert p["artstyle"]=="watercolor"
assert req(b,"POST","flux/preview",payload)["artstyle"]=="analog-broadcast-80s"
tid=req(a,"POST","flux/tests",payload)["id"]
t=wait(lambda:next(x for x in req(a,"GET","flux/tests")["tests"] if x["id"]==tid),lambda x:x["status"] in ("failed","complete"))
assert t["status"]=="complete",t
pid=t["result"]["portrait"]
assert a.get("/api/media/"+pid).is_success and b.get("/api/media/"+pid).status_code==404
assert b.post("/api/flux/tests/"+tid+"/decision",json={"decision":"saved"}).status_code==404
req(a,"POST","flux/tests/"+tid+"/decision",{"decision":"saved"})
req(a,"POST","flux/tests/"+tid+"/decision",{"decision":"discarded"})
assert a.get("/api/media/"+pid).status_code==404
print("PASS profile opt-in inheritance, isolation, uniform preview and owner test decisions",flush=True)
jid=req(a,"POST","jobs",{"seed":71,"token":"standard","count":1})["ids"][0]
j=wait(lambda:next(x for x in req(a,"GET","jobs")["jobs"] if x["id"]==jid),lambda x:x["status"] in ("failed","complete"))
assert j["status"]=="complete",j
cid=j["result"]["character"];portrait=j["result"]["portrait"]
req(a,"PUT","art-direction/rule-settings",{"rule_mode":"module_defaults"})
req(a,"PUT","art-direction/character-style/"+cid,{"style_id":"noir"})
assert b.put("/api/art-direction/character-style/"+cid,json={"style_id":"anime"}).status_code==404
char=req(a,"GET","characters/"+cid)
assert char["portrait"]==portrait
p=req(a,"POST","flux/preview",{"module_id":"last_broadcast","category":"character_portrait","character_id":cid,"seed":117,"rule_manager":True,"overrides":{"width":128,"height":128}})
assert p["artstyle"]=="noir" and p["rule_decision"]["source"]=="character"
selection={"ids":[cid],"categories":[]}
e=req(a,"POST","art-direction/rule-selection/estimate",selection)
assert req(a,"POST","art-direction/rule-selection/estimate",{**selection,"prompt_version":"1.20"})["count"]==1
assert req(a,"POST","art-direction/rule-selection/estimate",{**selection,"prompt_version":"legacy"})["count"]==0
assert req(a,"POST","art-direction/rule-selection/estimate",{**selection,"prompt_version":"missing","include_missing":True})["count"]==0
subtype=char["state"].get("subtype")
if subtype:
    assert req(a,"POST","art-direction/rule-selection/estimate",{**selection,"subtype":subtype})["count"]==1
    assert req(a,"POST","art-direction/rule-selection/estimate",{**selection,"subtype":"none-such"})["count"]==0
assert p["prompt_version"]=="1.20" and p["previous_prompt_version"]=="1.20"
print("PASS active picture version and subtype selection; previous actual prompt version",flush=True)
assert e["count"]==1,e
assert a.post("/api/art-direction/rule-selection/start",json={**selection,"confirm_token":"wrong"}).status_code==409
req(a,"POST","art-direction/rule-selection/start",{**selection,"confirm_token":e["confirm_token"]})
plan=wait(lambda:req(a,"GET","art-direction/regenerate-all"),lambda x:not x["active"])
assert plan["plans"]["private"]["complete"]==1,plan
after=req(a,"GET","characters/"+cid)
assert after["portrait"]!=portrait and after["state"]["artstyle_override"]=="noir"
assert a.get("/api/media/"+portrait).is_success
print("PASS private character override, targeted exact confirmation and regeneration; original portrait retained",flush=True)
