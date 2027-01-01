"""Implant-specific invariant and replay tests (original abstract game mechanics)."""
import copy,json,random
from pathlib import Path
import pytest
from ud import implants as c
from ud.content import module_scope
root=Path(__file__).resolve().parents[1]
@pytest.fixture(autouse=True)
def scope():
    d={}
    p=root/'modules/neon_divide'
    man=json.loads((p/'manifest.json').read_text())
    for key,path in man['content'].items():
        if (p/path).exists():d[key]=json.loads((p/path).read_text())
    # Test the pure authored mechanic even while other module data is developing.
    with module_scope('neon_divide',d):yield d
def state(form='humans',level=60,rank=6):
    return {'faction_id':form,'neon_identity':{'orig_body_form':form},'level':level,'rank':rank,'archetype':'implant_engineer','traits':['neon_trait_high_compatibility'],'abilities':{},'implants':{}}
def item(seed,cat=None,quality=4):
    return c.canonical_summary({'seed':seed,'quality':quality,'facts':c.roll(seed,quality,cat),'level':1,'condition':95},str(seed))
def test_catalog_rolls(scope):
    conf=c.validate(scope)
    assert len(conf['categories'])==14 and len(conf['bodies'])==12 and len(c.architecture(state()))==16
    assert len(c.architecture(state('digital_entities')))==9 and len(c.architecture(state('autonomous_machines')))==12
    assert len(c.architecture({**state('androids'),'anatomy_id':'machine'}))==12
    assert len(c.ability_defs())==14
    names=set();categories=set()
    for seed in range(5000):
        s=item(seed);assert c.verified_summary(s)
        assert s['facts']==c.roll(seed,4,s['facts']['category']);names.add(s['facts']['name']);categories.add(s['facts']['category'])
    assert len(names)>4500 and len(categories)==14
def test_1000_builds_bounded_and_replay(scope):
    r=random.Random(1190);forms=list(c.cfg()['bodies']);tested=set();allcats=set()
    for n in range(1000):
        form=forms[n%12];s=state(form,1+n%60,1+n%6);slots=c.architecture(s);r.shuffle(slots);used=0
        for slot in slots:
            opts=[id for id,v in c.cfg()['categories'].items() if slot in v['slots'] and form in v['forms']]
            if not opts:continue
            category=r.choice(opts);x=item(n*100+len(s['implants']),category,r.randint(1,6))
            if used+x['facts']['capacity']>c.capacity(s) or r.random()<.25:continue
            s['implants'][slot]=x;used+=x['facts']['capacity'];allcats.add(category)
        e=c.implant_effects(s);c.validate_state(s);assert e==c.implant_effects(json.loads(json.dumps(s)))
        assert e['capacity_used']==used<=c.capacity(s) and len(e['abilities'])==len(set(e['abilities']))
        assert all(abs(v)<=.12 for v in e['mods'].values()) and all(abs(v)<=3 for v in e['resource_mods'].values())
        assert len(e['visible'])<=len(s['implants']);tested.add(form)
    assert len(tested)==12 and len(allcats)==14
    s=state();used=0
    for i,slot in enumerate(c.architecture(s)):
        opts=[cat for cat,v in c.cfg()['categories'].items() if slot in v['slots']]
        if not opts:continue
        x=item(80000+i,opts[0],6)
        if used+x['facts']['capacity']>c.capacity(s):continue
        s['implants'][slot]=x;used+=x['facts']['capacity']
    c.ensure_capacity(s)
    reduced={**s,'level':1,'rank':1,'archetype':'street_samurai','traits':[]}
    assert used>c.capacity(reduced)
    with pytest.raises(ValueError):c.ensure_capacity(reduced)
