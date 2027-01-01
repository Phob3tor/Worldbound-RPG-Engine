#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_MODULES="" 
export WB_MODULES="$UD_DATA/modules" UD_MOCK_URL=http://127.0.0.1:18581 FLUID_DIAG_URL=http://127.0.0.1:18580 
unset WB_ART_REQUIRE_OPERATOR_KEY WB_ART_OPERATOR_KEY UD_SETUP_KEY
export UD_DEFAULT_COMFY_MODE=mock UD_COMFY_MODE=mock
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18581 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18580 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null||true' EXIT
for i in {1..240};do if curl -sf "$FLUID_DIAG_URL/api/health" >/dev/null&&curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .5;done
curl -sf "$FLUID_DIAG_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
curl -sf -X PATCH "$FLUID_DIAG_URL/api/global-art/settings" -H 'X-WB-Art-Operator: 1' -H 'Content-Type: application/json' --data '{"connection":"mock"}' >/dev/null
node tests/fluid_diagnostics_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
