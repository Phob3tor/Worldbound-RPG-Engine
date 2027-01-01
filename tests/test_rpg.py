from collections import Counter
import copy
from ud.rpg import foundation,finalize,local_bio,stats,promote,add_xp,slots
from ud.content import abilities,ranks,classes
from ud.combat import make_battle,simulate
def char(seed,rank=3,level=1):
    b=foundation(seed,"custom",{"rank":rank});b["level"]=level;s=finalize(b,local_bio(b))
    return {"name":s["identity"]["first_name"],"state":s}
def test_seed_and_distribution():
    assert foundation(123)==foundation(123)
    counts=Counter(foundation(i)["rank"] for i in range(1000));assert sum(counts.values())==1000
    assert 590<counts[1]<710 and 245<counts[2]<355 and 20<counts[3]<80
    assert counts[4]==counts[5]==counts[6]==0
    print(dict(counts))
def test_random_gender_distribution_and_overrides():
    counts=Counter(foundation(i)["gender"] for i in range(10000))
    assert 4700 < counts["female"] < 5100
    assert 4700 < counts["male"] < 5100
    assert 150 < counts["nonbinary"] < 250
    for i in range(100):
        for gender in ("female","male"):
            assert foundation(i,gender)["gender"] == gender
        assert foundation(i,"custom",{"gender":"nonbinary"})["gender"] == "nonbinary"
        # Demographics do not change the rank or class chosen for the same seed.
        base=foundation(i)
        custom=foundation(i,overrides={"gender":"nonbinary"})
        assert (base["rank"],base["archetype"],base["aptitude"],base["growth"]) == (custom["rank"],custom["archetype"],custom["aptitude"],custom["growth"])
    print(dict(counts))
def test_promotion():
    b=char(7,1,20)["state"];old=stats(b);identity=copy.deepcopy(b["identity"]);promote(b)
    assert b["rank"]==2 and b["original_rank"]==1 and b["level"]==20 and b["identity"]==identity
    assert all(stats(b)["primary"][k]>=old["primary"][k] for k in old["primary"])
    for rank in range(2,6):b["level"]=ranks()[rank]["max_level"];promote(b)
    orig=char(7,6,b["level"])["state"];assert stats(b)==stats(orig)
def test_content():
    assert len(abilities())==200 and len(classes())==12
    from ud.combat import statuses
    assert len(statuses())==29
    for a in abilities().values():
        assert a["effects"] and a["rank"]<=6
        for e in a["effects"]:
            if e["op"]=="status":assert e["status"] in statuses()
def test_deterministic_combat():
    left=[char(1),char(2),char(3)];right=[char(4),char(5),char(6)]
    a=simulate(make_battle(left,right,123));b=simulate(make_battle(left,right,123))
    assert a["status"]=="complete" and a["winner"]==b["winner"] and a["log"]==b["log"]
    assert a["round"]<=45 and all(0<=u["hp"]<=u["max_hp"] and 0<=u["ap"]<=5 for u in a["units"])
def test_resistance_bounds():
    a=char(1);b=char(2);b["state"]["resistances"]={k:.65 for k in b["state"]["resistances"]}
    x=simulate(make_battle([a],[b],90,max_rounds=20));assert x["status"]=="complete";assert all(e.get("amount",0)>=0 for e in x["log"])
def test_xp_cap():
    b=char(8,1)["state"];add_xp(b,10000000);assert b["level"]==20 and len(b["loadout"])<=slots(b)[0]
