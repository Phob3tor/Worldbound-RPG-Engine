#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_LOGIN_LAYOUT_URL=http://127.0.0.1:18097
export WB_MODULES="$UD_DATA/modules" WB_ART_REQUIRE_OPERATOR_KEY=true WB_ART_OPERATOR_KEY=login-layout-test-secret
cp -R modules "$WB_MODULES"
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18097 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null||true; rm -rf "$UD_DATA"' EXIT
for i in {1..240};do if curl -sf "$WB_LOGIN_LAYOUT_URL/api/health" >/dev/null;then break;fi;sleep .5;done
if ! curl -sf "$WB_LOGIN_LAYOUT_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
node tests/login_layout_browser.mjs
