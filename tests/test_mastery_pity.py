from types import SimpleNamespace
import pytest
from ud.rpg import foundation,finalize,local_bio,stats
from ud.pity import roll,view,RULES,validate_counts
from ud.mastery import view as mastery_view,record_mastery,validate_state
from ud.progression import TOKENS

def account(enabled=True):
    return SimpleNamespace(game_mode="progression",settings={"pity_enabled":enabled})

def test_pity_per_token_roll_and_toggle():
    a=account()
    low=next(i for i in range(1000) if foundation(i,"standard")["rank"]<5)
    for i in range(29):
        b,forced=roll(a,low,"standard")
        assert not forced and b["rank"]<5
    assert view(a)["rules"]["standard"]["until_guaranteed"]==1
    assert view(a)["rules"]["elite"]["misses"]==0
    a.settings["pity_enabled"]=False
    assert roll(a,low,"standard")[0]["rank"]<5
    assert view(a)["rules"]["standard"]["misses"]==29
    a.settings["pity_enabled"]=True
    b,forced=roll(a,low,"standard")
    assert forced and b["original_rank"]>=5 and b["rank"]>=5
    assert view(a)["rules"]["standard"]["misses"]==0
    assert roll(a,low,"mythic")[0]["rank"]==6
    a.game_mode="sandbox"
    assert not view(a)["enabled"]
    assert roll(a,low,"standard")[0]["rank"]<5

def test_pity_validation():
    with pytest.raises(ValueError):validate_counts({"standard":30})
    with pytest.raises(ValueError):validate_counts({"mythic":1})
    assert validate_counts({"standard":29})=={"standard":29}

def test_mastery_real_contribution_scales_class_stat_only():
    b=foundation(42,"standard",{"archetype":"medic"})
    b=finalize(b,local_bio(b));before=stats(b)
    for i in range(30):record_mastery(b,{"healing":100},False)
    assert mastery_view(b)["tier"]==0
    for i in range(5):record_mastery(b,{"healing":0},True)
    assert mastery_view(b)["wins"]==5 and mastery_view(b)["tier"]==0
    for i in range(3):record_mastery(b,{"healing":10},True)
    assert mastery_view(b)["tier"]==1 and stats(b)["hp"]==round(before["hp"]*1.02)
    assert stats(b)["attack"]==before["attack"]
    for i in range(100):record_mastery(b,{"healing":100},True)
    assert mastery_view(b)["tier"]==4 and mastery_view(b)["bonus_percent"]==8
    validate_state(b)
    b["archetype"]="brawler"
    assert mastery_view(b)["tier"]==0
    b["archetype"]="medic"
    assert mastery_view(b)["tier"]==4
    b["mastery"]["medic"]["contributions"]=1000
    with pytest.raises(ValueError):validate_state(b)
