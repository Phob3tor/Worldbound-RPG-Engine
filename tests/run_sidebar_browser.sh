#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_SIDEBAR_URL=http://127.0.0.1:18097
mkdir -p test-output
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18097 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_SIDEBAR_URL/api/health" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$UD_SIDEBAR_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/sidebar_browser.mjs
