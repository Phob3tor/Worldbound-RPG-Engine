"""Deterministic policy, exact decimals, pity, and migration regression."""
from collections import Counter
import copy
import random
from types import SimpleNamespace
import pytest
from ud.recruitment import compile_policy,policy,roll_rank,seeded_rank,resolve_roll,TOTAL,SCALE
from ud.content import module_scope,read
from ud.rpg import foundation
from ud import pity

EXPECTED={
    "standard":[65,30,5,0,0,0],"elite":[0,65,30,5,0,0],
    "rare":[0,0,80,20,0,0],"epic":[0,0,0,85,15,0],
    "legendary":[0,0,0,0,90,10],"mythic":[0,0,0,0,0,100],
}
TARGETS={"standard":3,"elite":4,"rare":4,"epic":5,"legendary":6}
LIMITS={"standard":30,"elite":25,"rare":20,"epic":15,"legendary":12}

def test_exact_boundaries_and_new_token_rules():
    class Ticket:
        def __init__(self,n):self.n=n
        def randrange(self,n):assert n==TOTAL;return self.n
    with module_scope("underworld-dynasty"):
        policies=policy()
        for token,row in EXPECTED.items():
            rule=policies[token]
            assert list(rule.chances().values())==row
            offset=0
            for rank,pct in enumerate(row,1):
                if pct:
                    assert roll_rank(token,Ticket(offset),policies)==rank
                    assert roll_rank(token,Ticket(offset+pct*SCALE-1),policies)==rank
                offset+=pct*SCALE
            assert offset==TOTAL
            assert all(rule.minimum<=seeded_rank(seed,token,policies)<=rule.maximum for seed in range(500))
        assert foundation(117,"mythic")["rank"]==6
        with pytest.raises(ValueError,match="cannot be overridden"):foundation(117,"standard",{"rank":6})
        assert foundation(117,overrides={"rank":6})["rank"]==6 # authored helper, no actual token
        # The sanctioned Sandbox Custom path still allows an explicit rank.
        assert foundation(117,"custom",{"rank":6})["rank"]==6

def test_pity_same_stream_limits_and_guaranteed_next_odds():
    with module_scope("underworld-dynasty"):
        policies=policy()
        for token,target in TARGETS.items():
            limit=LIMITS[token]
            low=next(i for i in range(1000) if seeded_rank(i,token,policies)<target)
            hit=next(i for i in range(1000) if seeded_rank(i,token,policies)==target)
            misses=0
            for i in range(limit-1):
                rank,forced,misses=resolve_roll(low,token,misses,True,policies)
                assert rank<target and not forced and misses==i+1
            rank,forced,misses=resolve_roll(low,token,misses,True,policies)
            assert rank==target and forced and misses==0
            rank,forced,misses=resolve_roll(hit,token,limit-1,True,policies)
            assert rank==target and not forced and misses==0
            assert resolve_roll(low,token,limit-1,False,policies)[2]==limit-1
        a=SimpleNamespace(game_mode="progression",settings={"pity_counts":{"standard":29,"elite":24}})
        v=pity.view(a)
        assert v["tokens"]["standard"]["probabilities"]["3"]==5
        assert v["tokens"]["standard"]["next_probabilities"]["3"]==100
        assert v["rules"]["elite"]["misses"]==24
        low=next(i for i in range(1000) if seeded_rank(i,"standard",policies)<3)
        base,forced=pity.roll(a,low,"standard",policies)
        assert forced and base["rank"]==base["original_rank"]==3
        assert a.settings["pity_counts"]["standard"]==0 and a.settings["pity_counts"]["elite"]==24
        before=copy.deepcopy(a.settings)
        a.game_mode="sandbox"
        assert not pity.view(a)["tokens"]["standard"]["protection_active"]
        a.settings=before
        base,forced=pity.roll(a,low,"standard",policies)
        assert not forced and base["rank"]<3 and a.settings==before

def prog():
    with module_scope("underworld-dynasty"):return read("progression")
def test_decimal_precision_and_config_failure_closed():
    p=prog();r=p["recruitment"]["rarity_probabilities"]["standard"]
    r.update({"1":64.333333333,"2":30.666666667,"3":5})
    x=compile_policy(p,range(1,7))
    assert x["standard"].weights[0][1]==64_333_333_333 and sum(v for _,v in x["standard"].weights)==TOTAL
    assert x["standard"].chances()=={"1":64.333333333,"2":30.666666667,"3":5,"4":0,"5":0,"6":0}
    assert x["standard"].chances(3)["3"]==100
    with pytest.raises(ValueError,match="exactly 100"):r["1"]=64.3;compile_policy(p,range(1,7))
    mutations=[
        lambda p:p.pop("recruitment"),
        lambda p:p["recruitment"]["rarity_probabilities"].pop("rare"),
        lambda p:p["recruitment"]["rarity_probabilities"].update({"invalid":{}}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"7":0}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"1":-1,"2":96}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"1":float("nan")}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"1":True}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"1":64.9999999999,"2":30.0000000001}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({"1":64,"4":1}),
        lambda p:p["recruitment"]["rarity_probabilities"]["standard"].update({str(i):0 for i in range(1,7)}),
        lambda p:p["pity"].update({"standard":[30,5]}),
        lambda p:p["pity"].update({"legendary":[12,4]}),
        lambda p:p["pity"].update({"mythic":[2,6]}),
        lambda p:p["pity"].update({"standard":[0,3]}),
    ]
    for mutate in mutations:
        broken=prog();mutate(broken)
        with pytest.raises(ValueError,match="Recruitment:"):compile_policy(broken,range(1,7))

def test_future_authored_token_and_policy_scales_with_world():
    p=prog();ids=list(EXPECTED)+["exalted"]
    p["token_definitions"]=[{"id":k,"name":k.title(),"min_rank":i+1} for i,k in enumerate(ids)]
    table=p["recruitment"]["rarity_probabilities"]
    for row in table.values():row["7"]=0
    table["exalted"]={str(i):100 if i==7 else 0 for i in range(1,8)}
    x=compile_policy(p,range(1,8))
    assert roll_rank("exalted",random.Random(1),x)==7
    assert x["standard"].maximum==3
    with pytest.raises(ValueError,match="unknown token"):roll_rank("invalid",random.Random(1),x)

def test_nonrarity_seed_independence_preserved():
    with module_scope("underworld-dynasty"):
        for seed in (0,1,117,1291):
            # For identical seed and rank, authored custom has the same
            # demographic/trait/potential RNG and all other stored base fields.
            rolled=foundation(seed,"standard")
            explicit=foundation(seed,"custom",{"rank":rolled["rank"]})
            assert rolled==explicit
