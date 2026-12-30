#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASELINE="$(mktemp -d)"
export UD_DATA="$(mktemp -d)"
export UD_MOCK_URL=http://127.0.0.1:18211
git archive worldbound-v1.1.0 | tar -x -C "$BASELINE"
start() {
  PYTHONPATH="$1/backend" "$ROOT/.venv/bin/python" -m uvicorn ud.main:app --host 127.0.0.1 --port 18210 >"$UD_DATA/upgrade.log" 2>&1 & G=$!
  for i in {1..100};do if curl -sf http://127.0.0.1:18210/api/health >/dev/null;then return;fi;sleep .25;done
  cat "$UD_DATA/upgrade.log";exit 1
}
trap 'kill "${G:-0}" 2>/dev/null || true' EXIT
start "$BASELINE"
.venv/bin/python - <<'PY'
import os,json,httpx
from pathlib import Path
store={}
with httpx.Client(base_url='http://127.0.0.1:18210/api',trust_env=False,timeout=30) as c:
 def f(path,method='GET',body=None):return c.request(method,path,json=body).raise_for_status().json()
 for module,cla,fac in [('underworld-dynasty','enforcer',None),('modern-horror','exorcist','undead'),('arena-of-empires','gladiator',None)]:
  c.headers.pop('X-UD-Profile',None)
  # Arena example class obtained from its content; old profile remains independent.
  a=f('/auth/register','POST',{'username':'upgrade120-'+module,'password':'upgrade-120-password','module_id':module,'game_mode':'sandbox'})
  c.headers['X-UD-Profile']=a['id']
  catalog=f('/content')
  if cla not in {x['id'] for x in catalog['classes']}:cla=catalog['classes'][0]['id']
  if module=='modern-horror':
   spec=catalog['species'];fac=next(k for k,v in spec.items() if 'exorcist' in v['allowed_classes'] and k=='undead')
  opts={'rank':6,'archetype':cla}
  if fac:opts['faction_id']=fac
  char=f('/characters','POST',{'seed':0,'overrides':opts})
  cid=char['id'];f('/characters/'+cid,'PATCH',{'level':40})
  b=f('/battles','POST',{'mode':'arena','members':[cid],'size':1,'rank':1,'level':1,'seed':100,'control':'auto'})
  raw=c.post('/portable/export',json={'kind':'profile'}).raise_for_status().content
  Path(os.environ['UD_DATA'],module+'.zip').write_bytes(raw)
  store[module]={'profile':a['id'],'character':f('/characters/'+cid),'battle':b['id']}
  f('/auth/logout','POST')
 Path(os.environ['UD_DATA'],'before.json').write_text(json.dumps(store))
PY
kill "$G";wait "$G" || true
start "$ROOT"
.venv/bin/python - <<'PY'
import json,os,httpx,sqlite3
from pathlib import Path
p=Path(os.environ['UD_DATA']);store=json.loads((p/'before.json').read_text())
with httpx.Client(base_url='http://127.0.0.1:18210/api',trust_env=False,timeout=30) as c:
 def f(path,method='GET',body=None):return c.request(method,path,json=body).raise_for_status().json()
 for module,old in store.items():
  c.headers.pop('X-UD-Profile',None)
  a=f('/auth/login','POST',{'username':'upgrade120-'+module,'password':'upgrade-120-password'})
  assert a['id']==old['profile'] and a['module_id']==module
  c.headers['X-UD-Profile']=a['id']
  char=f('/characters/'+old['character']['id'])
  assert char['state']==old['character']['state']
  assert char['stats']==old['character']['stats']
  if module=='modern-horror':
   assert char['legacy_class'] is True
   fail=c.post('/characters',json={'seed':12,'overrides':{'rank':1,'archetype':'exorcist','faction_id':'undead'}})
   assert fail.status_code==422,fail.text
  b=f('/battles/'+old['battle'])
  assert b['status']=='active'
  b=f('/battles/'+old['battle']+'/move','POST',{'auto':True,'steps':1000})
  assert b['status']=='complete'
  f('/auth/logout','POST')
  a=f('/auth/register','POST',{'username':'restored120-'+module,'password':'upgrade-120-password','module_id':module,'game_mode':'sandbox'})
  c.headers['X-UD-Profile']=a['id']
  r=c.post('/portable/import',files={'file':('profile.zip',(p/(module+'.zip')).read_bytes(),'application/zip')})
  assert r.is_success,r.text
  assert r.json()['characters']==1
  imported=f('/characters')['characters'][0]
  assert imported['archetype']==old['character']['archetype']
  f('/auth/logout','POST')
  print('PASS 1.1 → 1.2 direct SQLite and portable migration:',module)
 backups=list((p/'backups').glob('before-worldbound-*.sqlite3'));assert backups
 with sqlite3.connect(backups[-1]) as db:assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
 print('PASS pre-migration SQLite integrity and legacy restricted character preserved.')
PY
