#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d /tmp/underworld-v16-browser.XXXXXX)" UD_V16_URL=http://127.0.0.1:18066 UD_MOCK_URL=http://127.0.0.1:18166
echo "Isolated browser test data/logs: $UD_DATA"
mkdir -p test-output
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18166 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18066 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..80}; do if curl -sf "$UD_V16_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$UD_V16_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/v16_browser.mjs
