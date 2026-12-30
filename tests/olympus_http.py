"""Actual Worldbound HTTP test of the new module using the local generation mock."""
import os,time,httpx,io
from PIL import Image
base=os.environ['UD_TEST_URL']
c=httpx.Client(base_url=base,timeout=90,trust_env=False)
def get(n):return c.get('/api/'+n).raise_for_status().json()
def post(n,data):return c.post('/api/'+n,json=data).raise_for_status().json()
me=post('auth/register',{'username':'olympus-smoke','password':'test-password-123','module_id':'legends-of-olympus','game_mode':'sandbox'});c.headers['X-UD-Profile']=me['id']
c.patch('/api/settings',json={'comfy_mode':'mock','bio_language':'en'}).raise_for_status()
content=get('content'); assert len(content['classes'])==18 and len(content['abilities'])>=338 and len(content['patrons']['patrons'])==16
assert len(get('campaign'))>0
jobs=post('jobs',{'seed':42,'token':'custom','count':1,'overrides':{'faction_id':'cyclopes','archetype':'divine_smith','gender':'male','rank':4}})['ids']
for _ in range(120):
 j=next(a for a in get('jobs')['jobs'] if a['id']==jobs[0])
 if j['status'] in ['failed','complete']:break
 time.sleep(.5)
assert j['status']=='complete',j
r=j['result'];st=get('characters/'+r['character'])['state'];assert st['patron_id'] and st['favor']==0
portrait=r['portrait']; img=c.get('/api/media/'+portrait).raise_for_status().content
with Image.open(io.BytesIO(img)) as im:assert im.format=='JPEG' and im.size==(256,256)
prompt=r['metadata']['portrait']['parameters']['prompt'];assert 'Cyclops' in prompt or 'one central eye' in prompt
chars=[post('characters',{'seed':i,'overrides':{'archetype':cl,'faction_id':pid,'rank':6}})['id'] for i,cl,pid in [(101,'hoplite','mortals'),(102,'priest','mortals'),(103,'tidecaller','tritons'),(104,'hunter','centaurs'),(105,'stormcaller','olympian_descendants')]]
for mode,params in [('arena',{'rank':1,'level':1,'size':2}),('campaign',{'mission':'votive_dispute'}),('boss',{'boss_id':'dungeon_python','boss_tier':'street'}),('raid',{'raid_id':'gorgon_garden'}),('tower',{'tower_floor':1}),('survival',{'rank':1,'level':1,'size':2,'waves':2})]:
 try:
  battle=post('battles',{'members':chars,'control':'auto','mode':mode,**({'seed':827} if mode not in ('tower',) else {}),**params})
 except Exception as e:
  print('mode',mode,e,e.response.text,get('content')['default_scene']);raise
 for _ in range(8):
  battle=post('battles/'+battle['id']+'/move',{'auto':True,'steps':1000})
  if battle['status']=='complete':break
 assert battle['status']=='complete',(mode,battle['status'])
 print(mode,battle['winner'],battle['round'],flush=True)
print('Olympus HTTP generation and battle smoke passed')
