#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d /tmp/underworld-qol-browser.XXXXXX)" UD_QOL_URL=http://127.0.0.1:18092 UD_MOCK_URL=http://127.0.0.1:18192
mkdir -p test-output
echo "Isolated QoL browser logs: $UD_DATA"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18192 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18092 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..80}; do if curl -sf "$UD_QOL_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
curl -sf "$UD_QOL_URL/api/health" >/dev/null || { cat "$UD_DATA/game.log"; exit 1; }
node tests/qol_browser.mjs