def test_internal_and_compatibility_and_body_identity(scope):
    s=state();x=item(21,'synthetic_organs');s['implants']['heart']=x;assert c.active(s) and c.visible_fragments(s)==[]
    y=item(24,'cybernetic_limbs');s['implants']['left_arm']=y
    assert len(c.visible_fragments(s))==1 and 'left arm' in c.visible_fragments(s)[0]
    assert c.current_body_form(s)=='lightly_augmented_humans'
    assert s['neon_identity']['orig_body_form']=='humans'
    assert c.current_body_form({**s,'neon_identity':{'orig_body_form':'cyborgs'}})=='cyborgs'
    bad=copy.deepcopy(s);bad['implants']['brain']=bad['implants'].pop('left_arm')
    with pytest.raises(ValueError):c.validate_state(bad)
    bad=copy.deepcopy(s);bad['implants']['heart']['facts']['base_bonus']=5
    with pytest.raises(ValueError):c.validate_state(bad)
    old=c.implant_effects(s);s['implants'].pop('heart');assert len(c.implant_effects(s)['abilities'])<=len(old['abilities'])
def test_organic_and_synergy(scope):
    s=state();s['organic_development']={'reflex_training':3,'mental_discipline':3,'advanced_conditioning':3,'natural_resistance':3}
    assert not c.implant_effects(s)['abilities'];assert sum(c.implant_effects(s)['mods'].values())>.15
    a=item(43,'optical_implants');b=item(47,'sensor_packages');s['implants']={'left_eye':a,'right_eye':b}
    assert 'precision' in c.implant_effects(s)['synergies']
    gone=copy.deepcopy(s);gone['implants']={};assert not c.implant_effects(gone)['synergies']
    s['organic_development']['reflex_training']=4
    with pytest.raises(ValueError):c.validate_state(s)
def test_implant_generation_retry(scope,tmp_path,monkeypatch):
    import asyncio,io
    from PIL import Image
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud import flux,gear_generation,media
    from ud.mock import schema
    from ud.db import Base,Account,Entry,Media
    from ud.generation_settings import default_generation_settings
    eng=create_engine(f'sqlite:///{tmp_path/"neon-implant-gen.sqlite"}');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    monkeypatch.setattr(c,'Session',sessions);monkeypatch.setattr(media,'MEDIA',tmp_path)
    class Fake:
        def __init__(self):self.graphs={};self.fail=True
        async def objects(self):return schema()
        async def submit(self,g):
            i=str(len(self.graphs)+1);self.graphs[i]=g;return i
        async def wait(self,pid,progress=None):
            if any(x['class_type']=='SaveImage' for x in self.graphs[pid].values()):return {'9':{'images':[{'filename':'fake.png'}]}}
            return {'2':{'text':['malformed' if self.fail else '{"description":"A fictional cyberpunk collectible."}']}}
        async def image(self,x):
            b=io.BytesIO();Image.new('RGB',(256,256),(110,110,110)).save(b,format='PNG');return b.getvalue()
    fake=Fake();monkeypatch.setattr(flux,'image_client',lambda s:fake);monkeypatch.setattr(gear_generation,'_client',lambda s:fake)
    async def release(*args):pass
    monkeypatch.setattr(flux,'release_after_image',release)
    with sessions() as db:
        a=Account(username='implant-gen',password='fake',display='A',module_id='neon_divide',settings=default_generation_settings(),game_mode='sandbox',points=0,training=0);db.add(a);db.flush();e=c.new_item(db,a,2027,4,{'mode':'test'},'optical_implants');db.commit();id=e.id;facts=copy.deepcopy(e.data['facts']);c.generate(id,c.Generate(),db,a)
    assert c.claim_job()==id;asyncio.run(c.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);a=db.get(Account,e.owner);assert e.data['generation']['status']=='failed',e.data['generation'];assert e.data['facts']==facts;mid=e.data['image'];assert mid and db.get(Media,mid)
        c.generate(id,c.Generate(),db,a)
    assert any(facts['name'] in json.dumps(x,ensure_ascii=False) for x in fake.graphs.values())
    fake.fail=False
    assert c.claim_job()==id;asyncio.run(c.execute_job(id))
    with sessions() as db:
        e=db.get(Entry,id);assert e.data['generation']['status']=='complete',e.data['generation'];assert e.data['image']==mid and e.data['facts']==facts and e.data['description']
    eng.dispose()
