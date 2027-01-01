"""Actual FLUX graph and deterministic module age rules, no inference claim."""
import copy, json,re
from pathlib import Path
import pytest
from ud.content import module_scope,read,classes
from ud.module_registry import get_module
from ud.rpg import foundation,image_prompt_data
from ud.age_distribution import config,resolve,metadata,validate
from ud.compatibility import candidates
from ud import art_direction as art,flux,comfy,mock
from ud.generation_settings import default_generation_settings
MODS='underworld-dynasty modern-horror arena-of-empires arcane-realms legends-of-olympus galactic-dominion tides-of-fortune ascendant ashes-of-humanity wild-dominion microcosmos dead-mans-frontier the-dreaming midnight-society celestial-bureaucracy the-grand-debate embers_of_resistance great_expedition last_broadcast carnival_of_shadows neon_divide'.split()
@pytest.mark.parametrize('module',MODS)
def test_actual_composed_graph_subject_age_style_and_seed(module):
    with module_scope(module):
        data=get_module(module);assert data['valid'],data.get('errors');assert config()
        st=foundation(42,'custom');before=copy.deepcopy(st);info=image_prompt_data(st)
        assert info['prompt_version']=='1.20' and info['template_id'] and info['age']['configured']
        assert st==before and not re.search(r'\$\{?\w+',info['content'])
        s=default_generation_settings();s['art_direction']={'global_style':'watercolor'}
        s['flux_config']={'loras':[{'id':'ink','model':'ink.safetensors','enabled':True,'model_strength':.7,'clip_strength':0.,'trigger_words':'ExactInkTrigger'}]}
        effective=art.image_settings(s,'character_portrait',subject=st)
        composed=art.compose_prompt(effective,'character_portrait',info['content'])
        name,p,g,digest=flux.image_graph(effective,composed['prompt'],123,composed=True)
        n,k=p['map']['prompt'];text=g[str(n)]['inputs'][k]
        assert text==p['_effective']['prompt'] and 'ExactInkTrigger' in text and p['_effective']['seed']==123
        assert 'WB_CHARACTER_SUBJECT' not in text and 'WB_VISUAL_CONTEXT' not in text and not re.search(r'\$\{?\w+',text)
        assert not comfy.validate_graph(g,mock.schema())
        assert composed['style_id']=='watercolor' and not composed['negative_prompt']
        if info['age']['visible_age'] is None:assert 'apparent age '+str(st['age']) not in text.lower()
        else:assert str(info['age']['visible_age']) in text
        assert st==before

def test_weighted_age_distribution_and_overrides():
    with module_scope('midnight-society'):
        ages=[foundation(i,'custom',{'archetype':'field_agent'})['age'] for i in range(500)]
        assert sum(25<=a<=40 for a in ages)/len(ages)>.65 and sum(a>=61 for a in ages)/len(ages)<.05
        assert foundation(4,'custom',{'age':72})['age']==72
        old=foundation(4,'custom',{'age':66});copy_old=copy.deepcopy(old);image_prompt_data(old);assert old==copy_old
    with module_scope('the-grand-debate'):
        ages=[foundation(i,'custom',{'archetype':'mentor'})['age'] for i in range(500)];assert sum(a>=41 for a in ages)/len(ages)>.45
    with module_scope('arcane-realms'):
        st=foundation(77,'custom',{'faction_id':'high_elves','subtype':'starborn','age':30});assert 30<st['actual_age']<=600 and st['age']==30
        info=image_prompt_data(st);assert info['age']['visible_age']==30 and 'approximately 30 years old' in info['content'] and str(st['actual_age']) not in info['content']

