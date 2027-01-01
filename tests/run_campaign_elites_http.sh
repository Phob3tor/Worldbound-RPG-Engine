#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18197 UD_TEST_URL=http://127.0.0.1:18097
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18197 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18097 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$UD_TEST_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
.venv/bin/python tests/campaign_elites_http.py || { cat "$UD_DATA/game.log";exit 1; }
