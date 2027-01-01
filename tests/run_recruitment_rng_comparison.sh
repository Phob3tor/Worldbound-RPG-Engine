#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASE="$(mktemp -d)"
export UD_DATA="$(mktemp -d)"
.venv/bin/python - "$BASE" <<'PY'
import sys,zipfile
with zipfile.ZipFile("../Worldbound-RPG-Engine-v1.18.0.zip") as z:
 z.extractall(sys.argv[1])
PY
OLD="$BASE/Worldbound-RPG-Engine-v1.18.0"
PYTHONPATH="$OLD/backend" WB_MODULES="$OLD/modules" .venv/bin/python tests/recruitment_rng_snapshot.py "$UD_DATA/old.json"
PYTHONPATH="$ROOT/backend" WB_MODULES="$ROOT/modules" .venv/bin/python tests/recruitment_rng_snapshot.py "$UD_DATA/new.json"
.venv/bin/python - <<'PY'
import json,os
from pathlib import Path
p=Path(os.environ["UD_DATA"]);old=json.loads((p/"old.json").read_text());new=json.loads((p/"new.json").read_text())
assert old.keys()==new.keys()
changed=0;samples=0
for mid in old:
 for a,b in zip(old[mid],new[mid],strict=True):
  assert (a["token"],a["seed"])==(b["token"],b["seed"])
  rank0=a["state"].pop("rank");rank1=b["state"].pop("rank")
  orig0=a["state"].pop("original_rank");orig1=b["state"].pop("original_rank")
  assert orig0==rank0 and orig1==rank1
  changed+=rank0!=rank1;samples+=1
  assert a==b,(mid,a["token"],a["seed"],[k for k in a["state"] if a["state"][k]!=b["state"].get(k)])
print("PASS",samples,"real v1.18 versus v1.19 seeded natural recruits across all 20 old modules; exact state equality excluding rank/original_rank; changed rarity in",changed)
PY
