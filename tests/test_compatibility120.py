"""New declarative compatibility acceptance and rejection, no fixed module IDs."""
import copy
import pytest
from ud.compatibility import evaluate,candidates,legal_group_choice,validate
from ud.module_registry import get_module
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio,ability_compatible

def test_intersection_deny_and_weighted_class():
    cfg={'version':1,'rules':[{'target':'class','when':{'faction':['allied']},'allow':['healer','mage'],'weights':{'healer':3}},{'target':'class','when':{'species':['mortal']},'deny':['mage'],'weights':{'healer':2}}]}
    d={'classes':[{'id':'healer'},{'id':'mage'},{'id':'rogue'}],'species':{'allied':{'species':'mortal'}},'compatibility':cfg}
    assert candidates('allied',data=d)=={'healer':6}
    assert not evaluate({'faction':'allied','species':'mortal'},'class','mage',cfg)
    assert evaluate({'faction':'other','species':'mortal'},'class','rogue',cfg)

def test_joint_group_constraint():
    cfg={'rules':[{'target':'class','when':{'group:guild':['light'],'group:covenant':['winter']},'deny':['mage']}]}
    dims=[{'id':'guild','members':[{'id':'light'},{'id':'night'}]},{'id':'covenant','members':[{'id':'winter'},{'id':'summer'}]}]
    for seed in range(20):
        groups,w=legal_group_choice({'class':'mage'},'mage',cfg,dims,{},seed)
        assert groups!={'guild':'light','covenant':'winter'} and w==1
    assert legal_group_choice({'class':'mage'},'mage',cfg,dims,{'guild':'light','covenant':'winter'}) is None

def test_denied_explicit_old_module_and_generation():
    with module_scope('modern-horror'):
        with pytest.raises(ValueError):foundation(42,'custom',{'rank':1,'faction_id':'undead','archetype':'exorcist'})
        for seed in range(60):
            b=foundation(seed);assert not (b['faction_id']=='undead' and b['archetype']=='exorcist')
            s=finalize(b,local_bio(b));assert s['loadout']
        d=copy.deepcopy(get_module('modern-horror')['data']);d['compatibility']['rules'].append({'target':'class','when':{'faction':['undead']},'allow':[]})
        with pytest.raises(ValueError):validate(d)
