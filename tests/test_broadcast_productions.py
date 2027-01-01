"""Bounded deterministic production, programme schedules, VHS archive testing."""
import json,copy,random,pytest
from ud import expedition_journeys as j, production_rules as p,discovery_museum as m
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture(autouse=True)
def scope():
    rec=get_module('last_broadcast');assert rec and rec['valid'], rec and rec['errors']
    with module_scope('last_broadcast',rec['data']):yield rec['data']

def profiles(classes):
    out=[]
    for i,c in enumerate(classes):
        st=foundation(11721+i,'custom',{'rank':4,'archetype':c});st=finalize(st,local_bio(st));out.append(j.profile_snapshot({'id':str(i),'name':st['identity']['first_name'],'state':st}))
    return out

def run(region,party,plan,seed=773):
    c=j.cfg();r=j.keyed(c,'regions')[region]
    s=j.initial(c,r,party,j.recommendation(c,r,party),seed,production=plan)
    while s['status']=='active':j.auto_step(s)
    return s

def test_full_authoring_and_programme_choices(scope):
    p.validate(scope);j.validate(scope);m.validate(scope)
    c=p.cfg();assert len(c['genres'])==12 and len(c['slots'])==8 and len(c['audiences'])==8
    assert len(j.cfg()['events'])>=108 and len(j.cfg()['stages'])==9
    party=profiles(['news_anchor','broadcast_technician'])
    for invalid in [[],{'studio':'missing','slot':'morning','technical':[]},{'studio':'news_studio','slot':'missing','technical':[]},{'studio':'news_studio','slot':'morning','technical':[0,1]},{'studio':'news_studio','slot':'morning','technical':[{}]},{'studio':{},'slot':'morning','technical':[]}]:
        with pytest.raises(ValueError):p.choices(c,'channel_one',party,invalid)
    good=p.choices(c,'channel_one',party,{'studio':'news_studio','slot':'morning','technical':[1]})
    assert good['technical']==[1]

def test_cast_slot_technical_studio_influence():
    party=profiles(['news_anchor','broadcast_technician','weather_presenter'])
    s=run('channel_one',party,{'studio':'news_studio','slot':'morning','technical':[1],'studio_level':5});r=p.ratings(s)
    assert r['overall']>0 and len(r['scores'])==6
    s2=copy.deepcopy(s);s2['production']['studio_level']=1;assert p.ratings(s2)['scores']['technical_quality']<r['scores']['technical_quality']
    s2=copy.deepcopy(s);s2['production']['slot']='midnight';assert p.ratings(s2)['scores']['audience_appeal']<r['scores']['audience_appeal']
    s2=copy.deepcopy(s);s2['production']['technical']=[];assert p.ratings(s2)['scores']['signal_stability']<r['scores']['signal_stability']
    s2=copy.deepcopy(s);s2['party'][0]['class']='static_weaver';assert p.ratings(s2)['scores']['genre_authenticity']<r['scores']['genre_authenticity']

def test_portable_production_replay_and_presets():
    c=j.cfg();region=j.keyed(c,'regions')['channel_one'];party=profiles(['news_anchor','broadcast_technician'])
    plan={'studio':'news_studio','slot':'morning','technical':[1],'studio_level':2}
    s=j.initial(c,region,party,j.recommendation(c,region,party),173,production=plan)
    j.auto_step(s);j.auto_step(s);s=json.loads(json.dumps(s))
    restored=j.portable_data(j.KIND,s,set(s['members']));assert s==restored
    changed=copy.deepcopy(s);changed['production']['title']='Fraudulent title'
    with pytest.raises(ValueError):j.portable_data(j.KIND,changed,set(s['members']))
    preset={'name':'Late News','region':'channel_one','members':s['members'],'supplies':s['initial_supplies'],'vehicle_id':None,'production':{k:v for k,v in plan.items() if k!='studio_level'}}
    assert j.portable_data(j.PRESET,preset,set(s['members']))==preset

def test_archive_seeded_fiction_and_conditions():
    assert len(m.cfg()['categories'])==10 and len(m.cfg()['conditions'])==6
    seen=set()
    for i in range(100):
        f=m.roll(i,5,'lost_channel')
        assert f==m.roll(i,5,'lost_channel') and f['production_year'] in range(1975,1990) and f['genre']=='Archive revival'
        assert 0<=f['original_condition']<=5 and 1<=f['rarity']<=6
        assert str(f['production_year']) in f['name'];seen.add(f['name']);assert f['category'] in p.cfg()['archive_categories']['lost_channel']
    assert len(seen)>=95

def test_archive_restoration_alternate_unlock(monkeypatch):
    from types import SimpleNamespace
    data={'research':100,'condition':4,'facts':{'region':'cartoon_dimension'}}
    monkeypatch.setattr(m,'rows',lambda db,a:[SimpleNamespace(data=data)])
    assert not p.archive_unlocked(None,None,'lost_channel')
    data['condition']=5
    assert p.archive_unlocked(None,None,'lost_channel')
    assert not p.archive_unlocked(None,None,'static_void')
    data['research']=99
    assert not p.archive_unlocked(None,None,'lost_channel')

def test_archive_generation_failure_retry_preserves_artifact(tmp_path,monkeypatch):
    import asyncio,io
    from PIL import Image
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud import flux,gear_generation,media
    from ud.mock import schema
    from ud.db import Base,Account,Entry,Media
    from ud.generation_settings import default_generation_settings
    eng=create_engine(f'sqlite:///{tmp_path/"broadcast-archive-gen.sqlite"}');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(m,'Session',sessions);monkeypatch.setattr(media,'MEDIA',tmp_path)
    class Fake:
        def __init__(self):self.graphs={};self.fail=True
        async def objects(self):return schema()
        async def submit(self,g):
            i=str(len(self.graphs)+1);self.graphs[i]=g;return i
        async def wait(self,pid,progress=None):
            if any(x['class_type']=='SaveImage' for x in self.graphs[pid].values()):return {'9':{'images':[{'filename':'fake.png'}]}}
            return {'2':{'text':['malformed' if self.fail else '{"description":"An original fictional television recording."}']}}
        async def image(self,x):
            b=io.BytesIO();Image.new('RGB',(256,256),(110,110,110)).save(b,format='PNG');return b.getvalue()
    fake=Fake();monkeypatch.setattr(flux,'image_client',lambda s:fake);monkeypatch.setattr(gear_generation,'_client',lambda s:fake)
    async def release(*args):pass
    monkeypatch.setattr(flux,'release_after_image',release)
    with sessions() as db:
        a=Account(username='archive-gen',password='fake',display='A',module_id='last_broadcast',settings=default_generation_settings(),game_mode='sandbox',points=0,training=0);db.add(a);db.flush();e=m.discover(db,a,origin='gen',region='cartoon_dimension',participants=[],quality=3);db.commit();id=e.id;facts=copy.deepcopy(e.data['facts']);m.generate(id,m.Generate(),db,a)
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);a=db.get(Account,e.owner);assert e.data['generation']['status']=='failed',e.data['generation'];assert e.data['facts']==facts;mid=e.data['image'];assert mid and db.get(Media,mid)
        m.generate(id,m.Generate(),db,a)
    assert any('VHS' in json.dumps(x) and str(facts['production_year']) in json.dumps(x) and 'Saturday adventure' in json.dumps(x) for x in fake.graphs.values())
    fake.fail=False
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);assert e.data['generation']['status']=='complete',e.data['generation'];assert e.data['image']==mid and e.data['facts']==facts and e.data['description']
    eng.dispose()
