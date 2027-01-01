#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
# Specify a reusable location as WB_MIGRATION_TMP for staged runs; only ephemeral fixture DBs.
if [[ -z "${WB_MIGRATION_TMP:-}" ]];then
    WB_MIGRATION_TMP="$(mktemp -d)"
    trap 'rm -rf "$WB_MIGRATION_TMP"' EXIT
fi
BASE="$WB_MIGRATION_TMP"
mkdir -p "$BASE"
export UD_DATA="$BASE/data" WB_MODULES="$BASE/modules" UD_WORKFLOWS="$BASE/workflows"
ARCHIVE="$(realpath "${1:-../Worldbound-RPG-Engine-v1.19.0.zip}")"
OLD="$BASE/baseline/Worldbound-RPG-Engine-v1.19.0"
if [[ "${WB_MIGRATION_PHASE:-all}" != after ]];then
    mkdir -p "$BASE/baseline" "$UD_DATA"
    unzip -q "$ARCHIVE" -d "$BASE/baseline"
    cp -R "$OLD/modules" "$WB_MODULES"
    cp -R "$OLD/workflows" "$UD_WORKFLOWS"
    # A user-created workflow and a local theme customization must survive an upgrade.
    cp "$UD_WORKFLOWS/portrait/flux_gguf.api.json" "$UD_WORKFLOWS/portrait/migration-user.api.json"
    .venv/bin/python - <<'PY'
import os,json,hashlib
from pathlib import Path
p=Path(os.environ["WB_MODULES"])/"underworld-dynasty/config/theme.json"
d=json.loads(p.read_text());d["theme"]["accent"]="#d2a339";p.write_text(json.dumps(d))
w=Path(os.environ["UD_WORKFLOWS"])/"portrait/flux_gguf.api.json"
graph=json.loads(w.read_text())
n=next(iter(graph.values()));n.setdefault("_meta",{})["title"]="Custom fixture title"
w.write_text(json.dumps(graph))
roots=[Path(os.environ["UD_WORKFLOWS"]),p]
files=[f for r in roots for f in (r.rglob("*") if r.is_dir() else [r]) if f.is_file()]
Path(os.environ["UD_DATA"],"customized.json").write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}))
PY
    for phase in before supplement celestial grand embers great legacy_art broadcast; do
        PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE="$phase" .venv/bin/python tests/freedom_migration.py
    done
    PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/freedom_migration_supplement.py
    PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/freedom_character_art_graphs.py
    PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/freedom_statistics_baseline.py
    PYTHONPATH="$OLD/backend" WB_UPGRADE_PHASE=before .venv/bin/python tests/freedom_migration_compat.py
    [[ "${WB_MIGRATION_PHASE:-all}" != before ]] || exit 0
fi
# Optional actual release path: exercise the managed updater on a complete
# copy of the previous release, then import and run the upgraded archive code.
# Without WB_MIGRATION_RELEASE, test the current integrated source tree.
UPGRADE_BACKEND="backend"
if [[ -n "${WB_MIGRATION_RELEASE:-}" ]];then
    .venv/bin/python - "$OLD" "$BASE" "$(realpath "$WB_MIGRATION_RELEASE")" <<'PY'
from pathlib import Path
import importlib.util,sys,shutil
before,root,release=map(Path,sys.argv[1:])
for p in before.iterdir():
    if p.name in {"modules","workflows","data","backups"}:continue
    dest=root/p.name
    if p.is_dir():shutil.copytree(p,dest,dirs_exist_ok=True)
    else:shutil.copy2(p,dest)
loader=Path("deployment/manage.py").resolve()
spec=importlib.util.spec_from_file_location("migration_deploy",loader)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.ROOT=root
m.overlay_release(release)
print("Actual managed update over copied shipped 1.19 source completed")
PY
    UPGRADE_BACKEND="$BASE/backend"
else
# Emulate the additive update overlay (never overwrite unmodified files or user's generated assets).
.venv/bin/python - "$OLD" <<'PY'
from pathlib import Path
import os,sys,shutil,json
base=Path(sys.argv[1])
for folder,env in (("modules","WB_MODULES"),("workflows","UD_WORKFLOWS")):
    root=Path(folder);target=Path(os.environ[env])
    for p in root.rglob("*"):
        if not p.is_file():continue
        rel=p.relative_to(root);old=base/folder/rel
        # Ignore local/generated images and cache files; only packageable source.
        if any(v.startswith(".") or v in {"generated","__pycache__","data"} for v in rel.parts):continue
        if p.suffix.lower() not in {".json",".svg",".md",".txt",".py",".yaml",".yml",".css",".ts",".tsx",".html",".csv",".tsv"}:continue
        if old.exists() and old.read_bytes()==p.read_bytes():continue
        dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
PY
fi
PYTHONPATH="$UPGRADE_BACKEND" WB_UPGRADE_PHASE=after .venv/bin/python tests/freedom_migration_compat.py
PYTHONPATH="$UPGRADE_BACKEND" WB_UPGRADE_PHASE=after .venv/bin/python tests/freedom_migration.py
PYTHONPATH="$UPGRADE_BACKEND" WB_UPGRADE_PHASE=after .venv/bin/python tests/freedom_migration_supplement.py
PYTHONPATH="$UPGRADE_BACKEND" WB_UPGRADE_PHASE=after .venv/bin/python tests/freedom_character_art_graphs.py
.venv/bin/python - <<'PY'
import os,json,hashlib
from pathlib import Path
saved=json.loads(Path(os.environ["UD_DATA"],"customized.json").read_text())
for k,v in saved.items():assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==v,k
print("PASS bytes unchanged: local theme and all user/custom workflow files")
PY
