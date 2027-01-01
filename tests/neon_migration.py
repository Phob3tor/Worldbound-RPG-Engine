"""Test real 1.18.0 -> 1.19.0 migrations in two separate processes.

Called from neon_migration.sh against a shipped baseline ZIP,
using only disposable data and module directories.
"""
import hashlib, io, json, os, sqlite3, zipfile
from pathlib import Path
from fastapi.testclient import TestClient
from PIL import Image
from ud.main import app

DATA=Path(os.environ["UD_DATA"])
WORLDS=("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming","midnight-society","celestial-bureaucracy","the-grand-debate","embers_of_resistance","great_expedition","last_broadcast","carnival_of_shadows")
PASSWORD="worldbound-upgrade-test-only"
def sha(content): return hashlib.sha256(content).hexdigest()
def assert_preserved(old,new,path=""):
    # New optional metadata is compatible; pre-existing data may not change.
    if isinstance(old,dict):
        assert isinstance(new,dict),path
        for k,v in old.items():
            assert k in new,path+" missing "+str(k)
            assert_preserved(v,new[k],path+"."+str(k))
    elif isinstance(old,list):
        assert isinstance(new,list) and len(old)==len(new),path
        for i,v in enumerate(old):assert_preserved(v,new[i],path+"."+str(i))
    else:assert old==new,(path,old,new)

def request(c,method,path,**kwargs):
    r=c.request(method,"/api/"+path,**kwargs)
    assert r.is_success,(method,path,r.status_code,r.text[:1000])
    return r
def register(c,module,username):
    a=request(c,"POST","auth/register",json={"username":username,"password":PASSWORD,"game_mode":"sandbox","module_id":module}).json()
    c.headers["X-UD-Profile"]=a["id"]
    return a
def auth(c,module,prior):
    a=request(c,"POST","auth/login",json={"username":"upgrade-"+module,"password":PASSWORD}).json()
    c.headers["X-UD-Profile"]=a["id"]
    assert a["id"]==prior["account"] and a["module_id"]==module
    return a
def logout(c):
    request(c,"POST","auth/logout");c.headers.pop("X-UD-Profile",None)
def global_fixture(c,phase):
    # Synthetic operator token configured exclusively for the disposable DB.
    from ud.auth import attempts
    attempts.clear();os.environ['WB_ART_REQUIRE_OPERATOR_KEY']='true';os.environ['WB_ART_OPERATOR_KEY']='migration-global-art-test-key'
    c.headers['X-WB-Art-Operator']='1'
    request(c,'POST','global-art/unlock',json={'key':'migration-global-art-test-key'})
    if phase=='before':
        request(c,'PATCH','global-art/settings',json={'connection':'mock','width':192,'height':192,'icon_size':128,'enemy_pool_mode':'compact','enemy_pool_overrides':{'the-dreaming':'detailed'},'styles':{'last_broadcast':'western-comic','underworld-dynasty':'noir'},'flux_config':{'loras':[{'id':'shared-style','model':'shared-style.safetensors','model_strength':0.55,'clip_strength':0.4}]}})
        settings=request(c,'GET','global-art/settings').json()['settings']
        (DATA/'global-settings.json').write_text(json.dumps(settings))
    else:
        settings=request(c,'GET','global-art/settings').json()['settings']
        assert_preserved(json.loads((DATA/'global-settings.json').read_text()),settings,path="global art settings")
        print('PASS installation-wide art settings and per-world overrides',flush=True)
    request(c,'POST','global-art/logout');c.headers.pop('X-WB-Art-Operator',None)
    return settings

