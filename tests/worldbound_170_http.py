"""Black-box v1.7 check against real HTTP and deterministic local ComfyUI mock."""
import io,os,time
import httpx
from PIL import Image

URL=os.environ["UD_TEST_URL"]
WORLDS=tuple(os.getenv("UD_TEST_MODULES","underworld-dynasty,modern-horror,arena-of-empires,arcane-realms,legends-of-olympus,galactic-dominion,tides-of-fortune,ascendant,ashes-of-humanity").split(","))
c=httpx.Client(base_url=URL+"/api/",timeout=120,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs)
    assert r.is_success,(path,r.status_code,r.text[:1600])
    return r
def get(path):return req("GET",path).json()
def post(path,body):return req("POST",path,json=body).json()
def patch(path,body):return req("PATCH",path,json=body).json()
def finish(battle):
    for _ in range(10):
        battle=post("battles/"+battle["id"]+"/move",{"auto":True,"steps":1000})
        if battle["status"]=="complete":return battle
    raise AssertionError(("Battle did not terminate",battle["mode"],battle["round"]))
def generated(catalog,faction,seed):
    opts={"rank":3}
    if faction:
        p=catalog["species"][faction]
        opts.update(faction_id=faction,subtype=p["subtypes"][0]["id"],form=p["subtypes"][0]["forms"][0]["value"])
    start=post("jobs",{"seed":seed,"token":"custom","count":1,"overrides":opts})
    jid=start["ids"][0]
    for _ in range(450):
        rows=get("jobs")["jobs"]
        job=next(j for j in rows if j["id"]==jid)
        if job["status"] in ("failed","complete"):break
        time.sleep(.25)
    assert job["status"]=="complete",job
    r=job["result"]; st=get("characters/"+r["character"])["state"]
    assert st["identity"]["first_name"] and st["identity"]["last_name"]
    assert st["rank"]==3
    if faction:assert st["faction_id"]==faction
    image=req("GET","media/"+r["portrait"])
    with Image.open(io.BytesIO(image.content)) as im:
        assert im.format=="JPEG" and im.size==(256,256)
    prompt=r["metadata"]["portrait"]["parameters"]["prompt"]
    assert isinstance(prompt,str) and len(prompt)>40
    print("Mock-generated:",get("auth/me")["module_id"],st.get("species"),st["archetype"],flush=True)
    return r

