"""Module affinity and progress contract, old worlds remain neutral."""
import copy
from ud import patrons
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible
from ud.combat import make_battle
CFG={"enabled":True,"label":"Patron","progress_label":"Favor","max_favor":200,
     "points":{"win":10,"campaign":15},
     "tiers":[{"threshold":0,"multiplier":.25},{"threshold":50,"multiplier":1}],
     "patrons":[{"id":"north","name":"North","description":"North Star","bonuses":{"attack":.08,"crit":.02},
                 "synergy":{"stat":"attack","power":.03,"min_members":2}},{"id":"south","name":"South","description":"Sun","bonuses":{"defense":.08}}]}
def test_patron_legacy_neutral():
    with module_scope("underworld-dynasty"):
        state=foundation(42,"standard")
        assert "patron_id" not in state and patrons.view(state) is None
        assert patrons.award(state,{"mode":"campaign"},True)==0
def test_progression_caps_and_restrictions():
    with module_scope("underworld-dynasty",{"patrons":CFG}):
        s=finalize(foundation(42,"custom",{"patron_id":"north","rank":3}),local_bio(foundation(42,"custom",{"patron_id":"north","rank":3})))
        assert s["patron_id"]=="north" and s["favor"]==0
        low=stats(s)
        assert not patrons.permits(s,{"patrons":["north"],"min_favor":50})
        assert patrons.award(s,{"mode":"training"},True)==0
        assert patrons.award(s,{"mode":"campaign"},False)==0
        for _ in range(20):patrons.award(s,{"mode":"campaign"},True)
        assert s["favor"]==200 and stats(s)["attack"]>=low["attack"]
        assert patrons.permits(s,{"patrons":["north"],"min_favor":50})
        assert not patrons.permits(s,{"patrons":["south"]})
        patrons.validate_state(s)
        for invalid in (-1,201,3.2):
            import pytest
            with pytest.raises(ValueError):patrons.validate_state({**s,"favor":invalid})
def test_synergy_caps():
    with module_scope("underworld-dynasty",{"patrons":CFG}):
        u=[{"id":"A1","patron_id":"north"},{"id":"A2","patron_id":"north"},{"id":"A3","patron_id":"south"}]
        team={"active":[],"modifiers":{"A1":{"attack":.11},"A2":{},"A3":{}}}
        patrons.attach_synergies(team,u)
        assert team["modifiers"]["A1"]["attack"]==.12
        assert team["modifiers"]["A2"]["attack"]==.03
        assert not team["modifiers"]["A3"]
        assert len(team["active"])==1
