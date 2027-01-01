"""Production paths, masks and curated programmes: bounded/portable validation."""
import json,copy,pytest
from ud import carnival_performances as p,carnival_curiosities as k,discovery_museum as m,expedition_journeys as j
from ud.content import module_scope
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
@pytest.fixture(autouse=True)
def scope():
    rec=get_module('carnival_of_shadows');assert rec and rec['valid'], rec and rec['errors']
    with module_scope('carnival_of_shadows',rec['data']):yield rec['data']
def team(classes):
    out=[]
    for i,c in enumerate(classes):
        st=foundation(11821+i,'custom',{'rank':4,'archetype':c});st=finalize(st,local_bio(st));out.append(j.profile_snapshot({'id':str(i),'name':st['identity']['first_name'],'state':st}))
    return out

def test_distinct_path_catalog(scope):
    p.validate(scope);k.validate(scope);j.validate(scope);m.validate(scope)
    assert p.KIND!=j.KIND and p.PRESET!=j.PRESET
    assert len(p.jc()['events'])==81 and len(j.cfg()['events'])==108 and len(p.cfg()['slots'])==12
    assert len(k.cfg()['masks'])==10 and len(m.cfg()['categories'])==23
    assert set(j.keyed(p.jc(),'regions')).isdisjoint(j.keyed(j.cfg(),'regions'))
    party=team(['acrobat','stage_technician'])
    for invalid in [[],{'studio':'missing','slot':'paris','technical':[]},{'studio':'grand_circus_tent','slot':'missing','technical':[]},{'studio':'grand_circus_tent','slot':'paris','technical':[0,1]},{'studio':'grand_circus_tent','slot':'paris','technical':[{}]}]:
        with pytest.raises(ValueError):p.choose_plan('acrobatics',party,invalid)
def test_ratings_and_replay():
    party=team(['acrobat','stage_technician','juggler']);region='acrobatics';c=p.jc();r=j.keyed(c,'regions')[region]
    plan={'studio':'acrobatics_arena','slot':'budapest','technical':[1],'studio_level':5}
    s=p.initial(region,party,j.recommendation(c,r,party),773,plan)
    j.auto_step(s);j.auto_step(s)
    restored=p.portable_data(p.KIND,s,set(s['members']));assert restored==s
    changed=copy.deepcopy(s);changed['performance']['title']='Fraudulent title'
    with pytest.raises(ValueError):p.portable_data(p.KIND,changed,set(s['members']))
    while s['status']=='active':j.auto_step(s)
    scores=p.ratings(s);assert len(scores['scores'])==7
    changed=copy.deepcopy(s);changed['performance']['studio_level']=1;assert p.ratings(changed)['scores']['technical_precision']<scores['scores']['technical_precision']
    changed=copy.deepcopy(s);changed['performance']['slot']='prague';assert p.ratings(changed)['scores']['audience_appeal']<scores['scores']['audience_appeal']
    changed=copy.deepcopy(s);changed['performance']['technical']=[];assert p.ratings(changed)['scores']['team_coordination']<scores['scores']['team_coordination']

def test_masks_seeded_all_forms_and_curses():
    masks=k.cfg()['masks'];assert len(k.mask_ability_defs())==10
    for cat,d in masks.items():
        f=m.roll(117,4,'paris',cat);assert f==m.roll(117,4,'paris',cat) and f['mask']['ability']==d['active']['id'];assert f['mask']['species']==d['species']
        assert all(-.04<=v<=.04 for v in f['mask']['mods'].values())
        assert k.compatible(f,{'faction_id':d['species'][0]})
        assert not k.compatible(f,{'faction_id':'unknown'})
        assert k.slot(f)=='mask'
    cursed=m.roll(91,6,'venice','cursed_mask');assert cursed['mask']['curse']
    d={'facts':cursed,'puzzle_solved':False};assert min(k.mask_mods(d).values())<0
    d['puzzle_solved']=True;assert min(k.mask_mods(d).values())>=0
    for i in range(100):assert m.roll(i,3,'paris')['category']!='programme'

def test_programme_snapshot_validated():
    party=team(['ringmaster','stage_technician']);c=p.jc();region='theatre';r=j.keyed(c,'regions')[region]
    s=p.initial(region,party,j.recommendation(c,r,party),123,{'studio':'grand_circus_tent','slot':'paris','technical':[1],'studio_level':1})
    while s['status']=='active':j.auto_step(s)
    s['performance_ratings']=p.ratings(s);s['closed']=12345.6
    v=k.programme_snapshot(s);assert v['title']==s['performance']['title'] and v['cast']==[x['name'] for x in party] and v['date']==12345 and len(v['ratings'])==7
    assert k.validate_programme(v)==v
    invalid=copy.deepcopy(v);invalid['rating']+=1
    with pytest.raises(ValueError):k.validate_programme(invalid)

def test_mask_generation_failure_retry_preserves_artifact(tmp_path,monkeypatch):
    import asyncio,io
    from PIL import Image
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud import flux,gear_generation,media
    from ud.mock import schema
    from ud.db import Base,Account,Entry,Media
    from ud.generation_settings import default_generation_settings
    eng=create_engine(f'sqlite:///{tmp_path/"carnival-mask-gen.sqlite"}');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(m,'Session',sessions);monkeypatch.setattr(media,'MEDIA',tmp_path)
    class Fake:
        def __init__(self):self.graphs={};self.fail=True
        async def objects(self):return schema()
        async def submit(self,g):
            i=str(len(self.graphs)+1);self.graphs[i]=g;return i
        async def wait(self,pid,progress=None):
            if any(x['class_type']=='SaveImage' for x in self.graphs[pid].values()):return {'9':{'images':[{'filename':'fake.png'}]}}
            return {'2':{'text':['malformed' if self.fail else '{"description":"A unique fictional Venetian stage mask."}']}}
        async def image(self,x):
            b=io.BytesIO();Image.new('RGB',(256,256),(110,110,110)).save(b,format='PNG');return b.getvalue()
    fake=Fake();monkeypatch.setattr(flux,'image_client',lambda s:fake);monkeypatch.setattr(gear_generation,'_client',lambda s:fake)
    async def release(*args):pass
    monkeypatch.setattr(flux,'release_after_image',release)
    with sessions() as db:
        a=Account(username='archive-gen',password='fake',display='A',module_id='carnival_of_shadows',settings=default_generation_settings(),game_mode='sandbox',points=0,training=0);db.add(a);db.flush();e=m.discover(db,a,origin='gen',region='venice',participants=[],quality=3,category='venetian_mask',seed=2027);db.commit();id=e.id;facts=copy.deepcopy(e.data['facts']);m.generate(id,m.Generate(),db,a)
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);a=db.get(Account,e.owner);assert e.data['generation']['status']=='failed',e.data['generation'];assert e.data['facts']==facts;mid=e.data['image'];assert mid and db.get(Media,mid)
        m.generate(id,m.Generate(),db,a)
    assert any(facts['name'] in json.dumps(x,ensure_ascii=False) for x in fake.graphs.values())
    fake.fail=False
    assert m.claim_job()==id;asyncio.run(m.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);assert e.data['generation']['status']=='complete',e.data['generation'];assert e.data['image']==mid and e.data['facts']==facts and e.data['description']
    eng.dispose()