for i,module in enumerate(WORLDS):
    a=post("auth/register",{"username":"wb170-"+module,"password":"integration-test-password","game_mode":"sandbox","module_id":module})
    c.headers["X-UD-Profile"]=a["id"]
    patch("settings",{"comfy_mode":"mock","bio_language":"en"})
    catalog=get("content")
    if module!="ashes-of-humanity":
        assert not catalog.get("environment_enabled")
        assert get("settlement")["enabled"] is False
    choices={"modern-horror":"vampires","arcane-realms":"orcs","legends-of-olympus":"cyclopes","galactic-dominion":"threxians","tides-of-fortune":"drowned","ashes-of-humanity":"mutants"}
    faction=choices.get(module)
    if faction not in catalog["species"]:faction=next(iter(catalog["species"]),None)
    r=generated(catalog,faction,417+i)
    st=get("characters/"+r["character"])["state"]
    assert st["individualization_version"]==1 and st["attribute_potential"] and isinstance(st["traits"],list)
    if module not in ("galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity"):
        post("auth/logout",{});c.headers.pop("X-UD-Profile",None)
        continue
    tides=module=="tides-of-fortune"
    ascendant=module=="ascendant"
    ashes=module=="ashes-of-humanity"
    assert len(catalog["classes"])>=(24 if ascendant else 18 if tides else 20) and len(catalog["abilities"])>=(500 if ascendant else 350)
    assert len(catalog["species"])>=(4 if tides or ascendant else 8 if ashes else 16) and len(catalog["damage_types"])>=(11 if tides else 12)
    assert len(catalog["campaign"])>= (1 if ascendant else 8) and sum(len(x["missions"]) for x in catalog["campaign"])>= (20 if ascendant else 40)
    dimension="organization" if ascendant else "power" if tides else "affiliation" if ashes else "government"
    cfg=get("factions");assert cfg["dimension"]==dimension and len(cfg["factions"])>= (1 if ascendant else 12)
    government=cfg["factions"][0]["id"]
    group=catalog["groupings"];assert any(x["id"]==dimension and len(x["members"])>= (1 if ascendant else 12) for x in group)
    more=[pid for pid in catalog["species"] if pid!=faction]
    chars=[]
    for j,pid in enumerate(([faction,*more]*2)[:5]):
        p=catalog["species"][pid]
        char=post("characters",{"seed":900+j,"overrides":{"faction_id":pid,"groups":{dimension:government},"rank":6}})
        patch("characters/"+char["id"],{"level":char["max_level"]})
        chars.append(char["id"])
    synth=next((pid for pid in catalog["species"] if 'synth' in pid),None)
    if synth:generated(catalog,synth,982)
    if tides:
        generated(catalog,"sea_wraiths",985)
        assert len(get("expeditions")["routes"])>=10
        assert any(x["id"]=="origin" for x in group)
    current=get("factions");f=next(x for x in current["factions"] if x["id"]==government)
    assert f["members"]>=5 and f["icon_key"].startswith("group:"+dimension+":")
    assert not {x["id"] for x in current["factions"]}&set(catalog["species"])
    # The political reputation dimension is independent of species.
    battle=finish(post("battles",{"mode":"arena","members":chars,"rank":1,"level":1,"size":1,"seed":919,"control":"auto"}))
    assert battle["winner"]=="A",battle["winner"]
    after=next(x for x in get("factions")["factions"] if x["id"]==government)
    assert after["reputation"]>f["reputation"],(f,after)
    print("PASS political affiliation reputation",government,after["reputation"],flush=True)
    missions=catalog["campaign"][0]["missions"]
    bosses=get("bosses")["bosses"]; raids=get("raids")["raids"]
    assert bosses and raids and get("tower")["floors"]
    for mode,params in [("campaign",{"mission":missions[0]["id"]}),("boss",{"boss_id":bosses[0]["id"],"boss_tier":"street"}),("raid",{"raid_id":raids[0]["id"]}),("tower",{"tower_floor":1}),("survival",{"rank":1,"level":1,"size":2,"waves":2}),("training",{"rank":1,"level":1,"size":2})]:
        battle=finish(post("battles",{"mode":mode,"members":chars,"control":"auto",**params}))
        print("PASS combat mode",mode,battle["winner"],battle["round"],flush=True)
    for endpoint in ("contracts","expeditions","bounties","market","challenges","crafting","gear","farming","enemy-portraits","mission-backgrounds"):
        result=get(endpoint);assert result is not None,endpoint
        print("PASS catalogue",endpoint,flush=True)
    if ashes:
        s=get("settlement")
        assert s["enabled"] and len(s["buildings"])==14 and {"scrap","metal","components","electronics","fuel","water","food","medical_supplies","research_data","biomass","rare_alloys","energy_cells"}<=set(s["material_names"])
        assert catalog["environment_enabled"]
        print("PASS optional settlement and environmental catalogue",flush=True)
    # The same unlocked mission can be repeated through the persistent farm queue.
    farm=post("farming",{"mission":missions[0]["id"],"members":chars,"count":1})
    for _ in range(120):
        farm=get("farming/"+farm["id"])
        if farm["status"] not in ("queued","running"):break
        time.sleep(.25)
    assert farm["status"]=="complete" and farm["completed"]==1,farm
    print("PASS persistent auto-farming",flush=True)
    # The new mode uses the original ten-token onboarding.
    timing=get("generation/timing");assert timing is not None
    raw=req("POST","portable/export",json={"kind":"profile"})
    assert raw.content[:2]==b"PK"
    post("auth/logout",{})
    fresh=post("auth/register",{"username":"wb170-"+module+"-progression","password":"integration-test-password","game_mode":"progression","module_id":module})
    assert fresh["recruit_tokens"]["standard"]==10
    c.headers["X-UD-Profile"]=fresh["id"]
    assert get("characters")["total"]==0
    post("auth/logout",{})
print("PASS requested modules and game modes:",", ".join(WORLDS),flush=True)
