"""Test real 1.10.0 -> 1.11.0 migrations in two separate processes.

Called from run_worldbound_1110_upgrade.sh against a shipped baseline ZIP,
using only disposable data and module directories.
"""
import hashlib, io, json, os, sqlite3
from pathlib import Path
from fastapi.testclient import TestClient
from PIL import Image
from ud.main import app

DATA=Path(os.environ["UD_DATA"])
WORLDS=("underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier")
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
def prepare(c):
    stores={}
    for i,module in enumerate(WORLDS):
        a=register(c,module,"upgrade-"+module)
        request(c,"PATCH","settings",json={"comfy_mode":"mock","bio_language":"de","art_direction":{"global_style":"anime"}})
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
        raw=request(c,"POST","portable/export",json={"kind":"profile"}).content
        (DATA/(module+".zip")).write_bytes(raw)
        stores[module]={"account":a["id"],"prefs":a["settings"],"character":char,"battle":battle["id"],"image":sha(request(c,"GET","media/"+mid).content),"shared_id":shared,"shared_hash":shared_hash,"settlement":settlement,"colony":colony}
        logout(c)
        print("Created baseline",module,flush=True)
    (DATA/"before.json").write_text(json.dumps(stores))
def verify(c):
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
        logout(c)
        register(c,module,"restored-"+module)
        report=request(c,"POST","portable/import",files={"file":("profile.zip",(DATA/(module+".zip")).read_bytes(),"application/zip")}).json()
        assert report["characters"]==(2 if module in ("ashes-of-humanity","microcosmos") else 1)
        imported=next(x for x in request(c,"GET","characters").json()["characters"] if x["portrait"]);assert imported["archetype"]==char["archetype"]
        restored=request(c,"GET","characters/"+imported["id"]).json()
        assert restored["stats"]==old["character"]["stats"],module
        assert restored["state"]["equipment"]==old["character"]["state"]["equipment"],module
        if module=="wild-dominion":assert restored["state"]["anatomy_id"]==old["character"]["state"]["anatomy_id"]
        assert imported["portrait"] and imported["portrait"]!=char["portrait"]
        if module=="ascendant":
            gallery=request(c,"GET","characters/"+imported["id"]+"/costumes").json()
            assert len(gallery["variants"])==2 and any(v.get("costume",{}).get("name")=="Upgrade fixture" for v in gallery["variants"])
        with Image.open(io.BytesIO(request(c,"GET","media/"+imported["portrait"]).content)) as img:
            assert img.size==(96,96) and img.format=="JPEG"
        logout(c)
        print("PASS 1.10 -> 1.11 SQLite + profile roundtrip",module,flush=True)
    backups=list((DATA/"backups").glob("before-worldbound-*.sqlite3"));assert backups
    with sqlite3.connect(max(backups,key=lambda p:p.stat().st_mtime)) as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
        assert db.execute("select count(*) from accounts").fetchone()[0]==len(WORLDS)
    with sqlite3.connect(DATA/"underworld.sqlite3") as db:
        assert db.execute("pragma integrity_check").fetchone()[0]=="ok"
    print("PASS migration backup and SQLite integrity",flush=True)
if __name__=="__main__":
    with TestClient(app) as c:
        (prepare if os.environ["WB_UPGRADE_PHASE"]=="before" else verify)(c)
