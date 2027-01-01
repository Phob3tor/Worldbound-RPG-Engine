"""Regression tests for the original maritime world, equipment and optional ship rules."""
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear,compatible_gear,validate_gear
from ud.world_validation import validate_world
from ud.crafting_validation import validate_crafting
from ud.expedition_vehicles import validate as validate_vehicles

@pytest.fixture(autouse=True)
def tides():
    r=get_module('tides-of-fortune')
    assert r and r['valid'],r.get('errors')
    with module_scope('tides-of-fortune',r['data']):
        yield r['data']

def test_tides_story_world_and_ships(tides):
    counts=validate_world(tides)
    assert counts=={'bosses':15,'raids':8,'authored_enemies':158,'expeditions':12}
    assert len(tides['campaign'])==8
    assert sum(len(c['missions']) for c in tides['campaign'])==40
    assert tides['world_rules']['tower']['total']==40
    assert len(tides['prompts']['catalog']['scenes'])==32
    assert len({m['background'] for c in tides['campaign'] for m in c['missions']})>=20
    people=tides['species']
    for chapter in tides['campaign']:
        for mission in chapter['missions']:
            for i,e in enumerate(mission['encounter']):
                species=people[e['faction_id']]
                assert e['archetype'] in species['allowed_classes']
                assert e['appearance']
                if i or not mission.get('boss'):
                    assert species['portrait_hint'] in e['appearance']
                    assert e['subtype'] in {s['id'] for s in species['subtypes']}
                    assert e['form']
    assert all(b['portrait_hint'] and len(b['phases'])==3 for b in tides['bosses'])
    giant=[b for b in tides['bosses'] if b['id'] in ('lost_shore_leviathan','lost_shore_kraken')]
    assert len(giant)==2 and all(b['portrait_subject_override'] and ('nonhumanoid' in b['portrait_hint'] or 'no human body' in b['portrait_hint']) for b in giant)
    validate_vehicles(tides)
    cfg=tides['world_rules']['expedition_vehicles']
    assert len(cfg['types'])==8 and len(cfg['equipment'])==18
    assert len(cfg['slots'])==9 and len(cfg['roles'])==9 and len(cfg['events'])==8
    routes=tides['world_rules']['expeditions'];assert len({r['kind'] for r in routes})==12
    assert all(r['vehicle']['events'] and r['vehicle']['required_roles'] for r in routes)

def test_tides_random_equipment_and_crafting(tides):
    gear=read('gear_rules')
    assert len(gear['sets'])==61
    assert sum(len(v) for v in gear['bases'].values())==100
    assert len(tides['equipment'])==80
    assert len(tides['crafting']['recipes'])==54
    assert validate_crafting(tides)
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f"{slot}:{b['id']}",force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert item['bonuses']

def test_maritime_power_seals_and_sets_are_restricted(tides):
    groups=next(g for g in tides['groupings'] if g['id']=='power')['members'];assert len(groups)==12
    for i,m in enumerate(groups):
        pid=m['id'];assert 'power_'+pid in tides['gear_rules']['sets']
        f=foundation(42,'custom',{'rank':6,'faction_id':'humans','archetype':'captain','groups':{'power':pid,'origin':'brinewich'}})
        s=finalize(f,local_bio(f));s['level']=100
        item=roll_gear(i,force_base='ring_left:badge_'+pid,force_rarity=6,allow_set=False)
        item['id']=f'test-{i}'
        assert validate_gear(item,item['id']);assert compatible_gear(item,s)
        other=next(mm['id'] for mm in groups if mm['id']!=pid)
        different={**s,'groups':{**s['groups'],'power':other}}
        assert not compatible_gear(item,different)
        set_item=roll_gear(i,force_base='ring_right:silver_ring',force_rarity=6,boss_set='power_'+pid)
        assert compatible_gear(set_item,s)
        assert not compatible_gear(set_item,different)


def test_authored_group_identity_and_nonhuman_boss_prompts(tides):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    from ud.enemy_portraits import _prepare
    # The actual playable state must preserve both authored affinity axes.
    mission=tides['campaign'][5]['missions'][1]
    units=opponents(mission)
    for authored,unit in zip(mission['encounter'],units):
        assert unit['state']['groups']['origin']==authored['groups']['origin']
        assert unit['state']['groups']['power']==authored['groups']['power']
    normal=_prepare(None,None,dict(key='campaign:'+mission['id']+':1',kind='campaign',label=mission['encounter'][1]['name'],mission_id=mission['id'],rank=mission['rank'],level=mission['level'],size=mission['size'],index=1))
    # A normal supernatural portrait is still species-aware and includes its unique outfit.
    assert mission['encounter'][1]['appearance'] in normal['prompt']
    for defn in tides['bosses']:
        generated=boss_opponents(defn,dict(size=2,rank=defn['rank'],level=defn['level']),1234)
        assert generated[0]['state']['groups']['power']==defn['groups']['power']
        assert generated[1]['state']['groups']['origin']==defn['minion_groups']['origin']
        if not defn.get('portrait_subject_override'):continue
        spec=dict(key='boss:'+defn['id']+':0',kind='boss',label=defn['name'],boss_id=defn['id'],archetype=defn['archetype'],description=defn['description'],portrait_hint=defn['portrait_hint'],portrait_subject_override=True,faction_id=defn['faction_id'],groups=defn['groups'])
        prompt=_prepare(None,None,spec,diagnostic=True)
        assert defn['portrait_hint'] in prompt['prompt']
        assert 'portrait' not in prompt['diagnostic']['subject_parts'][0]['label'].lower()
        assert 'human anatomy' not in prompt['prompt'].lower()
