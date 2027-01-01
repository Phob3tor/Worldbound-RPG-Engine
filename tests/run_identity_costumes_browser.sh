#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_COSTUME_DATA:-$(mktemp -d)}" UD_MOCK_URL=http://127.0.0.1:18183 WB_COSTUME_URL=http://127.0.0.1:18083
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then cp -R modules "$WB_MODULES"; fi
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18183 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18083 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..120}; do if curl -sf "$WB_COSTUME_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_COSTUME_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/identity_costumes_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -30 "$UD_DATA/mock.log"; exit 1; }
