"""Regression tests for the original Galactic Dominion world and economy."""
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear,compatible_gear,validate_gear
from ud.world_validation import validate_world
from ud.crafting_validation import validate_crafting

@pytest.fixture(autouse=True)
def gd():
    r=get_module('galactic-dominion')
    assert r and r['valid'],r.get('errors')
    with module_scope('galactic-dominion',r['data']):
        yield r['data']

def test_galactic_campaign_and_world(gd):
    counts=validate_world(gd)
    assert counts=={'bosses':15,'raids':8,'authored_enemies':158,'expeditions':7}
    assert len(gd['campaign'])==8
    assert sum(len(c['missions']) for c in gd['campaign'])==40
    assert len(gd['world_rules']['tower']['bands'])==8
    assert gd['world_rules']['tower']['total']==40
    assert len(gd['prompts']['catalog']['scenes'])==30
    assert len({m['background'] for c in gd['campaign'] for m in c['missions']})>=20
    people=gd['species']
    for chapter in gd['campaign']:
        for mission in chapter['missions']:
            for i,e in enumerate(mission['encounter']):
                species=people[e['faction_id']]
                assert e['archetype'] in species['allowed_classes']
                assert e['appearance']
                if i or not mission.get('boss'):
                    assert species['portrait_hint'] in e['appearance']
                    assert e['subtype'] in {s['id'] for s in species['subtypes']}
                    assert e['form']
    assert all(b['portrait_hint'] and len(b['phases'])==3 for b in gd['bosses'])

def test_galactic_random_equipment_and_crafting(gd):
    gear=read('gear_rules')
    assert len(gear['sets'])==73
    assert sum(len(v) for v in gear['bases'].values())==100
    assert len(gd['equipment'])==80
    assert len(gd['crafting']['recipes'])==54
    assert validate_crafting(gd)
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f"{slot}:{b['id']}",force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert item['bonuses']

def test_political_badges_use_independent_affiliation(gd):
    groups=next(g for g in gd['groupings'] if g['id']=='government')['members']
    assert len(groups)==12
    for i,m in enumerate(groups):
        pid=m['id']
        assert 'power_'+pid in gd['gear_rules']['sets']
        f=foundation(42,'custom',{'rank':6,'faction_id':'terrans','archetype':'vanguard','groups':{'government':pid}})
        s=finalize(f,local_bio(f));s['level']=100
        item=roll_gear(i,force_base='ring_left:badge_'+pid,force_rarity=6,allow_set=False)
        item['id']=f'test-{i}'
        assert validate_gear(item,item['id'])
        assert compatible_gear(item,s)
        other=next(mm['id'] for mm in groups if mm['id']!=pid)
        different={**s,'groups':{**s['groups'],'government':other}}
        assert not compatible_gear(item,different)
