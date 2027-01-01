#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18199 WB_BROWSER_URL=http://127.0.0.1:18099
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
mkdir -p test-output
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18199 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18099 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..100}; do if curl -sf "$WB_BROWSER_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_BROWSER_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/arcane_augmentation_browser.mjs || { tail -100 "$UD_DATA/game.log"; exit 1; }
