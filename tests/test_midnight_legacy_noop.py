"""Each previously shipped world stays independent of the new optional systems."""
from ud.module_registry import discover
from ud.content import module_scope
from ud.rpg import foundation, finalize, local_bio
from ud import combat, operations

OLD_WORLDS={"underworld-dynasty","modern-horror","arena-of-empires","arcane-realms","legends-of-olympus","galactic-dominion","tides-of-fortune","ascendant","ashes-of-humanity","wild-dominion","microcosmos","dead-mans-frontier","the-dreaming"}

def test_previous_thirteen_worlds_operation_noop_and_actual_battle():
    found=discover()
    assert OLD_WORLDS<={k for k,v in found.items() if v['valid']}
    for world in sorted(OLD_WORLDS):
        with module_scope(world):
            assert not operations.config(),world
            a=foundation(125,'custom',{'rank':1});left=finalize(a,local_bio(a))
            b=foundation(387,'custom',{'rank':1});right=finalize(b,local_bio(b))
            battle=combat.make_battle([{'id':'a','name':'A','state':left}],[{'id':'b','name':'B','state':right}],45,control='auto',max_rounds=8)
            assert 'operation' not in battle or battle['operation'] is None,world
            combat.simulate(battle)
            assert battle['status']=='complete' and battle['winner'] in ('A','B','draw'),world
            assert 'operation' not in battle or battle['operation'] is None,world
            assert all('exposure' not in u for u in battle['units']),world
