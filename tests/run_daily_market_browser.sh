#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL=http://127.0.0.1:18082 UD_MOCK_URL=http://127.0.0.1:18182
mkdir -p test-output
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18182 >test-output/daily_market_browser_mock_server.log 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18082 >test-output/daily_market_browser_game_server.log 2>&1 & A=$!
trap 'kill "$A" "$M" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
node tests/daily_market_browser.mjs
