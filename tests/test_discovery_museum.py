"""Museum domain, actual authenticated HTTP, strict portable records and generation failures."""
import copy,json
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,get_db
from ud.content import module_scope
from ud import discovery_museum as m
from ud.rpg import foundation,finalize,local_bio
from ud.module_registry import discover
from ud.gear import _change_materials,materials_balance
from ud.portable import _export,Export,unpack
MODULE='great_expedition'
@pytest.fixture(scope='module')
def catalog():
    info=discover(force=True)[MODULE];assert info['valid'],info['errors'];return info['data']
@pytest.fixture
def world(catalog):
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    with module_scope(MODULE),sessions() as db:
        a=Account(username='museum-a',password='fake',display='A',module_id=MODULE,settings={},game_mode='sandbox',points=0,training=0)
        b=Account(username='museum-b',password='fake',display='B',module_id=MODULE,settings={},game_mode='sandbox',points=0,training=0)
        db.add_all([a,b]);db.flush()
        ch=[]
        for account,seed in [(a,12),(b,13)]:
            f=foundation(seed,'custom',{'rank':4,'archetype':'archaeologist'});c=Character(owner=account.id,name='Researcher',rank=4,level=1,archetype='archaeologist',state=finalize(f,local_bio(f)));db.add(c);db.flush();ch.append(c)
        _change_materials(db,a,{'paper':40,'restoration_fiber':10,'wood':20});db.commit();yield db,a,b,ch
    eng.dispose()
def test_config(catalog):
    m.validate(catalog);assert len(catalog['discovery_museum']['departments'])==10
    bad=copy.deepcopy(catalog);bad['discovery_museum']['properties'][1]['mods']['defense']=.5
    with pytest.raises(ValueError):m.validate(bad)
def test_research_and_ownership(world):
    db,a,b,ch=world;id=ch[0].id
    e=m.discover(db,a,origin='test-discovery',region='egypt',participants=[id,ch[1].id],quality=3);db.commit()
    assert m.discover(db,a,origin='test-discovery',region='egypt',participants=[id]).id==e.id
    assert e.data['participants']==[id];assert m.public(e)['property'] is None
    with pytest.raises(HTTPException):m.detail(e.id,db,b)
    with pytest.raises(HTTPException):m.action(e.id,m.Action(action='research',revision=0,member=ch[1].id),db,a)
    before=materials_balance(db,a.id)['paper'];v=m.action(e.id,m.Action(action='research',revision=0,member=id),db,a);assert v['research']==34
    assert materials_balance(db,a.id)['paper']==before-1
    with pytest.raises(HTTPException):m.action(e.id,m.Action(action='research',revision=0),db,a)
    v=m.action(e.id,m.Action(action='research',revision=1,member=id),db,a)
    v=m.action(e.id,m.Action(action='solve',revision=2,sequence=m.puzzle(e.data)['answer']),db,a);assert v['puzzle_solved']
    v=m.action(e.id,m.Action(action='research',revision=3,member=id),db,a);assert v['research']==100 and v['property']
    v=m.action(e.id,m.Action(action='document',revision=4),db,a);v=m.action(e.id,m.Action(action='display',revision=5),db,a);assert v['displayed']
    assert len(m.character(id,db,a)['journal'])>=3
    assert not m.overview(db,b)['artifacts']
def test_collection_and_records(world):
    db,a,b,ch=world
    for i in range(3):
        e=m.discover(db,a,origin=f'collection-{i}',region='egypt',participants=[ch[0].id],quality=4,category='tablet');db.commit()
        for rev in range(3):m.action(e.id,m.Action(action='research',revision=rev,member=ch[0].id),db,a)
        m.action(e.id,m.Action(action='document',revision=3),db,a);m.action(e.id,m.Action(action='display',revision=4),db,a)
    m.milestone('ancient_languages',db,a);assert a.training==3
    m.milestone('ancient_languages',db,a);assert a.training==3
    archive=_export(Export(),db,a);_,files=unpack(archive.body);data=json.loads(files['data.json']);records=[(x['kind'],m.portable_record(x['kind'],x['data'],{ch[0].id},set())) for x in data['entries'] if x['kind'] in m.KINDS]
    m.validate_archive(records)
    artifact=next(d for k,d in records if k==m.KIND);bad=copy.deepcopy(artifact);bad['facts']['rarity']=99
    with pytest.raises(ValueError):m.portable_record(m.KIND,bad,{ch[0].id},set())
    with pytest.raises(ValueError):m.validate_archive(records+[(m.KIND,artifact)])
    import asyncio,io
    from fastapi import UploadFile
    from ud.portable import import_zip
    c=Account(username='museum-import-test',password='fake',display='Imported',module_id=MODULE,settings={},game_mode='sandbox',points=0,training=0);db.add(c);db.commit()
    asyncio.run(import_zip(UploadFile(file=io.BytesIO(archive.body),filename='museum.zip'),db,c))
    restored=m.view(db,c);assert len(restored['artifacts'])==3 and restored['milestones']==['ancient_languages']
    assert all(x['participants'][0]!=ch[0].id for x in restored['artifacts'])
    with pytest.raises(HTTPException):asyncio.run(import_zip(UploadFile(file=io.BytesIO(archive.body),filename='museum.zip'),db,c))
