#!/bin/bash
# actual release roots supplied explicitly. All data synthetic and independently copied.
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT=$PWD
PHASE=${1:?before or after}; SNAP=$(realpath "${2:?extracted release root}"); WORK=$(realpath -m "${3:?fixture output directory}"); mkdir -p "$WORK"
export PYTHONPATH="$SNAP/backend" WB_MODULES="$SNAP/modules" UD_WORKFLOWS="$SNAP/workflows" UD_STATIC="${UD_STATIC:-$SNAP/frontend/dist}" UD_DATA="$WORK/data"
if [[ "$PHASE" == before ]];then
 "$ROOT/.venv/bin/python" tests/fluid_benchmark.py seed
else
 [[ -f "$UD_DATA/underworld.sqlite3" ]] || { echo 'Copy the genuine baseline data directory first'; exit 2; }
fi
"$ROOT/.venv/bin/python" tests/fluid_benchmark.py measure --output "$WORK/benchmark-$PHASE.json"
if [[ -f "$UD_STATIC/index.html" ]];then
 export WB_BROWSER_URL=http://127.0.0.1:18729 WB_BENCH_OUTPUT="$WORK/browser-$PHASE.json"
 "$ROOT/.venv/bin/python" -m uvicorn ud.main:app --host 127.0.0.1 --port 18729 > "$WORK/browser-server.log" 2>&1 & PID=$!
 trap 'kill "$PID" 2>/dev/null || true' EXIT
 for i in {1..600};do curl -fs "$WB_BROWSER_URL/api/health" >/dev/null && break; sleep .5;done
 node tests/fluid_benchmark_browser.mjs
fi
