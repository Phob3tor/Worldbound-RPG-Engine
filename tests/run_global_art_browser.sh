#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_GLOBAL_ART_DATA:-$(mktemp -d)}" UD_MOCK_URL=http://127.0.0.1:18192 WB_GLOBAL_ART_URL=http://127.0.0.1:18092
export WB_MODULES="$UD_DATA/modules"
if [[ "${WB_TEST_OPEN:-0}" == 1 ]]; then unset WB_ART_REQUIRE_OPERATOR_KEY WB_ART_OPERATOR_KEY UD_SETUP_KEY; else export WB_ART_REQUIRE_OPERATOR_KEY=true WB_ART_OPERATOR_KEY="${WB_ART_OPERATOR_KEY:-global-art-test-secret-2027}"; fi
if [[ ! -d "$WB_MODULES" ]]; then if [[ "${WB_TEST_SMALL:-0}" == 1 ]]; then mkdir -p "$WB_MODULES"; cp -R modules/underworld-dynasty modules/great_expedition "$WB_MODULES/"; else cp -R modules "$WB_MODULES"; fi; elif [[ "${WB_REFRESH_MODULES:-0}" == 1 ]]; then for m in modules/*; do if [[ -d "$m" && -f "$m/manifest.json" ]]; then cp -R "$m" "$WB_MODULES/"; fi; done; fi
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18192 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18092 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null||true' EXIT
for i in {1..240};do if curl -sf "$WB_GLOBAL_ART_URL/api/health" >/dev/null&&curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .5;done
if ! curl -sf "$WB_GLOBAL_ART_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
node tests/global_art_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -30 "$UD_DATA/mock.log";exit 1; }
