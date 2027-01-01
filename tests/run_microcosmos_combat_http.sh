#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_TEST_URL=http://127.0.0.1:18695
mkdir -p test-output
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18695 >test-output/microcosmos_combat_http_server.log 2>&1 & A=$!
trap 'kill "$A" 2>/dev/null || true' EXIT
for i in {1..60}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null; then break; fi; sleep .5; done
.venv/bin/python tests/microcosmos_combat_http.py
