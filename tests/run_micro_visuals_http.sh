#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18457 UD_TEST_URL=http://127.0.0.1:18456
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18457 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18456 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..100}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .4; done
if ! curl -sf "$UD_TEST_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
.venv/bin/python tests/micro_visuals_http.py || { cat "$UD_DATA/game.log";cat "$UD_DATA/mock.log"; exit 1; }
