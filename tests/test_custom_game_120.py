"""Exact Custom Game validation and server-side recruitment semantics."""
from copy import deepcopy
from types import SimpleNamespace
import random
import pytest
from ud.content import module_scope
from ud.custom_game import defaults,make_record,validate_record,validate_rules,snapshot,initial_grant,effective_rules
from ud.progression import is_custom,is_progression
from ud.recruitment import policy,compile_policy,resolve_roll,roll_rank,seeded_rank,TOTAL
from ud.pity import roll,view

def custom(rules=None):
    return SimpleNamespace(game_mode="custom",settings={"custom_game":make_record(rules)})

def pointmass(rules,token,rank):
    rows=rules["recruitment"];row=rows["rarity_probabilities"][token]
    rows["rarity_probabilities"][token]={k:100 if int(k)==rank else 0 for k in row}
    rows["pity"][token].update(enabled=False,rank=rank)
    return rules

def test_defaults_match_module_and_custom_can_reverse_all_token_bands():
    with module_scope("underworld-dynasty"):
        d=defaults();assert validate_rules(d)==d
        assert d["recruitment"]["rarity_probabilities"]["standard"]=={"1":65,"2":30,"3":5,"4":0,"5":0,"6":0}
        a=custom(pointmass(pointmass(deepcopy(d),"standard",6),"mythic",1))
        assert is_custom(a) and is_progression(a) and snapshot(a)["revision"]==1
        assert policy(a)["standard"].maximum==6 and policy(a)["mythic"].minimum==1
        b,f=roll(a,81,"standard");assert b["rank"]==b["original_rank"]==6 and not f
        b,f=roll(a,81,"mythic");assert b["rank"]==1 and not f
        assert view(a)["tokens"]["standard"]["probabilities"]["6"]==100
        assert policy()["standard"].maximum==3 and policy()["mythic"].minimum==6
        assert effective_rules(SimpleNamespace(game_mode="sandbox",settings=a.settings)) is None
        assert effective_rules(SimpleNamespace(game_mode="progression",settings=a.settings)) is None
        assert validate_record(a.settings["custom_game"])==a.settings["custom_game"]

def test_probability_validation_exact_zero_hundred_decimal_and_illegal_pity():
    with module_scope("underworld-dynasty"):
        r=defaults();rr=r["recruitment"];rr["rarity_probabilities"]["standard"]={"1":64.333333333,"2":30.666666667,"3":0,"4":0,"5":0,"6":5}
        rr["pity"]["standard"].update(rank=6)
        norm=validate_rules(r)
        assert norm["recruitment"]["rarity_probabilities"]["standard"]==rr["rarity_probabilities"]["standard"]
        broken=[
            lambda z:z["recruitment"]["rarity_probabilities"]["standard"].update({"1":-1,"2":96}),
            lambda z:z["recruitment"]["rarity_probabilities"]["standard"].update({"1":64.3}),
            lambda z:z["recruitment"]["rarity_probabilities"]["standard"].update({"7":0}),
            lambda z:z["recruitment"]["rarity_probabilities"].update({"imaginary":{}}),
            lambda z:z["recruitment"]["rarity_probabilities"].pop("elite"),
            lambda z:z["recruitment"]["rarity_probabilities"]["standard"].update({"1":True}),
            lambda z:z["recruitment"]["rarity_probabilities"]["standard"].update({"1":float("inf")}),
            lambda z:z["recruitment"]["pity"]["standard"].update(rank=4),
            lambda z:z["recruitment"]["pity"]["standard"].update(limit=0),
            lambda z:z["recruitment"]["pity"]["standard"].update(reset_on_success=1),
            lambda z:z["recruitment"]["pity"].pop("standard"),
            lambda z:z["starter"]["tokens"].update(standard=-1),
            lambda z:z["starter"].update(points=1000001),
            lambda z:z["starter"]["tokens"].update(imaginary=10),
            lambda z:z.update({"mode":"sandbox"}),
        ]
        for change in broken:
            value=deepcopy(r);change(value)
            with pytest.raises(ValueError):validate_rules(value)
        # A disabled guarantee does not constrain probabilities; enabling
        # it while it points to an impossible target is rejected.
        rr["pity"]["standard"].update(rank=4,enabled=False)
        assert validate_rules(r)["recruitment"]["pity"]["standard"]["rank"]==4
        rr["pity"]["standard"]["enabled"]=True
        with pytest.raises(ValueError,match="positive"):validate_rules(r)

