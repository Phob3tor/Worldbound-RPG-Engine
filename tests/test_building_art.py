"""Settlement art shares the existing module asset pipeline, never private media."""
import asyncio, copy, io
from PIL import Image
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from fastapi import HTTPException
from ud.content import module_scope, read
from ud.db import Base, Account, Entry, Job, Media, Login, get_db, now
from ud.generation_settings import default_generation_settings
from ud import asset_previews as preview, flux, media, jobs, mission_backgrounds as mb, shared_assets, art_direction, mock
from ud.module_registry import valid_module

WORLD='ashes-of-humanity'
def test_old_worlds_have_no_building_art():
    with module_scope('underworld-dynasty'):
        assert mb.building_catalog()=={}
        assert mb.portable_background
        assert not shared_assets.canonical_background({'category':'building','spec':{'id':'fake'}})
        with pytest.raises(ValueError,match='Unknown settlement building'):
            mb.portable_background({'category':'building','spec':{'id':'fake'},'key':'building:fake'},[])

def test_ashes_building_catalog_all_real_facilities():
    assert valid_module(WORLD)
    with module_scope(WORLD):
        defs=read('settlement')['buildings'];catalog=mb.building_catalog()
        assert len(defs)==len(catalog)>=14
        assert set(catalog)=={'building:'+d['id'] for d in defs}
        for d in defs:
            row=catalog['building:'+d['id']]
            assert 20<len(d['art_prompt'])<=700 and d['art_prompt'] in row['description']
            assert 'WORLDBOUND SETTLEMENT BUILDING' in mb.prompt_for(row)
            assert art_direction.background_category(row)=='building_background'
            assert row['asset_type']=='background'
            assert shared_assets.canonical_background(row)
            assert mb.portable_background(row,set())['key']==row['key']
        assert not shared_assets.canonical_background({'category':'building','spec':{'id':'fake'}})
        with module_scope(WORLD,{'settlement':read('settlement')}):
            assert not shared_assets.canonical_background(next(iter(mb.building_catalog().values())))

