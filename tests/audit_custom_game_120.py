"""100k actual integer-ticket Custom rolls per token per module, all 21 worlds."""
import hashlib,json,math,random,sys
from collections import Counter
from pathlib import Path
from ud.recruitment import compile_policy,roll_rank,resolve_roll,seeded_rank
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"test-output/custom-recruitment-120-audit.json"
N=100000
report={"draws_per_token_per_module":N,"modules":{},"total":0}
# Every table tests noncanonical weights, decimal percentages and extremes.
ROWS={"standard":[0,0,0,0,0,100],"elite":[15.25,8.5,26.25,0,50,0],"rare":[100,0,0,0,0,0],"epic":[5.125,0,24.875,0,32.5,37.5],"legendary":[0,55.55,0,44.45,0,0],"mythic":[10,20,30,0,0,40]}
for f in sorted((ROOT/"modules").glob("*/content/progression.json")):
    mid=f.parents[1].name
    data=json.loads(f.read_text());rarity=json.loads(f.with_name("rarity.json").read_text())
    token_rows={}
    for token,row in ROWS.items():
        data["recruitment"]["rarity_probabilities"][token]={str(i+1):x for i,x in enumerate(row)}
    data["pity"]={k:{"enabled":len([x for x in row if x])>1,"limit":3,"rank":max(i+1 for i,x in enumerate(row) if x),"reset_on_success":False} for k,row in ROWS.items()}
    policy=compile_policy(data,[x["rank"] for x in rarity],custom=True)
    for token,row in ROWS.items():
        seed=int.from_bytes(hashlib.sha256((mid+"/"+token).encode()).digest()[:8],"big")
        rng=random.Random(seed)
        counts=Counter(roll_rank(token,rng,policy) for _ in range(N))
        for rank,percent in enumerate(row,1):
            exp=N*percent/100;observed=counts[rank]
            if percent in (0,100):assert observed==exp,(mid,token,rank)
            else:assert abs(observed-exp)<=6*math.sqrt(exp*(1-percent/100)),(mid,token,rank,observed)
        rule=policy[token]
        if rule.pity_enabled:
            high=next(i for i in range(2000) if seeded_rank(i,token,policy)==rule.pity_rank)
            low=next(i for i in range(2000) if seeded_rank(i,token,policy)<rule.pity_rank)
            assert resolve_roll(high,token,0,True,policy)==(rule.pity_rank,False,1)
            assert resolve_roll(high,token,1,True,policy)==(rule.pity_rank,False,2)
            assert resolve_roll(low,token,2,True,policy)==(rule.pity_rank,True,0)
        token_rows[token]={"configured":rule.chances(),"observed":{str(i):counts[i] for i in range(1,7)}}
        report["total"]+=N
    report["modules"][mid]=token_rows
    print("PASS",mid,N*len(ROWS),"Custom draws + periodic pity threshold",flush=True)
assert len(report["modules"])==21
OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2)+"\n")
print("PASS",report["total"],"actual Custom rank draws, all 21 module schemas",flush=True)
