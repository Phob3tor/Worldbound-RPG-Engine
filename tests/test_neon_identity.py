"""Authoritative Neon identity, actual original/visible age, anatomy, portability."""
import copy,json
import pytest
from pathlib import Path
from ud.content import module_scope,read,classes
from ud.module_registry import manifest_record
from ud.rpg import foundation,finalize,local_bio,biography_prompt,_fiction_facts
from ud.neon_identity import config,validate_state,view,_weighted_age,visually_aged
from ud.compatibility import matrix,state_class_allowed
from ud.names import choose_name
from ud.portable import check_state
from ud.faction_rules import reputation_for,reputation_factions
from ud.portrait_visual import render_visual
from ud.media_subject import render_neon,protected_addition
from ud.portrait_visual import visual_details

@pytest.fixture(scope='module',autouse=True)
def neon():
    p=Path(__file__).resolve().parents[1]/'modules'/'neon_divide';r=manifest_record(p)
    assert r['valid'],r['errors']
    with module_scope('neon_divide',r['data']):yield

def test_original_body_form_and_factions():
    profiles=read('species');assert len(profiles)==12 and sum(len(x['subtypes']) for x in profiles.values())>=72
    assert len(classes())==30 and len(reputation_factions())==12
    m=matrix()
    for i,(species,entry) in enumerate(m.items()):
        for subtype,allowed in entry['subtypes'].items():assert allowed
        st=foundation(2018+i,'custom',{'faction_id':species,'archetype':entry['classes'][0],'rank':1})
        assert st['species']==species and state_class_allowed(st)
        assert reputation_for(st)==st['groups']['affiliation']
        assert st['origin']==st['groups']['home_origin']
        d=view(st);validate_state(st)
        assert d['orig_body_form']==species and d['orig_subtype']==st['subtype']
        assert d['current_body_form_id']==species
        assert (d['visible_age'] is not None)==visually_aged(st,config())
        if d['visible_age'] is None:assert not ({'age','height','actual_age','apparent_age'} & set(_fiction_facts(st)))
        st['assigned_name']=choose_name(st);s=finalize(st,local_bio(st));check_state(s)
    assert read('anatomy')['types']['digital']['allowed_slots']==['class_equipment','technical_accessory','personal_keepsake','interface_module','projection_focus']

def test_weighted_ages_and_strict_dossier():
    ages=[_weighted_age({'seed':i,'archetype':'street_samurai'},config()) for i in range(1500)]
    assert sum(25<=x<=40 for x in ages)/len(ages)>.65
    st=foundation(3432,'custom',{'faction_id':'androids','subtype':'androids_expressive_android','archetype':'synthetic_philosopher','age':30});d=view(st)
    assert d['visible_age']==30 and d['actual_age']>=45 and d['manufacture_year']==config()['year']-d['actual_age']
    t=copy.deepcopy(st);t['neon_identity']['orig_body_form']='humans'
    with pytest.raises(ValueError):validate_state(t)
    t=copy.deepcopy(st);t['name_pool']='humans'
    with pytest.raises(ValueError):validate_state(t)
    assert d['original_profession'] in biography_prompt(st)

def test_portraits_are_original_anatomy_not_random_cyberware():
    st=foundation(2018,'custom',{'faction_id':'humans','archetype':'street_samurai','age':32});p=render_neon(st,visual_details(st))
    assert p['subject']['original_body_form']=='humans' and p['subject']['current_body_form']=='humans'
    assert 'no additional visible installed modifications' in p['content'].lower() and p['subject']['installed_visible_modifications']==[]
    assert 'approximately 32 years old' in p['content']
    assert 'extra cybernetic implants' not in protected_addition('extra cybernetic implants with cinematic photography; soft neon ambience',{'protected':True,'neon':True}).lower()
    for sid,sub in [('androids','androids_crawler_android'),('digital_entities','digital_entities_luminous_knot'),('holographic_beings','holographic_beings_light_bloom'),('autonomous_machines','autonomous_machines_utility_crawler')]:
        st=foundation(2200,'custom',{'faction_id':sid,'subtype':sub});p=render_neon(st,visual_details(st));assert st['gender']=='unspecified' and view(st)['visible_age'] is None
        assert not any(t in visual_details(st)['traits'] for t in ('skin','hair_color','body_build','face'))
        assert 'approximately' not in p['content']

def test_traits_and_deterministic_names():
    rows=read('individualization')['traits'];assert len(rows)>=80 and len({t['id'] for t in rows})==len(rows)
    assert len({json.dumps(t['effects'],sort_keys=True) for t in rows})==len(rows)
    assert read('names')['pool_policy']=='strict'
    s=foundation(433,'custom',{'faction_id':'humans'});name=choose_name(s)
    assert choose_name(s)==name
    assert view(s)==view(foundation(433,'custom',{'faction_id':'humans'}))

def test_exact_visible_installs_and_removal_preserve_original_identity():
    from ud.implants import cfg,roll,compatible,visible_fragments,current_body_form
    st=foundation(2018,'custom',{'faction_id':'humans','archetype':'street_samurai','age':32});base=copy.deepcopy(st['neon_identity']);before=render_neon(st,visual_details(st))
    assert 'absolutely no visible cybernetic parts' in before['content']
    for category,d in cfg()['categories'].items():
        if d['organic'] or not d['visible']:continue
        f=roll(103,2,category)
        slot=next((slot for slot in d['slots'] if cfg()['slots'][slot]['visible'] and compatible(st,f,slot)),None)
        if slot:break
    else:pytest.fail('No visible compatible implant for human')
    st['implants']={slot:{'id':'exact-visible','seed':103,'quality':2,'facts':f,'level':1,'condition':100}}
    assert visible_fragments(st)
    after=render_neon(st,visual_details(st));assert st['neon_identity']==base and current_body_form(st)=='lightly_augmented_humans'
    assert 'absolutely no visible cybernetic parts' not in after['content']
    assert after['subject']['installed_visible_modifications']==visible_fragments(st)
    assert visible_fragments(st)[0] in after['content']
    from ud.art_direction import compose_prompt
    from ud.rpg import image_prompt
    composed=compose_prompt({},'character_portrait',image_prompt(st),{'positive_prompt':'Add extra cybernetic implants; cinematic photography'})['prompt']
    assert 'extra cybernetic implants' not in composed and visible_fragments(st)[0] in composed
    assert 'completely natural human anatomy' not in composed
    assert view(st)['original_body_form']=='Humans' and view(st)['current_body_form']=='Lightly Augmented Humans'
    assert len(_fiction_facts(st)['neon_dossier']['installed_modifications'])==1
    st['implants']={};assert current_body_form(st)=='humans'
    assert render_neon(st,visual_details(st))['content']==before['content']
    assert st['neon_identity']==base
