"""Actual independent tours/show/cabinet workflows with local ComfyUI mock."""
import io,time,os,httpx,subprocess,json
from contextlib import contextmanager
from PIL import Image
BASE=os.environ.get('UD_TEST_URL','http://127.0.0.1:18147');WORLD='carnival_of_shadows'
def ok(r):assert r.is_success,(r.status_code,r.text[:2000]);return r.json()
@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=180,trust_env=False) as c:
        p=ok(c.post('/api/auth/register',json={'username':name+str(time.time_ns()),'password':'test-carnival-password','game_mode':'sandbox','module_id':WORLD}));c.headers['X-UD-Profile']=p['id'];yield c
def get(c,p):return ok(c.get('/api/'+p))
def post(c,p,b):return ok(c.post('/api/'+p,json=b))
def choose(c,route,b,choice):
    return post(c,route+'/'+b['id']+'/choose',{'choice':choice,'revision':b['revision']})
def complete(c,route,b):
    while b['status']=='active':
        opts=[x for x in b['event']['choices'] if x['available']]
        a=next((x for x in opts if x['id'].startswith('showcase_')),None) or next((x for x in opts if x['id'].startswith('specialist_')),None) or next(x for x in opts if x.get('safe'))
        b=choose(c,route,b,a['id'])
    return b
