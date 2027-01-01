"""Actual Ashes settlement API and portable restore. Uses only isolated test DB."""
import concurrent.futures,io,json,os,sqlite3,time
import httpx
URL=os.environ["UD_TEST_URL"];DATA=os.environ["UD_DATA"]
assert DATA.startswith("/tmp/"),"Isolated fixture only"
c=httpx.Client(base_url=URL+"/api/",timeout=120,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:2000]);return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,json=body).json()
def reg(username):
    a=post("auth/register",{"username":username,"password":"integration-test-password","module_id":"ashes-of-humanity","game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=a["id"];return a
def building(s,id):return next(x for x in s["buildings"] if x["id"]==id)
def fixture_adjust(owner):
    """Simulated server time and resources in disposable SQLite only."""
    with sqlite3.connect(DATA+"/underworld.sqlite3") as db:
        id,d=db.execute("select id,data from entries where owner=? and kind='settlement'",(owner,)).fetchone()
        d=json.loads(d);d["last_tick"]-=100*3600000
        db.execute("update entries set data=? where id=?",(json.dumps(d),id))
def fixture_wallet(owner,mats):
    with sqlite3.connect(DATA+"/underworld.sqlite3") as db:
        id,d=db.execute("select id,data from entries where owner=? and kind='gear_materials'",(owner,)).fetchone()
        d=json.loads(d);d.update({k:100000 for k in mats})
        db.execute("update entries set data=? where id=?",(json.dumps(d),id))
a=reg("settlement-source")
s=get("settlement");assert s["enabled"] and len(s["buildings"])==14
with sqlite3.connect(DATA+"/underworld.sqlite3") as db:
    assert not db.execute("select id from entries where owner=? and kind='settlement'",(a["id"],)).fetchone()
team=[post("characters",{"seed":9100+i,"overrides":{"rank":6}}) for i in range(5)]
for ch in team:req("PATCH","characters/"+ch["id"],json={"level":ch["max_level"]})
ids=[x["id"] for x in team];w=ids[0]
s=post("settlement/assign",{"building":"salvage_yard","members":[w]});assert w in s["assigned_ids"]
assert c.post("battles",json={"mode":"arena","members":[w],"rank":1,"level":1,"size":1}).status_code==409
assert c.post("settlement/assign",json={"building":"greenhouse","members":[w]}).status_code==409
fixture_adjust(a["id"])
s=get("settlement");expected=s["pending"]["scrap"];assert 100<=expected<=200
# Two simultaneous calls: only one gets the credited output.
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    rs=list(pool.map(lambda _:post("settlement/claim",{}),range(2)))
assert sum(x["last_action"]["claimed"].get("scrap",0) for x in rs)==expected
assert post("settlement/claim",{})["last_action"]["claimed"]=={}
print("PASS server-clock 24h cap, concurrent exactly-once claims, busy locks",flush=True)
fixture_wallet(a["id"],s["materials"])
before=get("settlement")
for name in ("workshop","garage","barracks"):
    s=post("settlement/upgrade",{"building":name});assert building(s,name)["level"]==1
assert s["effects"]["craft_duration"]>.0 and s["effects"]["expedition_duration"]>.0 and s["effects"]["training_cost"]>.0
# Real craft job snapshot and validation through import.
catalog=get("crafting");recipe=next(r for r in catalog["recipes"] if r.get("duration",0)>0)
p=post("crafting/preview",{"recipe":recipe["id"],"batch":1});assert p["can_craft"] and p["duration"]<=recipe["duration"] and p["settlement_discount"]>0
order=post("crafting/start",{"recipe":recipe["id"],"batch":1,"preview_token":p["preview_token"]})
assert order["settlement_discount"]==p["settlement_discount"]
routes=get("expeditions")["routes"];gate=next(r for r in routes if r.get("settlement_requirement"))
assert gate["settlement_unlocked"] is False
assert c.post("expeditions",json={"route":gate["id"],"members":[]}).status_code==409
for name in ("command_center","power_station","communications_tower","communications_tower"):
    s=post("settlement/upgrade",{"building":name})
routes=get("expeditions")["routes"];assert next(r for r in routes if r["id"]=="technology_recovery")["settlement_unlocked"] is True
# Start any foot route with compatible ranks and actual reserved roster.
foot=next(r for r in routes if not r.get("vehicle") and not r.get("settlement_requirement") and r["size"]<=4 and r["rank"]<=6 and r["level"]<=team[0]["max_level"])
trip=post("expeditions",{"route":foot["id"],"members":ids[1:1+foot["size"]]})
assert trip["settlement_discount"]>0 and trip["ends"]-trip["started"]<foot["seconds"]
assert c.post("settlement/assign",json={"building":"garage","members":[ids[1]]}).status_code==409
fixture_adjust(a["id"])
archive=req("POST","portable/export",json={"kind":"profile"}).content
post("auth/logout",{});c.headers.pop("X-UD-Profile",None)
fresh=reg("settlement-target")
req("POST","portable/import",files={"file":("settlement.zip",archive,"application/zip")})
restored=get("settlement");assert building(restored,"workshop")["level"]==1 and building(restored,"communications_tower")["level"]==2
assert building(restored,"salvage_yard")["assigned"][0]["id"]!=w
assert restored["pending"]["scrap"]>0
assert c.post("portable/import",files={"file":("settlement.zip",archive,"application/zip")}).status_code>=400
print("PASS building effects, optional route gate, real craft/expedition timers, portable settlement worker/pending restore",flush=True)
