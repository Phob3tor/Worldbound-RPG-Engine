"""Actual Worldbound HTTP/independent simulated ComfyUI integration."""
import io,json,os,time
from pathlib import Path
from contextlib import contextmanager
import httpx
from PIL import Image

BASE=os.environ["UD_TEST_URL"]
@contextmanager
def client(name,module):
    c=httpx.Client(base_url=BASE,timeout=90,trust_env=False)
    me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","module_id":module,"game_mode":"sandbox"}).raise_for_status().json()
    c.headers["X-UD-Profile"]=me["id"]
    c.patch("/api/settings",json={"comfy_mode":"mock"}).raise_for_status()
    try:yield c
    finally:c.close()
def get(c,path):return c.get("/api/"+path).raise_for_status().json()
def post(c,path,body=None):return c.post("/api/"+path,json=body or {}).raise_for_status().json()
def wait(c,func,predicate,timeout=130):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        v=func(c)
        if predicate(v):return v
        time.sleep(.35)
    raise AssertionError(str(v)[:3200])
def entries(c,path="mission-backgrounds"):
    return {i["key"]:i for i in get(c,path)["items"]}
def image(c,mid,size):
    raw=c.get("/api/media/"+mid).raise_for_status().content
    with Image.open(io.BytesIO(raw)) as im:
        assert im.format=="JPEG" and im.size==size,(mid,im.size)
