"""Release contract: new world data, optional mechanics and old-world isolation."""
import json
from ud.module_registry import discover,compatible
from ud.content import module_scope,read
from ud.rpg import foundation,finalize,local_bio
from ud import combat,expedition_journeys as journeys,discovery_museum as museum
WORLD="great_expedition"

def test_release_catalogs_and_opt_in():
    modules=discover(force=True)
    assert len(set(modules)-{"last_broadcast","carnival_of_shadows"})==18 and all(x['valid'] for x in modules.values()),{k:v['errors'] for k,v in modules.items() if not v['valid']}
    assert compatible(['1.15.x']) and compatible(['1.16.x']) and not compatible(['9.99.x'])
    rec=modules[WORLD];d=rec['data'];assert rec['version']=='1.0.0' and set(rec['languages'])=={'en','de','fr','es','it'}
    assert len(d['classes'])==30 and len(d['abilities'])>=540
    assert len(d['species'])==12 and sum(len(x['subtypes']) for x in d['species'].values())>=70
    assert len(d['factions']['reputation_factions'])==12
    assert len(d['campaign'])==10 and sum(len(x['missions']) for x in d['campaign'])==50
    assert len(d['expedition_journeys']['regions'])==12 and len(d['expedition_journeys']['stages'])==9 and len(d['expedition_journeys']['events'])>=100
    assert len(d['discovery_museum']['departments'])>=10
    for cat in ('classes','abilities','equipment'):
        ids=[x['id'] for x in d[cat]]
        assert len(set(ids))==len(ids)
    for mid in modules:
        with module_scope(mid):
            assert journeys.enabled()==museum.enabled()==(mid in (WORLD,"last_broadcast","carnival_of_shadows"))
            if mid!=WORLD:
                assert not read('expedition_identity',{}).get('enabled')

def test_artifact_effects_only_bounded_and_opt_in():
    for mid in ('underworld-dynasty',WORLD):
        with module_scope(mid):
            from ud.content import abilities
            st=foundation(245,'custom',{'rank':1});st=finalize(st,local_bio(st))
            data={'id':'one','name':'A','state':st}
            baseline=combat.make_unit(data,'A',0,'mid',abilities())
            buff=combat.make_unit({**data,'artifact_effects':{'mods':{'precision':1,'defense':1,'initiative':-1}}},'A',0,'mid',abilities())
            if mid!=WORLD:assert baseline==buff
            else:
                for key in ('defense','initiative'):
                    assert abs(buff['stats'][key]/baseline['stats'][key]-1)<=.040001
