#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18168 UD_SYNERGY_URL=http://127.0.0.1:18068 UD_EXPANSION_URL=http://127.0.0.1:18068
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18168 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18068 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_EXPANSION_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
node tests/test_synergy_browser.mjs
node tests/expansion_browser.mjs
