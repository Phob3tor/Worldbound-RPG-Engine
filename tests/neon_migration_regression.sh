#!/bin/bash
# Runs shipped v1.18 tests against the authentic old release with its 20 catalogs.
# Optional WB_REG_BACKEND_TREE may supply a compatible frozen pre-change backend.
# Final updated-runtime checks use neon_migration_final.sh instead.
# Environment WB_REG_PHASE selects smoke, broad, or targeted (shared source domains).
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
BASEZIP="$(realpath "${1:-../Worldbound-RPG-Engine-v1.18.0.zip}")"
OUT="$ROOT/test-output/1190/old-regression-${WB_REG_PHASE:-broad}"
mkdir -p "$OUT"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
unzip -q "$BASEZIP" -d "$TMP"
SNAP="$TMP/Worldbound-RPG-Engine-v1.18.0"
if [[ -n "${WB_REG_BACKEND_TREE:-}" ]];then
  cp -R "$WB_REG_BACKEND_TREE/backend/." "$SNAP/backend/"
  cp -R "$WB_REG_BACKEND_TREE/migrations/." "$SNAP/migrations/"
fi

# Record source hashes so later edits cannot be mistaken for this exact test snapshot.
(cd "$SNAP";find backend migrations -type f -name '*.py' -print0 | sort -z | xargs -0 sha256sum) > "$OUT/source.sha256"
COUNT="${WB_TEST_SHARDS:-3}"
export WB_REG_PHASE="${WB_REG_PHASE:-broad}" COUNT SNAP ROOT OUT
"$ROOT/.venv/bin/python" - <<'PY'
import os,glob,re,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
snap=Path(os.environ['SNAP']);out=Path(os.environ['OUT']);root=Path(os.environ['ROOT']);n=int(os.environ['COUNT']);phase=os.environ['WB_REG_PHASE']
files=list(snap.glob('tests/test_*.py'));files={p.name for p in files}
# Keep source-level old tests unchanged. Smoke covers all old catalogs plus generic
# compatibility, operations and HP-free paths; targeted covers shared surfaces likely touched.
if phase=='smoke':
    suffixes='midnight_legacy_noop grand_debate_release great_expedition_release celestial_release worldbound_world tides_core arena_characters arcane_characters olympus galactic_dominion ascendant_core ashes_core wild_core microcosmos_core frontier_core dream_core midnight_core celestial_core grand_debate_core embers_core great_expedition_core horror_content rpg'.split()
elif phase=='targeted':
    suffixes='combat_report combat_effects battle_effects extended_combat resource_extensions parallel_combat encounter_rules operations environment_hazards team_support duels_temporal art_direction compact_enemy_pool bulk_asset_continuation global_art species_portrait_pipeline species_visual_content identity_costumes individualization intellectual_identity personal_background worldbound_130_portable worldbound_backup discovery_museum expedition_journeys workflows flux_settings recruitment_bio_retry generation_timing module_generation mission_backgrounds last_broadcast_art broadcast_productions broadcast_identity'.split()
elif phase=='final':
    suffixes='operations encounter_rules extended_combat resource_extensions art_direction species_portrait_pipeline identity_costumes rpg relationships awakening_chronicle expedition_identity discovery_museum expedition_journeys worldbound_130_portable recruitment_bio_retry global_art bulk_asset_continuation compact_enemy_pool last_broadcast_art broadcast_productions broadcast_identity'.split()
elif phase=='identity':
    suffixes='relationships awakening_chronicle expedition_identity celestial_identity midnight_identity dream_identity regional_campaign scenario_paths'.split()
elif phase=='broad':suffixes=None
else:raise ValueError(phase)
if suffixes is not None:files&={f'test_{s}.py' for s in suffixes}
durations=Counter()
for p in root.glob('test-output/1180/old-regression-broad/shard*.xml'):
    for node in ET.parse(p).getroot().iter('testcase'):
        durations[node.attrib['classname'].split('.')[-1]+'.py']+=float(node.attrib['time'])
shards=[[] for _ in range(n)];totals=[0]*n
for p in sorted(files,key=lambda p:(-durations.get(p,15),p)):
    i=min(range(n),key=lambda j:totals[j]);shards[i].append('tests/'+p);totals[i]+=durations.get(p,15)
for i,shard in enumerate(shards):(out/f'shard{i}.files').write_text('\n'.join(shard)+'\n')
print(f'{phase}: {len(files)} shipped test files, {n} shards, historical estimates',totals)
PY
pids=()
for ((i=0;i<COUNT;i++)); do
    (
        TMP_DATA="$TMP/shard$i"
        mkdir -p "$TMP_DATA/data"
        cp -R "$SNAP/modules" "$TMP_DATA/modules"
        cp -R "$SNAP/workflows" "$TMP_DATA/workflows"
        export UD_DATA="$TMP_DATA/data" WB_MODULES="$TMP_DATA/modules" UD_WORKFLOWS="$TMP_DATA/workflows" PYTHONPATH="$SNAP/backend"
        cd "$SNAP"
        mapfile -t FILES < "$OUT/shard$i.files"
        set +e
        "$ROOT/.venv/bin/python" -m pytest -q "${FILES[@]}" --junitxml="$OUT/shard$i.xml" >"$OUT/shard$i.log" 2>&1
        status=$?
        echo "$status" > "$OUT/shard$i.exit"
        exit "$status"
    ) & pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
for file in "$OUT"/shard*.log;do tail -n 8 "$file";done
exit "$rc"
