#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_REGION_DATA:-$(mktemp -d)}" WB_REGION_URL=http://127.0.0.1:18100
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then mkdir -p "$WB_MODULES"; cp -R modules/underworld-dynasty modules/embers_of_resistance "$WB_MODULES/"; fi
for i in {1..300};do if [[ -s "${UD_STATIC:-frontend/dist}/index.html" ]]; then break;fi;sleep .5;done
if [[ ! -s "${UD_STATIC:-frontend/dist}/index.html" ]]; then echo "Missing compiled frontend";exit 1;fi
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18100 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true' EXIT
for i in {1..600};do if curl -sf "$WB_REGION_URL/api/health" >/dev/null;then break;fi;sleep .5;done
if ! curl -sf "$WB_REGION_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
node tests/regional_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
