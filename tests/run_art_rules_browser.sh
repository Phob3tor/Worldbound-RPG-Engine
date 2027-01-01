#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18687 UD_TEST_URL=http://127.0.0.1:18686 WB_ART_REQUIRE_OPERATOR_KEY=false
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty modules/last_broadcast "$WB_MODULES/"
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18687 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18686 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..600}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .4; done
if ! curl -sf "$UD_TEST_URL/api/health" >/dev/null || ! curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
WB_ART_RULE_URL="$UD_TEST_URL" node tests/art_rules_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -100 "$UD_DATA/mock.log";exit 1; }
