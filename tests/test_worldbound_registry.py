"""Public API/module binding acceptance and malicious/invalid data cases."""
import copy,io,json,shutil,sqlite3,zipfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from ud import module_registry as registry,content
from ud.main import app
from ud.db import Account,Session,engine
from ud.auth import attempts
from ud.portable import unpack
from ud.rpg import foundation,finalize,local_bio

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def installations(tmp_path,monkeypatch):
    libs=tmp_path/"modules";shutil.copytree(ROOT/"modules",libs,ignore=shutil.ignore_patterns("generated"))
    shutil.copytree(ROOT/"module-template/lantern-frontier",libs/"lantern-frontier")
    bad=libs/"broken-world";shutil.copytree(libs/"lantern-frontier",bad)
    manifest=json.loads((bad/"manifest.json").read_text());manifest["id"]="broken-world"
    manifest["content"]["names"]="../outside.json";(bad/"manifest.json").write_text(json.dumps(manifest))
    (libs/"missing-manifest").mkdir()
    with monkeypatch.context() as m:
        m.setattr(registry,"MODULES",libs);m.setattr(content,"MODULES",libs)
        registry.discover(force=True)
        yield libs
    registry.discover(force=True)

def test_discovery_and_invalid_schema(installations):
    found=registry.discover()
    assert {id for id,m in found.items() if m["valid"]}=={"modern-horror","underworld-dynasty","lantern-frontier","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming","midnight-society","celestial-bureaucracy","the-grand-debate","embers_of_resistance","great_expedition","last_broadcast","carnival_of_shadows"}
    assert "path" in " ".join(found["broken-world"]["errors"]).lower()
    assert not found["missing-manifest"]["valid"]
    base=found["modern-horror"]["data"]
    for change in (
        lambda d:d["abilities"][0]["effects"][0].update(op="execute_python"),
        lambda d:d["abilities"][0]["effects"][0].update(type="unknown_damage"),
        lambda d:d["abilities"].append(copy.deepcopy(d["abilities"][0])),
        lambda d:d["rarity"][0].update(weight=-1),
        lambda d:d["prompts"].update(character_portrait="$unknown_placeholder"),
        lambda d:d["species"]["hunters"].update(allowed_classes=["missing"]),
        lambda d:d["equipment"][0].update(slot="unknown"),
        lambda d:d["campaign"][0]["missions"][0].update(size=999),
    ):
        d=copy.deepcopy(base);change(d)
        with pytest.raises((ValueError,KeyError)):registry.validate_content(d)
    d=copy.deepcopy(found["lantern-frontier"]["data"])
    with content.module_scope("lantern-frontier"):
        b=foundation(42,"custom",{"rank":2,"archetype":"keeper"})
        assert finalize(b,local_bio(b))["archetype"]=="keeper"
    assert content.active_module_id()=="underworld-dynasty"
    with content.module_scope("modern-horror"):
        assert "silver" in content.DAMAGE and "technology" not in content.DAMAGE
    assert "technology" in content.DAMAGE and "silver" not in content.DAMAGE

def send(client,method,path,**kwargs):
    r=client.request(method,"/api"+path,**kwargs)
    assert r.is_success,(path,r.status_code,r.text[:1200])
    return r
def register(client,name,module,mode="sandbox"):
    a=send(client,"POST","/auth/register",json={"username":name,"password":"module-test-password","module_id":module,"game_mode":mode}).json()
    client.headers["X-UD-Profile"]=a["id"]
    assert a["module_id"]==module
    return a
def create(c,seed,cls):
    return send(c,"POST","/characters",json={"seed":seed,"overrides":{"rank":3,"archetype":cls}}).json()

