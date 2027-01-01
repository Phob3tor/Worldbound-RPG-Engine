#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL=http://127.0.0.1:18084 UD_STATIC="$(mktemp -d)"
mkdir -p test-output
(cd frontend && npx vite build --outDir "$UD_STATIC" --emptyOutDir)
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18084 >test-output/challenge_browser_game_server.log 2>&1 & A=$!
trap 'kill "$A" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null; then break; fi; sleep .5; done
node tests/challenges_browser.mjs
