#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="${WB_AGENT_DATA:-$(mktemp -d)}" WB_AGENT_URL=http://127.0.0.1:18094
export WB_MODULES="$UD_DATA/modules"
if [[ ! -d "$WB_MODULES" ]]; then mkdir -p "$WB_MODULES"; cp -R modules/underworld-dynasty modules/the-grand-debate "$WB_MODULES"/; fi
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18094 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..360}; do if curl -sf "$WB_AGENT_URL/api/health" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_AGENT_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/intellectual_identity_browser.mjs || { tail -100 "$UD_DATA/game.log"; exit 1; }
