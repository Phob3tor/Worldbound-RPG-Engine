"""Generate natural ranked-token states for a true release baseline comparison."""
import json,sys
from ud.module_registry import discover
from ud.content import module_scope
from ud.rpg import foundation
from ud.progression import TOKENS
skip={"neon_divide"}
results={}
for mid,record in discover().items():
    if mid in skip:continue
    assert record["valid"],record["errors"]
    with module_scope(mid):
        samples=[]
        for token in TOKENS:
            for seed in (0,1,71,417):
                base=foundation(seed,token)
                samples.append({"token":token,"seed":seed,"state":base})
        results[mid]=samples
    print("sampled",mid,flush=True)
assert len(results)==20
with open(sys.argv[1],"w") as f:json.dump(results,f,ensure_ascii=False)
