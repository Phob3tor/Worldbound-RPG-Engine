"""List all modules and diagnostics; exit nonzero if any module is invalid."""
from ud.module_registry import discover
import json
records=discover(force=True)
for id,m in records.items():
    print(id, "OK" if m["valid"] else "INVALID",json.dumps(m.get("counts",{})))
    for e in m["errors"]:print(" -",e)
raise SystemExit(0 if records and all(m["valid"] for m in records.values()) else 1)