def test_nonhuman_and_conflicting_style_additions():
    cases=[('modern-horror','werewolves','moonbound','hybrid lupine form',['canine muzzle','wolf ears','fur']),('arcane-realms','constructs','stone_guardian',None,['stone','rune']),('galactic-dominion','threxians',None,None,['antennae','compound eyes']),('last_broadcast','living_puppet',None,None,['puppet','fabric']),('neon_divide','digital_entities','digital_entities_luminous_knot',None,['digital','signal'])]
    for module,fid,sub,form,terms in cases:
        with module_scope(module):
            args={'faction_id':fid};
            if sub:args['subtype']=sub
            if form:args['form']=form
            st=foundation(77,'custom',args);info=image_prompt_data(st)
            result=art.compose_prompt(default_generation_settings(),'character_portrait',info['content'],{'manual_prompt':'A different character, ordinary human with human face, extra arms. An oil painting. Dark textured atmosphere.'})
            assert all(x in result['prompt'].lower() for x in terms),(module,result['prompt'])
            assert 'extra arms' not in result['prompt'] and 'a different character' not in result['prompt'].lower()
            assert info['age']['visible_age'] is None
    with module_scope('underworld-dynasty'):
        result=art.compose_prompt(default_generation_settings(),'character_portrait','My raw authored design.',{'manual_prompt':'My exact manual prompt.'})
        assert result['prompt']=='My exact manual prompt.'

def test_negative_input_only_for_compatible_workflows(monkeypatch):
    with module_scope('underworld-dynasty'):
        s=default_generation_settings();s['cfg']=1.;s['negative_prompt']='unsupported negative content'
        with pytest.raises(flux.WorkflowError,match='CFG above 1'):
            flux.image_graph(s,'An adult person in a neutral setting.',3,composed=True)
        # Explicit conventional KSampler CFG is an opt-in supported
        # dual-conditioning setup, not an implicit FLUX default.
        s['cfg']=2.5;_,p,g,_=flux.image_graph(s,'An adult person in a neutral setting.',3,composed=True)
        assert p['_effective']['negative_prompt']=='unsupported negative content'
        # A custom mapped negative input stays authoritative even if a custom
        # workflow implements its own guidance differently.
        pg=flux.profile_graph
        def custom(*args,**kwargs):
            profile,graph,sha=pg(*args,**kwargs);profile['map']['negative_prompt']=['999','text'];graph['999']={'class_type':'CLIPTextEncode','inputs':{'text':'old explicit negative','clip':['2',0]}};return profile,graph,sha
        monkeypatch.setattr(flux,'profile_graph',custom);s['cfg']=1.
        _,p,g,_=flux.image_graph(s,'A neutral individual.',3,composed=True)
        assert g['999']['inputs']['text']=='unsupported negative content'

def test_style_is_not_a_substitution_of_subject():
    with module_scope('arcane-realms'):
        st=foundation(42,'custom',{'faction_id':'dragonkin','subtype':'embercrest'});info=image_prompt_data(st);before=copy.deepcopy(st)
        for style in ('photorealistic','anime','oil-painting','pixel-art','3d-render'):
            result=art.compose_prompt(default_generation_settings(),'character_portrait',info['content'],{'style_id':style,'positive_prompt':'A generic human with human face.'})
            assert result['style_id']==style and 'draconic muzzle' in result['prompt'].lower() and 'a generic human with human face' not in result['prompt'].lower()
            assert result['prompt'].count(art.BUILTINS[style]['prompt'])==1
        assert st==before

def test_micro_and_wild_asset_art_is_not_an_animal_or_cell():
    for module in ('wild-dominion','microcosmos'):
        with module_scope(module):
            s=default_generation_settings();s['art_direction']={'global_style':'watercolor','prefix':'Soft natural light'}
            result=art.compose_prompt(s,'item','One original fitted accessory, centered on neutral gray.')
            assert result['prompt'].startswith('One original fitted accessory')
            assert 'non-anthropomorphic' not in result['prompt'] and 'exact natural animal' not in result['prompt']
            raw=art.compose_prompt(s,'character_portrait','A free manual artwork.',{'manual_prompt':'An independent manual portrait.'})
            assert raw['prompt']=='An independent manual portrait.'
