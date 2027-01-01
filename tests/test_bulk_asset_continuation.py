"""Persistent, restart-safe bounded ordinary asset jobs (no real GPU)."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.db import Account,Entry,Base
from ud.content import module_scope
from ud.generation_settings import default_generation_settings
from ud import art_direction as art, mission_backgrounds as bg, enemy_portraits as ep

@pytest.mark.parametrize('namespace,api,limit,count',[('background',bg,600,1205),('enemy',ep,180,365)])
def test_bulk_continuation_beyond_cap(tmp_path,monkeypatch,namespace,api,limit,count):
    engine=create_engine(f'sqlite:///{tmp_path/"bulk.db"}');Base.metadata.create_all(engine)
    make=sessionmaker(engine,expire_on_commit=False)
    keys=[f'asset:{i}' for i in range(count)];specs={k:{'key':k,'label':k} for k in keys}
    monkeypatch.setattr(api,'catalog',lambda *a,**kw:specs)
    monkeypatch.setattr(api,'_status',lambda db,a:{'items':[{'key':k,'status':'missing'} for k in keys]})
    monkeypatch.setattr(api,'MAX_PENDING',limit)
    if namespace=='background':
        monkeypatch.setattr(api,'background_map',lambda *a:{})
        monkeypatch.setattr(api,'_bundled_asset',lambda *a:None)
    else:monkeypatch.setattr(api,'_images',lambda *a:{})
    waves=[]
    def dispatcher(opts,db,a,*,plan_settings,batch_id,summary):
        assert opts.regenerate is False and len(opts.keys)<=limit
        assert plan_settings['comfy_mode']=='mock'
        waves.append(list(opts.keys))
        for k in opts.keys:db.add(Entry(owner=a.id,kind=api.KIND,name=k,data={'key':k,'generation':{'batch_id':batch_id,'status':'queued'}}))
        db.commit()
        return {'added_keys':opts.keys,'blocked_keys':[]}
    monkeypatch.setattr(api,'queue_impl',dispatcher)
    with make() as db,module_scope('underworld-dynasty'):
        a=Account(username='bulk',display='Bulk',password='test',settings={**default_generation_settings(),"comfy_mode":"mock"});db.add(a);db.commit();owner=a.id
        result=art.start_bulk_plan(namespace,api.QueueOptions(continue_all=True,keys=keys),db,a)
        assert result['planned']==count
        # No client is needed once the finite selection is stored.
    art.fill_plan(namespace,make);assert len(waves)==1 and len(waves[0])==limit
    art.fill_plan(namespace,make);assert len(waves)==1
    with make() as db,module_scope('underworld-dynasty'):
        a=db.get(Account,owner);plan=art._latest_plan(db,owner,namespace)
        # Mimic cursor update lost after child-row commit. A restart must recover it.
        plan.data={**plan.data,'remaining':keys,'dispatched':0};db.commit()
        art.queue_control(art.QueueControl(namespace=namespace,action='pause'),db,a)
    art.fill_plan(namespace,make);assert len(waves)==1
    with make() as db,module_scope('underworld-dynasty'):
        a=db.get(Account,owner);art.queue_control(art.QueueControl(namespace=namespace,action='resume'),db,a)
    art.fill_plan(namespace,make);assert len(waves)==1
    def terminal():
        with make() as db:
            for k,row in api._cache(db,owner).items():
                g=row.data['generation'];
                if g['status']=='queued':row.data={**row.data,'generation':{**g,'status':'failed' if k==keys[0] else 'complete'}}
            db.commit()
    for _ in range(3):terminal();art.fill_plan(namespace,make)
    assert [len(w) for w in waves]==[limit,limit,count-2*limit]
    assert [k for w in waves for k in w]==keys
    with make() as db,module_scope('underworld-dynasty'):
        p=art.bulk_plan_status(db,db.get(Account,owner),namespace)
        assert p['status']=='complete' and p['remaining']==0 and p['dispatched']==count and p['failed']==1 and p['complete']==count-1
    art.fill_plan(namespace,make);assert len(waves)==3

@pytest.mark.parametrize('namespace,api',[('background',bg),('enemy',ep)])
def test_actual_catalog_bulk_queue_and_cancel(tmp_path,monkeypatch,namespace,api):
    engine=create_engine(f'sqlite:///{tmp_path/"real.db"}');Base.metadata.create_all(engine);make=sessionmaker(engine,expire_on_commit=False)
    monkeypatch.setattr(api,'MAX_PENDING',2)
    with make() as db,module_scope('underworld-dynasty'):
        a=Account(username='catalog',display='Catalog',password='test',settings={**default_generation_settings(),"comfy_mode":"mock"});db.add(a);db.commit();owner=a.id
        keys=[i['key'] for i in api._status(db,a)['items'] if i['status']=='missing'][:7];assert len(keys)==7
        x=art.start_bulk_plan(namespace,api.QueueOptions(keys=keys,continue_all=True),db,a);assert x['planned']==7
    art.fill_plan(namespace,make)
    with make() as db,module_scope('underworld-dynasty'):
        a=db.get(Account,owner);p=art.bulk_plan_status(db,a,namespace);assert p['queued']==2 and p['remaining']==5,p
        api.cancel(db,a)
    art.fill_plan(namespace,make)
    with make() as db,module_scope('underworld-dynasty'):
        p=art.bulk_plan_status(db,db.get(Account,owner),namespace);assert p['status']=='cancelled' and p['remaining']==0 and p['cancelled_remaining']==5 and p['cancelled']==2,p

@pytest.mark.parametrize('namespace,api,claim,execute',[('background',bg,bg.claim_background,bg.execute_background),('enemy',ep,ep.claim_enemy_portrait,ep.execute_enemy_portrait)])
def test_worker_completes_multiple_waves_without_browser(tmp_path,monkeypatch,namespace,api,claim,execute):
    import asyncio,io
    from PIL import Image
    from ud import flux,shared_assets,media
    import ud.db as db_module
    engine=create_engine(f'sqlite:///{tmp_path/"worker.db"}');Base.metadata.create_all(engine);make=sessionmaker(engine,expire_on_commit=False)
    monkeypatch.setattr(api,'Session',make);monkeypatch.setattr(db_module,'Session',make)
    monkeypatch.setattr(api,'MAX_PENDING',2)
    world=tmp_path/'underworld-dynasty';(world/'assets').mkdir(parents=True)
    monkeypatch.setattr(shared_assets,'module_path',lambda module_id=None:world)
    path=tmp_path/'media';path.mkdir();monkeypatch.setattr(media,'MEDIA',path)
    out=io.BytesIO();Image.new('RGB',(128,128),(40,80,120)).save(out,'PNG');raw=out.getvalue()
    requested=[]
    async def wait(*args,**kwargs):
        requested.append(1)
        return {'9':{'images':[{'filename':'mock.png'}]}}
    async def download(*args,**kwargs):return raw
    async def release(*args,**kwargs):return False
    monkeypatch.setattr(flux,'image_client',lambda s:object());monkeypatch.setattr(flux,'wait_image',wait);monkeypatch.setattr(flux,'download_image',download);monkeypatch.setattr(flux,'release_after_image',release)
    with module_scope('underworld-dynasty'),make() as db:
        a=Account(username='worker',display='Worker',password='test',settings={**default_generation_settings(),'comfy_mode':'mock'});db.add(a);db.commit();owner=a.id
        keys=[i['key'] for i in api._status(db,a)['items'] if i['status']=='missing' and i.get('share_on_generate')][:5];assert len(keys)==5
        art.start_bulk_plan(namespace,api.QueueOptions(continue_all=True,keys=keys),db,a)
    for _ in range(12):
        job=claim()
        if job:asyncio.run(execute(job))
    with module_scope('underworld-dynasty'),make() as db:
        a=db.get(Account,owner);plan=art.bulk_plan_status(db,a,namespace)
        assert plan['status']=='complete' and plan['complete']==5 and plan['failed']==0 and plan['remaining']==0,plan
        assert len(requested)==5
        for k in keys:
            record=shared_assets.shared_records(namespace,'underworld-dynasty')[k]
            assert shared_assets.shared_path('underworld-dynasty',record['id']).read_bytes()[:2]==b'\xff\xd8'
