"""Black-box structured portrait diagnostics, mock tests and selected regeneration.

Requires the actual HTTP service and independent deterministic mock ComfyUI.
Do not interpret mock image pixels as FLUX morphology verification.
"""
import os,time
import httpx
BASE=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=BASE+"/api/",timeout=90,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs)
    assert r.is_success,(path,r.status_code,r.text[:2000])
    return r.json()
def get(path,params=None):return req("GET",path,params=params)
def post(path,body):return req("POST",path,json=body)
def wait(fn,predicate,timeout=100):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        data=fn()
        if predicate(data):return data
        time.sleep(.35)
    raise AssertionError(str(data)[:2600])
me=post("auth/register",{"username":"species-http-"+str(time.time_ns()),"password":"integration-password","module_id":"modern-horror","game_mode":"sandbox"});c.headers["X-UD-Profile"]=me["id"]
req("PATCH","settings",json={"comfy_mode":"mock"})
subjects=get("flux/subjects",{"module_id":"modern-horror"})
assert "werewolves" in subjects["species"]
cls=subjects["compatibility_matrix"]["werewolves"]["subtypes"]["moonbound"][0]
subject={"faction_id":"werewolves","subtype":"moonbound","form":"hybrid lupine form","archetype":cls,"gender":"female"}
lab={"subject":subject,"category":"character_portrait","artstyle":"pixel-art","seed":882}
preview=post("flux/preview",lab)
assert not preview["errors"],preview["errors"]
assert "canine muzzle" in preview["prompt"].lower() and "pixel art" in preview["prompt"].lower()
assert preview["prompt"]!=preview["original_prompt"] and preview["subject"]["form"]==subject["form"]
assert any(x["parameter"]=="prompt" and x["value"]==preview["prompt"] for x in preview["workflow_inputs"])
assert preview["workflow"]==preview["graph"] and preview["seed"]==882
old=post("flux/preview",{**lab,"legacy_prompt":True})
assert old["prompt"]==preview["original_prompt"] and old["seed"]==882
jid=post("flux/tests",lab)["id"]
t=wait(lambda:next(j for j in get("flux/tests")["tests"] if j["id"]==jid),lambda j:j["status"] in ("complete","failed"))
assert t["status"]=="complete",t
assert t["result"]["metadata"]["prompt"]==preview["prompt"] and t["result"]["metadata"]["seed"]==882
print("PASS structured subject, exact workflow export, legacy same seed, actual mock lab graph",flush=True)

jid=post("jobs",{"count":1,"token":"custom","seed":42,"overrides":{**subject,"rank":2}})["ids"][0]
recruit=wait(lambda:next(j for j in get("jobs")["jobs"] if j["id"]==jid),lambda j:j["status"] in ("complete","failed"))
assert recruit["status"]=="complete",recruit
cid=recruit["result"]["character"]
char=get("characters/"+cid);original=char["portrait"];state=char["state"];seed=state["generation"]["portrait"]["seed"]
old_diag=post("flux/preview",{"character_id":cid,"seed":seed,"category":"character_portrait"})
assert old_diag["previous_prompt"]==state["generation"]["portrait"]["prompt"]
plan=post("art-direction/private/portraits",{"ids":[cid],"seed_mode":"original"})
assert plan["added"]==1
wait(lambda:get("art-direction/regenerate-all")["plans"]["private"],lambda x:x["status"]=="complete")
updated=get("characters/"+cid)
assert updated["portrait"]!=original and updated["state"]["private_art_current"]["metadata"]["seed"]==seed
assert updated["state"]["identity"]==state["identity"] and updated["state"]["abilities"]==state["abilities"] and updated["state"]["equipment"]==state["equipment"]
assert any(v["id"]==original for v in updated["state"]["private_art_history"])
plan=post("art-direction/private/portraits",{"species":"werewolf","seed_mode":"new"})
assert plan["added"]==1
wait(lambda:get("art-direction/regenerate-all")["plans"]["private"],lambda x:x["status"]=="complete")
next_char=get("characters/"+cid)
assert next_char["state"]["private_art_current"]["metadata"]["seed"]!=seed and next_char["state"]["seed"]==state["seed"]
print("PASS selected/specific species private plan original/new seed and unchanged RPG state",flush=True)

opponents=get("enemy-portraits")["items"]
key=next(x["key"] for x in opponents if x["kind"]=="pool" and "Moonbound" in x["label"] and "hybrid lupine form" in x["label"])
p=post("flux/preview",{"enemy_key":key,"category":"reusable_opponent","seed":123})
assert p["subject"]["form"]==subject["form"] and "canine muzzle" in p["prompt"].lower()
plan=post("enemy-portraits/regenerate-plan",{"keys":[key],"regenerate":True,"seed_mode":"original"})
assert plan["added"]==1
wait(lambda:get("art-direction/regenerate-all")["plans"]["enemy"],lambda x:x["status"]=="complete")
first=next(x for x in get("enemy-portraits")["items"] if x["key"]==key)
assert first["status"]=="complete" and first["image"].startswith("wb-") and "canine muzzle" in first["prompt"].lower()
plan=post("enemy-portraits/regenerate-plan",{"keys":[key],"regenerate":True,"seed_mode":"new"})
assert plan["added"]==1
wait(lambda:get("art-direction/regenerate-all")["plans"]["enemy"],lambda x:x["status"]=="complete")
next_enemy=next(x for x in get("enemy-portraits")["items"] if x["key"]==key)
assert next_enemy["status"]=="complete" and next_enemy["image"]!=first["image"] and next_enemy["seed"]!=first["seed"]
print("PASS reusable manifestation diagnosis and selected shared regeneration seed",flush=True)
