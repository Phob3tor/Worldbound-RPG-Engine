"""Actual The Dreaming core module content, not test fixture substitutes."""
import copy,json
import pytest
from ud.content import module_scope,read,classes,abilities
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible
from ud.names import choose_name,name_text
from ud.combat import make_battle,available,active,valid_targets,action,simulate

@pytest.fixture(scope='module',autouse=True)
def dream():
    m=get_module('the-dreaming')
    assert m and m['valid'],m.get('errors')
    with module_scope('the-dreaming',m['data']):yield

def test_actual_catalog_and_rules():
    sp=read('species');defs=abilities();groups=read('groupings');rules=read('combat_rules')
    assert len(sp)==16 and len(classes())==30 and len(defs)==592
    assert sum(len(v['subtypes']) for v in sp.values())==112
    forms=[f for p in sp.values() for v in p['subtypes'] for f in v['forms']]
    assert len(forms)==224 and all(f['combat_form'] in {q['id'] for q in rules['forms']} for f in forms)
    assert len({(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('encounter_effect',{}),sort_keys=True)) for a in defs.values()})==592
    assert sum('encounter_effect' in a for a in defs.values())>=100
    assert len(rules['encounter']['rules'])==12 and rules['revive_cap']==1
    assert len(read('talents')['trees'])==42 and len(read('equipment'))==80
    assert len(read('gear_rules')['material_definitions'])==12 and len(read('frontier_systems')['curses'])==8
    for g,n in [('affiliation',12),('emotion',12),('primary_symbol',40),('secondary_symbol',40),('origin_region',16)]:
        assert len(next(d['members'] for d in groups if d['id']==g))==n
    data=get_module('the-dreaming')
    for lang in ('de','fr','es','it'):
        d=data['locales'][lang]
        assert all(x['name'] in d for x in sp.values())
        assert all(v['name'] in d for p in sp.values() for v in p['subtypes'])
        assert all(f['value'] in d for f in forms)
        assert d['Lucidity']!='Lucidity' and d['Reality Stability']!='Reality Stability'

def build(seed,cl,sp='dreamwalkers',level=110,groups=None):
    ov={'archetype':cl,'faction_id':sp,'rank':6}
    if groups:ov['groups']=groups
    b=foundation(seed,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(seed),'name':name_text(st['identity']),'state':st}

def test_representative_class_actions_and_passives():
    # Test each class's actual first active, first passive, and explicit Lucid
    # rule skill or strongest ultimate; regression engine simulates remaining
    # ordinary moves over the seeded benchmark.
    defs=abilities();ally=build(760,'lucid_healer');enemy=build(761,'reality_anchor')
    for i,cl in enumerate(classes()):
        c=build(770+i,cl);st=c['state']
        rows=[a for a in defs.values() if a.get('classes')==[cl]]
        assert len(rows)==18,cl
        picks=[next(a for a in rows if a['category']!='passive'),next(a for a in rows if a['category']=='passive'),next((a for a in rows if 'encounter_effect' in a),rows[-1])]
        for j,d in enumerate(picks):
            assert ability_compatible(st,d)
            p=copy.deepcopy(c);state=p['state'];state['abilities'][d['id']]=1;state['passives']=[d['id']] if d['category']=='passive' else [];state['loadout']=[] if d['category']=='passive' else [d['id']]
            s=make_battle([p,ally],[enemy],seed=42000+i*10+j)
            if d['category']=='passive':
                simulate(s,steps=2)
            else:
                s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0'
                u['ap']=5
                for pool in u.get('resources',{}).values():pool['current']=pool['max']
                cand=valid_targets(s,u,s['abilities'][d['id']]);assert cand,d['id']
                assert d['id'] in {x['id'] for x in available(s,u)},d['id']
                action(s,d['id'],cand[0]['id'])
            assert all(0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and all(0<=x['current']<=x['max'] for x in u.get('resources',{}).values()) for u in s['units']),d['id']