def test_accounts_module_isolation_import_template_and_missing_module(installations):
    attempts.clear()
    d=TestClient(app);h=TestClient(app);t=TestClient(app);h2=TestClient(app)
    with d:
        catalog=d.get("/api/modules").json()
        assert catalog["default_module"]=="underworld-dynasty"
        assert sum(m["valid"] for m in catalog["modules"])==21
        assert d.get("/api/modules/modern-horror/assets/logo.svg").headers["content-type"]=="image/svg+xml"
        assert d.post("/api/auth/register",json={"username":"bad-world","password":"module-test-password","module_id":"broken-world"}).status_code==422
        a=register(d,"wb-ud-account","underworld-dynasty")
        b=register(h,"wb-mh-account","modern-horror")
        z=register(t,"wb-template-account","lantern-frontier")
        other=register(h2,"wb-mh-other","modern-horror","progression")
        assert other["recruit_tokens"]["standard"]==10
        assert {x["id"] for x in d.get("/api/content").json()["classes"]}!= {x["id"] for x in h.get("/api/content").json()["classes"]}
        r=create(d,33,"medic");q=create(h,45,"channeler");u=create(t,41,"keeper")
        with content.module_scope("modern-horror"):
            assert q["state"]["faction_id"] in content._disk_read("factions")["factions"] and q["state"]["species"]
        assert u["archetype"]=="keeper"
        assert d.get("/api/characters/"+q["id"]).status_code==404
        assert h.get("/api/characters/"+r["id"]).status_code==404
        assert h2.get("/api/characters/"+q["id"]).status_code==404
        assert h2.get("/api/characters").json()["total"]==0
        # A third module discovered without any engine or frontend registration.
        battle=send(t,"POST","/battles",json={"members":[u["id"]],"mode":"campaign","mission":"lantern_first","control":"auto"}).json()
        end=send(t,"POST","/battles/"+battle["id"]+"/move",json={"auto":True,"steps":1000}).json()
        assert end["status"]=="complete"
        assert t.get("/api/campaign").json()["chapters"][0]["id"]=="lantern_chapter"
        # Transfer within the same world is allowed, cross-world transfer is not.
        export=send(h,"POST","/portable/export",json={"kind":"profile"}).content
        m,_=unpack(export);assert m["module_id"]=="modern-horror" and m["engine_version"]==__import__("ud").__version__
        assert d.post("/api/portable/import",files={"file":("horror.zip",export,"application/zip")}).status_code==422
        assert h2.post("/api/portable/import",files={"file":("horror.zip",export,"application/zip")}).status_code==422 # mode binding
        s=TestClient(app);register(s,"wb-mh-restored","modern-horror")
        restored=send(s,"POST","/portable/import",files={"file":("horror.zip",export,"application/zip")}).json()
        assert restored["characters"]==1
        imported=s.get("/api/characters").json()["characters"][0]
        assert imported["faction_id"]==q["faction_id"] and imported["species"]==q["species"]
        with engine.begin() as conn:
            from sqlalchemy.exc import IntegrityError
            with pytest.raises(IntegrityError):
                conn.exec_driver_sql("UPDATE accounts SET module_id='modern-horror' WHERE id=?",(a["id"],))
        # Module removal leaves the account in place and still permits logout.
        shutil.rmtree(installations/"lantern-frontier");registry.discover(force=True)
        me=t.get("/api/auth/me").json()
        assert me["module_id"]=="lantern-frontier" and not me["module"]["valid"]
        assert t.get("/api/content").status_code==409
        assert t.post("/api/auth/logout").is_success
        with Session() as db:
            assert db.get(Account,z["id"]).module_id=="lantern-frontier"

def test_active_sandbox_pack_restore(installations):
    attempts.clear()
    with TestClient(app) as a, TestClient(app) as b:
        register(a,'wb-pack-original','underworld-dynasty');register(b,'wb-pack-dest','underworld-dynasty')
        defs=send(a,'GET','/packs/defaults').json()
        original=defs['abilities'][0]
        new={**original,'id':'unique_pack_move','name':'Pack Move'}
        defs['abilities'].append(new)
        id=send(a,'POST','/packs',json={'name':'Pack Test','content':{'abilities':defs['abilities']}}).json()['id']
        send(a,'POST',f'/packs/{id}/activate')
        create(a,137,'medic')
        archive=send(a,'POST','/portable/export',json={'kind':'profile'}).content
        send(b,'POST','/portable/import',files={'file':('pack-test.zip',archive,'application/zip')})
        assert any(p['active'] for p in send(b,'GET','/packs').json())
        assert any(x['id']=='unique_pack_move' for x in send(b,'GET','/content').json()['abilities'])
