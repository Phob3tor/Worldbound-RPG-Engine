"""Authored species morphology at the actual portrait and ComfyUI boundaries.

These are text/graph tests; they deliberately do not claim that a GPU produced
an image with this anatomy. All existing species and manifestations are covered.
"""
from copy import deepcopy
import pytest
from ud.content import module_scope,read
from ud.compatibility import candidates
from ud.rpg import foundation,image_prompt_data
from ud.art_direction import compose_prompt
from ud.generation_settings import default_generation_settings
from ud.jobs import graph_for
from ud import comfy,mock
from ud.enemy_portraits import pool_key,_prepare

MODULES=['modern-horror','arcane-realms','legends-of-olympus','arena-of-empires']

@pytest.mark.parametrize('module',MODULES)
def test_every_existing_species_subtype_and_form_has_a_visual_definition(module):
    with module_scope(module):
        for fid,profile in read('species').items():
            assert profile['visual']['anatomy'], fid
            assert profile['visual']['composition'], fid
            assert set(profile['form_visuals'])=={f['value'] for s in profile['subtypes'] for f in s['forms']}
            for i,subtype in enumerate(profile['subtypes']):
                assert subtype['visual'], (fid,subtype['id'])
                allowed=list(candidates(fid,subtype['id']))
                assert allowed
                for j,form in enumerate(subtype['forms']):
                    # Cycle variant, gender and archetype while preserving exact
                    # user-assigned subtype and form.
                    b=foundation(42+i*19+j,'custom',{'faction_id':fid,'subtype':subtype['id'],
                        'form':form['value'],'archetype':allowed[(i+j)%len(allowed)],'gender':('female','male','nonbinary')[(i+j)%3]})
                    previous=deepcopy(b)
                    result=image_prompt_data(b)
                    assert b==previous, 'diagnostic rendering must not alter stored appearance or identity'
                    assert result['subject']['species']==b['species']
                    assert result['subject']['subtype']==subtype['id']
                    assert result['subject']['form']==form['value']
                    assert {'Species','Subspecies','Manifestation'}<={x['label'] for x in result['visual_definition']['layers']}
                    assert profile['visual']['anatomy'].rstrip('.') in result['content']
                    assert result['visual_definition']['resolved']['composition']
                    assert result['content']!=result['original_content']
                    assert len(result['content'])<16000

# Required positive anatomical features, not just race names.
CASES=[
 ('modern-horror','vampires','feral','monstrous humanoid',('elongated fangs','dark subcutaneous veins','crimson glowing eyes')),
 ('modern-horror','undead','zombie','reanimated humanoid',('flaking dry skin','sunken cheeks','milky dead eyes')),
 ('modern-horror','undead','ghoul','grave-adapted creature',('long fingers','ashen grey leathery skin','pointed teeth')),
 ('modern-horror','werewolves','moonbound','hybrid lupine form',('wolf ears','canine muzzle','fangs','fur spreading')),
 ('modern-horror','werewolves','silverfang','fully transformed wolf-like humanoid',('true wolf head','upright wolf ears','clawed hands')),
 ('modern-horror','demons','cinderborn','ember-lit otherworldly manifestation',('glowing orange-red cracks','smoke-black horns','molten ember eyes')),
 ('modern-horror','angels','radiant','winged celestial humanoid',('feathered wings','luminous eyes','halo')),
 ('modern-horror','angels','watcher','humanlike guise',('supernatural eyes','holy symbols','feather-shaped beams')),
 ('modern-horror','spirits','poltergeist','floating silhouette',('translucent ectoplasm','dissolving contours','visible through the body')),
 ('arcane-realms','orcs','steppe','adult humanoid',('lower ivory tusks','heavy jaw','broad flattened nose')),
 ('arcane-realms','goblins','canal','adult humanoid',('oversized protruding pointed ears','hooked','compact wiry body')),
 ('arcane-realms','high_elves','starborn','adult humanoid',('long tapering pointed ears','high cheekbones')),
 ('arcane-realms','dark_elves','gloam','adult humanoid',('long pointed ears','slate','luminous ruby')),
 ('arcane-realms','dragonkin','embercrest','adult humanoid',('draconic muzzle','scale hide','slit reptilian pupils')),
 ('arcane-realms','lizardfolk','saltflat','adult humanoid',('fully reptilian face','scale-covered nostrils','slit pupils')),
 ('arcane-realms','undead','skeleton','adult humanoid',('bare bone skeleton','exposed skull','skeletal jaw')),
 ('arcane-realms','elementals','lightning','adult humanoid',('luminous violet-blue filaments','branching arcs')),
 ('arcane-realms','constructs','metal_golem','adult humanoid',('articulated plates','rivets','mechanical face')),
 ('legends-of-olympus','cyclopes','one_eyed_clan',None,('exactly one large central cyclopean eye','no second eyes')),
 ('legends-of-olympus','centaurs','horse_clan',None,('four-legged horse body','equine hooves','no human legs')),
 ('legends-of-olympus','gorgons','serpent_lineage',None,('living serpents','serpentine pupils')),
 ('legends-of-olympus','harpies','wind_kin',None,('feathered wings','bird talons')),
 ('legends-of-olympus','tritons','sea_lineage',None,('fish tail','finned ears','webbed fingers')),
 ('legends-of-olympus','underworld_shades','departed_soul',None,('translucent spectral','dissolving body contours')),
 ('legends-of-olympus','divine_automata','forge_creation',None,('articulated hammered bronze','axle joints','mechanical face')),
]
STYLES=('photorealistic','anime','western-comic','fantasy-illustration','oil-painting','3d-render','pixel-art')

