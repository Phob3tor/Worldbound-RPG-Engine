#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL=http://127.0.0.1:18061 UD_MOCK_URL=http://127.0.0.1:18161
mkdir -p test-output
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18161 >test-output/raid_mock_server.log 2>&1 & M=$!
A=""
trap 'kill "$M" 2>/dev/null || true; if [ -n "$A" ]; then kill "$A" 2>/dev/null || true; fi' EXIT
start_app(){ .venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18061 >>test-output/raid_game_server.log 2>&1 & A=$!; for i in {1..60}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then return; fi; sleep .5; done; return 1; }
start_app
.venv/bin/python tests/raids_http.py begin
kill "$A"; wait "$A" || true; A=""
start_app
.venv/bin/python tests/raids_http.py finish
