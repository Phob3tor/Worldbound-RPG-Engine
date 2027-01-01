#!/bin/bash
# Focused current tests against genuine extracted candidate runtime/all 21 catalogs.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; RELEASE="$(realpath "${1:-../release-1200-candidate/Worldbound-RPG-Engine-v1.20.0.zip}")"
OUT="$ROOT/test-output/1200/old-regression-final-candidate"; mkdir -p "$OUT"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
unzip -q "$RELEASE" -d "$TMP"
SNAP="$TMP/Worldbound-RPG-Engine-v1.20.0"
# Independent per-shard modules/workflows and DB, run current test expectations with packaged runtime.
GROUPS0='rpg mastery_pity worldbound_130_portable module_economy relationships awakening_chronicle neon_implants carnival_performances expedition_journeys operations encounter_rules'
GROUPS1='art_direction art_rules flux_settings llm_management workflows generation_timing global_art bulk_asset_continuation compact_enemy_pool species_portrait_pipeline species_visual_content identity_costumes recruitment_bio_retry microcosmos_core neon_identity last_broadcast_art'
pids=()
for i in 0 1;do
  ( WORK="$TMP/shard$i"; mkdir -p "$WORK/data"; cp -R "$SNAP/modules" "$WORK/modules"; cp -R "$SNAP/workflows" "$WORK/workflows"
    export UD_DATA="$WORK/data" WB_MODULES="$WORK/modules" UD_WORKFLOWS="$WORK/workflows" PYTHONPATH="$SNAP/backend"
    names=GROUPS$i; files=(); for suffix in ${!names};do files+=("tests/test_$suffix.py");done
    set +e; "$ROOT/.venv/bin/python" -m pytest -vv --tb=short "${files[@]}" --junitxml="$OUT/shard$i.xml" >"$OUT/shard$i.log" 2>&1; status=$?; echo "$status" > "$OUT/shard$i.exit"; exit "$status"
  ) & pids+=("$!")
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1;done
for file in "$OUT"/shard*.log;do tail -n 10 "$file";done
exit "$rc"
