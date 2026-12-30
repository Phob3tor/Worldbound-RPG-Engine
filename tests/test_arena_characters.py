"""Arena catalog, historical-inspired strict names and real combat operations."""
import copy,json
import pytest
from ud.content import module_scope,classes,abilities,DAMAGE,ATTRS,read,ranks
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible
from ud.names import choose_name,name_text
from ud.combat import make_battle,simulate,action,valid_targets,available,pressure
from ud.synergies import definitions,resolve
from ud.faction_rules import faction_for,attach_allegiances,FACTIONS
from ud.progression import starter_tokens,catalog,grant
from ud.talents import validate_state

@pytest.fixture(autouse=True)
def arena():
    with module_scope("arena-of-empires"):yield

def recruit(i,cl="murmillo",nation="romans",rank=6,level=80,gender=None):
    overrides={"archetype":cl,"faction_id":nation,"rank":rank}
    if gender:overrides["gender"]=gender
    base=foundation(i,"custom",overrides);base["level"]=level
    st=finalize(base,local_bio(base))
    return {"id":str(i),"name":name_text(st["identity"]),"state":st}

def start(a,b,companion,seed=72):
    s=make_battle([a,companion],[b],seed,difficulty="hard")
    s["order"]=["A0",*[u["id"] for u in s["units"] if u["id"]!="A0"]];s["turn"]=0
    s["units"][0]["ap"]=5
    return s

def test_arena_has_244_abilities_and_all_declared_roles():
    assert len(classes())==14 and len(abilities())==244 and len(FACTIONS)==12
    assert len({(a["target"],json.dumps(a["effects"],sort_keys=True)) for a in abilities().values()})>=230
    assert set(DAMAGE)=={"slashing","piercing","blunt","projectile","unarmed","fire","poison","bleeding"} and "discipline" in ATTRS
    assert len(read("status_effects"))>=40
    assert len(definitions())==16
    for cl,row in classes().items():
        assert row["role"] and row["gear_recommendation"] and row["icon_prompt"]
        for nation in read("species"):
            for gender in ("female","male"):
                x=foundation(42,"custom",{"archetype":cl,"faction_id":nation,"gender":gender,"rank":1})
                assert x["archetype"]==cl and x["faction_id"]==nation
                assert x["species"]=="human" and x["gender"]==gender and x["actual_age"]==x["age"]
                st=finalize(x,local_bio(x))
                assert st["loadout"] and st["passives"] and all(ability_compatible(st,abilities()[a]) for a in st["loadout"]+st["passives"])
    for a in abilities().values():
        assert a["classes"] or a["factions"]
        assert a["icon_prompt"] and a["animation"] and a["description"]

def test_native_gender_name_pools_never_cross_and_stats_equal():
    data=read("names");profiles=read("species")
    assert data["pool_policy"]=="strict" and set(data["pools"])==set(profiles)
    used=set()
    for nation,profile in profiles.items():
        pool=data["pools"][nation]
        assert profile["name_pool"]==nation and not profile["resistances"] and not profile["status_resistances"]
        assert len(pool["first_female"])>=16 and len(pool["first_male"])>=16
        assert pool["naming_convention"] and pool["alias"]
        for gender in ("female","male"):
            for seed in range(20):
                base=foundation(seed,"custom",{"faction_id":nation,"gender":gender,"archetype":"pugilist"})
                chosen=choose_name(base,used)
                assert chosen["first_name"] in pool["first_"+gender] and chosen["last_name"] in pool["last_"+gender]
            # The culture-specific appearance lists are genuine weighted
            # profiles, with a nonzero overlapping range rather than rigid bounds.
            assert len(profile["appearance"]["skin"])>=7
            assert all(x["weight"]>0 for x in profile["appearance"]["skin"])
            assert set(x["value"] for x in profile["appearance"]["clothes"])!=set(x["value"] for x in read("appearance")["clothes"])
    assert len(used)==480
    seed=59;baseline=None
    for nation in profiles:
        for gender in ("female","male"):
            st=recruit(seed,"pugilist",nation,4,36,gender)["state"]
            sample=(st["aptitude"],st["growth"],st["resistances"],stats(st))
            if baseline is None:baseline=sample
            assert sample==baseline  # no innate stat/talent change based on sex/origin
    # Nation-specific signature abilities are learned only by that grouping.
    assert ability_compatible(recruit(10,"pugilist","romans")["state"],abilities()["ae_legionary_formation"])
    assert not ability_compatible(recruit(10,"pugilist","nubians")["state"],abilities()["ae_legionary_formation"])

