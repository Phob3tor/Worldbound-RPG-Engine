"""Actual four-world game HTTP server and independent ComfyUI mock."""
import io,json,os,time
from pathlib import Path
from contextlib import ExitStack,contextmanager
import httpx
from PIL import Image

BASE=os.environ["UD_TEST_URL"]
@contextmanager
def client(name,module,language="en"):
    c=httpx.Client(base_url=BASE,timeout=90,trust_env=False)
    me=c.post("/api/auth/register",json={"username":name,"password":"test-password-123","module_id":module,"game_mode":"sandbox"}).raise_for_status().json()
    c.headers["X-UD-Profile"]=me["id"]
    c.patch("/api/settings",json={"comfy_mode":"mock","bio_language":language}).raise_for_status()
    try:yield c
    finally:c.close()
def get(c,path):return c.get("/api/"+path).raise_for_status().json()
def post(c,path,body=None):return c.post("/api/"+path,json=body or {}).raise_for_status().json()
def wait(c,func,predicate,timeout=180):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        v=func(c)
        if predicate(v):return v
        time.sleep(.5)
    raise AssertionError(str(v)[:3200])
def entries(c,path="mission-backgrounds"):
    return {i["key"]:i for i in get(c,path)["items"]}
def image(c,mid,size):
    raw=c.get("/api/media/"+mid).raise_for_status().content
    with Image.open(io.BytesIO(raw)) as im:
        assert im.format=="JPEG" and im.size==size,(mid,im.size)
