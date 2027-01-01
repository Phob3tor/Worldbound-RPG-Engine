"""Last Broadcast identity and compatibility: actual authoritative foundation
and state import path, no LLM or Flux needed for deterministic facts."""
import copy,json
import pytest
from ud.content import module_scope,read,classes
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,biography_prompt,image_prompt
from ud.broadcast_identity import config,validate_state,view,_weighted_age,assign
from ud.compatibility import matrix,state_class_allowed
from ud.names import choose_name,name_text,name_key
from ud.portable import check_state
from ud.faction_rules import reputation_for,reputation_factions

@pytest.fixture(scope='module',autouse=True)
def broadcast():
    r=get_module('last_broadcast')
    assert r and r['valid'],r.get('errors')
    with module_scope('last_broadcast',r['data']):yield

def test_all_compatibility_and_original_forms():
    profiles=read('species')
    assert len(profiles)==14
    assert sum(len(p['subtypes']) for p in profiles.values())>=80
    assert len(classes())==30
    assert len(reputation_factions())==12
    networks={x['id']:x for x in read('groupings')[0]['members']}
    assert len(networks)==12
    m=matrix()
    assert set().union(*(set(x['classes']) for x in m.values()))==set(classes())
    for i,(fid,row) in enumerate(m.items()):
        for subtype,allowed in row['subtypes'].items():
            assert allowed
        for cl in row['classes']:
            possible=[n for n in networks.values() if fid in n['species'] and cl in n['classes']]
            assert possible
        # Probe each form against real class restrictions and random affiliation.
        st=foundation(2017+i,'custom',{'faction_id':fid,'archetype':row['classes'][0],'rank':1})
        assert st['species']==fid and state_class_allowed(st)
        assert reputation_for(st)==st['groups']['network']
        assert st['form'].endswith('original broadcast')
        assert st['actual_age']==st['age']
        visible=view(st)['visible_age']
        assert (visible is not None)==(fid in config()['human_forms'])
        validate_state(st)
        if fid not in config()['human_forms']:
            p=read('species')[fid]
            for k in ('skin','hair_color','body_build','face'):
                assert st.get(k)=='none'
            assert p['nonbiological']
            assert st.get('personality') not in ('none',None,'')
            assert st.get('motivation') not in ('none',None,'')
            assert st.get('supernatural_traits') not in ('none',None,'')
            from ud.rpg import _fiction_facts
            facts=_fiction_facts(st)
            assert not ({'age','height','actual_age','apparent_age'} & set(facts))
        bad=next((cl for cl in classes() if cl not in row['classes']),None)
        if bad:
            with pytest.raises(ValueError):foundation(880+i,'custom',{'faction_id':fid,'archetype':bad})

def test_each_class_has_authoritative_source_and_starter():
    m=matrix();names=set()
    for i,cl in enumerate(classes()):
        fid=next(f for f,row in m.items() if cl in row['classes'])
        st=foundation(3456+i,'custom',{'faction_id':fid,'archetype':cl,'rank':1})
        st['assigned_name']=choose_name(st,names)
        identity=local_bio(st);s=finalize(st,identity)
        assert s['abilities'] and s['loadout']
        assert s['broadcast_identity']['original_role']==cl
        assert s['broadcast_identity']['production_year']<=s['broadcast_identity']['airing_end']<=1989
        assert s['broadcast_identity']['program_title'] in biography_prompt(s)
        assert identity['first_name']==st['assigned_name']['first_name']
        validate_state(s);check_state(s)
    assert len(names)==30

def test_weighted_age_and_human_visible_only():
    sample=lambda cl:[_weighted_age({'seed':i,'archetype':cl,'species':'live_action_human','age':30},config()) for i in range(1500)]
    ordinary=sample('commercial_presenter');older=sample('news_anchor');younger=sample('fitness_instructor')
    assert sum(25<=x<=40 for x in ordinary)/len(ordinary)>.64
    assert sum(x>40 for x in older)>sum(x>40 for x in ordinary)
    assert sum(x<25 for x in younger)>sum(x<25 for x in ordinary)
    assert all(18<=x<=100 for x in ordinary+older+younger)
    s=foundation(1818,'custom',{'faction_id':'live_action_human','archetype':'news_anchor','age':61})
    assert s['age']==s['broadcast_identity']['visible_age']==61
    assert s['broadcast_identity']['existence_years']<=9
    t=copy.deepcopy(s);t['broadcast_identity']['program_title']='Forged title'
    with pytest.raises(ValueError):validate_state(t)

def test_name_pools_traits_and_optional_alt_portrait():
    p=read('names')
    assert p['pool_policy']=='strict'
    assert len(p['pools'])==14
    traits=read('individualization')['traits']
    assert len(traits)>=80 and len({t['id'] for t in traits})==len(traits)
    assert len({json.dumps(t['effects'],sort_keys=True) for t in traits})==len(traits)
    from ud.narrative_identity import validate_state as narrative_validate
    for i in range(16):
        s=foundation(7097+i,'custom',{'faction_id':'practical_effect_monster','archetype':'midnight_monster'})
        assert s['broadcast_identity']==foundation(7097+i,'custom',{'faction_id':'practical_effect_monster','archetype':'midnight_monster'})['broadcast_identity']
        narrative_validate(s)
        if s['narrative_identity']['alternative_form']:
            assert s['narrative_identity']['alternative_form'].endswith('guest illustration')
            break
    else:pytest.fail('No on-demand authored alternate found')
