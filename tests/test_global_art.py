"""Install queue security, source preservation and durable resume invariants."""
import io,copy,asyncio
from PIL import Image
import pytest
from ud import global_art as ga,shared_assets as shared
from ud.content import module_scope

def test_installation_canonical_replacement_retains_variants(tmp_path,monkeypatch):
    folder=tmp_path;monkeypatch.setattr(shared,"_folder",lambda *a,**k:folder)
    shared._INDEX_CACHE.pop("underworld-dynasty",None)
    raw=io.BytesIO();Image.new("RGB",(64,64),(30,70,90)).save(raw,"PNG");raw=raw.getvalue()
    with module_scope("underworld-dynasty"):
        old=shared.store_shared("underworld-dynasty","background","module-cover:cover",raw,{"format":"jpeg","signature":"old","family":"configured"})
        new=shared.store_shared("underworld-dynasty","background","module-cover:cover",raw,{"format":"jpeg","signature":"new","family":"installation"})
        assert old!=new
        assert shared.shared_records("background","underworld-dynasty")["module-cover:cover"]["id"]==new
        assert shared.shared_path("underworld-dynasty",old) and shared.find_variant("background","module-cover:cover","old","underworld-dynasty")["id"]==old
        assert shared.find_variant("background","module-cover:cover","different","underworld-dynasty",allow_legacy=True)["id"]==new
    shared._INDEX_CACHE.pop("underworld-dynasty",None)

def test_global_plan_skips_concurrent_asset_and_resumes_known_id(monkeypatch):
    item={"module_id":"underworld-dynasty","namespace":"background","key":"module-cover:cover","label":"Cover","group":"preview","source":None,"status":"running","render":{"prompt_id":"known-prompt"}}
    plan={"id":"plan","status":"running","items":[item],"cursor":1,"settings":{},"replace_existing":False,"timings":[]}
    db={"settings":{},"plan":plan}
    monkeypatch.setattr(ga,"_state",lambda:db);monkeypatch.setattr(ga,"_save",lambda:None)
    ga.resume_global();assert item["status"]=="queued" and item["render"]["prompt_id"]=="known-prompt"
    monkeypatch.setattr(ga,"_key",lambda:"safe-operator-key")
    assert ga.claim_global()==("plan",0)
    monkeypatch.setattr(ga,"_source",lambda x:"other-new-shared-file")
    asyncio.run(ga.execute_global(("plan",0)))
    assert item["status"]=="skipped" and plan["status"]=="complete"
    assert ga._public_plan(plan)["skipped"]==1

def test_global_catalog_never_reads_owner_records():
    cat=ga._catalog("underworld-dynasty")
    assert "module-cover:cover" in cat["background"]
    assert ga._cover("underworld-dynasty")==cat["background"]["module-cover:cover"]
    assert all(v["kind"]!="custom" for v in cat["enemy"].values())
    assert all(not k.startswith("custom:") for k in cat["enemy"])

def test_cancel_and_explicit_retry_controls(monkeypatch):
    running={"module_id":"underworld-dynasty","namespace":"background","key":"module-cover:cover","label":"Cover","group":"preview","source":None,"status":"running","render":{"prompt_id":"known"}}
    waiting={**running,"key":"generic:warehouse","status":"queued","render":{}}
    plan={"id":"control","status":"running","items":[running,waiting],"cursor":1,"settings":{"connection":"external"},"replace_existing":False,"timings":[]}
    db={"settings":{"connection":"mock"},"plan":plan}
    monkeypatch.setattr(ga,"_state",lambda:db);monkeypatch.setattr(ga,"_save",lambda:None)
    view=ga.control(ga.Control(action="cancel"),_=True)["plan"]
    assert view["status"]=="cancelled" and waiting["status"]=="cancelled" and running["status"]=="running"
    ga._finish(("control",0),"failed","mock failure")
    view=ga.control(ga.Control(action="retry",use_current_settings=True),_=True)["plan"]
    assert view["status"]=="queued" and running["status"]=="queued" and running["render"]=={} and waiting["status"]=="cancelled"
    assert plan["settings"]["connection"]=="mock"

def test_default_open_access_and_optional_operator_gate(tmp_path,monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    app=FastAPI();app.include_router(ga.router)
    monkeypatch.setattr(ga,'DATA',tmp_path)
    monkeypatch.setattr(ga,'STATE_FILE',tmp_path/'global-art.json')
    monkeypatch.setattr(ga,'_CACHE',None)
    monkeypatch.delenv('WB_ART_REQUIRE_OPERATOR_KEY',raising=False)
    monkeypatch.delenv('WB_ART_OPERATOR_KEY',raising=False)
    monkeypatch.delenv('UD_SETUP_KEY',raising=False)
    monkeypatch.setattr(ga,'_preview_urls',lambda:{})
    monkeypatch.setattr(ga,'_settings_view',lambda:{'settings':ga._state()['settings']})
    monkeypatch.setattr(ga,'rate',lambda req:None)
    client=TestClient(app);base='/api/global-art';header={'X-WB-Art-Operator':'1'}
    status=client.get(base+'/status').json()
    assert status['enabled'] and status['authorized'] and not status['protected']
    assert client.get(base+'/settings').status_code==200
    assert client.patch(base+'/settings',json={'icon_size':128}).status_code==403
    assert client.patch(base+'/settings',json={'icon_size':128},headers=header).status_code==200
    assert client.get(base+'/settings').json()['settings']['icon_size']==128
    monkeypatch.setenv('WB_ART_OPERATOR_KEY','a-legacy-secret-key')
    assert client.get(base+'/settings').status_code==200
    monkeypatch.setenv('WB_ART_REQUIRE_OPERATOR_KEY','true')
    assert client.get(base+'/settings').status_code==401
    assert client.post(base+'/unlock',json={'key':'wrong'},headers=header).status_code==401
    assert client.post(base+'/unlock',json={'key':'a-legacy-secret-key'},headers=header).status_code==200
    assert client.get(base+'/settings').status_code==200
    assert client.post(base+'/logout',headers=header).status_code==200
    assert client.get(base+'/settings').status_code==401
    monkeypatch.delenv('WB_ART_OPERATOR_KEY')
    assert client.get(base+'/settings').status_code==503
    assert not client.get(base+'/status').json()['enabled']

def test_worker_claims_in_open_mode_without_any_secret(monkeypatch):
    monkeypatch.delenv('WB_ART_REQUIRE_OPERATOR_KEY',raising=False)
    monkeypatch.delenv('WB_ART_OPERATOR_KEY',raising=False)
    monkeypatch.delenv('UD_SETUP_KEY',raising=False)
    plan={'id':'open','status':'queued','cursor':0,'items':[{'status':'queued'}]}
    monkeypatch.setattr(ga,'_state',lambda:{'plan':plan})
    monkeypatch.setattr(ga,'_save',lambda:None)
    assert ga.claim_global()==('open',0)
    assert plan['items'][0]['status']=='running'
    monkeypatch.setenv('WB_ART_REQUIRE_OPERATOR_KEY','true')
    assert ga.claim_global() is None
