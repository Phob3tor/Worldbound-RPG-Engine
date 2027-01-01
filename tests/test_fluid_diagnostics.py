"""Diagnostic privacy and queue control invariants; no actual GPU required."""
import asyncio,os,time
from pathlib import Path
import httpx
import pytest
from fastapi import FastAPI,HTTPException
from fastapi.testclient import TestClient
from ud import diagnostics as d,global_art as ga,flux
from ud.db import migrate,Session,Account,Job,uid

def test_cleanup_stale_atomic_files_only_and_preview_invalidation(tmp_path,monkeypatch):
    folder=tmp_path/'data';folder.mkdir();media=folder/'media';media.mkdir()
    owner=media/('a'*32);owner.mkdir();modules=tmp_path/'modules';modules.mkdir()
    shared=modules/'world'/'assets'/'generated';shared.mkdir(parents=True)
    monkeypatch.setattr(d,'DATA',folder);monkeypatch.setattr(d,'MEDIA',media);monkeypatch.setattr(d,'MODULES',modules);monkeypatch.setattr(d,'discover',lambda:{'world':{'valid':True}})
    old=[folder/'.global-art-abcdefgh.tmp',owner/'.media-abcdefgh.tmp',shared/'.image-abcdefgh.tmp']
    keep=[folder/'database.sqlite3',owner/'a.jpg',shared/'wb-real.jpg',shared/'index.json',shared/'unknown.tmp',shared/'.image-recent12.tmp']
    for p in old+keep:p.write_bytes(b'123456')
    for p in old:os.utime(p,(time.time()-90000,)*2)
    symlink=shared/'.image-symlink1.tmp';symlink.symlink_to(keep[2])
    plan=d.cleanup_preview(_=True);assert plan['files']==3 and plan['bytes']==18
    old[0].write_bytes(b'changed')
    with pytest.raises(HTTPException) as e:d.cleanup(d.Cleanup(token=plan['token'],confirm=True),_=True)
    assert e.value.status_code==409 and all(p.exists() for p in old)
    os.utime(old[0],(time.time()-90000,)*2)
    plan=d.cleanup_preview(_=True);assert d.cleanup(d.Cleanup(token=plan['token'],confirm=True),_=True)['removed']==3
    assert not any(p.exists() for p in old) and all(p.exists() for p in keep) and symlink.is_symlink()

def test_per_item_recovery_cancel_and_offline_backoff(monkeypatch):
    item={'module_id':'underworld-dynasty','namespace':'background','key':'module-cover:cover','label':'Cover','group':'preview','source':None,'status':'queued','render':{}}
    plan={'id':'plan','status':'queued','items':[dict(item),dict(item,key='generic:warehouse')],'cursor':0,'settings':ga._defaults(),'replace_existing':False,'timings':[]}
    monkeypatch.setattr(ga,'_state',lambda:{'plan':plan});monkeypatch.setattr(ga,'_save',lambda:None)
    ga.item_control(ga.ItemControl(plan_id='plan',index=1,action='cancel'),_=True)
    assert plan['items'][1]['status']=='cancelled';assert ga.queue_items('cancelled',0,50,_=True)['total']==1
    ga.item_control(ga.ItemControl(plan_id='plan',index=1,action='retry'),_=True)
    assert plan['items'][1]['status']=='queued'
    # Simulate connectivity error before submission through actual global worker.
    monkeypatch.setattr(ga,'_source',lambda _:None)
    monkeypatch.setattr(ga,'_cover',lambda _: {'category':'module-cover','key':'module-cover:cover','label':'Cover'})
    from types import SimpleNamespace
    monkeypatch.setattr(ga,'_profile',lambda *a:SimpleNamespace(settings={},module_id='underworld-dynasty'))
    monkeypatch.setattr(ga,'canonical_background',lambda _:True)
    monkeypatch.setattr(ga.mb,'prompt_for',lambda _:'a cover')
    monkeypatch.setattr(ga.mb,'_settings',lambda *a,**k:{'comfy_url':'http://127.0.0.1:8188'})
    monkeypatch.setattr(ga.art,'for_subject',lambda s,subject:s)
    monkeypatch.setattr(ga.mb,'graph_for',lambda *a:('flow',{}, {},'digest'))
    monkeypatch.setattr(ga.flux,'graph_metadata',lambda *a:{'graph_sha256':'test'})
    monkeypatch.setattr(ga.flux,'image_client',lambda _:object())
    async def fail(*args,**kwargs):raise httpx.ConnectError('secret_url_and_password')
    monkeypatch.setattr(ga.flux,'wait_image',fail)
    assert ga.claim_global()==('plan',0);asyncio.run(ga.execute_global(('plan',0)))
    assert plan['items'][0]['status']=='queued' and plan['retry_after']>time.time() and ga.claim_global() is None
    plan['retry_after']=time.time()-1
    assert ga.claim_global()==('plan',0)
    # Ambiguous POST cannot automatically retry.
    async def ambiguous(*args,**kwargs):
        kwargs['persist']({'prompt_id_submitting':True},'submitting');raise httpx.ConnectError('secret_password')
    monkeypatch.setattr(ga.flux,'wait_image',ambiguous);asyncio.run(ga.execute_global(('plan',0)))
    assert plan['items'][0]['status']=='failed' and plan['items'][0]['render']['prompt_id_submitting']
    assert 'secret_password' not in plan['items'][0]['error']

