#!/bin/bash
# Focused current tests against genuine extracted candidate runtime/all 21 catalogs.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; RELEASE="$(realpath "${1:-../release-1190-candidate/Worldbound-RPG-Engine-v1.19.0.zip}")"
OUT="$ROOT/test-output/1190/old-regression-final-candidate"; mkdir -p "$OUT"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
unzip -q "$RELEASE" -d "$TMP"
SNAP="$TMP/Worldbound-RPG-Engine-v1.19.0"
# Independent per-shard modules/workflows and DB, run current test expectations with packaged runtime.
GROUPS0='operations encounter_rules extended_combat resource_extensions relationships expedition_identity discovery_museum expedition_journeys last_broadcast_combat last_broadcast_world broadcast_productions carnival_combat carnival_world carnival_performances'
GROUPS1='art_direction art_rules species_portrait_pipeline identity_costumes recruitment_bio_retry global_art bulk_asset_continuation compact_enemy_pool last_broadcast_art last_broadcast_identity carnival_identity'
GROUPS2='rpg mastery_pity worldbound_110 worldbound_130_portable module_economy wild_dominion_balance carnival_release awakening_chronicle'
pids=()
for i in 0 1 2;do
  ( WORK="$TMP/shard$i"; mkdir -p "$WORK/data"; cp -R "$SNAP/modules" "$WORK/modules"; cp -R "$SNAP/workflows" "$WORK/workflows"
    export UD_DATA="$WORK/data" WB_MODULES="$WORK/modules" UD_WORKFLOWS="$WORK/workflows" PYTHONPATH="$SNAP/backend"
    names=GROUPS$i; files=(); for suffix in ${!names};do files+=("tests/test_$suffix.py");done
    set +e; "$ROOT/.venv/bin/python" -m pytest -q "${files[@]}" --junitxml="$OUT/shard$i.xml" >"$OUT/shard$i.log" 2>&1; status=$?; echo "$status" > "$OUT/shard$i.exit"; exit "$status"
  ) & pids+=("$!")
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1;done
for file in "$OUT"/shard*.log;do tail -n 10 "$file";done
exit "$rc"
