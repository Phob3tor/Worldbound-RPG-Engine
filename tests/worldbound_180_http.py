"""Real HTTP end-to-end checks for the animal-only module (actual server + mock)."""
import io,os,time
import httpx
from PIL import Image
URL=os.environ['UD_TEST_URL']
c=httpx.Client(base_url=URL+'/api/',timeout=150,trust_env=False)
def req(method,path,**kwargs):
    r=c.request(method,path,**kwargs);assert r.is_success,(path,r.status_code,r.text[:1800]);return r
def get(path,params=None):return req('GET',path,params=params).json()
def post(path,body):return req('POST',path,json=body).json()
def patch(path,body):return req('PATCH',path,json=body).json()
def register(username,mode='sandbox'):
    a=post('auth/register',{'username':username,'password':'worldbound-180-integration-only','module_id':'wild-dominion','game_mode':mode});c.headers['X-UD-Profile']=a['id'];return a
def logout():post('auth/logout',{});c.headers.pop('X-UD-Profile',None)
def finish(b):
    for _ in range(12):
        if b['status']=='complete':return b
        b=post('battles/'+b['id']+'/move',{'auto':True,'steps':1000})
    raise AssertionError(('Unfinished actual battle',b['mode'],b.get('round')))

a=register('wild-180-api');patch('settings',{'comfy_mode':'mock','bio_language':'en','sandbox_free':True})
cat=get('content');assert cat['name_mode']=='mononym' and cat['anatomy']['enabled']
assert len(cat['classes'])>=20 and len(cat['abilities'])>=400 and len(cat['species'])==16
assert len(cat['anatomy']['habitats'])>=12 and sum(len(x['missions']) for x in cat['campaign'])>=40
variants=[(f,v) for f,p in cat['species'].items() for v in p['subtypes']];assert len(variants)>=250
beagle=next((f,v) for f,v in variants if v['name'].casefold()=='beagle')
# Full identity and class constraints via real create endpoint, across all groups.
initial=get('compendium');assert initial['completion']['variants']['discovered']==0
members=[];names=set()
for i,(f,p) in enumerate(cat['species'].items()):
    variant=beagle[1] if f==beagle[0] else p['subtypes'][0]
    s=post('characters',{'seed':501+i,'overrides':{'rank':6,'faction_id':f,'subtype':variant['id']}})
    st=get('characters/'+s['id'])['state'];assert st['subtype']==variant['id'] and st['anatomy_id']==variant['anatomy_id'] and st['rank']==6
    assert st['identity']['first_name']==s['name'] and st['identity']['last_name']=='' and s['name'] not in names
    assert st['compendium_origin'].startswith('specimen:') and st['archetype'] in cat['compatibility_matrix'][f]['subtypes'][variant['id']]
    names.add(s['name']);s=patch('characters/'+s['id'],{'level':s['max_level']});members.append(s)
print('PASS all 16 animal groups, natural data, unique mononyms, rank independence',flush=True)
# Promotion through all six ranks, not merely manual rank edits.
r=post('characters',{'seed':556,'overrides':{'rank':1,'faction_id':beagle[0],'subtype':beagle[1]['id']}})
for i in range(1,6):
    r=patch('characters/'+r['id'],{'level':r['max_level']});r=post('characters/'+r['id']+'/promote',{'confirm':True});assert r['rank']==i+1
assert r['state']['original_rank']==1 and r['state']['subtype']==beagle[1]['id']
print('PASS rank 1 to 6 Beagle via five actual promotions',flush=True)
# Invalid anatomical choice must not turn a Beagle into a flying class.
for cl in ('aerial_hunter','constrictor'):
    response=c.post('characters',json={'seed':12,'overrides':{'rank':6,'faction_id':beagle[0],'subtype':beagle[1]['id'],'archetype':cl}})
    assert response.status_code in (400,409,422),(cl,response.text)
# Actual portrait+biography through Comfy mock; correct facts persist.
job=post('jobs',{'token':'custom','count':1,'seed':12345,'overrides':{'rank':6,'faction_id':beagle[0],'subtype':beagle[1]['id']}})['ids'][0]
for _ in range(480):
    j=next(x for x in get('jobs')['jobs'] if x['id']==job)
    if j['status'] in ('complete','failed'):break
    time.sleep(.25)
assert j['status']=='complete',j
result=j['result'];char=get('characters/'+result['character']);assert char['state']['subtype']==beagle[1]['id'];assert char['state']['identity']['last_name']==''
with Image.open(io.BytesIO(req('GET','media/'+result['portrait']).content)) as pic:assert pic.format=='JPEG'
prompt=result['metadata']['portrait']['parameters']['prompt'];assert 'beagle' in prompt.lower() and 'anatom' in prompt.lower(),prompt
print('PASS real mock workflow to JPEG, immutable animal facts',flush=True)
# Five high-level members from different groups for ordinary combat modes.
team=[x['id'] for x in members[:5]];mission=cat['campaign'][0]['missions'][0]['id'];boss=get('bosses')['bosses'][0]['id'];raid=get('raids')['raids'][0]['id']
for mode,params in [('arena',{'size':2,'rank':1,'level':1}),('campaign',{'mission':mission}),('boss',{'boss_id':boss,'boss_tier':'street'}),('raid',{'raid_id':raid}),('tower',{'tower_floor':1}),('survival',{'size':2,'rank':1,'level':1,'waves':2}),('training',{'size':2,'rank':1,'level':1})]:
    b=finish(post('battles',{'mode':mode,'members':team,'control':'auto',**params}));assert b['winner'] in ('A','B',None)
    print('PASS mode',mode,b['winner'],b.get('round'),flush=True)
for endpoint in ('contracts','expeditions','market','challenges','crafting','gear','farming','enemy-portraits','mission-backgrounds','tower'):
    assert get(endpoint) is not None,endpoint
farm=post('farming',{'mission':mission,'members':team,'count':1})
for _ in range(240):
    farm=get('farming/'+farm['id'])
    if farm['status'] not in ('queued','running'):break
    time.sleep(.25)
assert farm['status']=='complete',farm
print('PASS persistent auto-farming, game catalogues',flush=True)
comp=get('compendium');assert comp['completion']['groups']['discovered']==16 and comp['completion']['variants']['discovered']>=16
# Existing reward claim system, immutable profile separation; keep historical discoveries.
mid=next(m for m in comp['milestones'] if m['id']=='compendium_first_tracks')['id'];post('contracts/achievements/'+mid+'/claim',{})
assert c.post('contracts/achievements/'+mid+'/claim',json={}).status_code==409
p=post('characters/'+r['id']+'/remove',{'confirm':True});post('characters/'+r['id']+'/purge',{'confirm':True});after=get('compendium');assert after['completion']==comp['completion']
raw=req('POST','portable/export',json={'kind':'profile'}).content;assert raw[:2]==b'PK'
logout();other=register('wild-isolated');assert get('compendium')['completion']['taxa']['discovered']==0
assert c.get('characters/'+char['id']).status_code==404
report=req('POST','portable/import',files={'file':('wild-profile.zip',raw,'application/zip')}).json();assert report['characters']>=16
assert get('compendium')['completion']==after['completion'];assert c.post('portable/import',files={'file':('wild-profile.zip',raw,'application/zip')}).status_code in (400,409,422)
logout();new=register('wild-progression','progression');assert new['recruit_tokens']['standard']==10 and get('characters')['total']==0
assert get('compendium')['completion']['groups']['discovered']==0
print('PASS compendium rewards, deletion persistence, profile isolation, export/import, Progression onboarding',flush=True)
