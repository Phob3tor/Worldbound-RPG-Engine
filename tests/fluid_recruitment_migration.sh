#!/bin/bash
# Actually update an isolated shipped 1.20 installation with real old earned draws.
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT="$PWD"
DATA_ROOT="${WB_RECRUIT_FIXTURE_TMP:-$(mktemp -d)}"; mkdir -p "$DATA_ROOT"
[[ -n "${WB_RECRUIT_FIXTURE_TMP:-}" ]] || trap 'rm -rf "$DATA_ROOT"' EXIT
OLDZIP="$(realpath "${1:-../Worldbound-RPG-Engine-v1.20.0.zip}")"
UPDATEZIP="$(realpath "${2:-../Worldbound-RPG-Engine-Update-v1.20.x-to-v1.21.0.zip}")"
unzip -q "$OLDZIP" -d "$DATA_ROOT"
OLD="$DATA_ROOT/Worldbound-RPG-Engine-v1.20.0"; export UD_DATA="$OLD/data" WB_MODULES="$OLD/modules" UD_WORKFLOWS="$OLD/workflows"
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/fluid_recruitment_migration.py
.venv/bin/python - "$OLD" "$UPDATEZIP" <<'PY'
import sys,importlib.util
from pathlib import Path
s=importlib.util.spec_from_file_location('deployment',Path('deployment/manage.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.ROOT=Path(sys.argv[1]);m.overlay_release(Path(sys.argv[2]))
PY
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=after .venv/bin/python tests/fluid_recruitment_migration.py
