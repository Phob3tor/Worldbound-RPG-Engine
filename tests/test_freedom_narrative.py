"""Creative Freedom 21-world narrative prompt and JSON contracts."""
import json,copy,re
from pathlib import Path
import pytest
from ud.content import module_scope,read
from ud.module_registry import discover,get_module
from ud.rpg import foundation,finalize,local_bio,biography_prompt,biography_system_prompt,narrative_biography_facts
from ud import llm_management as llm,narrative_text as n,mock
from ud.names import choose_name
from ud.generation_settings import default_generation_settings
from ud.jobs import settings_params
from ud.prompts import render
ROOT=Path(__file__).resolve().parents[1]

def worlds():return sorted(x.name for x in (ROOT/'modules').iterdir() if (x/'manifest.json').exists())
def representative_states(data,seed=12000):
    profiles=data.get('species',{})
    picks=list(profiles) if profiles else [None]
    # across all forms for every world, including unusual natural/digital shapes
    for i,fid in enumerate(picks):
        overrides={'rank':1}
        if fid:overrides['faction_id']=fid
        b=foundation(seed+i,'custom',overrides);b['assigned_name']=choose_name(b)
        yield b

def test_21_worlds_narrative_contexts_and_templates():
    assert len(worlds())==21
    count=0;kinds=set();examples={}
    for id in worlds():
        rec=get_module(id);assert rec and rec['valid'],(id,rec and rec['errors'])
        with module_scope(id,rec['data']):
            system=biography_system_prompt()
            assert 'fictional' in system.lower() and 'JSON' in system
            if id not in ('wild-dominion','microcosmos'):assert 'actual versus visible age' in system
            for b in representative_states(rec['data']):
                before=copy.deepcopy(b);facts=narrative_biography_facts(b)
                user=biography_prompt(b,'de');assert '$facts' not in user and '$language' not in user and 'Language: de (German)' in user
                assert json.loads(user.split('Character: ',1)[1])==facts
                assert 'first_name' in facts and 'last_name' in facts and facts['first_name']==b['assigned_name']['first_name']
                assert not {'stats','resistances','equipment','abilities','rank','level'}&set(facts)
                assert len(user)<11000 and b==before
                kind=facts['subject_kind'];kinds.add(kind)
                if kind in ('natural_animal','fictional_microform'):assert not {'age','height','class_name','identity_age'}&set(facts)
                else:assert facts['species'] and 'identity_age' in facts and facts.get('class_name')
                if id not in examples:
                    examples[id]={'system':system,'biography_user':user,'facts':facts}
                count+=1
            example={'name':'Original item','label':'Original item','category':'collectible','description':'The supplied fictional catalog description.'}
            for k in ('item_user','relationship_user','asset_lore_user'):
                prompt=render(k,language='French',facts=json.dumps(example));assert 'French' in prompt and 'Original item' in prompt and '$facts' not in prompt
            s=default_generation_settings();s['bio_language']='fr';base=next(representative_states(rec['data']))
            a=settings_params(s,base,'bio');r=settings_params(s,base,'bio',attempt=1,truncated=True)
            assert 'Language: fr (French)' in a['user_prompt'] and 'Final response contract' in a['system_prompt'] and 'Retry:' in r['system_prompt']
    assert count>=125 and {'natural_animal','fictional_microform','nonbiological_identity','fictional_individual'}<=kinds

def test_strict_json_and_guard():
    for raw in ('{"description":"one","description":"two"}','{"description":NaN}','{"description":"incomplete','{"description":"ok"}{"x":2}', '[1,2]'):
        with pytest.raises(ValueError):llm.decode_object(raw)
    assert llm.decode_object('```json\n{"description":"A complete object."}\n```')['description']=='A complete object.'
    with module_scope('underworld-dynasty'):
        with pytest.raises(ValueError):llm.description_result('{"description":"This object grants attack +99 and changes the permanent combat statistics."}')

def test_fixed_identity_and_nonhuman_contradictions():
    r=get_module('modern-horror');assert r['valid'],r['errors']
    with module_scope('modern-horror',r['data']):
        b=foundation(42,'custom',{'rank':1,'faction_id':'human' if 'human' in read('species',{}) else next(iter(read('species',{})))});b['assigned_name']=choose_name(b)
        identity=local_bio(b);facts=narrative_biography_facts(b);other=next((x for p in read('species',{}).values() for x in [p.get('species')] if isinstance(x,str) and len(x)>3 and x.casefold()!=str(b.get('species')).casefold()),None)
        if other:
            bad={**identity,'biography':f"They are a person. I am a {other}."}
            with pytest.raises(ValueError):n.validate_biography(b,bad,'en')
        age=facts.get('identity_age',{});known={v for v in age.values() if type(v) is int}
        if known:
            x=max(known)+20
            with pytest.raises(ValueError):n.validate_biography(b,{**identity,'biography':f'{identity["first_name"]} is {x} years old.'},'en')

def test_shared_history_does_not_invent_and_language_fallback():
    ctx={'names':['Ada Voss','Nara Vale'],'wins':0,'losses':1,'draws':0,'relationship':'Acquaintances','recorded_shared_events':[{'mode':'campaign','outcome':'loss','location':'harbor'}]}
    assert n.validate_shared_story('Ada Voss and Nara Vale consider the documented outcome.',ctx)
    for text in ('Ada Voss and Nara Vale are married.','Ada Voss and Nara Vale won a battle together.','A stranger reflects upon the result.'):
        with pytest.raises(ValueError):n.validate_shared_story(text,ctx)
    assert 'verbindet' in n.fallback_description('de','Ada Voss','relationship','Nara Vale')
    assert 'partagent' in n.fallback_description('fr','Ada Voss','relationship','Nara Vale')
    assert 'comparten' in n.fallback_description('es','Ada Voss','relationship','Nara Vale')
    assert 'condividono' in n.fallback_description('it','Ada Voss','relationship','Nara Vale')
    with module_scope('underworld-dynasty'):
        b=foundation(12004,'custom',{'rank':1});b['assigned_name']=choose_name(b)
        for lang,marker in [('de','Fiktionales Profil'),('fr','Profil fictif'),('es','Perfil ficticio'),('it','Profilo fittizio')]:
            f=n.fallback_biography(b,lang);assert marker in f['description'] and f['first_name']==b['assigned_name']['first_name']

def test_mock_localized_relationship_and_events():
    for lang in ('German','French','Spanish','Italian'):
        user='WORLDBOUND_RELATIONSHIP_STORY. Write in '+lang+'. Facts: {"names":["Ada Voss","Nara Vale"],"wins":0,"together":0}'
        text=mock.mock_relationship_story(user)['description'];assert 'Ada Voss' in text and 'Nara Vale' in text
        assert n.validate_shared_story(text,{'names':['Ada Voss','Nara Vale'],'wins':0,'relationship':'Acquaintances'})
