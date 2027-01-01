"""100,000 actual rank-resolver draws per token per installed module."""
import json,sys,random,math,time,hashlib
from pathlib import Path
from collections import Counter
from ud.recruitment import compile_policy,roll_rank,seeded_rank,resolve_roll
from test_recruitment_119 import EXPECTED,LIMITS,TARGETS
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"test-output/recruitment-119-audit.json"
N=100000
report={"draws_per_token_per_module":N,"modules":{},"total":0}
for p in sorted((ROOT/"modules").glob("*/content/progression.json")):
    mid=p.parents[1].name
    data=json.loads(p.read_text());rarity=json.loads(p.with_name("rarity.json").read_text())
    policies=compile_policy(data,[r["rank"] for r in rarity]);result={}
    assert set(policies)==set(EXPECTED),mid
    for token,row in EXPECTED.items():
        rule=policies[token]
        assert list(rule.chances().values())==row,(mid,token)
        seed=int.from_bytes(hashlib.sha256((mid+"/"+token).encode()).digest()[:8],"big")
        rng=random.Random(seed)
        counts=Counter(roll_rank(token,rng,policies) for _ in range(N))
        assert sum(counts.values())==N
        # Zero-probability ranks cannot occur, including on exact bucket
        # boundary; statistical check uses conservative 6-sigma deviation,
        # not probabilistic proof of the strict rank bands.
        for rank,percent in enumerate(row,1):
            observed=counts[rank];exp=N*percent/100
            if percent in (0,100):assert observed==exp,(mid,token,rank,observed)
            else:assert abs(observed-exp)<=6*math.sqrt(exp*(1-percent/100)),(mid,token,rank,observed,exp)
        pity=None
        if token in TARGETS:
            target=TARGETS[token];limit=LIMITS[token]
            assert rule.pity_rank==target and rule.pity_limit==limit
            low=next(i for i in range(1000) if seeded_rank(i,token,policies)<target)
            misses=0
            for step in range(limit):
                rank,forced,misses=resolve_roll(low,token,misses,True,policies)
                assert rule.allowed(rank)
                if step+1<limit:assert not forced and rank<target and misses==step+1
                else:assert forced and rank==target and misses==0
            pity={"limit":limit,"guaranteed_rank":target,"forced_at":limit}
        result[token]={"counts":{str(r):counts[r] for r in range(1,7)},"pity":pity}
        report["total"]+=N
    report["modules"][mid]=result
    print("PASS",mid,N*len(EXPECTED),"actual rolls + pity boundary sequences",flush=True)
assert len(report["modules"])==21, f"Expected all 21 modules, got {len(report['modules'])}"
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(report,indent=2)+"\n")
print("PASS",report["total"],"actual rank draws; all 21 module distributions and pity bands",flush=True)
