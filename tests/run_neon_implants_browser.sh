#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_NEON_IMPLANTS_URL=http://127.0.0.1:18158 UD_MOCK_URL=http://127.0.0.1:18258
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/neon_divide "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18258 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18158 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..600};do if curl -sf "$WB_NEON_IMPLANTS_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_NEON_IMPLANTS_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
node tests/neon_implants_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
