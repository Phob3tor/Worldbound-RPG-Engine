#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" UD_MOCK_URL=http://127.0.0.1:18188 UD_TEST_URL=http://127.0.0.1:18000
.venv/bin/python -m uvicorn ud.mock:app --host 127.0.0.1 --port 18188 >/tmp/ud_mock.log 2>&1 & M=$!
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18000 >/tmp/ud_app.log 2>&1 & A=$!
trap 'kill "$A" "$M" 2>/dev/null || true' EXIT
for i in {1..30}; do if curl -sf "$UD_TEST_URL/api/health" >/dev/null && curl -sf "$UD_MOCK_URL/system_stats" >/dev/null; then break; fi; sleep .5; done
.venv/bin/python tests/smoke_mock.py
kill "$A" "$M" 2>/dev/null || true
wait "$A" "$M" 2>/dev/null || true
.venv/bin/python -m ud.backup create "$UD_DATA/full-backup.zip"
.venv/bin/python -m ud.backup verify "$UD_DATA/full-backup.zip"
RESTORE_DIR="$(mktemp -d)"
UD_DATA="$RESTORE_DIR" .venv/bin/python -m ud.backup restore "$UD_DATA/full-backup.zip" --confirm-offline
UD_DATA="$RESTORE_DIR" .venv/bin/python - <<'PY'
import os,sqlite3
from pathlib import Path
p=Path(os.environ["UD_DATA"])
with sqlite3.connect(p/"underworld.sqlite3") as db:
 assert db.execute('select count(*) from accounts').fetchone()[0]==2
 assert db.execute('select count(*) from logins').fetchone()[0]==0
 assert db.execute('select count(*) from characters').fetchone()[0]==66
assert next((p/"media").rglob("*.jpg"))
print("PASS offline backup restore to independent data directory")
PY