def test_real_shared_generation_preview_upload_and_http(tmp_path,monkeypatch):
    from ud import packs
    from ud.auth import digest
    from ud.main import app
    import ud.db as db_module
    engine=create_engine(f'sqlite:///{tmp_path/"building.db"}',connect_args={'check_same_thread':False})
    Base.metadata.create_all(engine);sessions=sessionmaker(engine,expire_on_commit=False)
    for mod in (preview,flux,jobs,mb,packs,db_module):monkeypatch.setattr(mod,'Session',sessions)
    folder=tmp_path/'media';folder.mkdir();monkeypatch.setattr(media,'MEDIA',folder)
    module_folder=tmp_path/WORLD;module_folder.mkdir();(module_folder/'assets').mkdir()
    monkeypatch.setattr(shared_assets,'module_path',lambda module_id=None:tmp_path/(module_id or WORLD))
    # Execute the real bundled mock's submitted workflow and download its output.
    graphs=[]
    async def wait(_,graph,*args,**kwargs):
        pid='building-'+str(len(graphs));graphs.append(copy.deepcopy(graph));await mock.execute(pid,'test',graph)
        return mock.history[pid]['outputs']
    async def download(_,image,*args,**kwargs):return mock.images[image['filename']]
    async def release(*args,**kwargs):return False
    monkeypatch.setattr(flux,'image_client',lambda s:object())
    monkeypatch.setattr(flux,'wait_image',wait);monkeypatch.setattr(flux,'download_image',download)
    monkeypatch.setattr(flux,'release_after_image',release)
    pref={**default_generation_settings(),'comfy_mode':'mock','asset_queue_sizes':{'width':512,'icon_size':128}}
    with module_scope(WORLD),sessions() as db:
        a=Account(username='building-a',password='x',display='A',settings=pref,module_id=WORLD)
        b=Account(username='building-b',password='x',display='B',settings={**pref,'asset_queue_sizes':{'width':1024,'icon_size':384}},module_id=WORLD)
        db.add_all([a,b]);db.flush();aid,bid=a.id,b.id
        db.add_all([Login(token=digest('build-a'),owner=aid,expires=now()+3600),Login(token=digest('build-b'),owner=bid,expires=now()+3600)])
        db.commit()
        counts=preview.Counts(**{k:int(k=='building') for k in preview.GROUPS})
        result=preview.start(preview.Start(counts=counts,seed=64,background_width=512,icon_size=128),db,a)
        assert result['plan']['counts']['total']==1 and result['limits']['building_count']>=14
        item=result['items'][0];key=item['key']
        assert item['kind']=='building' and item['category']=='building_background' and item['reusable']
        assert key.startswith('building:') and 'SETTLEMENT BUILDING' in item['prompt']
        assert not mb.building_assets(db,b)['assets']
    for _ in range(4):
        preview.fill_preview_plan()
        with sessions() as db:jids=[j.id for j in db.scalars(select(Job).where(Job.status=='queued'))]
        for jid in jids:asyncio.run(jobs.execute_job(jid))
    with module_scope(WORLD),sessions() as db:
        a=db.get(Account,aid);b=db.get(Account,bid);g=preview.gallery(None,db,a)
        assert g['plan']['status']=='review',g
        sample=g['items'][0];assert sample['status']=='complete' and sample['image']
        assert not mb.building_assets(db,b)['assets']
        preview.decide(sample['id'],preview.Decision(decision='accepted'),db,a)
        result=preview.confirm(preview.Confirm(confirm=True,include_enemies=False),db,a)
        assert result['reused']==1,result
        shared=mb.building_assets(db,b)['assets'][key];assert shared_assets.is_shared_id(shared)
        assert Image.open(shared_assets.shared_path(WORLD,shared)).size==(512,288)
        assert shared_assets.shared_records('background',WORLD)[key]['id']==shared
        # A regular missing building uses same production graph and worker.
        second=next(k for k in mb.building_catalog() if k!=key)
        result=mb.queue_impl(mb.QueueOptions(keys=[second],width=512,icon_size=128),db,a,summary=True)
        assert result['added']==1
        rid=mb._cache(db,aid)[second].id
        duplicate=mb.queue_impl(mb.QueueOptions(keys=[second],width=1024,icon_size=384),db,b,summary=True)
        assert duplicate["added"]==0 and second in duplicate["blocked_keys"]
    asyncio.run(mb.execute_background(rid))
    with module_scope(WORLD),sessions() as db:
        a=db.get(Account,aid);b=db.get(Account,bid)
        assert mb.building_assets(db,b)['assets'].get(second)
        assert len(graphs)==2
        # Private uploaded override cannot be claimed by another account;
        # shared image remains visible to all other profiles and in index.
        buf=io.BytesIO();Image.new('RGB',(480,270),'#a33433').save(buf,'PNG')
        private=media.store_image(db,aid,buf.getvalue());db.commit()
        with pytest.raises(HTTPException):mb.assign_image(mb.AssetImage(key=key,media_id=private),db,b)
        mb.assign_image(mb.AssetImage(key=key,media_id=private),db,a)
        assert mb.building_assets(db,a)['assets'][key]==private
        assert mb.building_assets(db,b)['assets'][key]==shared
        row=mb._cache(db,aid)[key]
        assert mb.portable_background(row.data,{private})['manual'] is True
    def dbdep():
        with sessions() as db:yield db
    app.dependency_overrides[get_db]=dbdep
    try:
        client=TestClient(app);client.cookies.set('ud_session','build-a')
        response=client.get('/api/mission-backgrounds/buildings',headers={'x-ud-profile':aid})
        assert response.status_code==200,response.text
        data=response.json()
        assert len(data['items'])>=14 and all(i['category']=='building' for i in data['items'])
        assert data['assets'][key]==private
        response=client.put('/api/mission-backgrounds/image?compact=true',headers={'x-ud-profile':aid},json={'key':key,'media_id':private})
        assert response.status_code==200 and response.json()=={'key':key,'image':private,'manual':True,'status':'complete'}
        response=client.post('/api/mission-backgrounds/queue?compact=true',headers={'x-ud-profile':aid},json={'keys':[second],'width':512,'icon_size':128})
        assert response.status_code==200 and response.json()['added']==0 and 'items' not in response.json()
        client.cookies.set('ud_session','build-b')
        assert client.get('/api/mission-backgrounds/buildings',headers={'x-ud-profile':bid}).json()['assets'][key]==shared
        assert client.get('/api/media/'+private,headers={'x-ud-profile':bid}).status_code==404
    finally:app.dependency_overrides.pop(get_db,None)
