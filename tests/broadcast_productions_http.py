"""Owner-scoped real HTTP production, programme plan, archival restoration and
portable restore, with ComfyUI mock-generated media/lore."""
import io, time, os, httpx
from contextlib import contextmanager
from PIL import Image
BASE=os.environ.get('UD_TEST_URL','http://127.0.0.1:18137')
WORLD='last_broadcast'
def ok(r):assert r.is_success,(r.status_code,r.text[:2000]);return r.json()
@contextmanager
def client(name):
    with httpx.Client(base_url=BASE,timeout=180,trust_env=False) as c:
        p=ok(c.post('/api/auth/register',json={'username':name+str(time.time_ns()),'password':'test-production-password','game_mode':'sandbox','module_id':WORLD}));c.headers['X-UD-Profile']=p['id'];yield c
def choose(c,b,choice):
    return ok(c.post('/api/journeys/'+b['id']+'/choose',json={'choice':choice,'revision':b['revision']}))
def complete(c,b):
    # Maximize well-supported outcomes, relying on actual authored probabilities.
    while b['status']=='active':
        opts=[x for x in b['event']['choices'] if x['available']]
        a=next((x for x in opts if x['id'].startswith('showcase_')),None) or next((x for x in opts if x['id'].startswith('specialist_')),None) or next(x for x in opts if x.get('safe'))
        b=choose(c,b,a['id'])
    return b
def get(c,p):return ok(c.get('/api/'+p))
def post(c,p,b):return ok(c.post('/api/'+p,json=b))
def wallet(c):return {k:get(c,'auth/me')[k] for k in ('points','training')}
def wait(fn,pred,seconds=180):
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        v=fn()
        if pred(v):return v
        time.sleep(.5)
    raise AssertionError(str(v)[:4000])
with client('broadcast-productions') as c:
    ok(c.patch('/api/settings',json={'comfy_mode':'mock'}))
    me=get(c,'auth/me');members=[]
    for i,cl in enumerate(('news_anchor','broadcast_technician','weather_presenter','field_reporter','investigative_journalist','cartoon_inventor')):
        x=post(c,'characters',{'seed':11760+i,'overrides':{'rank':5,'archetype':cl}});members.append(x['id'])
    cats=get(c,'journeys');assert len(cats['regions'])==12 and len(cats['stages'])==9 and len(cats['production']['slots'])==8
    studio=next(i for i in cats['production']['genres'][0]['studios'] if cats['production']['studio_levels'][i]>0)
    base={'region':'channel_one','members':members[:4],'production':{'studio':studio,'slot':'morning','technical':[1]}}
    assert c.post('/api/journeys',json={**base,'auto':True}).status_code==409
    assert c.post('/api/journeys/prepare',json={**base,'production':{**base['production'],'technical':[0,1,2,3]}}).status_code==422
    prep=post(c,'journeys/prepare',base);preset=post(c,'journeys/presets/save',{'name':'News pilot',**base,'supplies':prep['recommended']})
    before=wallet(c);b=post(c,'journeys',{**base,'supplies':prep['recommended']})
    assert b['production']['technical']==[1] and b['production']['slot']=='morning' and set(b['ratings']['scores'])=={'audience_appeal','technical_quality','genre_authenticity','entertainment_value','originality','signal_stability'}
    assert c.post('/api/journeys',json=base).status_code==409
    assert set(members[:4])<=set(get(c,'expeditions/busy')['members'])
    old=b['revision'];b=choose(c,b,next(x['id'] for x in b['event']['choices'] if x.get('safe')))
    assert c.post('/api/journeys/'+b['id']+'/choose',json={'choice':'safe_casting','revision':old}).status_code==409
    b=complete(c,b)
    for i in range(4):
        if b['status']=='complete':break
        b=complete(c,post(c,'journeys',base))
    assert b['status']=='complete' and b['stage']==9 and b['reward']['artifact']['id']
    after=wallet(c);assert after!=before
    assert choose(c,b,'safe_casting')['reward']==b['reward'] and wallet(c)==after
    mus=get(c,'museum');assert mus['archive_mode']=='broadcast' and len(mus['conditions'])==6 and len(mus['artifacts'])==1
    item=mus['artifacts'][0];assert item['production_year'] in range(1975,1990) and item['genre']=='News desk' and item['source_programme']==b['production']['title']
    h=get(c,'characters/'+members[0])['state']['history'];assert {'broadcast_production','broadcast_shared_airing','broadcast_archive_recovery'}<={v.get('event') for v in h if isinstance(v,dict)}
    # Grant only disposable test-wallet research materials, via local fixture.
    import subprocess
    subprocess.run(['.venv/bin/python','-c',"import sys;from ud.content import module_scope;from ud.db import Session,Account;from ud.gear import _change_materials;db=Session();ctx=module_scope('last_broadcast');ctx.__enter__();_change_materials(db,db.get(Account,sys.argv[1]),{'tape_reels':30,'archive_tokens':30,'film_stock':30});db.commit();db.close();ctx.__exit__(None,None,None)",me['id']],check=True)
    for _ in range(4):
        if item['research']==100:break
        item=post(c,'museum/artifact/'+item['id']+'/action',{'action':'research','revision':item['revision'],'member':members[1]})
    for _ in range(5):
        if item['condition']==5:break
        item=post(c,'museum/artifact/'+item['id']+'/action',{'action':'restore','revision':item['revision'],'member':members[1]})
    assert item['research']==100 and item['condition']==5 and item['name']!='Unidentified recording'
    item=post(c,'museum/artifact/'+item['id']+'/generate',{})
    item=wait(lambda:get(c,'museum/artifact/'+item['id']),lambda x:x['generation']['status'] in ('complete','failed'))
    assert item['generation']['status']=='complete' and item['description'] and item['image'],item
    im=Image.open(io.BytesIO(c.get('/api/media/'+item['image']).raise_for_status().content));assert im.format=='JPEG'
    active=post(c,'journeys',{**base,'members':members[4:],'production':{**base['production'],'technical':[1]}});active=choose(c,active,next(x['id'] for x in active['event']['choices'] if x.get('safe')))
    payload=c.post('/api/portable/export',json={'kind':'profile'}).raise_for_status().content
    with client('broadcast-isolated') as other:
        assert other.get('/api/journeys/'+active['id']).status_code==404
        assert other.get('/api/media/'+item['image']).status_code==404
        ok(other.post('/api/portable/import',files={'file':('broadcast.zip',payload,'application/zip')}))
        rows=get(other,'journeys');restored=rows['active'][0]
        assert restored['production']==active['production'] and restored['ratings']==active['ratings'] and restored['history']==active['history']
        assert set(restored['members']).isdisjoint(active['members']) and rows['presets'][0]['production']==preset['production']
        assert set(rows['presets'][0]['members']).isdisjoint(preset['members'])
        copy=get(other,'museum')['artifacts'][0];assert copy['id']!=item['id'] and copy['condition']==5 and copy['research']==100 and copy['production_year']==item['production_year']
        continued=choose(other,restored,next(x['id'] for x in restored['event']['choices'] if x.get('safe')));assert continued['stage']==2
    print('PASS HTTP production schedule, 9 stages, one-time receipt, busy members, restoration + actual JPEG/LLM mock, private media, portable active and complete/preset/recording remap.')
