"""Regression tests for Ascendant's original campaign, equipment and crisis data."""
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio
from ud.gear_rules import roll_gear,compatible_gear,validate_gear
from ud.world_validation import validate_world
from ud.crafting_validation import validate_crafting
from ud.module_economy import validate_economy
from ud.rivalries import validate as validate_rivalries
from ud.expedition_vehicles import validate as validate_vehicles

@pytest.fixture(autouse=True)
def ascendant():
    r=get_module('ascendant')
    assert r and r['valid'],r.get('errors')
    with module_scope('ascendant',r['data']):
        yield r['data']

def test_ascendant_story_and_dynamic_crisis_config(ascendant):
    counts=validate_world(ascendant)
    assert counts=={'bosses':15,'raids':8,'authored_enemies':158,'expeditions':10}
    assert len(ascendant['campaign'])==8
    assert sum(len(c['missions']) for c in ascendant['campaign'])==40
    assert ascendant['world_rules']['tower']['total']==40
    assert len(ascendant['prompts']['catalog']['scenes'])==32
    assert len({m['background'] for c in ascendant['campaign'] for m in c['missions']})>=20
    people=ascendant['species']
    for chapter in ascendant['campaign']:
        for mission in chapter['missions']:
            for i,e in enumerate(mission['encounter']):
                species=people[e['faction_id']]
                assert e['archetype'] in species['allowed_classes']
                assert e['appearance']
                assert set(e['groups'])=={'power_origin','alignment','organization'}
                if i or not mission.get('boss'):
                    assert species['portrait_hint'] in e['appearance']
                    assert e['subtype'] in {s['id'] for s in species['subtypes']}
                    assert e['form']
    assert all(b['portrait_hint'] and len(b['phases'])==3 for b in ascendant['bosses'])
    validate_rivalries(ascendant)
    cfg=ascendant['world_rules']['crises'];assert cfg['enabled'] and len(cfg['templates'])==12
    assert ascendant['world_rules']['nemesis']['enabled']
    for template in cfg['templates']:
        assert len(template['stages'])==4 and template['stages'][-1]['boss_ids']
        assert all(s['scenes'] for s in template['stages'])
        assert all(s['enemy_classes'] for s in template['stages'][:-1])
    validate_vehicles(ascendant)
    carriers=ascendant['world_rules']['expedition_vehicles']
    assert len(carriers['types'])==4 and len(carriers['equipment'])==10
    assert len(carriers['roles'])==6 and len(carriers['events'])==5
    assert sum(bool(r.get('vehicle')) for r in ascendant['world_rules']['expeditions'])==3

def test_ascendant_equipment_and_crafting(ascendant):
    gear=read('gear_rules')
    assert len(gear['sets'])==62
    assert sum(len(v) for v in gear['bases'].values())==100
    assert len(ascendant['equipment'])==82
    assert len(ascendant['crafting']['recipes'])==54
    assert validate_crafting(ascendant) and validate_economy(ascendant)
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f"{slot}:{b['id']}",force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert item['bonuses']

def test_organization_credentials_and_sets_are_restricted(ascendant):
    members=next(g for g in ascendant['groupings'] if g['id']=='organization')['members'];assert len(members)==10
    for i,m in enumerate(members):
        pid=m['id'];assert 'power_'+pid in ascendant['gear_rules']['sets']
        f=foundation(42,'custom',{'rank':6,'faction_id':'humans','archetype':'titan','groups':{'organization':pid,'power_origin':'mutants','alignment':'hero'}})
        s=finalize(f,local_bio(f));s['level']=100
        item=roll_gear(i,force_base='ring_left:badge_'+pid,force_rarity=6,allow_set=False)
        item['id']=f'test-{i}'
        assert validate_gear(item,item['id']);assert compatible_gear(item,s)
        other=next(mm['id'] for mm in members if mm['id']!=pid)
        different={**s,'groups':{**s['groups'],'organization':other}}
        assert not compatible_gear(item,different)
        set_item=roll_gear(i,force_base='ring_right:silver_ring',force_rarity=6,boss_set='power_'+pid)
        assert compatible_gear(set_item,s) and not compatible_gear(set_item,different)

def test_authored_identity_and_nonhuman_megathreat_prompts(ascendant):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    from ud.enemy_portraits import _prepare
    mission=ascendant['campaign'][5]['missions'][1]
    units=opponents(mission)
    for authored,unit in zip(mission['encounter'],units):
        for k,v in authored['groups'].items():assert unit['state']['groups'][k]==v
    normal=_prepare(None,None,dict(key='campaign:'+mission['id']+':1',kind='campaign',label=mission['encounter'][1]['name'],mission_id=mission['id'],rank=mission['rank'],level=mission['level'],size=mission['size'],index=1))
    assert mission['encounter'][1]['appearance'] in normal['prompt']
    giants=0
    for defn in ascendant['bosses']:
        generated=boss_opponents(defn,dict(size=2,rank=defn['rank'],level=defn['level']),1234)
        for k,v in defn['groups'].items():assert generated[0]['state']['groups'][k]==v
        for k,v in defn['minion_groups'].items():assert generated[1]['state']['groups'][k]==v
        if not defn.get('portrait_subject_override'):continue
        giants+=1
        spec=dict(key='boss:'+defn['id']+':0',kind='boss',label=defn['name'],boss_id=defn['id'],archetype=defn['archetype'],description=defn['description'],portrait_hint=defn['portrait_hint'],portrait_subject_override=True,faction_id=defn['faction_id'],groups=defn['groups'])
        prompt=_prepare(None,None,spec,diagnostic=True)
        assert defn['portrait_hint'] in prompt['prompt']
        assert 'human anatomy' not in prompt['prompt'].lower()
    assert giants>=6