def sample(fid,sid,form):
    return foundation(81,'custom',{'rank':3,'faction_id':fid,'subtype':sid,'archetype':next(iter(candidates(fid,sid))),
           'gender':'female',**({'form':form} if form else {})})

@pytest.mark.parametrize('module,fid,sid,form,terms',CASES)
def test_visible_morphology_survives_selected_styles_and_actual_workflow(module,fid,sid,form,terms):
    with module_scope(module):
        b=sample(fid,sid,form)
        content=image_prompt_data(b)['content']
        for marker in terms:assert marker.lower() in content.lower()
        for style in STYLES:
            settings=default_generation_settings();settings['art_direction']={'global_style':style}
            composed=compose_prompt(settings,'character_portrait',content)
            assert composed['style_id']==style
            for marker in terms:assert marker.lower() in composed['prompt'].lower()
        settings=default_generation_settings()
        settings['art_direction']={'global_style':'anime'}
        _,profile,graph,_=graph_for(settings,b,'portrait')
        node,field=profile['map']['prompt'];actual=graph[str(node)]['inputs'][field]
        for marker in terms:assert marker.lower() in actual.lower()
        assert not comfy.validate_graph(graph,mock.schema())

@pytest.mark.parametrize('module,fid,sid,form,terms',[CASES[3],CASES[5],CASES[6],CASES[8],CASES[15],CASES[16],CASES[17]])
def test_reusable_opponent_exact_species_and_form_prompt(module,fid,sid,form,terms):
    with module_scope(module):
        b=sample(fid,sid,form);key=pool_key(b['archetype'],'female',81,fid,sid,b['form'])
        spec={'key':key,'kind':'pool','label':'Test portrait','gender':'female','archetype':b['archetype'],'faction_id':fid,'subtype':sid,'form':b['form']}
        result=_prepare(None,None,spec,diagnostic=True)
        assert result['diagnostic']['subject']['form']==b['form']
        for marker in terms:assert marker.lower() in result['prompt'].lower()

@pytest.mark.parametrize('module,fid,sid,form',[('arcane-realms','undead','skeleton','adult humanoid'),('arcane-realms','constructs','arcane_automaton','adult humanoid'),('modern-horror','werewolves','moonbound','hybrid lupine form'),('legends-of-olympus','gorgons','serpent_lineage',None)])
def test_old_human_traits_cannot_overwrite_nonhuman_anatomy_or_saved_state(module,fid,sid,form):
    with module_scope(module):
        b=sample(fid,sid,form)
        # Mimic a legacy contradictory randomly assigned haircut and anatomy.
        b.update(hair_color='ordinary highlighted human hair',hairstyle='ordinary human haircut',facial_hair='ordinary human moustache',face='generic ordinary human oval face',body_build='ordinary human body',eye_shape='ordinary human eyes')
        original=deepcopy(b)
        new=image_prompt_data(b)
        assert b==original
        for k in ('hair_color','hairstyle','facial_hair','face','eye_shape'):
            assert b[k] not in new['content'], (fid,k)
        assert 'ordinary human haircut' in new['original_content'] or read('species')[fid].get('biological') is False


def test_named_modern_horror_bosses_preserve_visible_identity():
    with module_scope('modern-horror'):
        for id,terms in [('vault_lunar_alpha',('true lupine head','upright wolf ears','fur')),('vault_archon_silence',('silver feather wings','luminous eyes')),('vault_echo_keeper',('semi-transparent spectral','translucent facial contour'))]:
            spec=next(x for x in read('bosses') if x['id']==id)
            result=_prepare(None,None,{**spec,'key':f'boss:{id}:0','kind':'boss','boss_id':id,'label':spec['name']},diagnostic=True)
            assert spec['name'] in result['prompt']
            for marker in terms:assert marker.lower() in result['prompt'].lower()
