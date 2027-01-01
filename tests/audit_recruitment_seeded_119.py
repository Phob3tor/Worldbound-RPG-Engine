"""Audit the exact per-request seed path, distributing samples over all worlds."""
from collections import Counter
import json,math,random
from pathlib import Path
from ud.recruitment import compile_policy,resolve_roll
from test_recruitment_119 import EXPECTED
root=Path(__file__).resolve().parents[1]
policies=[]
for p in sorted((root/"modules").glob("*/content/progression.json")):
    profiles=json.loads(p.read_text());ranks=json.loads(p.with_name("rarity.json").read_text())
    policies.append(compile_policy(profiles,[r["rank"] for r in ranks]))
assert len(policies)==21
N=100000
rng=random.Random(119021)
report={}
for token,row in EXPECTED.items():
    counts=Counter()
    for i in range(N):
        # Same per-request independent seed distribution as real recruitment.
        rank,forced,misses=resolve_roll(rng.randrange(2147483648),token,0,False,policies[i%len(policies)])
        assert not forced and misses==0
        counts[rank]+=1
    for rank,pct in enumerate(row,1):
        expected=N*pct/100;observed=counts[rank]
        if pct in (0,100):assert observed==expected
        else:assert abs(observed-expected)<=6*math.sqrt(expected*(1-pct/100))
    report[token]={str(r):counts[r] for r in range(1,7)}
    print("PASS exact per-request seed path",token,report[token],flush=True)
(root/"test-output/recruitment-119-seeded-audit.json").write_text(json.dumps({"total":N*len(EXPECTED),"module_count":21,"counts":report},indent=2)+"\n")
print("PASS",N*len(EXPECTED),"independent actual seeded recruitment requests",flush=True)
