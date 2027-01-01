#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
COUNT=${WB_TEST_SHARDS:-4}
mkdir -p test-output/1130/final
mapfile -t FILES < <(find tests -maxdepth 1 -name 'test_*.py' | sort)
pids=()
for ((i=0;i<COUNT;i++)); do
    file_list=()
    for ((j=i;j<${#FILES[@]};j+=COUNT)); do file_list+=("${FILES[j]}"); done
    echo "${file_list[@]}" > "test-output/1130/final/shard$i.files"
    (
        DATA="$(mktemp -d)"
        trap 'rm -rf "$DATA"' EXIT
        cp -R modules "$DATA/modules"
        set +e
        PYTHONPATH=backend UD_DATA="$DATA" WB_MODULES="$DATA/modules" .venv/bin/python -m pytest -q "${file_list[@]}" >"test-output/1130/final/shard$i.log" 2>&1
        status=$?
        echo "$status" >"test-output/1130/final/shard$i.exit"
        exit "$status"
    ) & pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
tail -n 8 test-output/1130/final/shard*.log
exit "$rc"