with client("arena-gen-a","arena-of-empires") as a,client("arena-gen-b","arena-of-empires") as b,client("arena-other-world","underworld-dynasty") as other:
    root=Path(os.environ["WB_MODULES"])
    man=json.loads((root/"arena-of-empires/manifest.json").read_text());names=json.loads((root/"arena-of-empires"/man["content"]["names"]).read_text())
    factions=json.loads((root/"arena-of-empires/content/factions.json").read_text())["factions"]
    portraits=[]
    request_specs=[("numidians","female","retiarius"),("numidians","male","secutor"),("greeks","female","hoplomachus"),("romans","male","murmillo")]
    ids=[]
    for seed,(nation,gender,klass) in enumerate(request_specs,1001):
        ids.append(post(a,"jobs",{"seed":seed,"token":"custom","count":1,"overrides":{"faction_id":nation,"gender":gender,"archetype":klass}})["ids"][0])
    def jobs(c):return {j["id"]:j for j in get(c,"jobs")["jobs"] if j["id"] in ids}
    results=wait(a,jobs,lambda rows:all(rows.get(id,{}).get("status") in ("complete","failed") for id in ids))
    for id,(nation,gender,klass) in zip(ids,request_specs):
        j=results[id];assert j["status"]=="complete",j
        base=j["payload"]["base"];ident=j["result"]["identity"];pool=names["pools"][nation]
        assert base["faction_id"]==nation and base["name_pool"]==nation and base["gender"]==gender
        assert ident["first_name"] in pool["first_"+gender] and ident["last_name"] in pool.get("last_"+gender,pool["last"])
        assert not ident["alias"] or ident["alias"] in pool["alias"]
        prompt=j["result"]["metadata"]["portrait"]["parameters"]["prompt"]
        assert "Arena of Empires" in prompt and factions[nation]["name"] in prompt and gender in prompt
        assert "No modern clothes" in prompt and "medieval plate armor" in prompt
        for field in ("skin","hair_color","eye_color","clothes","armor_style","headwear"):
            if base.get(field) not in (None,"","none"):assert base[field] in prompt,(field,base[field])
        text=j["result"]["metadata"]["bio"]["parameters"]["user_prompt"]
        facts=json.loads(text.split("Character: ",1)[1])
        assert facts["group_name"]==factions[nation]["name"] and facts["gender"]==gender
        assert facts["first_name"]==ident["first_name"] and facts["last_name"]==ident["last_name"]
        assert "Arena of Empires" in j["result"]["metadata"]["bio"]["parameters"]["system_prompt"]
        assert "[MOCK]" in ident["biography"] and "behind the Veil" not in ident["biography"]
        image(a,j["result"]["portrait"],(256,256));portraits.append(j["result"]["portrait"])
        assert b.get("/api/media/"+portraits[-1]).status_code==404
    assert len(set(portraits))==4
    catalog=get(a,"mission-backgrounds");cats=catalog["categories"]
    for k,n in {"faction":12,"class":14,"ability":200,"talent-tree":18,"talent":126,"damage":8,"fame":5,"category":22,"generic":20}.items():
        assert cats[k]["total"]>=n,(k,cats.get(k))
    assets={i["key"]:i for i in catalog["items"]}
    chosen=["token:standard","faction:numidians","class:medicus","talent-tree:combat_mastery","talent-background:combat_mastery",
            "damage:piercing","category:sword","fame:crowd_favorite","scene-mode:ludus","challenge:daily-boss"]
    chosen.append(next(k for k in assets if k.startswith("talent:")))
    chosen.append(next(k for k in assets if k.startswith("achievement:")))
    for k in chosen:
        assert "Arena of Empires" in assets[k]["prompt"],k
        if assets[k]["asset_type"]=="icon":assert "centered horizontally and vertically" in assets[k]["prompt"] and "medium-gray" in assets[k]["prompt"]
    assert post(a,"mission-backgrounds/queue",{"keys":chosen,"width":512,"icon_size":128})["added"]==len(chosen)
    assert post(b,"mission-backgrounds/queue",{"keys":chosen,"width":512,"icon_size":128})["added"]==0
    ready=wait(b,entries,lambda rs:all(rs[k]["status"]=="complete" and rs[k]["image"] for k in chosen))
    for k in chosen:
        mid=ready[k]["image"];assert mid.startswith("wb-") and ready[k]["shared"]
        image(b,mid,(128,128) if assets[k]["asset_type"]=="icon" else (512,288))
        assert other.get("/api/media/"+mid).status_code==404
    # Fixed national portraits in campaign and boss keys.
    foes=entries(a,"enemy-portraits")
    ek=[next(k for k in foes if k.startswith("campaign:")),next(k for k in foes if k.startswith("boss:")),next(k for k in foes if k.startswith("pool:") and ":numidians:" in k)]
    assert post(a,"enemy-portraits/queue",{"keys":ek})["added"]==3
    assert post(b,"enemy-portraits/queue",{"keys":ek})["added"]==0
    ready=wait(b,lambda c:entries(c,"enemy-portraits"),lambda rs:all(rs[k]["status"]=="complete" and rs[k]["image"] for k in ek))
    for k in ek:
        assert "Arena of Empires" in ready[k]["prompt"] and ready[k]["shared"]
        image(b,ready[k]["image"],(256,256))
    assert "Numidians" in ready[ek[-1]]["prompt"]
    # Relationship story includes actual declared national context and stays private.
    chars=[results[id]["result"]["character"] for id in ids[:2]]
    rel=post(a,"relationships",{"members":chars})
    post(a,f"relationships/{rel['id']}/generate")
    rows=lambda c:get(c,"relationships?character="+chars[0])
    rel2=wait(a,rows,lambda rs:any(r["id"]==rel["id"] and r.get("generation",{}).get("status") in ("complete","failed") for r in rs))
    assert next(r for r in rel2 if r["id"]==rel["id"])["generation"]["status"]=="complete"
    archive=a.post("/api/portable/export",json={"kind":"profile"}).raise_for_status().content
    imported=b.post("/api/portable/import",files={"file":("arena.zip",archive,"application/zip")}).raise_for_status().json()
    assert imported["characters"]>=4 and get(b,"characters")["total"]>=4
    imported_assets=get(b,"mission-backgrounds/map")["assets"]
    source_assets=get(a,"mission-backgrounds/map")["assets"];assert all(imported_assets[k]==source_assets[k] for k in chosen)
    print("PASS Arena strict national names and identity prompts, national pool/boss/campaign portraits, extended talent/damage/category/fame/achievement/location asset graph generation and shared cache isolation, private recruits and relationship LLM, portable profile archive roundtrip")
