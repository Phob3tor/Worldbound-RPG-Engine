#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_THEME_URL=http://127.0.0.1:18095
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
.venv/bin/python - <<'PY'
import os,json
from pathlib import Path
p=Path(os.environ["WB_MODULES"])/"underworld-dynasty"/"config/theme.json"
d=json.loads(p.read_text());d["theme"]["accent"]="#32be88";d["theme"]["colors"]["c51434e"]="#2a8860";d["theme"]["layout"]["sidebarWidth"]=260;p.write_text(json.dumps(d))
PY
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18095 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..100}; do if curl -sf "$WB_THEME_URL/api/health" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_THEME_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/worldbound_theme_override_browser.mjs
