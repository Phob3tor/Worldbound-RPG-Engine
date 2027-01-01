#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18184 WB_PREVIEW_URL=http://127.0.0.1:18084
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18184 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18084 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$WB_PREVIEW_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_PREVIEW_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/individualization_preview_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -30 "$UD_DATA/mock.log"; exit 1; }