def wallet(c):return {k:get(c,'auth/me')[k] for k in ('points','training')}
def wait(fn,pred,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if pred(v):return v
        time.sleep(.5)
    raise AssertionError(str(v)[:4000])
with client('carnival-perf') as c:
    ok(c.patch('/api/settings',json={'comfy_mode':'mock'}))
    me=get(c,'auth/me');members=[]
    for i,cl in enumerate(('ringmaster','stage_technician','clown','stage_actor','illusionist','mask_weaver','clockwork_artisan')):
        ov={'rank':5,'archetype':cl,'faction_id':'humans' if i<6 else 'automata'}
        x=post(c,'characters',{'seed':11861+i,'overrides':ov});members.append(x['id'])
    cats=get(c,'carnival-performances');assert len(cats['regions'])==9 and len(cats['production']['slots'])==12 and len(cats['stages'])==9
    tours=get(c,'journeys');assert len(tours['regions'])==12 and len(tours['stages'])==9 and not tours['active']
    base={'region':'theatre','members':members[:4],'production':{'studio':'grand_circus_tent','slot':'paris','technical':[1]}}
    assert c.post('/api/carnival-performances',json={**base,'auto':True}).status_code==409
    prep=post(c,'carnival-performances/prepare',base);preset=post(c,'carnival-performances/presets/save',{'name':'Evening theatre',**base,'supplies':prep['recommended']})
    before=wallet(c);b=post(c,'carnival-performances',{**base,'supplies':prep['recommended']})
    assert b['production']['technical']==[1] and b['production']['slot']=='paris' and len(b['ratings']['scores'])==7
    assert c.post('/api/journeys',json={'region':'paris','members':members[:2]}).status_code==409
    old=b['revision'];b=choose(c,'carnival-performances',b,next(x['id'] for x in b['event']['choices'] if x.get('safe')))
    assert c.post('/api/carnival-performances/'+b['id']+'/choose',json={'choice':'safe_cast','revision':old}).status_code==409
    b=complete(c,'carnival-performances',b)
    for _ in range(4):
        if b['status']=='complete':break
        b=complete(c,'carnival-performances',post(c,'carnival-performances',base))
    assert b['status']=='complete' and b['stage']==9 and b['reward']['artifact']['id']
    after=wallet(c);assert after!=before and choose(c,'carnival-performances',b,'safe_cast')['reward']==b['reward'] and wallet(c)==after
    mus=get(c,'museum');assert mus['archive_mode']=='carnival';programme=next(x for x in mus['artifacts'] if x.get('programme'))
    pp=programme['programme'];assert pp['title']==b['production']['title'] and pp['city']=='paris' and len(pp['cast'])==4 and len(pp['attractions'])==3 and len(pp['ratings'])==7
    h=get(c,'characters/'+members[0])['state']['history'];assert {'carnival_performance','carnival_shared_stage'}<={v.get('event') for v in h if isinstance(v,dict)}
    # Separate actual journey path, same roster exclusion in reverse.
    tour=post(c,'journeys',{'region':'paris','members':members[4:6]})
    assert c.post('/api/carnival-performances',json={**base,'members':members[4:6],'production':{**base['production'],'technical':[1]}}).status_code==409
    tour=complete(c,'journeys',tour)
    for _ in range(4):
        if tour['status']=='complete':break
        tour=complete(c,'journeys',post(c,'journeys',{'region':'paris','members':members[4:6]}))
    assert tour['status']=='complete' and tour['reward']['artifact']['id']
    assert len(get(c,'carnival-performances')['history'])>=1 and len(get(c,'journeys')['history'])>=1
    # Disposable fixture issues one otherwise naturally rolled mask and common ordinary gear/materials.
    code="""import sys,json
from ud.db import Session,Account,Character,Entry,uid
from ud.content import module_scope,read
from ud.gear import _change_materials
from ud.gear_rules import roll_gear,compatible_gear
from ud.discovery_museum import discover,roll
db=Session();ctx=module_scope('carnival_of_shadows');ctx.__enter__()
a=db.get(Account,sys.argv[1]);ch=db.get(Character,sys.argv[2])
_change_materials(db,a,{'thread':30,'paint':30,'wood':30,'costume_materials':30})
seed=next(i for i in range(1000) if roll(i,5,'paris','venetian_mask')['mask']['curse'])
e=discover(db,a,origin='test-wearable-mask',region='paris',participants=[ch.id],quality=5,category='venetian_mask',seed=seed)
d=roll_gear(123,1,1,force_slot='mask',force_rarity=1,allow_set=False,wearers=[ch.state]);i=uid();d.update(id=i,source={'mode':'campaign','rank':1,'level':1});db.add(Entry(id=i,owner=a.id,kind='gear',name=d['name'],data=d))
legacy=next(x for x in read('equipment') if x['slot']=='mask' and x['rank']<=ch.rank and compatible_gear(x,ch.state,'mask'));db.add(Entry(owner=a.id,kind='item',name=legacy['name'],data={'item':legacy['id'],'count':1}))
db.commit();print(json.dumps({'artifact':e.id,'gear':i,'legacy':legacy['id']}));db.close();ctx.__exit__(None,None,None)
"""
    fixture=json.loads(subprocess.check_output(['.venv/bin/python','-c',code,me['id'],members[0]],text=True).splitlines()[-1])
    aid=fixture['artifact'];item=get(c,'museum/artifact/'+aid)
    for _ in range(4):
        if item['research']==100:break
        item=post(c,'museum/artifact/'+aid+'/action',{'action':'research','revision':item['revision'],'member':members[5]})
    assert item['research']==100 and item['mask']['curse_active']
    # Incorrect physical form fails, despite owning a valid museum asset.
    assert c.post('/api/museum/artifact/'+aid+'/action',json={'action':'bind','revision':item['revision'],'member':members[6]}).status_code==409
    post(c,'gear/equip',{'character':members[0],'item':fixture['gear'],'slot':'mask'})
    ordinary_preset=post(c,'equipment-presets',{'character':members[0],'name':'Ordinary mask preset'})
    assert c.post('/api/museum/artifact/'+aid+'/action',json={'action':'bind','revision':item['revision'],'member':members[0]}).status_code==409
    post(c,'gear/unequip',{'character':members[0],'item':fixture['gear'],'slot':'mask'})
    item=post(c,'museum/artifact/'+aid+'/action',{'action':'bind','revision':item['revision'],'member':members[0]});assert item['bound']==members[0]
    assert c.post('/api/gear/equip',json={'character':members[0],'item':fixture['gear'],'slot':'mask'}).status_code==409
    assert c.post('/api/inventory/equip',json={'character':members[0],'item':fixture['legacy'],'slot':'mask'}).status_code==409
    assert not get(c,'equipment-presets/'+ordinary_preset['id']+'/preview')['can_apply']
    auto=post(c,'gear/auto-equip',{'character':members[0]});assert not any(x['slot']=='mask' for x in auto['changes'])
    f=get(c,'characters/'+members[0]);assert f['artifact_effects']['mask_ability']==item['mask']['ability'] and item['mask']['ability'] not in f['state']['abilities']
    seq=[x.split(': ',1)[1] for x in item['puzzle']['clues']];item=post(c,'museum/artifact/'+aid+'/action',{'action':'solve','revision':item['revision'],'sequence':seq,'member':members[5]})
    assert item['mask']['curse_active'] is False
    # Covers and local model lore remain optional, generated in actual mock pipeline.
    programme=post(c,'museum/artifact/'+programme['id']+'/generate',{})
    programme=wait(lambda:get(c,'museum/artifact/'+programme['id']),lambda x:x['generation']['status'] in ('complete','failed'))
    assert programme['generation']['status']=='complete' and programme['description'] and programme['image'],programme
    im=Image.open(io.BytesIO(c.get('/api/media/'+programme['image']).raise_for_status().content));assert im.format=='JPEG'
    active=post(c,'carnival-performances',{**base,'members':members[1:4],'production':{**base['production'],'technical':[0]}});active=choose(c,'carnival-performances',active,next(x['id'] for x in active['event']['choices'] if x.get('safe')))
    payload=c.post('/api/portable/export',json={'kind':'profile'}).raise_for_status().content
    with client('carnival-restore') as other:
        assert other.get('/api/carnival-performances/'+active['id']).status_code==404
        assert other.get('/api/media/'+programme['image']).status_code==404
        ok(other.post('/api/portable/import',files={'file':('carnival.zip',payload,'application/zip')}))
        restored=get(other,'carnival-performances')['active'][0]
        assert restored['production']==active['production'] and restored['ratings']==active['ratings'] and restored['history']==active['history']
        assert set(restored['members']).isdisjoint(active['members'])
        copy=get(other,'museum')['artifacts'];p_copy=next(x for x in copy if x.get('programme'));mask=next(x for x in copy if x.get('mask') and x.get('bound'))
        assert p_copy['programme']==pp and p_copy['id']!=programme['id'] and p_copy['image']!=programme['image']
        assert mask['bound']!=members[0] and mask['mask']==item['mask']
        continued=choose(other,'carnival-performances',restored,next(x['id'] for x in restored['event']['choices'] if x.get('safe')));assert continued['stage']==2
    print('PASS HTTP distinct performance/tour paths, mutual reservations, 7 ratings and programme receipt, actual mask equip and incompatible/ordinary slot rejection, curse suppression, ordinary preset/auto-equip guard, ComfyUI mock JPEG/lore, profile isolation, portable show/tour/programme/mask association remap.')
