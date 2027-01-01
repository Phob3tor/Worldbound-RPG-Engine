#!/bin/bash
# Requires the previous release tag in the source checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASELINE="$(mktemp -d)"
export UD_DATA="$(mktemp -d)"
export UD_UPGRADE_FROM="${UD_UPGRADE_FROM:-v1.7.2}"
BASE_URL=http://127.0.0.1:18197
export UD_MOCK_URL=http://127.0.0.1:18198
"$ROOT/.venv/bin/python" -m uvicorn ud.mock:app --app-dir "$ROOT/backend" --host 127.0.0.1 --port 18198 >"$UD_DATA/mock.log" 2>&1 & M=$!
git archive "${UD_UPGRADE_FROM:-v1.7.2}" | tar -x -C "$BASELINE"
start() {
  PYTHONPATH="$1/backend" "$ROOT/.venv/bin/python" -m uvicorn ud.main:app --host 127.0.0.1 --port 18197 >"$UD_DATA/upgrade.log" 2>&1 & G=$!
  for i in {1..60};do if curl -sf "$BASE_URL/api/health" >/dev/null;then return;fi;sleep .25;done
  cat "$UD_DATA/upgrade.log";exit 1
}
trap 'kill "${G:-0}" "$M" 2>/dev/null || true' EXIT
start "$BASELINE"
.venv/bin/python - <<'PY'
import os,json,httpx
from pathlib import Path
with httpx.Client(base_url='http://127.0.0.1:18197',trust_env=False,timeout=20) as c:
 def f(path,method='GET',body=None):return c.request(method,'/api'+path,json=body).raise_for_status().json()
 a=f('/auth/register','POST',{'username':'upgrade-fixture','password':'upgrade-password'})
 c.headers['X-UD-Profile']=a['id']
 f('/settings','PATCH',{'comfy_mode':'mock','llm_model':'custom-settings.gguf'})
 f('/examples','POST')
 roster=f('/characters?sort=power&limit=5')['characters']
 b=f('/battles','POST',{'mode':'arena','members':[x['id'] for x in roster],'size':1,'rank':1,'level':1,'seed':100,'control':'auto'})
 sandbox={'profile':a['id'],'members':[x['id'] for x in roster],'battle':b['id'],'settings':f('/auth/me')['settings'],'roster':f('/characters?limit=100')['characters']}
 # JPEG media genuinely created by the previous release, not a fabricated file.
 mids=[r['portrait'] for r in sandbox['roster'] if r['portrait']]
 assert mids and all((Path(os.environ['UD_DATA'],'media',a['id'],m+'.jpg')).is_file() for m in mids)
 legacy_zip=c.post('/api/portable/export',json={'kind':'profile'}).raise_for_status().content
 Path(os.environ['UD_DATA'],'legacy-profile.zip').write_bytes(legacy_zip)
 f('/auth/logout','POST')
 p=f('/auth/register','POST',{'username':'upgrade-progression','password':'upgrade-password','game_mode':'progression'})
 c.headers['X-UD-Profile']=p['id']
 f('/settings','PATCH',{'comfy_mode':'mock'})
 f('/jobs','POST',{'token':'standard','count':1})
 import time
 for _ in range(120):
  if f('/jobs')['counts'].get('complete')==1:break
  time.sleep(.25)
 else:raise AssertionError('Previous release mock recruit did not complete')
 prog={'profile':p['id'],'wallet':f('/auth/me')['recruit_tokens'],'roster':f('/characters?limit=100')['characters']}
 assert prog['wallet']['standard']==9 and len(prog['roster'])==1
 login=f('/contracts')['login'];f('/contracts/login/claim','POST',{'day':login['key']});prog['wallet']=f('/auth/me')['recruit_tokens'];prog['pity']=f('/pity')
 if os.environ['UD_UPGRADE_FROM'].startswith('worldbound-'):
  f('/auth/logout','POST')
  h=f('/auth/register','POST',{'username':'upgrade-horror','password':'upgrade-password','module_id':'modern-horror','game_mode':'sandbox'})
  c.headers['X-UD-Profile']=h['id']
  char=f('/characters','POST',{'seed':143,'overrides':{'rank':6,'archetype':'channeler'}})
  cid=char['id'];f('/characters/'+cid,'PATCH',{'level':120})
  tpath='/characters/'+cid+'/talents';tree=f(tpath)
  node=next(n for branch in tree['branches'] for n in branch['nodes'] if n['can_allocate'])
  f(tpath+'/allocate','POST',{'id':node['id']})
  b=f('/battles','POST',{'members':[cid],'mode':'arena','rank':1,'level':1,'size':1,'seed':202,'control':'auto'})
  win=f('/battles/'+b['id']+'/move','POST',{'auto':True,'steps':1000})
  assert win['winner']=='A'
  items=f('/gear')['items']
  for item in items:
   if c.post('/api/gear/equip',json={'character':cid,'item':item['id']}).is_success:break
  else:raise AssertionError('No valid gear equip')
  sandbox['horror']={'profile':h['id'],'character':f('/characters/'+cid),'talents':f(tpath),'gear':f('/gear'),'id':cid}
 Path(os.environ['UD_DATA'],'upgrade-fixture.json').write_text(json.dumps({**sandbox,'progression':prog,'media':mids}))