def prepare(c):
    global_fixture(c,"before")
    stores={}
    for i,module in enumerate(WORLDS):
        from ud.auth import attempts
        attempts.clear() # independent synthetic migration fixtures
        a=register(c,module,"upgrade-"+module)
        request(c,"PATCH","settings",json={"comfy_mode":"mock","bio_language":"de","workflow_overrides":{"flux_gguf":{"file":"portrait/migration-user.api.json"}}})
        request(c,"PUT","enemy-portraits/pool-mode",json={"mode":"compact"})
        buf=io.BytesIO()
        Image.new("RGB",(96,96),(20*i,73,125)).save(buf,format="JPEG")
        media=request(c,"POST","media",files={"file":("portrait.jpg",buf.getvalue(),"image/jpeg")}).json()
        mid=media["id"]
        catalog=request(c,"GET","content").json()
        from ud.content import module_scope
        from ud.shared_assets import store_shared
        key="class:"+catalog["classes"][0]["id"]
        with module_scope(module):
            shared=store_shared(module,"background",key,buf.getvalue(),{"prompt":"Baseline example art","seed":44})
        shared_hash=sha(request(c,"GET","media/"+shared).content)
        char=request(c,"POST","characters",json={"seed":100+i,"overrides":{"rank":6,"archetype":catalog["classes"][0]["id"]},"portrait":mid}).json()
        cid=char["id"]
        if module=="ascendant":
            costume=request(c,"POST","media",files={"file":("variant.jpg",buf.getvalue(),"image/jpeg")}).json()["id"]
            request(c,"POST","characters/"+cid+"/costumes/upload",json={"media_id":costume,"name":"Upgrade fixture","preset":"civilian"})
        request(c,"PATCH","characters/"+cid,json={"level":30,"favorite":True})
        # Fund a disposable fixture, then use the real 1.6 inventory API to
        # acquire/equip a catalog item that is compatible with this recruit.
        from ud.db import Session,Account
        from ud.gear_rules import compatible_gear
        from ud.content import read
        with Session() as db:
            row=db.get(Account,a["id"]);row.training=10000;db.commit()
        st=request(c,"GET","characters/"+cid).json()["state"]
        with module_scope(module):
            gear=next((x for x in read("equipment") if compatible_gear(x,st)),None)
        assert gear is not None,module
        request(c,"POST","inventory/buy",json={"item":gear["id"]})
        request(c,"POST","inventory/equip",json={"item":gear["id"],"character":cid})
        battle=request(c,"POST","battles",json={"mode":"arena","members":[cid],"size":1,"rank":1,"level":1,"seed":100,"control":"auto"}).json()
        char=request(c,"GET","characters/"+cid).json()
        a=request(c,"GET","auth/me").json()
        settlement=None;colony=None
        if module=="ashes-of-humanity":
            worker=request(c,"POST","characters",json={"seed":1892,"overrides":{"rank":3}}).json()
            view=request(c,"GET","settlement").json()
            building=next(b for b in view["buildings"] if b["level"]>0 and b["assignment_capacity"]>0)
            view=request(c,"POST","settlement/assign",json={"building":building["id"],"members":[worker["id"]]}).json()
            settlement={"building":building["id"],"worker":worker["id"]}
        if module=="microcosmos":
            extra=request(c,"POST","characters",json={"seed":1892,"overrides":{"rank":3}}).json()
            d=request(c,"GET","colonies").json();spec=d["specializations"][0]["id"]
            colony=request(c,"POST","colonies",json={"name":"Migration colony","members":[cid,extra["id"]],"specialization":spec}).json()["colonies"][0]
        if module=="the-dreaming":
            request(c,"POST","scenario-paths/journal/notes",json={"title":"Migration journal", "text":"Private fictional note"})
            scenes=request(c,"GET","scenario-paths").json()["regions"]
            request(c,"POST","scenario-paths/compositions",json={"name":"Migration composition","scene":scenes[0]["id"],"rank":1,"level":1})
            a=request(c,"GET","auth/me").json()
        raw=request(c,"POST","portable/export",json={"kind":"profile"}).content
        (DATA/(module+".zip")).write_bytes(raw)
        stores[module]={"account":a["id"],"prefs":a["settings"],"character":char,"battle":battle["id"],"image":sha(request(c,"GET","media/"+mid).content),"shared_id":shared,"shared_hash":shared_hash,"settlement":settlement,"colony":colony}
        logout(c)
        print("Created baseline",module,flush=True)
    (DATA/"before.json").write_text(json.dumps(stores))
