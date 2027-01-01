#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_MUSEUM_URL=http://127.0.0.1:18109
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/great_expedition "$WB_MODULES/"
[[ -s "${UD_STATIC:-frontend/dist}/index.html" ]] || { echo "Missing compiled frontend";exit 1; }
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18109 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true' EXIT
for i in {1..600};do if curl -sf "$WB_MUSEUM_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_MUSEUM_URL/api/health" >/dev/null
node tests/museum_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
