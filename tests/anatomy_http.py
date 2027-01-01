"""Actual Wild Dominion HTTP facts, filters, combat habitat and targeted loot."""
import os
import httpx
URL=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=URL+"/api/",timeout=180,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:2000]);return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,json=body).json()
def reg(username):
    a=post("auth/register",{"username":username,"password":"integration-test-password","module_id":"wild-dominion","game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=a["id"];return a
reg("anatomy-source")
d=get("content");assert d["name_mode"]=="mononym" and d["anatomy"]["enabled"] and len(d["species"])==16
assert sum(len(p["subtypes"]) for p in d["species"].values())>=250
def create(seed,fid,sub,cl,rank,level=None):
    x=post("characters",{"seed":seed,"overrides":{"faction_id":fid,"subtype":sub,"archetype":cl,"rank":rank}})
    assert x["state"]["identity"]["last_name"]=="" and x["name"] and x["natural_slots"] and x["age_phase"]
    if level=="max":x=req("PATCH","characters/"+x["id"],json={"level":x["max_level"]}).json()
    return x
bad=c.post("characters",json={"seed":121,"overrides":{"faction_id":"canids","subtype":"canids_beagle","archetype":"constrictor","rank":6}})
assert bad.status_code==422,bad.text
dog=create(122,"canids","canids_beagle","scout",6,"max")
dog2=create(123,"canids","canids_beagle","pack_hunter",1)
eagle=create(124,"birds_of_prey","birds_of_prey_golden_eagle","aerial_hunter",6,"max")
mole=create(125,"small_mammals","small_mammals_european_mole","burrower",1)
lion=create(126,"felids","felids_lion","apex_predator",1)
assert dog["rank"]==6 and dog2["rank"]==1 and dog["taxon_id"]==dog2["taxon_id"]
assert dog["variant_kind"]=="breed" and eagle["anatomy_id"]=="avian" and "fly" in eagle["movement_ids"]
assert dog["origin"] in dog["habitat_ids"] and eagle["origin"] in eagle["habitat_ids"]
assert get("characters?taxon=domestic_dog")["total"]==2
assert get("characters?subtype=canids_beagle&taxon=domestic_dog&variant_kind=breed")["total"]==2
assert get("characters?movement=fly")["total"]==1
assert get("characters?movement=fly&taxon=domestic_dog")["total"]==0
assert c.get("characters?anatomy=unknown").status_code==422
assert "feathers" in eagle["natural_slots"] and "feathers" not in dog["natural_slots"]
print("PASS actual taxonomy, mononyms, rank independence, class restrictions and pre-page roster filters",flush=True)
scene=d["anatomy"]["habitats"][dog["habitat_ids"][0]]["scene_ids"][0]
b=post("battles",{"members":[dog["id"],eagle["id"]],"opponents":[mole["id"],lion["id"]],"mode":"sandbox","control":"auto","background":scene,"initial":{"B0":{"statuses":["burrowed"]}}})
assert b["habitat"]["id"]==dog["habitat_ids"][0]
assert any(u.get("habitat_matched") for u in b["units"] if u["character"]==dog["id"])
eu=next(u for u in b["units"] if u["character"]==eagle["id"])
assert eu["ground_mitigation"]>0 and "fly" in eu["movement_ids"]
mu=next(u for u in b["units"] if u["character"]==mole["id"])
assert "burrowed" in mu["withdraw_statuses"]
for _ in range(10):
    b=post("battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
    if b["status"]=="complete":break
assert b["status"]=="complete"
# Actual rewarded battle loot must belong to a usable physical slot of a
# participating animal, not a random incompatible natural adaptation.
b=post("battles",{"members":[dog["id"]],"mode":"arena","control":"auto","rank":1,"level":1,"size":1,"background":scene})
for _ in range(10):
    b=post("battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
    if b["status"]=="complete":break
assert b["winner"]=="A"
loot=b.get("loot_awarded",b.get("rewards",{}).get("loot",[]))
if loot:
    assert all(set(i.get("allowed_slots",[i["slot"]]))&set(dog["natural_slots"]) for i in loot)
    item=loot[0];slot=next(iter(set(item.get("allowed_slots",[item["slot"]]))&set(dog["natural_slots"])))
    req("POST","gear/equip",json={"character":dog["id"],"item":item["id"],"slot":slot})
print("PASS actual habitat snapshot, flight/burrow metadata and compatible targeted adaptations",flush=True)
raw=req("POST","portable/export",json={"kind":"profile"}).content
post("auth/logout",{});c.headers.pop("X-UD-Profile",None)
reg("anatomy-target")
req("POST","portable/import",files={"file":("animal.zip",raw,"application/zip")})
restored=get("characters?taxon=domestic_dog");assert restored["total"]==2
assert all(x["taxon_id"]=="domestic_dog" and x["anatomy_id"]=="quadruped" for x in restored["characters"])
print("PASS portable animal taxonomy and natural adaptation restore",flush=True)
