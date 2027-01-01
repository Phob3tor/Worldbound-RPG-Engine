"""Test real 1.16.0 -> 1.17.0 migrations in two separate processes.

Called from last_broadcast_migration.sh against a shipped baseline ZIP,
using only disposable data and module directories.
"""
import hashlib, io, json, os, sqlite3, zipfile
from pathlib import Path
from fastapi.testclient import TestClient
from PIL import Image
from ud.main import app

DATA=Path(os.environ["UD_DATA"])
WORLDS=("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming","midnight-society","celestial-bureaucracy","the-grand-debate","embers_of_resistance","great_expedition")
PASSWORD="worldbound-upgrade-test-only"
def sha(content): return hashlib.sha256(content).hexdigest()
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
        request(c,'PATCH','global-art/settings',json={'connection':'mock','width':192,'height':192,'icon_size':128,'enemy_pool_mode':'compact','enemy_pool_overrides':{'the-dreaming':'detailed'}})
        settings=request(c,'GET','global-art/settings').json()['settings']
        (DATA/'global-settings.json').write_text(json.dumps(settings))
    else:
        settings=request(c,'GET','global-art/settings').json()['settings']
        assert settings==json.loads((DATA/'global-settings.json').read_text())
        print('PASS installation-wide art settings and per-world overrides',flush=True)
    request(c,'POST','global-art/logout');c.headers.pop('X-WB-Art-Operator',None)

def prepare(c):
    global_fixture(c,"before")
    stores={}
    for i,module in enumerate(WORLDS):
        from ud.auth import attempts
        attempts.clear() # independent synthetic migration fixtures
        a=register(c,module,"upgrade-"+module)
        request(c,"PATCH","settings",json={"comfy_mode":"mock","bio_language":"de","art_direction":{"global_style":"anime"},"workflow_overrides":{"flux_gguf":{"file":"portrait/migration-user.api.json"}}})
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

def verify(c):
    global_fixture(c,"after")
    stores=json.loads((DATA/"before.json").read_text())
    for module,old in stores.items():
        # Distinct synthetic clients, not a bypass of production rate limiting.
        from ud.auth import attempts
        attempts.clear()
        a=auth(c,module,old)
        assert a["settings"]==old["prefs"],module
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
        logout(c)
        register(c,module,"restored-"+module)
        report=request(c,"POST","portable/import",files={"file":("profile.zip",(DATA/(module+".zip")).read_bytes(),"application/zip")}).json()
        with zipfile.ZipFile(DATA/(module+".zip")) as archived:expected_count=len(json.loads(archived.read("data.json"))["characters"])
        assert report["characters"]==expected_count
        imported=next(x for x in request(c,"GET","characters").json()["characters"] if x["portrait"]);assert imported["archetype"]==char["archetype"]
        restored=request(c,"GET","characters/"+imported["id"]).json()
        assert restored["stats"]==old["character"]["stats"],module
        assert restored["state"]["equipment"]==old["character"]["state"]["equipment"],module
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
        if module=="wild-dominion":assert restored["state"]["anatomy_id"]==old["character"]["state"]["anatomy_id"]
        assert imported["portrait"] and imported["portrait"]!=char["portrait"]
        if module=="ascendant":
            gallery=request(c,"GET","characters/"+imported["id"]+"/costumes").json()
            assert len(gallery["variants"])==2 and any(v.get("costume",{}).get("name")=="Upgrade fixture" for v in gallery["variants"])
        with Image.open(io.BytesIO(request(c,"GET","media/"+imported["portrait"]).content)) as img:
            assert img.size==(96,96) and img.format=="JPEG"
        logout(c)
        print("PASS 1.16 -> 1.17 SQLite + profile roundtrip",module,flush=True)
    backups=list((DATA/"backups").glob("before-worldbound-*.sqlite3"));assert backups
    assert not list((DATA/"backups").glob("before-worldbound-*.tmp*")),"Temporary SQLite journal sidecars survived migration"
    with sqlite3.connect(max(backups,key=lambda p:p.stat().st_mtime)) as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert db.execute("select count(*) from accounts").fetchone()[0]==len(WORLDS)
        assert db.execute("select version_num from alembic_version").fetchone()[0]=="0019_engine1160"
    with sqlite3.connect(DATA/"underworld.sqlite3") as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert db.execute("select version_num from alembic_version").fetchone()[0]=="0020_engine1170"
    print("PASS migration backup and SQLite integrity",flush=True)
if __name__=="__main__":
    with TestClient(app) as c:
        {"before":prepare,"supplement":supplement_midnight,"celestial":supplement_celestial,"grand":supplement_grand,"embers":supplement_embers,"great":supplement_great,"after":verify}[os.environ["WB_UPGRADE_PHASE"]](c)
