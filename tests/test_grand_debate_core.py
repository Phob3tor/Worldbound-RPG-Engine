"""Actual nonviolent Grand Debate catalog and representative class actions."""
import copy,json
import pytest
from ud.content import module_scope,read,classes,abilities
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible
from ud.names import name_text
from ud.combat import make_battle,available,active,valid_targets,action,simulate

@pytest.fixture(scope='module',autouse=True)
def debate():
    m=get_module('the-grand-debate')
    assert m and m['valid'],m.get('errors')
    with module_scope('the-grand-debate',m['data']):yield

def test_actual_catalog_and_rules():
    defs=abilities();rules=read('combat_rules')
    assert not read('species',{}) and len(classes())==30 and len(defs)==540
    assert len({a['name'] for a in defs.values()})==540
    assert len({(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('debate_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True)) for a in defs.values()})==540
    assert sum('debate_effect' in a for a in defs.values())==469
    assert sum('contribute' in a.get('debate_effect',{}) for a in defs.values())==167
    dc=rules['debate']
    assert len(dc['argument_types'])==10 and len(dc['fallacies'])==11 and len(dc['topics'])==20
    fallacy_ids={f['status_id'] for f in dc['fallacies']}
    assert not any(e.get('status') in fallacy_ids for a in defs.values() for e in a['effects'])
    assert len(read('talents')['trees'])==42 and len(read('equipment'))==96
    assert len(read('gear_rules')['slots'])==12 and len(read('gear_rules')['material_definitions'])==12
    assert len(read('factions')['factions'])==12 and len(read('individualization')['traits'])==24
    assert len(read('crafting')['recipes'])==36
    assert all(not word in a['name'].lower().split() for a in defs.values() for word in ('kill','sword','gun','blood','weapon'))
    m=get_module('the-grand-debate')
    for lang in ('de','fr','es','it'):
        d=m['locales'][lang];terms=m['terminology'][lang]
        assert all(x['name'] in d for x in classes().values())
        assert all(x['name'] in d for x in read('factions')['factions'].values())
        assert all(x['name'] in d for x in read('status_effects'))
        assert d['Attack']!='Attack' and d['Health']!='Health' and d['Damage']!='Damage'
        assert d['Coherence']!='Coherence' and d['Evidence']!='Evidence'
        assert terms['Battle']!='Battle'

def build(seed,cl,level=105):
    f=classes()[cl]['allowed_factions'][0]
    b=foundation(seed,'custom',{'archetype':cl,'faction_id':f,'rank':6})
    b['level']=level;st=finalize(b,local_bio(b))
    return {'id':str(seed),'name':name_text(st['identity']),'state':st}

def test_representative_class_actions_and_passives():
    defs=abilities();ally=build(760,'teacher');opponent=build(761,'mentor')
    for i,cl in enumerate(classes()):
        c=build(770+i,cl);st=c['state']
        rows=[a for a in defs.values() if a.get('classes')==[cl]]
        assert len(rows)==18,cl
        picks=[next(a for a in rows if a['category']!='passive'),next(a for a in rows if a['category']=='passive'),next(a for a in rows if 'debate_effect' in a and a['ability_type']=='active')]
        for j,d in enumerate(picks):
            assert ability_compatible(st,d)
            p=copy.deepcopy(c);state=p['state'];state['abilities'][d['id']]=1;state['passives']=[d['id']] if d['category']=='passive' else [];state['loadout']=[] if d['category']=='passive' else [d['id']]
            s=make_battle([p,ally],[opponent],seed=42000+i*10+j)
            if d['category']=='passive':simulate(s,steps=2)
            else:
                s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0'
                u['ap']=5
                for pool in u.get('resources',{}).values():pool['current']=pool['max']
                cand=valid_targets(s,u,s['abilities'][d['id']]);assert cand,d['id']
                if d['id'] not in {x['id'] for x in available(s,u)}:
                    assert d.get('debate_effect',{}).get('contribute') or d.get('operation_effect',{}).get('team_intel_cost'),d['id']
                    simulate(s,steps=1)
                else:action(s,d['id'],cand[0]['id'])
            assert all(0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and all(0<=x['current']<=x['max'] for x in u.get('resources',{}).values()) for u in s['units']),d['id']
