#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL=http://127.0.0.1:18147 UD_MOCK_URL=http://127.0.0.1:18247
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/carnival_of_shadows "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18247 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18147 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..300};do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .5;done
curl -sf "$UD_TEST_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log";exit 1; }
.venv/bin/python tests/carnival_performance_http.py || { tail -100 "$UD_DATA/game.log";exit 1; }
