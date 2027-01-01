#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18787 UD_TEST_URL=http://127.0.0.1:18786
export WB_MODULES="$UD_DATA/modules"
mkdir -p "$WB_MODULES"
cp -R modules/underworld-dynasty "$WB_MODULES/underworld-dynasty"
cp -R modules/underworld-dynasty "$WB_MODULES/decimal-recruitment"
.venv/bin/python - <<'PY'
import os,json
from pathlib import Path
p=Path(os.environ["WB_MODULES"])/"decimal-recruitment"
m=p/"manifest.json";v=json.loads(m.read_text());v.update(id="decimal-recruitment",name="Decimal Recruitment");m.write_text(json.dumps(v))
t=p/"config/theme.json";t.write_text(t.read_text().replace("/api/modules/underworld-dynasty/","/api/modules/decimal-recruitment/"))
f=p/"content/progression.json";v=json.loads(f.read_text());v["recruitment"]["rarity_probabilities"]["standard"].update({"1":64.5,"2":30.5});f.write_text(json.dumps(v))
PY
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18787 >"$UD_DATA/mock.log" 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18786 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" "$M" 2>/dev/null || true' EXIT
for i in {1..600};do if curl -sf "$UD_TEST_URL/api/health" >/dev/null&&curl -sf "$UD_MOCK_URL/system_stats" >/dev/null;then break;fi;sleep .4;done
if ! curl -sf "$UD_TEST_URL/api/health" >/dev/null;then cat "$UD_DATA/game.log";exit 1;fi
node tests/recruitment_119_browser.mjs || { tail -100 "$UD_DATA/game.log";tail -100 "$UD_DATA/mock.log";exit 1; }
