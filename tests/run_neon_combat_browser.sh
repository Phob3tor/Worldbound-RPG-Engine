#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_NEON_BATTLE_URL=http://127.0.0.1:18159
export WB_MODULES="$UD_DATA/modules" UD_STATIC="${UD_STATIC:-$PWD/test-output/1190/final-dist}"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/neon_divide "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18159 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..300};do if curl -sf "$WB_NEON_BATTLE_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_NEON_BATTLE_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
node tests/neon_combat_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