def test_custom_pity_reset_vs_periodic_and_paused_counter():
    with module_scope("underworld-dynasty"):
        r=defaults();r["recruitment"]["rarity_probabilities"]["standard"]={"1":65,"2":0,"3":0,"4":0,"5":0,"6":35}
        rule=r["recruitment"]["pity"]["standard"];rule.update(enabled=True,limit=3,rank=6,reset_on_success=True)
        a=custom(r);p=policy(a)
        low=next(i for i in range(1000) if seeded_rank(i,"standard",p)==1)
        high=next(i for i in range(1000) if seeded_rank(i,"standard",p)==6)
        assert resolve_roll(low,"standard",0,True,p)==(1,False,1)
        assert resolve_roll(high,"standard",1,True,p)==(6,False,0)
        assert resolve_roll(low,"standard",2,True,p)==(6,True,0)
        rule["reset_on_success"]=False
        b=custom(r);p=policy(b)
        assert resolve_roll(high,"standard",1,True,p)==(6,False,2)
        assert resolve_roll(low,"standard",2,True,p)==(6,True,0)
        assert resolve_roll(high,"standard",2,True,p)==(6,False,0)
        b.settings["pity_counts"]={"standard":2}
        v=view(b);assert v["tokens"]["standard"]["next_probabilities"]["6"]==100
        assert v["rules"]["standard"]["reset_on_success"] is False
        b.settings["pity_enabled"]=False
        base,f=roll(b,low,"standard");assert base["rank"]==1 and not f and b.settings["pity_counts"]=={"standard":2}
        b.settings["pity_enabled"]=True
        rule["enabled"]=False;b.settings["custom_game"]=make_record(r)
        base,f=roll(b,low,"standard");assert base["rank"]==1 and not f and b.settings["pity_counts"]=={"standard":2}
        assert not view(b)["tokens"]["standard"]["protection_active"]

def test_immutable_rule_snapshots_and_starter_grant():
    with module_scope("underworld-dynasty"):
        d=defaults();d["starter"]["tokens"]["standard"]=17;d["starter"]["points"]=23
        a=custom(d);s=snapshot(a)
        assert initial_grant(a)["tokens"]["standard"]==17
        s["rules"]["starter"]["tokens"]["standard"]=1
        assert snapshot(a)["rules"]["starter"]["tokens"]["standard"]==17
        a.settings["custom_game"]["rules"]["starter"]["tokens"]["standard"]=8
        assert initial_grant(a)["tokens"]["standard"]==17
        assert snapshot(a)["rules"]["starter"]["tokens"]["standard"]==8
        with module_scope("modern-horror"):
            with pytest.raises(ValueError,match="different module"):validate_record(a.settings["custom_game"])

def test_future_module_tokens_and_rank_count_are_not_fixed():
    # A hypothetical module has seven ranks and a seventh authored token;
    # every token may freely select a rank outside its canonical module band.
    tokens=("standard","elite","rare","epic","legendary","mythic","exalted")
    progression={"token_definitions":[{"id":k,"min_rank":i+1} for i,k in enumerate(tokens)],
        "recruitment":{"rarity_probabilities":{k:{str(i):100 if i==7-j else 0 for i in range(1,8)} for j,k in enumerate(tokens)}},
        "pity":{k:{"enabled":False,"limit":1,"rank":7-j,"reset_on_success":False} for j,k in enumerate(tokens)}}
    p=compile_policy(progression,range(1,8),custom=True);rng=random.Random(3)
    assert roll_rank("standard",rng,p)==7 and roll_rank("exalted",rng,p)==1
    with pytest.raises(ValueError,match="unknown token"):roll_rank("invalid",rng,p)
