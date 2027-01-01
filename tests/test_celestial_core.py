"""Actual Celestial Bureaucracy module and all class curricula."""
import copy,json
import pytest
from ud.content import module_scope,read,classes,abilities
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible
from ud.names import name_text
from ud.combat import make_battle,available,active,valid_targets,action,simulate

@pytest.fixture(scope='module',autouse=True)
def celestial():
    m=get_module('celestial-bureaucracy')
    assert m and m['valid'],m.get('errors')
    with module_scope('celestial-bureaucracy',m['data']):yield

def test_actual_catalog_and_rules():
    sp=read('species');defs=abilities();rules=read('combat_rules')
    assert len(sp)==14 and len(classes())==30 and len(defs)==540
    assert sum(len(v['subtypes']) for v in sp.values())==84
    assert len({a['name'] for a in defs.values()})==540
    assert len({(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('process_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True)) for a in defs.values()})==540
    assert sum('process_effect' in a for a in defs.values())==413
    assert len(rules['processes']['applications'])==12 and len(rules['processes']['workload_thresholds'])==5
    assert len(rules['processes']['jurisdictions'])==10 and rules['revive_cap']==1
    assert len(read('talents')['trees'])==43 and len(read('equipment'))==96
    assert len(read('gear_rules')['slots'])==12 and len(read('gear_rules')['material_definitions'])==12
    assert len(read('factions')['reputation_factions'])==12 and len(read('individualization')['traits'])==24
    assert len(read('crafting')['recipes'])==36 and len(read('frontier_systems')['curses'])==8
    for app in rules['processes']['applications']:
        assert any(a.get('process_effect',{}).get('submit')==app['id'] for a in defs.values())
    data=get_module('celestial-bureaucracy')
    for lang in ('de','fr','es','it'):
        d=data['locales'][lang]
        assert all(x['name'] in d for x in classes().values())
        assert all(x['name'] in d for x in sp.values())
        assert all(x['name'] in d for x in read('factions')['reputation_factions'].values())
        assert all(x['name'] in d for x in read('status_effects'))
        assert d['Paperwork']!='Paperwork' and d['Approval']!='Approval'

def build(seed,cl,level=105):
    b=foundation(seed,'custom',{'archetype':cl,'faction_id':'angels','rank':6})
    b['level']=level;st=finalize(b,local_bio(b))
    return {'id':str(seed),'name':name_text(st['identity']),'state':st}

def test_representative_class_actions_and_passives():
    defs=abilities();ally=build(760,'miracle_administrator');enemy=build(761,'compliance_officer')
    for i,cl in enumerate(classes()):
        c=build(770+i,cl);st=c['state']
        rows=[a for a in defs.values() if a.get('classes')==[cl]]
        assert len(rows)==18,cl
        picks=[next(a for a in rows if a['category']!='passive'),next(a for a in rows if a['category']=='passive'),next(a for a in rows if 'process_effect' in a and a['ability_type']=='active')]
        for j,d in enumerate(picks):
            assert ability_compatible(st,d)
            p=copy.deepcopy(c);state=p['state'];state['abilities'][d['id']]=1;state['passives']=[d['id']] if d['category']=='passive' else [];state['loadout']=[] if d['category']=='passive' else [d['id']]
            s=make_battle([p,ally],[enemy],seed=42000+i*10+j)
            if d['category']=='passive':simulate(s,steps=2)
            else:
                s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0'
                u['ap']=5
                for pool in u.get('resources',{}).values():pool['current']=0 if pool.get('polarity')=='negative' else pool['max']
                cand=valid_targets(s,u,s['abilities'][d['id']]);assert cand,d['id']
                if d['id'] not in {x['id'] for x in available(s,u)}:
                    assert d.get('operation_effect',{}).get('team_intel_cost') or d.get('operation_effect',{}).get('team_influence_cost') or d.get('process_effect',{}).get('submit'),d['id']
                    simulate(s,steps=1)
                else:action(s,d['id'],cand[0]['id'])
            assert all(0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and all(0<=x['current']<=x['max'] for x in u.get('resources',{}).values()) for u in s['units']),d['id']
