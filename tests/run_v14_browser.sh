#!/bin/bash
# Real browser integration suite. Run the frontend production build first.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d /tmp/underworld-v14-browser.XXXXXX)" UD_V14_URL=http://127.0.0.1:18084 UD_MOCK_URL=http://127.0.0.1:18184
mkdir -p test-output
echo "Isolated browser test data/logs: $UD_DATA"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18184 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18084 >"$UD_DATA/game.log" 2>&1 & A=$!
trap 'kill "$A" "$M" 2>/dev/null || true' EXIT
for i in {1..80}; do
 if curl -sf "$UD_V14_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi
 sleep .5
done
if ! curl -sf "$UD_V14_URL/api/health" >/dev/null || ! curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then
 cat "$UD_DATA/game.log" "$UD_DATA/mock.log"; exit 1
fi
node tests/game_modes_browser.mjs