def test_curse_association_is_optional(world):
    db,a,b,ch=world
    seed=next(i for i in range(1000) if m.roll(i,3,'egypt')['property']=='burden_of_eternity')
    e=m.discover(db,a,origin='curse-test',region='egypt',participants=[ch[0].id],quality=3,seed=seed);db.commit()
    for rev in range(3):m.action(e.id,m.Action(action='research',revision=rev,member=ch[0].id),db,a)
    assert m.public(e)['property']['mods']['initiative']<0
    m.action(e.id,m.Action(action='bind',revision=3,member=ch[0].id),db,a);assert m.snapshot(ch[0])['mods']=={'defense':.04,'initiative':-.03}
    from ud.roster import display
    from ud.combat import make_unit
    from ud.content import abilities
    bound=display(ch[0]);assert bound['artifact_effects']['mods']['initiative']==-.03
    from ud.roster import roster
    cards=roster(db=db,a=a,page=1,limit=20)['characters'];assert len(cards)==1 and cards[0]['artifact_effects']==bound['artifact_effects']
    u=make_unit(bound,'A',0,'mid',abilities())
    m.action(e.id,m.Action(action='unbind',revision=4),db,a);assert m.snapshot(ch[0]) is None
    base=make_unit(display(ch[0]),'A',0,'mid',abilities())
    assert u['stats']['initiative']==pytest.approx(base['stats']['initiative']*.97)
    assert u['stats']['defense']==pytest.approx(base['stats']['defense']*1.04)
def test_http(catalog,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud import packs
    eng=create_engine(f'sqlite:///{tmp_path/"museum.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    def override():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions);app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app);r=client.post('/api/auth/register',json={'username':'museum-http-test','password':'test-password-123','module_id':MODULE,'game_mode':'sandbox'});assert r.status_code==200,r.text
        owner=r.json()['id'];client.headers.update({'X-UD-Profile':owner})
        with sessions() as db,module_scope(MODULE):
            a=db.get(Account,owner);_change_materials(db,a,{'paper':5});e=m.discover(db,a,origin='http-receipt',region='egypt',participants=[],quality=2);db.commit();id=e.id
        r=client.get('/api/museum');assert r.status_code==200 and len(r.json()['artifacts'])==1,r.text
        r=client.post('/api/museum/artifact/'+id+'/action',json={'revision':0,'action':'research'});assert r.status_code==200 and r.json()['research']==25,r.text
        r=client.get('/api/museum/artifact/'+id);assert r.status_code==200 and r.json()['research']==25
        client.post('/api/auth/logout');assert client.get('/api/museum').status_code==401
    finally:app.dependency_overrides.pop(get_db,None);eng.dispose()
def test_legacy():
    with module_scope('underworld-dynasty'):assert not m.enabled()

def test_deferred_generation_retains_seeded_discovery(catalog,tmp_path,monkeypatch):
    import asyncio,io
    from PIL import Image
    from ud import flux,gear_generation,media
    from ud.mock import schema
    from ud.db import Media
    from ud.generation_settings import default_generation_settings
    eng=create_engine(f'sqlite:///{tmp_path/"museum-gen.sqlite"}');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(m,'Session',sessions);monkeypatch.setattr(media,'MEDIA',tmp_path)
    class Fake:
        def __init__(self):self.graphs={};self.fail=True
        async def objects(self):return schema()
        async def submit(self,g):
            i=str(len(self.graphs)+1);self.graphs[i]=g;return i
        async def wait(self,pid,progress=None):
            if any(x['class_type']=='SaveImage' for x in self.graphs[pid].values()):return {'9':{'images':[{'filename':'fake.png'}]}}
            return {'2':{'text':['malformed' if self.fail else '{"description":"An original fictional museum object."}']}}
        async def image(self,x):
            b=io.BytesIO();Image.new('RGB',(256,256),(110,110,110)).save(b,format='PNG');return b.getvalue()
    fake=Fake();monkeypatch.setattr(flux,'image_client',lambda s:fake);monkeypatch.setattr(gear_generation,'_client',lambda s:fake)
    async def release(*args):pass
    monkeypatch.setattr(flux,'release_after_image',release)
    with module_scope(MODULE),sessions() as db:
        a=Account(username='gen-a',password='fake',display='A',module_id=MODULE,settings=default_generation_settings(),game_mode='sandbox',points=0,training=0);db.add(a);db.flush();e=m.discover(db,a,origin='gen',region='egypt',participants=[],quality=3);db.commit();id=e.id;facts=copy.deepcopy(e.data['facts']);m.generate(id,m.Generate(),db,a)
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with module_scope(MODULE),sessions() as db:
        e=db.get(Entry,id);a=db.get(Account,e.owner);assert e.data['generation']['status']=='failed',e.data['generation'];assert e.data['facts']==facts;mid=e.data['image'];assert mid and db.get(Media,mid)
        m.generate(id,m.Generate(),db,a)
    fake.fail=False
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);assert e.data['generation']['status']=='complete',e.data['generation'];assert e.data['image']==mid and e.data['facts']==facts and e.data['description']
    eng.dispose()