def supplement_midnight(c):
    """Populate actual 1.12-specific state in the shipped baseline (before migration)."""
    from ud.auth import attempts
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text())
    old=stores["midnight-society"]
    auth(c,"midnight-society",old)
    cid=old["character"]["id"]
    network=request(c,"GET","network").json()
    dept=network["departments"][0]["id"]
    link=request(c,"PUT",f"network/departments/{dept}",json={"member":cid}).json()
    assert any(d["assigned_id"]==cid for d in link["departments"])
    paths=request(c,"GET","operation-paths").json()
    first=next(x for x in paths["operations"] if x.get("unlocked"))
    request(c,"POST",f"operation-paths/{first['id']}/start",json={"members":[cid],"control":"auto"})
    old["midnight"]={"department":dept,"operation":first["id"]}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+cid).json()
    (DATA/"midnight-society.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores))
    logout(c)
    print("PASS baseline Midnight network and classified operation fixtures",flush=True)

def supplement_celestial(c):
    from ud.auth import attempts
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text())
    old=stores["celestial-bureaucracy"]
    auth(c,"celestial-bureaucracy",old)
    cid=old["character"]["id"]
    worker=request(c,"POST","characters",json={"seed":1892,"overrides":{"rank":3,"archetype":"clerk"}}).json()
    request(c,"POST","settlement/assign",json={"building":"reception","members":[worker["id"]]})
    assert request(c,"POST","department-bureau/orders/reception_intro/complete",json={}).json()["orders"][0]["complete"]
    old["celestial"]={"worker":worker["id"],"worker_name":worker["name"]}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+cid).json()
    (DATA/"celestial-bureaucracy.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores))
    logout(c)
    print("PASS baseline Celestial employee and departmental work order",flush=True)

def supplement_grand(c):
    from ud.auth import attempts
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text())
    old=stores["the-grand-debate"]
    auth(c,"the-grand-debate",old)
    cid=old["character"]["id"]
    worker=request(c,"POST","characters",json={"seed":2192,"overrides":{"rank":3,"archetype":"scholar"}}).json()
    request(c,"POST","settlement/assign",json={"building":"library","members":[worker["id"]]})
    request(c,"POST","academy/works/treatise_good_life/begin",json={"authors":[worker["id"]]})
    old["grand"]={"worker":worker["id"],"worker_name":worker["name"]}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+cid).json()
    (DATA/"the-grand-debate.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores))
    logout(c)
    print("PASS baseline Grand Debate academy and draft",flush=True)


def supplement_embers(c):
    from ud.auth import attempts
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text())
    old=stores["embers_of_resistance"]
    auth(c,"embers_of_resistance",old)
    worker=request(c,"POST","characters",json={"seed":2392,"overrides":{"rank":3,"archetype":"doctor"}}).json()
    request(c,"POST","settlement/assign",json={"building":"field_hospital","members":[worker["id"]]})
    from ud.db import Session,Account
    from ud.content import module_scope
    from ud.gear import _change_materials
    with Session() as db,module_scope("embers_of_resistance"):
        _change_materials(db,db.get(Account,old["account"]),{"medical_fabric":5});db.commit()
    request(c,"POST","regional-campaign/tasks/western_meadow_medical/complete")
    old["embers"]={"worker":worker["id"],"worker_name":worker["name"],"task":"western_meadow_medical"}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+old["character"]["id"]).json()
    (DATA/"embers_of_resistance.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores))
    logout(c)
    print("PASS baseline Embers humanitarian milestone, assigned medic and regional progress",flush=True)

def supplement_great(c):
    from ud.auth import attempts
    from ud.db import Session,Account
    from ud.content import module_scope
    from ud.gear import _change_materials
    from ud.discovery_museum import discover
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text())
    old=stores["great_expedition"]
    auth(c,"great_expedition",old)
    cid=old["character"]["id"]
    # Resume partially constructed disposable fixture on a test retry.
    current=request(c,"GET","journeys").json()["active"]
    if current:
        expedition=current[0];worker=expedition["members"][0]
    else:
        worker=request(c,"POST","characters",json={"seed":4061,"overrides":{"rank":5,"archetype":"archaeologist"}}).json()["id"]
        expedition=request(c,"POST","journeys",json={"region":"egypt","members":[worker]}).json()
    if expedition["revision"]==0:
        expedition=request(c,"POST","journeys/"+expedition["id"]+"/choose",json={"choice":"careful","revision":expedition["revision"]}).json()
    with Session() as db,module_scope("great_expedition"):
        a=db.get(Account,old["account"])
        _change_materials(db,a,{"paper":8});e=discover(db,a,origin="migration-artifact",region="egypt",participants=[cid],quality=3);db.commit();artifact=e.id
    item=request(c,"GET","museum/artifact/"+artifact).json()
    if item["research"]==0:
        # The lead recruit is already in a preserved arena battle; a museum
        # can conduct basic research without assigning that busy specialist.
        item=request(c,"POST","museum/artifact/"+artifact+"/action",json={"revision":0,"action":"research"}).json()
    old["great"]={"journey":expedition["id"],"worker":worker,"revision":expedition["revision"],"history":expedition["history"],"artifact":artifact,"artifact_id":item["id"],"research":item["research"]}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+cid).json()
    (DATA/"great_expedition.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores))
    logout(c)
    print("PASS baseline Great Expedition active journey, researcher, artifact and partial research",flush=True)

def generation_snapshot():
    # Inspect only the disposable local fixture installation. Any unexpected
    # automatic image work or change in shared media on upgrade is a regression.
    roots=Path(os.environ["WB_MODULES"])
    generated={str(f.relative_to(roots)):sha(f.read_bytes()) for f in roots.glob("*/assets/generated/**/*") if f.is_file()}
    with sqlite3.connect(DATA/"underworld.sqlite3") as db:
        jobs=db.execute("select count(*) from jobs").fetchone()[0]
        private_media=db.execute("select count(*) from media").fetchone()[0]
    return {"generated":generated,"job_count":jobs,"private_media":private_media}
def supplement_legacy_art(c):
    # The actual 1.18 profile app stores these via dedicated API routes,
    # not the generic basic settings PATCH. Assert readback and re-export.
    from ud.auth import attempts
    stores=json.loads((DATA/"before.json").read_text())
    for module,old in stores.items():
        attempts.clear();auth(c,module,old)
        style={"global_style":"anime","module_styles":{module:"noir"},"category_styles":{"item":"oil-painting"}}
        request(c,"PUT","art-direction/settings",json=style)
        request(c,"PATCH","flux",json={"loras":[{"id":"fixture-style","model":"fixture-style.safetensors","model_strength":0.65,"clip_strength":0.4,"artstyles":["noir"]}]})
        old["prefs"]=request(c,"GET","auth/me").json()["settings"]
        assert_preserved(style,old["prefs"]["art_direction"],module+" readback style")
        assert old["prefs"]["flux_config"]["loras"][0]["id"]=="fixture-style"
        (DATA/(module+".zip")).write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
        logout(c);print("PASS baseline persistent legacy art and LoRA profile",module,flush=True)
    (DATA/"before.json").write_text(json.dumps(stores))

def supplement_broadcast(c):
    from ud.auth import attempts
    from ud.db import Session,Account
    from ud.content import module_scope
    from ud.gear import _change_materials
    from ud.discovery_museum import discover
    attempts.clear()
    stores=json.loads((DATA/"before.json").read_text());old=stores["last_broadcast"]
    auth(c,"last_broadcast",old)
    custom=old["prefs"]["art_direction"]
    custom={**custom,"styles":[{"id":"fixture-preset","name":"Fixture personal tint","prompt":"Original muted ink-study treatment, no lettering.","favorite":True,"workflow_profile":"flux_gguf"}],"category_styles":{**custom.get("category_styles",{}),"boss_portrait":"fixture-preset"}}
    request(c,"PUT","art-direction/settings",json=custom)
    members=[]
    for i,cl in enumerate(("news_anchor","broadcast_technician","weather_presenter","field_reporter","investigative_journalist","cartoon_inventor")):
        x=request(c,"POST","characters",json={"seed":11760+i,"overrides":{"rank":5,"archetype":cl}}).json();members.append(x["id"])
    catalog=request(c,"GET","journeys").json();studio=next(i for i in catalog["production"]["genres"][0]["studios"] if catalog["production"]["studio_levels"][i]>0)
    base={"region":"channel_one","members":members[:4],"production":{"studio":studio,"slot":"morning","technical":[1]}}
    prep=request(c,"POST","journeys/prepare",json=base).json()
    preset=request(c,"POST","journeys/presets/save",json={"name":"Migration news pilot",**base,"supplies":prep["recommended"]}).json()
    def choose(b,opt):
        return request(c,"POST","journeys/"+b["id"]+"/choose",json={"choice":opt["id"],"revision":b["revision"]}).json()
    def safe(b):return next(x for x in b["event"]["choices"] if x.get("safe"))
    b=None
    for _ in range(6):
        b=request(c,"POST","journeys",json={**base,"supplies":prep["recommended"]}).json()
        while b["status"]=="active":
            opts=[x for x in b["event"]["choices"] if x["available"]]
            o=next((x for x in opts if x["id"].startswith("showcase_")),None) or next((x for x in opts if x["id"].startswith("specialist_")),None) or safe(b)
            b=choose(b,o)
        if b["status"]=="complete":break
    assert b["status"]=="complete" and b["stage"]==9 and b["reward"]["artifact"]["id"]
    item=request(c,"GET","museum/artifact/"+b["reward"]["artifact"]["id"]).json()
    with Session() as db,module_scope("last_broadcast"):
        a=db.get(Account,old["account"]);_change_materials(db,a,{"tape_reels":30,"archive_tokens":30,"film_stock":30});db.commit()
    item=request(c,"POST","museum/artifact/"+item["id"]+"/action",json={"action":"research","revision":item["revision"],"member":members[1]}).json()
    active=request(c,"POST","journeys",json={**base,"members":members[4:],"production":{**base["production"],"technical":[1]}}).json();active=choose(active,safe(active))
    old["broadcast"]={"active":active,"complete":b,"preset":preset,"archive":item}
    old["prefs"]=request(c,"GET","auth/me").json()["settings"]
    old["character"]=request(c,"GET","characters/"+old["character"]["id"]).json()
    (DATA/"last_broadcast.zip").write_bytes(request(c,"POST","portable/export",json={"kind":"profile"}).content)
    (DATA/"before.json").write_text(json.dumps(stores));logout(c)
    (DATA/"generation-before.json").write_text(json.dumps(generation_snapshot()))
    print("PASS baseline Last Broadcast active/complete production, ratings, VHS archive and reusable programme preset",flush=True)

def compare_actual_migrated_art(module,settings,global_settings,reference):
    from ud.content import module_scope
    from ud.rpg import foundation,finalize,local_bio,image_prompt
    from ud.art_direction import image_settings,compose_prompt
    from ud import flux,global_art
    def digest(obj):
        return sha(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())
    with module_scope(module):
        base=foundation(74210+WORLDS.index(module)*41,"custom",{"rank":1})
        st=finalize(base,local_bio(base));st["level"]=1;text=image_prompt(st)
        def bundle(values,cat):
            cfg=image_settings(values,cat);p=compose_prompt(cfg,cat,text)
            _,_,graph,_=flux.image_graph(cfg,p["prompt"],44,composed=True)
            return {"prompt":digest(p["prompt"]),"negative":digest(p["negative_prompt"]),"style":p["style_id"],"graph":digest(graph),"loras":digest(cfg.get("_loras",[]))}
        assert bundle(settings,"character_portrait")==reference["stored_profile_art"],module+" migrated account art/LoRA/workflow graph changed"
        shared=global_art._profile(module,global_settings).settings
        assert bundle(shared,"reusable_opponent")==reference["global_shared_art"],module+" migrated installation shared-art graph changed"
def verify(c):
    assert generation_snapshot()==json.loads((DATA/"generation-before.json").read_text()),"Upgrade automatically altered shared art, private media or generation queue"
    print("PASS upgrade leaves all existing generated files, media and job counts untouched",flush=True)
    global_settings=global_fixture(c,"after")
    art_reference=json.loads((DATA/"compatibility-before.json").read_text())
    stores=json.loads((DATA/"before.json").read_text())
    for module,old in stores.items():
        # Distinct synthetic clients, not a bypass of production rate limiting.
        from ud.auth import attempts
        attempts.clear()
        a=auth(c,module,old)
        assert_preserved(old["prefs"],a["settings"],path=module+" profile settings")
        compare_actual_migrated_art(module,a["settings"],global_settings,art_reference[module])
        char=request(c,"GET","characters/"+old["character"]["id"]).json()
        assert char["state"]==old["character"]["state"],module
        assert char["stats"]==old["character"]["stats"] and char["portrait"]==old["character"]["portrait"],module
        assert char["state"].get("traits")==old["character"]["state"].get("traits") and char["state"].get("attribute_potential")==old["character"]["state"].get("attribute_potential"),module
        assert char["state"].get("attribute_potential"),module
        assert char["state"]["equipment"]==old["character"]["state"]["equipment"] and char["state"]["equipment"],module
        assert sha(request(c,"GET","media/"+char["portrait"]).content)==old["image"],module
        assert sha(request(c,"GET","media/"+old["shared_id"]).content)==old["shared_hash"],module
        b=request(c,"GET","battles/"+old["battle"]).json();assert b["status"]=="active"
        b=request(c,"POST","battles/"+old["battle"]+"/move",json={"auto":True,"steps":1000}).json();assert b["status"]=="complete"
        if old.get("settlement"):
            view=request(c,"GET","settlement").json()
            building=next(x for x in view["buildings"] if x["id"]==old["settlement"]["building"])
            assert old["settlement"]["worker"] in [w["id"] if isinstance(w,dict) else w for w in building["assigned"]]
        if old.get("colony"):
            cv=request(c,"GET","colonies").json()["colonies"][0];assert cv["id"]==old["colony"]["id"] and cv["members"]==old["colony"]["members"]
        if old.get("midnight"):
            links=request(c,"GET","network").json()
            assert any(d["id"]==old["midnight"]["department"] and d["assigned_id"]==char["id"] for d in links["departments"])
            assert old["midnight"]["operation"] in json.dumps(request(c,"GET","operation-paths").json())
        if old.get("celestial"):
            assert request(c,"GET","department-bureau/handbook").json()["work_orders"]==1
            view=request(c,"GET","settlement").json()
            reception=next(x for x in view["buildings"] if x["id"]=="reception")
            assert old["celestial"]["worker"] in [w["id"] if isinstance(w,dict) else w for w in reception["assigned"]]
        if old.get("grand"):
            assert request(c,"GET","academy/character/"+old["grand"]["worker"]).json()["assigned_room"]=="library"
            assert "treatise_good_life" in json.dumps(request(c,"GET","academy").json())
        if old.get("embers"):
            assert old["embers"]["task"] in json.dumps(request(c,"GET","regional-campaign").json())
            field=next(x for x in request(c,"GET","settlement").json()["buildings"] if x["id"]=="field_hospital")
            assert old["embers"]["worker"] in [w["id"] if isinstance(w,dict) else w for w in field["assigned"]]
        if old.get("great"):
            g=old["great"]
            j=request(c,"GET","journeys/"+g["journey"]).json()
            assert j["revision"]==g["revision"] and j["members"]==[g["worker"]] and j["history"]==g["history"]
            artifact=request(c,"GET","museum/artifact/"+g["artifact"]).json()
            assert artifact["research"]==g["research"]
            j=request(c,"POST","journeys/"+g["journey"]+"/choose",json={"choice":"careful","revision":g["revision"]}).json()
            assert j["revision"]>g["revision"]
        if old.get("broadcast"):
            x=old["broadcast"];view=request(c,"GET","journeys").json()
            active=next(j for j in view["active"] if j["id"]==x["active"]["id"])
            complete=next(j for j in view["history"] if j["id"]==x["complete"]["id"])
            preset=next(j for j in view["presets"] if j["id"]==x["preset"]["id"])
            for k in ("production","ratings","history","members","revision"):assert active[k]==x["active"][k],k
            for k in ("production","ratings","history","reward"):assert complete[k]==x["complete"][k],k
            assert preset["production"]==x["preset"]["production"]
            archive=request(c,"GET","museum/artifact/"+x["archive"]["id"]).json()
            for k in ("condition","research","production_year","source_programme","genre"):assert archive[k]==x["archive"][k],k
            safe=next(v["id"] for v in active["event"]["choices"] if v.get("safe"))
            j=request(c,"POST","journeys/"+active["id"]+"/choose",json={"choice":safe,"revision":active["revision"]}).json()
            assert j["revision"]>active["revision"]
        logout(c)
        register(c,module,"restored-"+module)
        report=request(c,"POST","portable/import",files={"file":("profile.zip",(DATA/(module+".zip")).read_bytes(),"application/zip")}).json()
        with zipfile.ZipFile(DATA/(module+".zip")) as archived:
            exported=json.loads(archived.read("data.json"));expected_count=len(exported["characters"])
        portable_settings=exported["profile"]["settings"]
        restored_settings=request(c,"GET","auth/me").json()["settings"]
        for key in ("art_direction","flux_config","asset_variants","asset_queue_sizes"):
            if key in portable_settings:assert_preserved(portable_settings[key],restored_settings[key],path=module+" portable "+key)
        assert report["characters"]==expected_count
        imported=next(x for x in request(c,"GET","characters").json()["characters"] if x["portrait"]);assert imported["archetype"]==char["archetype"]
        restored=request(c,"GET","characters/"+imported["id"]).json()
        assert restored["stats"]==old["character"]["stats"],module
        assert restored["state"]["equipment"]==old["character"]["state"]["equipment"],module
        assert restored["state"].get("artstyle_override")==old["character"]["state"].get("artstyle_override"),module
        if module=="the-dreaming":
            journal=request(c,"GET","scenario-paths/journal").json()
            assert "Migration journal" in json.dumps(journal)
            assert "Migration composition" in json.dumps(request(c,"GET","scenario-paths").json())
        if old.get("midnight"):
            links=request(c,"GET","network").json()
            assert any(d["id"]==old["midnight"]["department"] and d["assigned_id"]==restored["id"] for d in links["departments"])
            assert old["midnight"]["operation"] in json.dumps(request(c,"GET","operation-paths").json())
            assert restored["state"].get("agent_dossier")==old["character"]["state"].get("agent_dossier")
        if old.get("celestial"):
            assert request(c,"GET","department-bureau/handbook").json()["work_orders"]==1
            view=request(c,"GET","settlement").json()
            reception=next(x for x in view["buildings"] if x["id"]=="reception")
            worker=next(x for x in request(c,"GET","characters").json()["characters"] if x["name"]==old["celestial"]["worker_name"])
            assert worker["id"] in [w["id"] if isinstance(w,dict) else w for w in reception["assigned"]]
        if old.get("grand"):
            worker=next(x for x in request(c,"GET","characters").json()["characters"] if x["name"]==old["grand"]["worker_name"])
            assert request(c,"GET","academy/character/"+worker["id"]).json()["assigned_room"]=="library"
            data=request(c,"GET","academy").json()
            assert any(row["id"]=="treatise_good_life" and row.get("record") for row in data["works"])
        if old.get("embers"):
            assert old["embers"]["task"] in json.dumps(request(c,"GET","regional-campaign").json())
            worker=next(x for x in request(c,"GET","characters").json()["characters"] if x["name"]==old["embers"]["worker_name"])
            field=next(x for x in request(c,"GET","settlement").json()["buildings"] if x["id"]=="field_hospital")
            assert worker["id"] in [w["id"] if isinstance(w,dict) else w for w in field["assigned"]]
        if old.get("great"):
            g=old["great"]
            copied=request(c,"GET","journeys").json()["active"][0]
            assert copied["revision"]==g["revision"] and len(copied["members"])==1 and copied["members"]!=[g["worker"]] and copied["history"]==g["history"]
            article=request(c,"GET","museum").json()["artifacts"][0]
            assert article["id"]!=g["artifact"] and article["research"]==g["research"]
            restored_item=request(c,"GET","museum/artifact/"+article["id"]).json()
            assert restored_item["participants"]==[restored["id"]]
        if old.get("broadcast"):
            x=old["broadcast"];view=request(c,"GET","journeys").json()
            active=view["active"][0]
            assert active["production"]==x["active"]["production"] and active["ratings"]==x["active"]["ratings"] and active["history"]==x["active"]["history"]
            assert active["id"]!=x["active"]["id"] and set(active["members"]).isdisjoint(x["active"]["members"])
            assert view["presets"][0]["production"]==x["preset"]["production"] and set(view["presets"][0]["members"]).isdisjoint(x["preset"]["members"])
            archive=request(c,"GET","museum").json()["artifacts"][0]
            assert archive["id"]!=x["archive"]["id"]
            for k in ("condition","research","production_year","source_programme","genre"):assert archive[k]==x["archive"][k],k
            assert any(q["status"]=="complete" and q["production"]==x["complete"]["production"] and q["ratings"]==x["complete"]["ratings"] for q in view["history"])
        if module=="wild-dominion":assert restored["state"]["anatomy_id"]==old["character"]["state"]["anatomy_id"]
        assert imported["portrait"] and imported["portrait"]!=char["portrait"]
        if module=="ascendant":
            gallery=request(c,"GET","characters/"+imported["id"]+"/costumes").json()
            assert len(gallery["variants"])==2 and any(v.get("costume",{}).get("name")=="Upgrade fixture" for v in gallery["variants"])
        with Image.open(io.BytesIO(request(c,"GET","media/"+imported["portrait"]).content)) as img:
            assert img.size==(96,96) and img.format=="JPEG"
        logout(c)
        print("PASS 1.18 -> 1.19 SQLite + profile roundtrip",module,flush=True)
    backups=list((DATA/"backups").glob("before-worldbound-*.sqlite3"));assert backups
    assert not list((DATA/"backups").glob("before-worldbound-*.tmp*")),"Temporary SQLite journal sidecars survived migration"
    with sqlite3.connect(max(backups,key=lambda p:p.stat().st_mtime)) as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert db.execute("select count(*) from accounts").fetchone()[0]==len(WORLDS)
        assert db.execute("select version_num from alembic_version").fetchone()[0]=="0021_engine1180"
    with sqlite3.connect(DATA/"underworld.sqlite3") as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert db.execute("select version_num from alembic_version").fetchone()[0]=="0022_engine1190"
    print("PASS migration backup and SQLite integrity; 40 actual migrated profile/shared-art prompt/LoRA/workflow graphs matched prior reference",flush=True)
if __name__=="__main__":
    with TestClient(app) as c:
        {"before":prepare,"supplement":supplement_midnight,"celestial":supplement_celestial,"grand":supplement_grand,"embers":supplement_embers,"great":supplement_great,"legacy_art":supplement_legacy_art,"broadcast":supplement_broadcast,"after":verify}[os.environ["WB_UPGRADE_PHASE"]](c)