def test_every_arena_ability_executes_and_passives_bounded():
    pool={cl:recruit(100+i,cl) for i,cl in enumerate(classes())}
    enemy=recruit(700,"scissor","gauls")
    ally=recruit(800,"medicus","egyptians")
    for a in abilities().values():
        cl=(a["classes"] or ["murmillo"])[0]
        actor=copy.deepcopy(pool[cl])
        if not ability_compatible(actor["state"],a):actor=recruit(1000+a["rank"],cl,a["factions"][0])
        actor["state"]["abilities"][a["id"]]=5
        passive=a["category"]=="passive"
        actor["state"]["loadout"]=[] if passive else [a["id"]]
        actor["state"]["passives"]=[a["id"]] if passive else []
        s=start(actor,enemy,ally);u=s["units"][0]
        if passive:
            assert len(u["passive_effects"])==len(a["effects"])
            simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s["abilities"][a["id"]]);assert legal
            assert a["id"] in {x["id"] for x in available(s,u)}
            action(s,a["id"],legal[0]["id"])
        assert all(0<=x["hp"]<=x["max_hp"] and 0<=x["ap"]<=5 for x in s["units"])

def test_nation_formation_thresholds_and_mixed_synergy():
    f=FACTIONS["romans"]
    for size in (2,3,4,5):
        units=[{"id":str(i),"name":str(i),"faction_id":"romans"} for i in range(size)]
        team={"modifiers":{u["id"]:{} for u in units}}
        attach_allegiances(team,units)
        bonus=f[["","", "bonus_two","bonus_three","bonus_four","bonus_five"][size]]
        assert all(x["defense"]==pytest.approx(bonus) for x in team["modifiers"].values())
    units=[{"id":str(i),"archetype":"murmillo","faction_id":id} for i,id in enumerate(["romans","greeks","egyptians","nubians"])]
    active={x["id"] for x in resolve(units)["active"]}
    assert {"ae_many_nations","ae_mediterranean_exchange","ae_river_schools"}<=active
    assert "ae_many_nations" not in {x["id"] for x in resolve(units[:3])["active"]}
    gaul=[{"id":str(i),"archetype":"murmillo","faction_id":"gauls"} for i in range(2)]
    result=resolve(gaul);assert "ae_torc_tempo" in {x["id"] for x in result["active"]}
    assert result["modifiers"]["0"]["initiative"]==pytest.approx(.035)
    assert len(definitions())==16

def test_drop_table_and_progression_rank_curve():
    from types import SimpleNamespace
    from collections import Counter
    from ud.rpg import add_xp,promote,xp_needed
    a=SimpleNamespace(recruit_tokens=starter_tokens())
    assert sum(a.recruit_tokens.values())==10
    tiers=catalog()
    for tier in (tiers[0],tiers[-1]):
        actual=Counter()
        for roll in range(10000):actual.update(grant(a,tier,roll=roll))
        assert dict(actual)=={k:n for k,n in tier["chances"].items() if n}
    b=recruit(42,"medicus","britons",1,1)["state"]
    add_xp(b,xp_needed(1)-1);assert b["level"]==1
    add_xp(b,1);assert b["level"]==2
    add_xp(b,10**9);assert b["level"]==ranks()[1]["max_level"]
    promote(b);assert b["rank"]==2
