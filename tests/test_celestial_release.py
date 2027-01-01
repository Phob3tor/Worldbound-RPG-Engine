"""Release-level feature and compatibility contract."""
from pathlib import Path
import json
from ud.module_registry import discover,compatible
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio
from ud import combat

WORLD='celestial-bureaucracy'
def test_all_15_worlds_and_template_version_compatibility():
    modules=discover(force=True)
    assert len(modules)>=15
    assert all(x['valid'] for x in modules.values()),{k:v['errors'] for k,v in modules.items() if not v['valid']}
    assert compatible(['1.12.x']) and compatible(['1.13.x']) and not compatible(['9.99.x'])
    cel=modules[WORLD];d=cel['data']
    assert cel['version']=='1.0.0' and set(cel['languages'])=={'en','de','fr','es','it'}
    assert len(d['classes'])>=30 and len(d['abilities'])>=500
    assert len(d['species'])>=14 and sum(len(s['subtypes']) for s in d['species'].values())>=80
    assert len(next(g for g in d['groupings'] if g['id']=='department')['members'])>=12
    effect_keys=('category','target','ap','cooldown','effects','process_effect','resource_costs','resource_gains','operation_effect')
    assert len({json.dumps({k:x.get(k) for k in effect_keys},sort_keys=True) for x in d['abilities']})>=500
    assert len(d['campaign'])>=10 and sum(len(r['missions']) for r in d['campaign'])>=50
    assert len(d['raids'])>=8
    for cat in ('classes','abilities','equipment'):
        ids=[x['id'] for x in d[cat]]
        assert len(set(ids))==len(ids)
    assert {'paperwork','approval','karma'} <= {x['id'] for x in d['combat_resources']['definitions']}
    for id,module in modules.items():
        if id==WORLD or id=="the-grand-debate":continue
        assert not module['data'].get('combat_rules',{}).get('processes')
        assert 'department_bureau' not in module['data'] or not module['data']['department_bureau'].get('enabled')
        # All existing manifests remain valid in the updated engine, and
        # representative existing recruit creation still succeeds.
        with module_scope(id):
            base=foundation(42,'custom',{'rank':1})
            left=finalize(base,local_bio(base))
            other=foundation(43,'custom',{'rank':1})
            right=finalize(other,local_bio(other))
            assert left['archetype'] in {x['id'] for x in module['data']['classes']}
            s=combat.make_battle([{'id':'one','name':'A','state':left}],[{'id':'two','name':'B','state':right}],2027,control='auto',max_rounds=8)
            assert 'processes' not in s
            combat.simulate(s)
            assert 'processes' not in s and s['status']=='complete' and s['winner'] in ('A','B','draw'),id
