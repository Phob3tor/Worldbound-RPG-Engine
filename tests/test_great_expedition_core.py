"""Actual Great Expedition module and gameplay checks, not synthetic fixtures."""
import copy,json
import pytest
from ud.content import module_scope,read,classes,abilities
from pathlib import Path
from ud.module_registry import manifest_record
from ud.rpg import foundation,finalize,local_bio,ability_compatible
from ud.names import name_text
from ud.combat import make_battle,available,active,valid_targets,action,simulate

@pytest.fixture(scope='module',autouse=True)
def great_expedition():
    m=manifest_record(Path(__file__).resolve().parents[1]/'modules/great_expedition')
    assert m and m['valid'],m.get('errors')
    with module_scope('great_expedition',m['data']):yield m

def test_actual_catalog_and_rules(great_expedition):
    defs=abilities();rules=read('combat_rules')
    assert len(read('species',{}))==12 and len(classes())==30 and len(defs)==540
    assert len({a['name'] for a in defs.values()})==540
    assert len({(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True),json.dumps(a.get('support_effect',{}),sort_keys=True),json.dumps(a.get('encounter_effect',{}),sort_keys=True)) for a in defs.values()})==540
    assert sum('support_effect' in a for a in defs.values())>300
    assert sum('operation_effect' in a for a in defs.values())>100
    assert sum('encounter_effect' in a for a in defs.values())==30
    assert all(not any(e['op']=='revive' for e in a['effects']) for a in defs.values())
    assert rules['revive_cap']==1
    assert {r['id'] for r in read('combat_resources')['definitions']}=={'focus','stamina','courage','knowledge','relic_energy'}
    assert len(rules['team_support']['morale_tiers'])==5 and len(rules['encounter']['rules'])==10
    assert len(read('talents')['trees'])==42 and len(read('equipment'))==112
    assert len(read('gear_rules')['slots'])==14 and len(read('gear_rules')['material_definitions'])==12
    assert len(read('factions')['reputation_factions'])==12 and read('factions')['reputation_dimension']=='expedition_society' and len(read('individualization')['traits'])==84
    assert len(read('crafting')['recipes'])==42
    assert len({x['name'] for x in read('gear_rules')['material_definitions']})==12
    data=great_expedition
    for lang in ('de','fr','es','it'):
        d=data['locales'][lang]
        assert all(x['name'] in d for x in classes().values())
        assert all(x['name'] in d for x in read('factions')['reputation_factions'].values())
        assert all(x['name'] in d for x in read('species').values())
        assert all(v['name'] in d for x in read('species').values() for v in x['subtypes'])
        assert all(x['name'] in d for x in read('status_effects'))
        assert all(x['name'] in d and x['description'] in d for x in defs.values())
        assert all(x['name'] in d for x in read('equipment'))
        assert all(x['name'] in d for x in read('individualization')['traits'])

def build(seed,cl,level=105):
    b=foundation(seed,'custom',{'archetype':cl,'faction_id':'humans','rank':6})
    b['level']=level;st=finalize(b,local_bio(b))
    return {'id':str(seed),'name':name_text(st['identity']),'state':st}

def test_representative_class_actions_and_passives():
    defs=abilities();ally=build(760,'expedition_medic');enemy=build(761,'bodyguard')
    for i,cl in enumerate(classes()):
        c=build(770+i,cl);st=c['state']
        rows=[a for a in defs.values() if a.get('classes')==[cl]]
        assert len(rows)==18,cl
        picks=[next(a for a in rows if a['category']!='passive'),next(a for a in rows if a['category']=='passive'),next(a for a in rows if 'support_effect' in a and a['ability_type']=='active')]
        for j,d in enumerate(picks):
            assert ability_compatible(st,d)
            p=copy.deepcopy(c);state=p['state'];state['abilities'][d['id']]=1;state['passives']=[d['id']] if d['category']=='passive' else [];state['loadout']=[] if d['category']=='passive' else [d['id']]
            s=make_battle([p,ally],[enemy],seed=42000+i*10+j)
            if d['category']=='passive':simulate(s,steps=2)
            else:
                s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0'
                u['ap']=5
                for pool in u.get('resources',{}).values():pool['current']=pool['max']
                cand=valid_targets(s,u,s['abilities'][d['id']]);assert cand,d['id']
                if d['id'] not in {x['id'] for x in available(s,u)}:
                    # An explicitly pooled cost is deliberately unavailable
                    # until Intel/Influence is earned; test ordinary fallback.
                    assert d.get('operation_effect',{}).get('team_intel_cost') or d.get('operation_effect',{}).get('team_influence_cost') or any(k in d.get('support_effect',{}) for k in ('coordination_cost','supplies_cost','morale_min')),d['id']
                    simulate(s,steps=1)
                else:action(s,d['id'],cand[0]['id'])
            assert all(0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and all(0<=x['current']<=x['max'] for x in u.get('resources',{}).values()) for u in s['units']),d['id']

def test_anatomy_equipment_actual_catalog():
    from ud.anatomy import gear_slot_allowed
    profiles=read('species');assert sum(len(p['subtypes']) for p in profiles.values())==72
    assert sum(len(v['forms']) for p in profiles.values() for v in p['subtypes'])==138
    all_slots=read('gear_rules')['slots']
    for sid,p in profiles.items():
        for v in p['subtypes']:
            state={'faction_id':sid,'subtype':v['id'],'species':sid}
            assert all(gear_slot_allowed(state,[sl])==(sl in v['natural_slots']) for sl in all_slots)
            if v['anatomy_id']!='humanoid':
                assert not gear_slot_allowed(state,['boots'])
                assert not gear_slot_allowed(state,['expedition_clothing'])
                assert gear_slot_allowed(state,['minor_relic'])
    assert len(read('summons')['templates'])==4
    assert len({a['name'] for a in read('individualization')['traits']})==84
    rr=read('combat_resources')
    assert all('relic_energy' not in rr['classes'][cid] for cid in ('archaeologist','historian','mechanic'))
    assert all('relic_energy' in rr['classes'][cid] for cid in ('medium','ancient_guardian','relic_channeler'))
