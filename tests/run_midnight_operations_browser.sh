#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_MIDNIGHT_OPS_DATA:-$(mktemp -d)}" WB_MIDNIGHT_OPS_URL=http://127.0.0.1:18097
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then mkdir -p "$WB_MODULES"; cp -R modules/underworld-dynasty modules/midnight-society "$WB_MODULES/"; fi
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18097 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true' EXIT
for i in {1..600};do if curl -sf "$WB_MIDNIGHT_OPS_URL/api/health" >/dev/null;then break;fi;sleep .5;done
if ! curl -sf "$WB_MIDNIGHT_OPS_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
for i in {1..300};do if [[ -s "${UD_STATIC:-frontend/dist}/index.html" ]]; then break;fi;sleep .5;done
node tests/midnight_operations_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
