#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASELINE="$(mktemp -d)"
export UD_DATA="$(mktemp -d)"
trap 'rm -rf "$BASELINE" "$UD_DATA"' EXIT
ARCHIVE="$(realpath "${1:-../Worldbound-RPG-Engine-v1.15.0.zip}")"
unzip -q "$ARCHIVE" -d "$BASELINE"
OLD="$BASELINE/Worldbound-RPG-Engine-v1.15.0"
export WB_MODULES="$UD_DATA/modules"
cp -R "$OLD/modules" "$WB_MODULES"
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/worldbound_1160_upgrade.py
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=supplement .venv/bin/python tests/worldbound_1160_upgrade.py
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=celestial .venv/bin/python tests/worldbound_1160_upgrade.py
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=grand .venv/bin/python tests/worldbound_1160_upgrade.py
PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=embers .venv/bin/python tests/worldbound_1160_upgrade.py
cp -R modules/. "$WB_MODULES/"
PYTHONPATH=backend WB_UPGRADE_PHASE=after .venv/bin/python tests/worldbound_1160_upgrade.py
