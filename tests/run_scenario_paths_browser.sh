#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_SCENARIO_DATA:-$(mktemp -d)}" WB_SCENARIO_URL=http://127.0.0.1:18097
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then cp -R modules "$WB_MODULES"; fi
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18097 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true' EXIT
for i in {1..240};do if curl -sf "$WB_SCENARIO_URL/api/health" >/dev/null;then break;fi;sleep .5;done
if ! curl -sf "$WB_SCENARIO_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
node tests/scenario_paths_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
