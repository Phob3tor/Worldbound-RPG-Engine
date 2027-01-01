"""Release contract: new world data and opt-in semantics across shipped worlds."""
import json
from ud.module_registry import discover,compatible
from ud.content import module_scope
from ud.rpg import foundation,finalize,local_bio
from ud import combat

WORLD='the-grand-debate'

def test_eighteen_worlds_and_grand_debate_definitions():
    modules=discover(force=True)
    assert len(set(modules)-{"last_broadcast","carnival_of_shadows"})==18
    assert all(x['valid'] for x in modules.values()),{k:v['errors'] for k,v in modules.items() if not v['valid']}
    assert compatible(['1.13.x']) and compatible(['1.14.x']) and not compatible(['9.99.x'])
    mod=modules[WORLD];d=mod['data']
    assert mod['version']=='1.0.0' and set(mod['languages'])=={'en','de','fr','es','it'}
    assert len(d['classes'])>=30 and len(d['abilities'])>=500
    assert len(d['factions']['factions'])==12
    assert not d.get('species')
    mechanics=('category','target','ap','cooldown','effects','debate_effect','resource_costs','resource_gains','operation_effect')
    assert len({json.dumps({k:x.get(k) for k in mechanics},sort_keys=True) for x in d['abilities']})>=500
    q=d['combat_rules']['debate']
    assert len(q['topics'])>=20 and len(q['argument_types'])>=10 and len(q['fallacies'])>=10
    assert len(d['campaign'])>=10 and sum(len(r['missions']) for r in d['campaign'])>=50
    assert len(d['gear_rules']['slots'])>=12
    for cat in ('classes','abilities','equipment'):
        ids=[x['id'] for x in d[cat]]
        assert len(set(ids))==len(ids)

def test_other_worlds_do_not_enter_debate_and_can_play():
    modules=discover()
    assert len(set(modules)-{"last_broadcast","carnival_of_shadows"})==18
    for id,module in modules.items():
        if id==WORLD:continue
        assert not module['data'].get('combat_rules',{}).get('debate')
        with module_scope(id):
            a=foundation(42,'custom',{'rank':1});b=foundation(43,'custom',{'rank':1})
            left=finalize(a,local_bio(a));right=finalize(b,local_bio(b))
            s=combat.make_battle([{'id':'one','name':'A','state':left}],[{'id':'two','name':'B','state':right}],2027,control='auto',max_rounds=8)
            assert 'debate' not in s
            combat.simulate(s)
            assert 'debate' not in s and s['status']=='complete' and s['winner'] in ('A','B','draw'),id
