#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend UD_DATA="$(mktemp -d)" WB_GEAR_BROWSER_URL=http://127.0.0.1:18094
export WB_MODULES="$UD_DATA/modules"
cp -R modules "$WB_MODULES"
# Deterministic isolated, disposable fixture; grant only in this test database.
.venv/bin/python - <<'PY'
from ud.auth import ph
from ud.db import migrate,Session,Account,Entry,uid
from ud.content import module_scope
from ud.gear_rules import roll_gear
from ud.generation_settings import default_generation_settings
migrate()
with module_scope("underworld-dynasty"),Session() as db:
    a=Account(username="wb-gear-requirements",password=ph.hash("test-password-123"),display="Gear requirements test",module_id="underworld-dynasty",game_mode="sandbox",settings=default_generation_settings(),training=1000,points=1000)
    db.add(a);db.flush()
    item=None
    for seed in range(1,10000):
        candidate=roll_gear(seed,enemy_rank=1,level=1)
        if candidate["requirements"].get("classes") and set(candidate["requirements"])=={"classes"}:
            item=candidate;break
    assert item is not None
    id=uid();item.update({"id":id,"generation":{"status":"complete"},"source":{"mode":"arena","rank":1,"level":1}})
    db.add(Entry(id=id,owner=a.id,kind="gear",name=item["name"],data=item));db.commit()
PY
.venv/bin/python -m uvicorn ud.main:app --host 127.0.0.1 --port 18094 >"$UD_DATA/game.log" 2>&1 & G=$!
trap 'kill "$G" 2>/dev/null || true' EXIT
for i in {1..100}; do if curl -sf "$WB_GEAR_BROWSER_URL/api/health" >/dev/null; then break; fi; sleep .5; done
if ! curl -sf "$WB_GEAR_BROWSER_URL/api/health" >/dev/null; then cat "$UD_DATA/game.log";exit 1;fi
node tests/worldbound_gear_requirements_browser.mjs || { tail -100 "$UD_DATA/game.log"; exit 1; }
