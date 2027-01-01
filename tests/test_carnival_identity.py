"""Actual authoritative carnival content, character foundation and portability."""
import copy,json
import pytest
from ud.content import module_scope,read,classes
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,biography_prompt,_fiction_facts
from ud.carnival_identity import config,validate_state,view,_weighted_age
from ud.compatibility import matrix,state_class_allowed
from ud.names import choose_name,name_text,name_key
from ud.portable import check_state
from ud.faction_rules import reputation_for,reputation_factions

@pytest.fixture(scope='module',autouse=True)
def carnival():
    r=get_module('carnival_of_shadows')
    assert r and r['valid'],r.get('errors')
    with module_scope('carnival_of_shadows',r['data']):yield

def test_independent_troupes_and_anatomical_compatibility():
    profiles=read('species');assert len(profiles)==14
    assert sum(len(p['subtypes']) for p in profiles.values())>=84
    assert len(classes())==30 and len(reputation_factions())==12
    networks={x['id']:x for x in read('groupings')[0]['members']}
    assert networks['wandering_performers']['species']==['humans']
    m=matrix();assert set().union(*(set(x['classes']) for x in m.values()))==set(classes())
    for i,(species,entry) in enumerate(m.items()):
        for subtype,allowed in entry['subtypes'].items():assert allowed
        for cl in entry['classes']:
            assert any(species in t['species'] and cl in t['classes'] for t in networks.values())
        st=foundation(2018+i,'custom',{'faction_id':species,'archetype':entry['classes'][0],'rank':1})
        assert st['species']==species and state_class_allowed(st)
        assert reputation_for(st)==st['groups']['troupe']
        assert st['form'].endswith('stage form')
        assert st['origin']==st['groups']['home_origin']
        assert st['actual_age']>=st['age']
        d=view(st);validate_state(st)
        assert (d['visible_age'] is not None)==(species in config()['human_forms'])
        assert (d['fabrication_year'] is not None)==(species not in config()['human_forms'])
        if species not in config()['human_forms']:
            p=read('species')[species]
            for k in ('skin','hair_color','body_build','face'):assert st.get(k)=='none'
            assert st.get('personality') not in ('none',None,'')
            assert st.get('motivation') not in ('none',None,'')
            assert st.get('supernatural_traits') not in ('none',None,'')
            facts=_fiction_facts(st)
            assert not ({'age','height','actual_age','apparent_age'} & set(facts))
            assert p['nonbiological']
        bad=next((cl for cl in classes() if cl not in entry['classes']),None)
        if bad:
            with pytest.raises(ValueError):foundation(880+i,'custom',{'faction_id':species,'archetype':bad})
    # Explicitly test that material-specific slots cannot be used by humans.
    slots=read('anatomy')['types']
    assert {'puppet_body','joint_mechanism','strings','painted_face','control_cross','decorative_components'}<=set(slots['puppet']['allowed_slots'])
    assert {'mechanical_core','gear_assembly','structural_frame','artificial_limbs','decorative_casing','power_mechanism'}<=set(slots['mechanical']['allowed_slots'])
    assert {'reflective_core','glass_surface','mirror_frame','spectral_anchor','reflection_fragment'}<=set(slots['reflective']['allowed_slots'])
    assert not {'puppet_body','mechanical_core','reflective_core'}&set(slots['human']['allowed_slots'])

def test_every_class_starts_and_has_valid_stage_dossier():
    m=matrix();names=set()
    for i,cl in enumerate(classes()):
        fid=next(f for f,row in m.items() if cl in row['classes'])
        st=foundation(3456+i,'custom',{'faction_id':fid,'archetype':cl,'rank':1})
        st['assigned_name']=choose_name(st,names)
        identity=local_bio(st);s=finalize(st,identity)
        assert s['abilities'] and s['loadout']
        d=s['carnival_identity'];assert d['original_role']==cl
        assert d['stage_identity'] in biography_prompt(s)
        assert identity['first_name']==st['assigned_name']['first_name']
        validate_state(s);check_state(s)
    assert len(names)==30

def test_weighted_ages_long_lived_and_cultural_names():
    sample=lambda cl:[_weighted_age({'seed':i,'archetype':cl,'species':'humans','age':30},config()) for i in range(1500)]
    usual=sample('comedian');older=sample('ringmaster');younger=sample('acrobat')
    assert sum(25<=x<=40 for x in usual)/len(usual)>.65
    assert sum(x>40 for x in older)>sum(x>40 for x in usual)
    assert sum(x<25 for x in younger)>sum(x<25 for x in usual)
    s=foundation(1821,'custom',{'faction_id':'vampires','archetype':'ringmaster','age':30,'groups':{'home_origin':'france'}})
    assert s['age']==s['carnival_identity']['visible_age']==30
    assert s['actual_age']>=70 and s['actual_age']==s['carnival_identity']['actual_age']
    assert s['name_pool']=='france'
    pool=read('names')['pools']['france']
    pair=choose_name(s);assert pair['last_name'] in pool['last']
    t=copy.deepcopy(s);t['carnival_identity']['stage_identity']='Forged title'
    with pytest.raises(ValueError):validate_state(t)
    t=copy.deepcopy(s);t['name_pool']='germany'
    with pytest.raises(ValueError):validate_state(t)
    # Dossier retains actual century-long age, but generic appearance age is
    # never passed to the visual renderer as a human apparent-age override.
    assert _fiction_facts(s)['carnival_dossier']['actual_age']==s['actual_age']

def test_traits_names_and_optional_alternatives():
    p=read('names');assert p['pool_policy']=='strict' and len(p['pools'])>=23
    traits=read('individualization')['traits']
    assert len(traits)>=84 and len({t['id'] for t in traits})==len(traits)
    assert len({json.dumps(t['effects'],sort_keys=True) for t in traits})==len(traits)
    from ud.narrative_identity import validate_state as narrative_validate
    for i in range(16):
        s=foundation(7097+i,'custom',{'faction_id':'living_marionettes','archetype':'marionette_performer'})
        assert s['carnival_identity']==foundation(7097+i,'custom',{'faction_id':'living_marionettes','archetype':'marionette_performer'})['carnival_identity']
        narrative_validate(s)
        if s['narrative_identity']['alternative_form']:
            assert s['narrative_identity']['alternative_form'].endswith('backstage guise')
            break
    else:pytest.fail('No on-demand authored alternate found')
