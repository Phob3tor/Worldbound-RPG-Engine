#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_MODULES="" 
export WB_MODULES="$UD_DATA/modules" UD_MOCK_URL=http://127.0.0.1:18583 FLUID_DIAG_URL=http://127.0.0.1:18582 
unset WB_ART_REQUIRE_OPERATOR_KEY WB_ART_OPERATOR_KEY UD_SETUP_KEY
export UD_DEFAULT_COMFY_MODE=mock UD_COMFY_MODE=mock
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18583 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18582 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null||true' EXIT
for i in {1..240};do if curl -sf "$FLUID_DIAG_URL/api/health" >/dev/null&&curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .5;done
curl -sf "$FLUID_DIAG_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
curl -sf -X PATCH "$FLUID_DIAG_URL/api/global-art/settings" -H 'X-WB-Art-Operator: 1' -H 'Content-Type: application/json' --data '{"connection":"mock"}' >/dev/null

curl -sf "$FLUID_DIAG_URL/api/global-art/diagnostics?probe=true" > "$UD_DATA/install.json"
.venv/bin/python - "$UD_DATA/install.json" <<'PYTEST'
import json,sys
x=json.load(open(sys.argv[1]));assert x['profiles']==0 and x['comfy']['reachable'] is True,x
assert x['comfy']['remote_running']==0 and x['comfy']['remote_pending']==0,x['comfy']
assert x['storage']['modules']['underworld-dynasty']['bytes']>0
assert x['api']['samples']>0
print("PASS actual installation endpoint, local mock connection, queue counts and live storage scan")
PYTEST
