"""Integrated release contract for the nineteenth world and legacy opt-in boundary."""
from ud.module_registry import discover,compatible
from ud.content import module_scope,read
from ud import production_rules
from ud.rpg import foundation,finalize,local_bio

WORLD='last_broadcast'
FORMS={'live_action_human','cel_animated_human','cartoon_creature','animated_robot','stop_motion_entity','practical_effect_monster','living_puppet','costume_mascot','animated_object','spectral_broadcast','static_entity','signal_fragment','test_pattern_entity','retro_mechanical_being'}
NETWORKS={'news_network','midnight_horror','saturday_cartoons','commercial_network','action_channel','music_television','sports_network','science_channel','daytime_drama','western_classics','static_entities','lost_programming'}
CLASSES=set('news_anchor field_reporter weather_presenter talk_show_host investigative_journalist cartoon_hero cartoon_villain animated_trickster cartoon_inventor cartoon_sidekick creature_performer horror_protagonist midnight_monster spectral_performer practical_effects_specialist commercial_presenter product_mascot infomercial_host game_show_host comedy_performer action_hero stunt_performer sports_champion fitness_instructor music_performer television_scientist documentary_presenter broadcast_technician signal_manipulator static_weaver'.split())

def test_full_catalog_and_module_boundaries():
    modules=discover(force=True)
    assert len(set(modules)-{"carnival_of_shadows"})==19 and all(x['valid'] for x in modules.values()),{k:v['errors'] for k,v in modules.items() if not v['valid']}
    assert compatible(['1.16.x']) and compatible(['1.17.x']) and not compatible(['9.99.x'])
    rec=modules[WORLD];d=rec['data']
    assert rec['version']=='1.0.0' and set(rec['languages'])=={'en','de','fr','es','it'}
    assert {x['id'] for x in d['classes']}==CLASSES
    assert len(d['abilities'])>=500
    assert set(d['species'])==FORMS
    assert sum(len(s['subtypes']) for s in d['species'].values())>=80
    assert set(d['factions']['reputation_factions'])==NETWORKS
    assert set(n['id'] for g in d['groupings'] if g['id']=='network' for n in g['members'])==NETWORKS
    assert len(d['campaign'])==10 and sum(len(x['missions']) for x in d['campaign'])==50
    assert len(d['settlement']['buildings'])>=15
    assert len(d['expedition_journeys']['stages'])==9
    assert len(d['broadcast_production']['slots'])>=8
    for cat in ('classes','abilities','equipment'):
        ids=[x['id'] for x in d[cat]]; assert len(set(ids))==len(ids)
    for mid in modules:
        with module_scope(mid):
            assert bool(production_rules.cfg())==(mid==WORLD)
            assert bool(read('broadcast_identity',{}).get('enabled'))==(mid==WORLD)

def test_all_form_recruitment_uses_compatible_classes_and_networks():
    with module_scope(WORLD):
        classes=read('classes');networks=read('groupings')[0]['members']
        for k,form in enumerate(sorted(FORMS)):
            permitted=[x['id'] for x in classes if form in x.get('allowed_factions',[]) and any(form in g['species'] and x['id'] in g['classes'] for g in networks)]
            assert permitted,form
            state=foundation(5000+k,'custom',{'rank':3,'faction_id':form,'archetype':permitted[0]})
            state=finalize(state,local_bio(state))
            assert state['faction_id']==form
            assert state['archetype']==permitted[0]
            assert state['species']
