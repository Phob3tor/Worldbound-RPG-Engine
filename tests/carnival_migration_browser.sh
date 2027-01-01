#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASE="${WB_MIGRATION_TMP:-$(cat test-output/1180/regression-migration.path)}"
UPGRADED_BACKEND="backend"
[[ ! -d "$BASE/backend" ]] || UPGRADED_BACKEND="$BASE/backend"
export PYTHONPATH="$UPGRADED_BACKEND" UD_DATA="$BASE/data" WB_MODULES="$BASE/modules" UD_WORKFLOWS="$BASE/workflows"
export UD_STATIC="${UD_STATIC:-$ROOT/frontend/dist}"
export WB_BROWSER_URL=http://127.0.0.1:18718
[[ -s "${UD_STATIC:-frontend/dist}/index.html" ]]
# Snapshot generation work/art bytes before opening each migrated profile's manager.
.venv/bin/python - <<'PY'
from pathlib import Path
import os,json,sqlite3,hashlib
root=Path(os.environ["UD_DATA"]);modules=Path(os.environ["WB_MODULES"])
with sqlite3.connect(root/"underworld.sqlite3") as c:n=c.execute("select count(*) from jobs").fetchone()[0]
files={str(x.relative_to(modules)):hashlib.sha256(x.read_bytes()).hexdigest() for x in modules.glob("*/assets/generated/**/*") if x.is_file()}
(root/"browser-art-before.json").write_text(json.dumps({"jobs":n,"files":files}))
PY
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18718 >"$BASE/browser-server.log" 2>&1 & P=$!
trap 'kill "$P" 2>/dev/null||true' EXIT
for i in {1..600};do if curl -sf "$WB_BROWSER_URL/api/health" >/dev/null;then break;fi;sleep .5;done
curl -sf "$WB_BROWSER_URL/api/health" >/dev/null || { cat "$BASE/browser-server.log";exit 1; }
node tests/carnival_migration_browser.mjs || { tail -100 "$BASE/browser-server.log";exit 1; }

.venv/bin/python - <<'PY'
from pathlib import Path
import os,json,sqlite3,hashlib
root=Path(os.environ["UD_DATA"]);modules=Path(os.environ["WB_MODULES"])
with sqlite3.connect(root/"underworld.sqlite3") as c:n=c.execute("select count(*) from jobs").fetchone()[0]
files={str(x.relative_to(modules)):hashlib.sha256(x.read_bytes()).hexdigest() for x in modules.glob("*/assets/generated/**/*") if x.is_file()}
assert json.loads((root/"browser-art-before.json").read_text())=={"jobs":n,"files":files}
print("PASS visiting every migrated profile art manager is read-only for existing job queue and shared asset bytes")
PY
