#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_COMPENDIUM_DATA:-$(mktemp -d)}" UD_MOCK_URL=http://127.0.0.1:18188 WB_COMPENDIUM_URL=http://127.0.0.1:18088
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then cp -R modules "$WB_MODULES"; elif [[ "${WB_REFRESH_MODULES:-0}" == 1 ]]; then cp -R modules/wild-dominion "$WB_MODULES/"; fi
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18188 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18088 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..180}; do if curl -sf "$WB_COMPENDIUM_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_COMPENDIUM_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/compendium_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -30 "$UD_DATA/mock.log"; exit 1; }
