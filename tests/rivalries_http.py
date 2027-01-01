"""Actual Ascendant HTTP flow with local deterministic ComfyUI mock."""
import os,time,io
import httpx
from PIL import Image
url=os.environ["UD_TEST_URL"]
c=httpx.Client(base_url=url+"/api/",timeout=120,trust_env=False)

def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:2000]);return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,json=body).json()
def register(name):
    a=post("auth/register",{"username":name,"password":"integration-test-password","module_id":"ascendant","game_mode":"sandbox"})
    c.headers["X-UD-Profile"]=a["id"]
    req("PATCH","settings",json={"comfy_mode":"mock","bio_language":"en"})
    return a
def finish(b):
    for _ in range(10):
        b=post("battles/"+b["id"]+"/move",{"auto":True,"steps":1000})
        if b["status"]=="complete":
            assert b["winner"]=="A",b["winner"];return b
    raise AssertionError("Battle did not terminate")
def await_job(path,id):
    for _ in range(400):
        data=get(path);e=next(x for x in data.get("rivals",data.get("runs",[])) if x["id"]==id);j=e["job"]
        if j["status"] in ("failed","complete"):break
        time.sleep(.25)
    assert j["status"]=="complete",j
    return e

a=register("rivalries-source")
team=[]
for index in range(5):
    hero=post("characters",{"seed":9307+index,"overrides":{"rank":6}})
    req("PATCH","characters/"+hero["id"],json={"level":hero["max_level"]});team.append(hero["id"])
r=post("nemeses",{});assert r["stage"]==1 and r["thematic_identity"]["enabled"]
post("nemeses/"+r["id"]+"/art",{"phase":"image"});r=await_job("nemeses",r["id"])
assert r["private_image"];raw=req("GET","media/"+r["private_image"]);assert Image.open(io.BytesIO(raw.content)).format=="JPEG"
post("nemeses/"+r["id"]+"/art",{"phase":"text"});r=await_job("nemeses",r["id"]);assert "[MOCK]" in r["story"]
b=post("nemeses/"+r["id"]+"/challenge",{"members":team,"control":"auto"})
assert c.post("battles",json={"mode":"arena","members":team,"rank":1,"level":1,"size":1}).status_code==409
result=finish(b);r=next(x for x in get("nemeses")["rivals"] if x["id"]==r["id"]);assert r["stage"]==2
print("PASS rival image, story, real battle, team lock and development",flush=True)
templates=get("crises")["templates"];run=post("crises",{"template":templates[0]["id"]})
post("crises/"+run["id"]+"/art",{"phase":"image"});run=await_job("crises",run["id"]);assert run["stages"][0]["image"]
for i in range(len(run["stages"])):
    result=finish(post("crises/"+run["id"]+"/challenge",{"members":team,"control":"auto"}))
assert result["rewards"]["promotion"]>0
replay=post("crises",{"template":run["template"]});assert not replay["first_clear_available"]
active=post("crises/"+replay["id"]+"/challenge",{"members":team,"control":"auto"})
archive=req("POST","portable/export",json={"kind":"profile"}).content
post("auth/logout",{});c.headers.pop("X-UD-Profile",None)
register("rivalries-target")
req("POST","portable/import",files={"file":("rivalries.zip",archive,"application/zip")})
r2=get("nemeses")["rivals"][0];assert r2["stage"]==r["stage"] and r2["private_image"] and r2["private_image"]!=r["private_image"]
assert req("GET","media/"+r2["private_image"]).is_success
runs=get("crises")["runs"];assert any(x["status"]=="complete" for x in runs);assert any(x["status"]=="active" and not x["battle_id"] and not x["first_clear_available"] for x in runs)
assert get("generation/timing?namespace=private")["remaining"]==0
print("PASS actual multistage crisis, ledger, private image and complete portable restore",flush=True)
