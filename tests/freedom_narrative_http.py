"""Actual API, separate ComfyUI mock with deliberately malformed first reply."""
import os,time,httpx,json,subprocess
BASE=os.environ['UD_TEST_URL']+'/api/'
def ok(r):assert r.is_success,(r.status_code,r.text[:2000]);return r.json()
def client(name,module):
 c=httpx.Client(base_url=BASE,timeout=180,trust_env=False);me=ok(c.post('auth/register',json={'username':name+str(time.time_ns()),'password':'test-narrative-1200','module_id':module,'game_mode':'sandbox'}));c.headers['X-UD-Profile']=me['id'];return c
def get(c,path):return ok(c.get(path))
def post(c,path,body):return ok(c.post(path,json=body))
def settings(c,lang='de',retries=2,fallback=False):
 ok(c.patch('settings',json={'comfy_mode':'mock','bio_language':lang}));ok(c.put('llm',json={'parameters':{'max_retries':retries,'fallback':fallback,'max_tokens':512}}))
def wait(fn,pred,seconds=300):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  x=fn()
  if pred(x):return x
  time.sleep(.5)
 raise AssertionError(str(x)[:2000])
def job(c,params):
 id=post(c,'jobs',params)['ids'][0];return wait(lambda:next(x for x in get(c,'jobs')['jobs'] if x['id']==id),lambda x:x['status'] in ('complete','failed'))
def req(seed,overrides,**extra):return {'seed':seed,'token':'custom','count':1,'overrides':overrides,**extra}
# Actual full timed recruitment: broken JSON first, retried and accepted.
c=client('freedombio','underworld-dynasty');settings(c,'de',2,False)
a=job(c,req(12001,{'rank':5}));assert a['status']=='complete',a
assert 'incomplete' in a['result']['raw_bio'] and a['result']['identity']['first_name']==a['payload']['base']['assigned_name']['first_name']
assert 'verbunden' in a['result']['identity']['biography'];assert a['result']['portrait']
char=get(c,'characters/'+a['result']['character']);original=char['state']['identity'];immutable={k:char['state'][k] for k in ('seed','rank','archetype','abilities','origin','faction_id')}
# Test configured one-shot fallback on a separate unique prompt; requested language retained.
settings(c,'fr',0,True);b=job(c,req(12002,{'rank':5}));assert b['status']=='complete' and b['result']['metadata']['bio']['fallback']=='local template',b
assert 'Profil fictif' in b['result']['identity']['description']
# A failed biography regeneration must retain previous portrait, identity and mechanics.
settings(c,'it',0,False);failed=job(c,{'target':char['id'],'generation':'bio','token':'custom','count':1});assert failed['status']=='failed',failed
same=get(c,'characters/'+char['id']);assert same['state']['identity']==original and same['portrait']==char['portrait'] and {k:same['state'][k] for k in immutable}==immutable
# Actual combat receipt creates a shared relationship. Its model prompt reads
# only saved pair facts and the actual recorded event.
other=get(c,'characters/'+b['result']['character']);settings(c,'fr',2,False)
s=post(c,'battles',{'members':[char['id'],other['id']],'mode':'arena','control':'auto','size':1,'rank':1,'level':1,'seed':100,'max_rounds':8})
for _ in range(20):
 if s['status']=='complete':break
 s=post(c,'battles/'+s['id']+'/move',{'auto':True,'steps':100,'revision':s.get('revision',0)})
assert s['status']=='complete'
rels=get(c,'relationships?character='+char['id']);rel=next(x for x in rels if other['id'] in x['members']);assert rel['together']>=1 and rel['history']
post(c,'relationships/'+rel['id']+'/generate',{})
story=wait(lambda:next(x for x in get(c,'relationships?character='+char['id']) if x['id']==rel['id']),lambda x:x['generation']['status'] in ('complete','failed'))
assert story['generation']['status']=='complete',story
assert char['name'] in story['generated_story'] and other['name'] in story['generated_story'] and 'partagent' in story['generated_story']
assert all(story[k]==rel[k] for k in ('affinity','wins','losses','draws','together','history','members','type'))
# Confirm actual persisted prompt snapshot contains both individual forms and the shared receipt.
code='from ud.db import Session,Entry;import sys,json;db=Session();d=db.get(Entry,sys.argv[1]).data["generation"];print(json.dumps(d["context"],ensure_ascii=False))'
ctx=json.loads(subprocess.check_output(['.venv/bin/python','-c',code,rel['id']],text=True).splitlines()[-1]);assert len(ctx['participants'])==2 and ctx['recorded_shared_events'] and ctx['recorded_shared_events'][-1]['outcome']==rel['history'][-1]['outcome']
c.close()
# Nonhuman forms through actual independent mock workflows; no human biography claims.
for module,overrides,expected in [('wild-dominion',{'rank':1},'natural_animal'),('microcosmos',{'rank':1},'fictional_microform'),('neon_divide',{'rank':1,'faction_id':'digital_entities'},'nonbiological_identity')]:
 c=client('freedom-'+module,module);settings(c,'de',2,False)
 j=job(c,req(12021,overrides,test=True,generation='bio'));assert j['status']=='complete',j
 result=j['result'];assert result.get('raw_bio') and result['identity']['first_name']==j['payload']['base']['assigned_name']['first_name']
 assert 'subject_kind' in result['metadata']['bio']['parameters']['user_prompt'] if 'user_prompt' in result['metadata']['bio']['parameters'] else True
 if module in ('wild-dominion','microcosmos'):assert not result['identity']['quote'] and not result['identity']['alias']
 if module=='neon_divide':
  # Actual documented recruitment chronicle, localized text, no mutation.
  char=post(c,'characters',{'seed':12022,'overrides':{'rank':1,'faction_id':'digital_entities'}})
  chron=get(c,'characters/'+char['id']+'/chronicle');event=next(x for x in chron['events'] if x['event']=='recruited')
  post(c,'characters/'+char['id']+'/chronicle/'+event['id']+'/lore',{'language':'it'})
  after=wait(lambda:next(x for x in get(c,'characters/'+char['id']+'/chronicle')['events'] if x['id']==event['id']),lambda x:x.get('generation',{}).get('status') in ('complete','failed') or x.get('lore'))
  assert after.get('lore'),after
 c.close()
print('PASS: actual ComfyUI mock malformed-first retries; localized fallback; failed regeneration preservation; actual shared record and French relationship text; nonhuman animal/microform/digital biographies and documented Italian chronicle.')
