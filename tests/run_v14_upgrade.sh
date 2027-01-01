#!/bin/bash
# Requires the previous release tag in the source checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASELINE="$(mktemp -d)"
export UD_DATA="$(mktemp -d)"
export UD_UPGRADE_FROM="${UD_UPGRADE_FROM:-v1.3.0}"
BASE_URL=http://127.0.0.1:18079
git archive "${UD_UPGRADE_FROM:-v1.3.0}" | tar -x -C "$BASELINE"
start() {
  PYTHONPATH="$1/backend" "$ROOT/.venv/bin/python" -m uvicorn ud.main:app --host 127.0.0.1 --port 18079 >"$UD_DATA/upgrade.log" 2>&1 & G=$!
  for i in {1..60};do if curl -sf "$BASE_URL/api/health" >/dev/null;then return;fi;sleep .25;done
  cat "$UD_DATA/upgrade.log";exit 1
}
trap 'kill "${G:-0}" 2>/dev/null || true' EXIT
start "$BASELINE"
.venv/bin/python - <<'PY'
import os,json,httpx
from pathlib import Path
with httpx.Client(base_url='http://127.0.0.1:18079',trust_env=False,timeout=20) as c:
 def f(path,method='GET',body=None):return c.request(method,'/api'+path,json=body).raise_for_status().json()
 a=f('/auth/register','POST',{'username':'upgrade-fixture','password':'upgrade-password'})
 c.headers['X-UD-Profile']=a['id']
 f('/settings','PATCH',{'comfy_mode':'mock','llm_model':'custom-settings.gguf'})
 f('/examples','POST')
 roster=f('/characters?sort=power&limit=5')['characters']
 b=f('/battles','POST',{'mode':'arena','members':[x['id'] for x in roster],'size':1,'rank':1,'level':1,'seed':100,'control':'auto'})
 Path(os.environ['UD_DATA'],'upgrade-fixture.json').write_text(json.dumps({'profile':a['id'],'members':[x['id'] for x in roster],'battle':b['id'],'settings':f('/auth/me')['settings'],'roster':f('/characters?limit=100')['characters']}))
PY
kill "$G";wait "$G" || true
start "$ROOT"
.venv/bin/python - <<'PY'
import os,json,httpx
from pathlib import Path
old=json.loads(Path(os.environ['UD_DATA'],'upgrade-fixture.json').read_text())
with httpx.Client(base_url='http://127.0.0.1:18079',trust_env=False,timeout=20) as c:
 def f(path,method='GET',body=None):return c.request(method,'/api'+path,json=body).raise_for_status().json()
 a=f('/auth/login','POST',{'username':'upgrade-fixture','password':'upgrade-password'})
 assert a["id"]==old["profile"]
 assert a["game_mode"]=="sandbox" and sum(a["recruit_tokens"].values())==0
 c.headers['X-UD-Profile']=a['id']
 assert f('/auth/me')['settings']==old['settings']
 roster=f('/characters?limit=100')['characters']
 assert roster==old['roster']
 assert f('/gear')['total']==0
 assert len(f('/bosses')['bosses'])==4
 assert len(f('/raids')['raids'])>=3
 old_b=f('/battles/'+old['battle'])
 assert old_b['status']=='active' and 'synergies' in old_b
 b=f('/battles/'+old['battle']+'/move','POST',{'auto':True,'steps':1000})
 assert b['status']=='complete' and b['winner']=='A'
 assert len(b['rewards']['loot'])==1 and f('/gear')['total']==1
 new_b=f('/battles','POST',{'mode':'arena','members':old['members'],'size':1,'rank':1,'level':1,'seed':102,'control':'auto'})
 assert 'synergies' in new_b
 print('PASS actual',os.environ["UD_UPGRADE_FROM"],'SQLite database upgrade preserves profile/password, roster, settings, active battle; loot, synergies and raids work')
PY
