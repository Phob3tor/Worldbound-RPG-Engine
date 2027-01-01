#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18797 WB_BUILDING_URL=http://127.0.0.1:18697
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
export UD_STATIC="$UD_DATA/static"
cp -R frontend/dist "$UD_STATIC"
test -f "$UD_STATIC/index.html" || { echo "Frontend snapshot missing index.html; finish frontend build first.";exit 1; }
mkdir -p test-output/170
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18797 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18697 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$WB_BUILDING_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_BUILDING_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/building_preview_browser.mjs || { tail -100 "$UD_DATA/game.log";exit 1; }
