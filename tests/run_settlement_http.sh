#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
GAME_PORT=${GAME_PORT:-18687}
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL="http://127.0.0.1:$GAME_PORT" WB_MODULES
WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port "$GAME_PORT" >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null; then break; fi; sleep .4; done
.venv/bin/python tests/settlement_http.py || { tail -100 "$UD_DATA/game.log"; exit 1; }
