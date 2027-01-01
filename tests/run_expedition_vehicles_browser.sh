#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
MOCK_PORT="${WB_VEHICLE_MOCK_PORT:-19419}"
BROWSER_PORT="${WB_VEHICLE_BROWSER_PORT:-19420}"
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL="http://127.0.0.1:$MOCK_PORT" WB_BROWSER_URL="http://127.0.0.1:$BROWSER_PORT"
export WB_MODULES="$UD_DATA/modules" WB_TEST_MODULE="${WB_TEST_MODULE:-tides-of-fortune}"
cp -R modules "$WB_MODULES"
if [[ "$WB_TEST_MODULE" == "lantern-frontier" ]]; then cp -R module-template/lantern-frontier "$WB_MODULES";fi
mkdir -p test-output
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port "$MOCK_PORT" >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port "$BROWSER_PORT" >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$WB_BROWSER_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .4; done
if ! curl -sf "$WB_BROWSER_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/expedition_vehicles_browser.mjs || { tail -100 "$UD_DATA/game.log"; exit 1; }
