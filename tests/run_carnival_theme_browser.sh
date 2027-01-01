#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_CARNIVAL_THEME_URL=http://127.0.0.1:18138
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/carnival_of_shadows "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18138 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..600};do if curl -sf "$WB_CARNIVAL_THEME_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_CARNIVAL_THEME_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
node tests/carnival_theme_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