def test_actual_api_owner_privacy_and_operator_gate(monkeypatch,tmp_path):
    migrate()
    from ud.auth import router as auth
    app=FastAPI();app.include_router(auth);app.include_router(d.router);app.include_router(ga.router)
    app.middleware('http')(d.observe_request)
    monkeypatch.setattr(d,'scan_storage',lambda:{'categories':{},'modules':{},'generated_bytes':0})
    monkeypatch.setattr(ga,'_state',lambda:{'settings':{'connection':'mock','hidden':'SECRET_API_KEY'},'plan':None})
    monkeypatch.delenv('WB_ART_REQUIRE_OPERATOR_KEY',raising=False);monkeypatch.delenv('UD_SETUP_KEY',raising=False)
    A=TestClient(app);B=TestClient(app);C=TestClient(app)
    a=A.post('/api/auth/register',json={'username':'diag-private-a','password':'VERY-SECRET-PASSWORD-1'}).json()
    b=B.post('/api/auth/register',json={'username':'diag-private-b','password':'VERY-SECRET-PASSWORD-2'}).json()
    with Session() as db:
        target=Job(owner=a['id'],status='failed',payload={'prompt':'SECRET_PROMPT'},result={},error='https://secret.example?api_key=SECRET_KEY')
        other=Job(owner=b['id'],status='failed',payload={},result={},error='PRIVATE OTHER FAILURE')
        db.add_all([target,other]);db.commit();aid,bid=target.id,other.id
    anon=C.get('/api/global-art/diagnostics');assert anon.status_code==200
    raw=anon.text
    for secret in ('diag-private-a','diag-private-b','SECRET','secret.example',aid,bid):assert secret not in raw
    assert C.get('/api/diagnostics/profile').status_code==401
    own=A.get('/api/diagnostics/profile');assert own.status_code==200 and aid in own.text and bid not in own.text
    for secret in ('SECRET','secret.example','PRIVATE OTHER FAILURE'):assert secret not in own.text
    monkeypatch.setenv('WB_ART_REQUIRE_OPERATOR_KEY','true');monkeypatch.setenv('WB_ART_OPERATOR_KEY','TEST-OPERATOR-SECRET')
    assert C.get('/api/global-art/diagnostics').status_code==401
    assert C.post('/api/global-art/diagnostics/cleanup',json={'token':'bad','confirm':True}).status_code==401

def test_storage_nested_modules_and_private_media_categories(tmp_path,monkeypatch):
    migrate()
    folder=tmp_path/'data';folder.mkdir();media=folder/'media';media.mkdir();modules=folder/'modules';modules.mkdir()
    with Session() as db:
        from ud.db import Media
        a=Account(username='storage-diagnostic-owner',password='privatepassword',display='Private person',module_id='underworld-dynasty')
        db.add(a);db.flush();owner=a.id
        m=Media(owner=owner,filename='gear-private-secret.jpg',width=10,height=10);db.add(m);db.commit();ident=m.id
    private=media/owner;private.mkdir();(private/(ident+'.jpg')).write_bytes(b'12345')
    shared=modules/'underworld-dynasty'/'assets'/'generated';shared.mkdir(parents=True)
    mid='wb-'+'a'*32
    (shared/(mid+'.jpg')).write_bytes(b'123456789')
    (shared/'index.json').write_text('{"enemy|test":{"id":"'+mid+'"}}')
    monkeypatch.setattr(d,'DATA',folder);monkeypatch.setattr(d,'MEDIA',media);monkeypatch.setattr(d,'MODULES',modules);monkeypatch.setattr(d,'discover',lambda:{'underworld-dynasty':{'valid':True}})
    result=d.scan_storage(force=True);row=result['modules']['underworld-dynasty']
    assert row['categories']['enemy_portraits']['bytes']==9 and row['categories']['equipment_images']['bytes']==5
    assert row['private_media_bytes']==5 and result['categories']['equipment_images']['bytes']==5
    assert 'gear-private-secret' not in str(result) and owner not in str(result) and str(tmp_path) not in str(result)

def test_known_prompt_retry_preserves_remote_id(monkeypatch):
    x={'module_id':'underworld-dynasty','namespace':'background','key':'module-cover:cover','label':'Cover','group':'preview','status':'failed','retry_kind':'resume','render':{'prompt_id':'known-id','fingerprint':'fixed'}}
    plan={'id':'retry','status':'complete','items':[x],'settings':{},'cursor':1,'replace_existing':False,'timings':[]}
    monkeypatch.setattr(ga,'_state',lambda:{'plan':plan});monkeypatch.setattr(ga,'_save',lambda:None)
    ga.item_control(ga.ItemControl(plan_id='retry',index=0,action='retry'),_=True)
    assert x['render']['prompt_id']=='known-id'
    x.update(status='failed',retry_kind='restart');plan.update(status='complete')
    ga.item_control(ga.ItemControl(plan_id='retry',index=0,action='retry'),_=True)
    assert x['render']=={}