with ExitStack() as stack:
    modules=("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms")
    clients=[stack.enter_context(client("arc-"+str(i),m)) for i,m in enumerate(modules)]
    a=clients[-1];b=stack.enter_context(client("arc-shared-b","arcane-realms"))
    # Queue actual recruits across all modules before waiting to demonstrate the
    # one shared GPU worker switches owner/module correctly.
    requests=[]
    for i,c in enumerate(clients[:3]):
        requests.append((c,post(c,"jobs",{"seed":101+i,"token":"standard","count":1})["ids"][0],("urban noir","Modern Horror","Arena of Empires")[i]))
    for i,(fid,sub,cl) in enumerate((("elementals","fire","sorcerer"),("constructs","crystal_construct","runemaster"))):
        requests.append((a,post(a,"jobs",{"seed":200+i,"token":"custom","count":1,"overrides":{"faction_id":fid,"subtype":sub,"archetype":cl,"gender":"female"}})["ids"][0],"Arcane Realms"))
    for c,id,style in requests:
        job=wait(c,lambda c:next(j for j in get(c,"jobs")["jobs"] if j["id"]==id),lambda j:j["status"] in ("failed","complete"))
        assert job["status"]=="complete",job
        prompt=job["result"]["metadata"]["portrait"]["parameters"]["prompt"];assert style in prompt
        if c is a:
            assert "nonbiological humanoid" in prompt and "apparent age" not in prompt
            facts=json.loads(job["result"]["metadata"]["bio"]["parameters"]["user_prompt"].split("Character: ",1)[1])
            assert facts["nonbiological"] and facts["identity_presentation"]=="female" and "gender" not in facts
            assert facts["subtype"] in ("fire","crystal_construct") and "Eldervale" in job["result"]["identity"]["biography"]
            assert b.get("/api/media/"+job["result"]["portrait"]).status_code==404
        image(c,job["result"]["portrait"],(256,256))
    # Every old module receives its own crafting imagery and optional text lore.
    old_keys=[]
    for c in clients[:3]:
        catalog=entries(c)
        key=next(k for k in catalog if k.startswith("craft-station:"))
        assert catalog[key]["lore_enabled"]
        old_keys.append((c,key))
        assert post(c,"mission-backgrounds/queue",{"keys":[key],"include_lore":True,"icon_size":128})["added"]==1
    # All new asset categories available from declarative data in Arcane.
    assets=entries(a);types={x["category"] for x in assets.values()}
    requested=("item-set","craft-station","craft-station-background","craft-category","recipe","socket","component","enchantment","resource","summon","material")
    assert set(requested)<=types
    chosen=[next(x["key"] for x in assets.values() if x["category"]==category) for category in requested]
    lore_keys=[next(x["key"] for x in assets.values() if x["category"]==category) for category in ("material","component","enchantment","summon")]
    for k in chosen:
        assert "Arcane Realms" in assets[k]["prompt"],k
        if assets[k]["asset_type"]=="icon":assert "centered horizontally and vertically" in assets[k]["prompt"] and "medium-gray" in assets[k]["prompt"]
    assert post(a,"mission-backgrounds/queue",{"keys":lore_keys,"include_lore":True,"width":512,"icon_size":128})["added"]==len(lore_keys)
    remaining=[k for k in chosen if k not in lore_keys]
    assert post(a,"mission-backgrounds/queue",{"keys":remaining,"width":512,"icon_size":128})["added"]==len(remaining)
    assert post(b,"mission-backgrounds/queue",{"keys":chosen,"width":512,"icon_size":128})["added"]==0
    for c,key in old_keys:
        row=wait(c,entries,lambda rs:rs[key]["image"] and rs[key]["lore_status"]=="complete")[key]
        assert row["shared"] and row["description_ai"] and "[MOCK]" in row["description_ai"]
        image(c,row["image"],(128,128))
        assert a.get("/api/media/"+row["image"]).status_code==404
    ready=wait(b,entries,lambda rs:all(rs[k]["image"] and rs[k]["status"]=="complete" for k in chosen) and all(rs[k]["lore_status"]=="complete" for k in lore_keys))
    for k in chosen:
        mid=ready[k]["image"]
        assert mid.startswith("wb-") and ready[k]["shared"]
        image(b,mid,(512,288) if assets[k]["asset_type"]=="background" else (128,128))
        assert clients[0].get("/api/media/"+mid).status_code==404
    for k in lore_keys:assert "[MOCK]" in ready[k]["description_ai"] and ready[k]["label"] in ready[k]["description_ai"]
    # Generate a second language from the same world data without replacing the image.
    k=lore_keys[0];stored=ready[k]["image"]
    assert b.patch("/api/settings",json={"bio_language":"de"}).raise_for_status()
    assert entries(b)[k]["lore_status"]=="missing"
    assert post(b,"mission-backgrounds/queue",{"keys":[k],"lore_only":True})["added"]==1
    de=wait(b,entries,lambda rs:rs[k]["lore_status"]=="complete")[k]
    assert de["image"]==stored and "Katalogeintrag" in de["description_ai"]
    assert get(a,"mission-backgrounds/map")["descriptions"][k]!=de["description_ai"]
    # Distinct subtype-specific enemy art from exact module roots.
    foes=entries(a,"enemy-portraits")
    pool_fire=next(k for k in foes if k.startswith("pool:") and ":elementals:fire:" in k)
    pool_water=next(k for k in foes if k.startswith("pool:") and ":elementals:water:" in k)
    assert post(a,"enemy-portraits/queue",{"keys":[pool_fire,pool_water]})["added"]==2
    er=wait(b,lambda c:entries(c,"enemy-portraits"),lambda rs:all(rs[k]["status"]=="complete" and rs[k]["image"] for k in (pool_fire,pool_water)))
    assert er[pool_fire]["prompt"]!=er[pool_water]["prompt"] and "Fire" in er[pool_fire]["label"] and "Water" in er[pool_water]["label"]
    root=Path(os.environ["WB_MODULES"])/"arcane-realms/assets/generated"
    lore=json.loads((root/"lore.json").read_text())
    assert "en|"+k in lore and "de|"+k in lore
    print("PASS four module recruits, distinct nonbiological/subtype prompts, old-world crafting icon/lore, Arcane item-set/crafting/socket/enchantment/resource/summon shared art, actual separate mock LLM descriptions, language isolation, module/media isolation")
