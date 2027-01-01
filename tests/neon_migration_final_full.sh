#!/bin/bash
# Optional final integrated rerun of every previous shipped test file; assertions
# come from the current release (new probability expectations), runtime from ZIP.
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT="$PWD"
RELEASE="$(realpath "${1:-../release-1190-candidate/Worldbound-RPG-Engine-v1.19.0.zip}")"
PREVIOUS="$(realpath "${2:-../Worldbound-RPG-Engine-v1.18.0.zip}")"
OUT="$ROOT/test-output/1190/old-regression-final-full"; mkdir -p "$OUT"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
unzip -q "$RELEASE" -d "$TMP"
SNAP="$TMP/Worldbound-RPG-Engine-v1.19.0"; COUNT="${WB_FINAL_SHARDS:-3}"
export ROOT OUT PREVIOUS COUNT
.venv/bin/python - <<'PY'
import os,zipfile,xml.etree.ElementTree as ET,collections
from pathlib import Path
root=Path(os.environ['ROOT']);out=Path(os.environ['OUT']);count=int(os.environ['COUNT'])
with zipfile.ZipFile(os.environ['PREVIOUS']) as z:
    files=sorted({n.split('/')[-1] for n in z.namelist() if '/tests/test_' in n and n.endswith('.py')})
durations=collections.Counter()
for p in root.glob('test-output/1190/old-regression-broad/shard*.xml'):
    for node in ET.parse(p).getroot().iter('testcase'):durations[node.attrib['classname'].split('.')[-1]+'.py']+=float(node.attrib['time'])
for p in root.glob('test-output/1180/old-regression-broad/shard*.xml'):
    for node in ET.parse(p).getroot().iter('testcase'):
        f=node.attrib['classname'].split('.')[-1]+'.py'
        if f not in durations:durations[f]=float(node.attrib['time'])
groups=[[] for _ in range(count)];sums=[0]*count
for f in sorted(files,key=lambda f:(-durations.get(f,30),f)):
    assert (root/'tests'/f).exists(),f
    i=min(range(count),key=lambda j:sums[j]);groups[i].append('tests/'+f);sums[i]+=durations.get(f,30)
for i,g in enumerate(groups):(out/f'shard{i}.files').write_text('\n'.join(g)+'\n')
print('Final full test files:',len(files),'shards',count,'historical estimates',sums)
PY
pids=()
for ((i=0;i<COUNT;i++)); do
  ( WORK="$TMP/shard$i"; mkdir -p "$WORK/data"; cp -R "$SNAP/modules" "$WORK/modules"; cp -R "$SNAP/workflows" "$WORK/workflows"
    export UD_DATA="$WORK/data" WB_MODULES="$WORK/modules" UD_WORKFLOWS="$WORK/workflows" PYTHONPATH="$SNAP/backend"
    mapfile -t files < "$OUT/shard$i.files"
    set +e; "$ROOT/.venv/bin/python" -m pytest -q "${files[@]}" --junitxml="$OUT/shard$i.xml" >"$OUT/shard$i.log" 2>&1; status=$?; echo "$status" > "$OUT/shard$i.exit"; exit "$status"
  ) & pids+=("$!")
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1;done
for file in "$OUT"/shard*.log;do tail -n 12 "$file";done
exit "$rc"
