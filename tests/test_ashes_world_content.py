"""Regression tests for Ashes: authentic world content, equipment and resource supply."""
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
from ud.settlement import validate as validate_settlement

@pytest.fixture(autouse=True)
def ashes():
    r=get_module('ashes-of-humanity')
    assert r and r['valid'],r.get('errors')
    with module_scope('ashes-of-humanity',r['data']):
        yield r['data']

def test_ashes_story_world_crises_and_vehicles(ashes):
    counts=validate_world(ashes)
    assert counts=={'bosses':15,'raids':8,'authored_enemies':158,'expeditions':12}
    assert len(ashes['campaign'])==8
    assert sum(len(c['missions']) for c in ashes['campaign'])==40
    assert ashes['world_rules']['tower']['total']==40
    assert len(ashes['prompts']['catalog']['scenes'])==36
    assert len({m['background'] for c in ashes['campaign'] for m in c['missions']})>=20
    people=ashes['species']
    for chapter in ashes['campaign']:
        for mission in chapter['missions']:
            for i,e in enumerate(mission['encounter']):
                species=people[e['faction_id']]
                assert e['archetype'] in species['allowed_classes']
                assert e['appearance']
                assert set(e['groups'])=={'origin','affiliation'}
                if i or not mission.get('boss'):
                    assert species['portrait_hint'] in e['appearance']
                    assert e['subtype'] in {s['id'] for s in species['subtypes']}
                    assert e['form']
    assert all(b['portrait_hint'] and len(b['phases'])==3 for b in ashes['bosses'])
    validate_rivalries(ashes);validate_vehicles(ashes);validate_settlement(ashes)
    cfg=ashes['world_rules']['crises'];assert cfg['enabled'] and len(cfg['templates'])==10
    assert ashes['world_rules']['nemesis']['enabled']
    for template in cfg['templates']:
        assert len(template['stages'])==4 and template['stages'][-1]['boss_ids']
        assert all(s['scenes'] for s in template['stages'])
        assert all(s['enemy_classes'] for s in template['stages'][:-1])
    carriers=ashes['world_rules']['expedition_vehicles']
    assert len(carriers['types'])==10 and len(carriers['equipment'])==16
    assert len(carriers['roles'])==9 and len(carriers['events'])==7
    routes=ashes['world_rules']['expeditions']
    assert sum(bool(r.get('vehicle')) for r in routes)==11
    assert sum(bool(r.get('settlement_requirement')) for r in routes)==2
    assert next(r for r in routes if r['id']=='ruin_exploration').get('vehicle') is None

def test_ashes_equipment_and_crafting(ashes):
    gear=read('gear_rules')
    assert len(gear['sets'])==65
    assert sum(len(v) for v in gear['bases'].values())==102
    assert len(ashes['equipment'])==82
    assert len(ashes['crafting']['recipes'])==54
    assert validate_crafting(ashes) and validate_economy(ashes)
    base={'scrap','metal','components','electronics','fuel','water','food','medical_supplies','research_data','biomass','rare_alloys','energy_cells'}
    assert base<={x['id'] for x in gear['material_definitions']}
    assert base<={k for r in ashes['crafting']['combat_materials'] for k in r['weights']}
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f"{slot}:{b['id']}",force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert item['bonuses']

def test_affiliation_credentials_and_sets_are_restricted(ashes):
    members=next(g for g in ashes['groupings'] if g['id']=='affiliation')['members'];assert len(members)==12
    from ud.compatibility import candidates
    for i,m in enumerate(members):
        pid=m['id'];assert 'power_'+pid in ashes['gear_rules']['sets']
        cls=next(iter(candidates('humans',data=ashes,groups={'affiliation':pid,'origin':'settlement'})))
        f=foundation(42,'custom',{'rank':6,'faction_id':'humans','archetype':cls,'groups':{'affiliation':pid,'origin':'settlement'}})
        s=finalize(f,local_bio(f));s['level']=100
        item=roll_gear(i,force_base='ring_left:badge_'+pid,force_rarity=6,allow_set=False)
        item['id']=f'test-{i}'
        assert validate_gear(item,item['id']);assert compatible_gear(item,s)
        other=next(mm['id'] for mm in members if mm['id']!=pid)
        different={**s,'groups':{**s['groups'],'affiliation':other}}
        # Group choice must actually be eligible for this class, so select
        # a separately valid other affiliation if the first is restricted.
        other=next((mm['id'] for mm in members if mm['id']!=pid and cls in candidates('humans',data=ashes,groups={'affiliation':mm['id'],'origin':'settlement'})),None)
        if other:
            different={**s,'groups':{**s['groups'],'affiliation':other}}
            assert not compatible_gear(item,different)
        set_item=roll_gear(i,force_base='ring_right:silver_ring',force_rarity=6,boss_set='power_'+pid)
        assert compatible_gear(set_item,s)
        if other:assert not compatible_gear(set_item,different)

def test_authored_identity_and_nonhuman_boss_prompts(ashes):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    from ud.enemy_portraits import _prepare
    mission=ashes['campaign'][5]['missions'][1]
    units=opponents(mission)
    for authored,unit in zip(mission['encounter'],units):
        for k,v in authored['groups'].items():assert unit['state']['groups'][k]==v
    normal=_prepare(None,None,dict(key='campaign:'+mission['id']+':1',kind='campaign',label=mission['encounter'][1]['name'],mission_id=mission['id'],rank=mission['rank'],level=mission['level'],size=mission['size'],index=1))
    assert mission['encounter'][1]['appearance'] in normal['prompt']
    giants=0
    for defn in ashes['bosses']:
        generated=boss_opponents(defn,dict(size=2,rank=defn['rank'],level=defn['level']),1234)
        for k,v in defn['groups'].items():assert generated[0]['state']['groups'][k]==v
        for k,v in defn['minion_groups'].items():assert generated[1]['state']['groups'][k]==v
        if not defn.get('portrait_subject_override'):continue
        giants+=1
        spec=dict(key='boss:'+defn['id']+':0',kind='boss',label=defn['name'],boss_id=defn['id'],archetype=defn['archetype'],description=defn['description'],portrait_hint=defn['portrait_hint'],portrait_subject_override=True,faction_id=defn['faction_id'],groups=defn['groups'])
        prompt=_prepare(None,None,spec,diagnostic=True)
        assert defn['portrait_hint'] in prompt['prompt']
        assert 'human anatomy' not in prompt['prompt'].lower() or 'no human' in prompt['prompt'].lower()
    assert giants>=5
