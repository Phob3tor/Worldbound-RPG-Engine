#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d /tmp/fluid-qol-XXXXXX)" FLUID_QOL_URL=http://127.0.0.1:18590 UD_DEFAULT_COMFY_MODE=mock UD_COMFY_MODE=mock
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty "$WB_MODULES/"
.venv/bin/python tests/fluid_qol_browser_seed.py
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18590 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true' EXIT
for i in {1..300};do if curl -sf "$FLUID_QOL_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$FLUID_QOL_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
node tests/fluid_qol_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
