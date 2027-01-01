#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
MOCK_PORT=${MOCK_PORT:-18642}; GAME_PORT=${GAME_PORT:-18641}
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL="http://127.0.0.1:$MOCK_PORT" UD_TEST_URL="http://127.0.0.1:$GAME_PORT" WB_MODULES
WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port "$MOCK_PORT" >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port "$GAME_PORT" >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .4; done
if ! curl -sf "$UD_TEST_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
.venv/bin/python tests/worldbound_160_http.py || { tail -100 "$UD_DATA/game.log"; exit 1; }
