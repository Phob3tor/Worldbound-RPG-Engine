#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASE="${WB_MIGRATION_TMP:-$(cat test-output/1170/regression-migration.path)}"
UPGRADED_BACKEND="backend"
[[ ! -d "$BASE/backend" ]] || UPGRADED_BACKEND="$BASE/backend"
export PYTHONPATH="$UPGRADED_BACKEND" UD_DATA="$BASE/data" WB_MODULES="$BASE/modules" UD_WORKFLOWS="$BASE/workflows"
export UD_STATIC="${UD_STATIC:-$ROOT/frontend/dist}"
export WB_BROWSER_URL=http://127.0.0.1:18717
[[ -s "${UD_STATIC:-frontend/dist}/index.html" ]]
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18717 >"$BASE/browser-server.log" 2>&1 & P=$!
trap 'kill "$P" 2>/dev/null||true' EXIT
for i in {1..600};do if curl -sf "$WB_BROWSER_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_BROWSER_URL/api/health" >/dev/null || { cat "$BASE/browser-server.log";exit 1; }
node tests/last_broadcast_migration_browser.mjs || { tail -100 "$BASE/browser-server.log";exit 1; }