PY
kill "$G";wait "$G" || true
start "$ROOT"
.venv/bin/python - <<'PY'
import os,json,httpx
from pathlib import Path
old=json.loads(Path(os.environ['UD_DATA'],'upgrade-fixture.json').read_text())
with httpx.Client(base_url='http://127.0.0.1:18197',trust_env=False,timeout=20) as c:
 def f(path,method='GET',body=None):return c.request(method,'/api'+path,json=body).raise_for_status().json()
 a=f('/auth/login','POST',{'username':'upgrade-fixture','password':'upgrade-password'})
 assert a["id"]==old["profile"] and a["module_id"]=="underworld-dynasty"
 assert a["game_mode"]=="sandbox" and sum(a["recruit_tokens"].values())==0
 c.headers['X-UD-Profile']=a['id']
 assert f('/auth/me')['settings']==old['settings']
 roster=f('/characters?limit=100')['characters']
 assert len(roster)==len(old['roster'])
 assert all({k:x[k] for k in oldc}==oldc for x,oldc in zip(roster,old['roster']))
 assert all(x['mastery']['tier']==0 for x in roster)
 assert len([m for ch in f('/campaign')['chapters'] for m in ch['missions']])==23
 assert f('/farming')['marks']['unlimited']
 assert f('/gear')['total']==0
 assert len(f('/bosses')['bosses'])==4
 assert len(f('/raids')['raids'])>=3
 old_b=f('/battles/'+old['battle'])
 assert old_b['status']=='active' and 'synergies' in old_b and old_b.get('tactics_version')==1
 b=f('/battles/'+old['battle']+'/move','POST',{'auto':True,'steps':1000})
 assert b['status']=='complete' and b['winner']=='A'
 assert len(b['rewards']['loot'])==1 and f('/gear')['total']==1
 new_b=f('/battles','POST',{'mode':'arena','members':old['members'],'size':1,'rank':1,'level':1,'seed':102,'control':'auto'})
 assert 'synergies' in new_b and new_b.get('tactics_version')==1
 assert 'combat_report' in b
 assert f('/collection/loot')['total']>=1
 import time
 for _ in range(80):
  if all((Path(os.environ['UD_DATA'],'media',a['id'],m+'.jpg')).is_file() for m in old['media']):break
  time.sleep(.1)
 for m in old['media']:
  assert c.get('/api/media/'+m).headers['Content-Type']=='image/jpeg'
  assert Path(os.environ['UD_DATA'],'media',a['id'],m+'.jpg').is_file()
  assert not Path(os.environ['UD_DATA'],'media',a['id'],m+'.webp').exists()
 f('/auth/logout','POST')
 p=f('/auth/login','POST',{'username':'upgrade-progression','password':'upgrade-password'})
 c.headers['X-UD-Profile']=p['id']
 assert p['module_id']=='underworld-dynasty' and p['id']==old['progression']['profile'] and p['game_mode']=='progression' and p['recruit_tokens']==old['progression']['wallet']
 r=f('/characters?limit=100')['characters'];assert [{k:x[k] for k in oldc} for x,oldc in zip(r,old['progression']['roster'])]==old['progression']['roster']
 assert f('/pity')==old['progression']['pity']
 assert not f('/contracts')['login']['claimable']
 marks=f('/farming')['marks'];assert marks['balance']==5 and marks['claimable'] and not marks['unlimited']
 assert f('/notifications')['items']==[]
 assert not f('/challenges')['groups'][0]['challenges'][0]['cleared']
 # GET never creates a journal or touches the paid wallet.
 assert f('/auth/me')['recruit_tokens']==old['progression']['wallet']
 assert list(Path(os.environ['UD_DATA'],'backups').glob('before-worldbound-*.sqlite3'))
 f('/auth/logout','POST')
 migrated=f('/auth/register','POST',{'username':'upgrade-portable','password':'upgrade-password','module_id':'underworld-dynasty','game_mode':'sandbox'})
 c.headers['X-UD-Profile']=migrated['id']
 legacy_zip=Path(os.environ['UD_DATA'],'legacy-profile.zip').read_bytes()
 out=c.post('/api/portable/import',files={'file':('legacy-profile.zip',legacy_zip,'application/zip')}).raise_for_status().json()
 assert out['characters']==len(old['roster'])
 assert len(f('/characters?limit=100')['characters'])==len(old['roster'])
 for char in f('/characters?limit=100')['characters']:
  assert char['portrait'] and c.get('/api/media/'+char['portrait']).headers['Content-Type']=='image/jpeg'
 f('/auth/logout','POST')
 wrong=f('/auth/register','POST',{'username':'upgrade-other-world','password':'upgrade-password','module_id':'modern-horror','game_mode':'sandbox'})
 c.headers['X-UD-Profile']=wrong['id']
 assert c.post('/api/portable/import',files={'file':('legacy-profile.zip',legacy_zip,'application/zip')}).status_code==422
 if 'horror' in old:
  h=old['horror'];f('/auth/logout','POST')
  profile=f('/auth/login','POST',{'username':'upgrade-horror','password':'upgrade-password'})
  assert profile['module_id']=='modern-horror' and profile['id']==h['profile']
  c.headers['X-UD-Profile']=profile['id']
  after=f('/characters/'+h['id'])
  assert after['stats']==h['character']['stats'] and after['state']==h['character']['state']
  assert f('/characters/'+h['id']+'/talents')['allocations']==h['talents']['allocations']
  gear=f('/gear');assert gear['total']==h['gear']['total']
  assert [(x['id'],x['equipped_to']) for x in gear['items']]==[(x['id'],x['equipped_to']) for x in h['gear']['items']]
  print('PASS Modern Horror actual 1.0 account, invested talents and equipped gear preserved')
 print('PASS actual baseline '+os.environ['UD_UPGRADE_FROM']+' portable profile ZIP import preserves Sandbox roster and JPEGs; cross-world import refused')
 print('PASS actual baseline '+os.environ['UD_UPGRADE_FROM']+' SQLite upgrade preserves Sandbox and Progression profiles/passwords, roster, paid token wallet, model settings, active battle, unchanged JPEG media identifiers and v1.7 economy, tactics, legacy reports, collections and campaign')
PY
