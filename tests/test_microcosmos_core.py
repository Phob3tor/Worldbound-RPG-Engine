"""Fictional Microcosmos content: identities, classes, bounded game resources and effects."""
import copy,json
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,choose_alias
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud import anatomy

@pytest.fixture(scope='module',autouse=True)
def micro():
    r=get_module('microcosmos');assert r and r['valid'],r.get('errors')
    with module_scope('microcosmos',copy.deepcopy(r['data'])):yield

def variants():
    return [(g,v) for g,p in read('species').items() for v in p['subtypes']]

def recruit(i,g,v,cl,r=6,l=135):
    b=foundation(i,'custom',{'archetype':cl,'faction_id':g,'subtype':v,'rank':r});b['level']=l
    st=finalize(b,local_bio(b));return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_core_declarations_and_tactical_diversity():
    vs=variants();assert len(vs)==256 and len({v['taxon_id'] for _,v in vs})==256
    assert len({v['id'] for _,v in vs})==256 and len(classes())==24 and len(read('species'))==16
    assert all(v['variant_kind']=='form' and 'Fictional form' in v['scientific_name'] for _,v in vs)
    assert len(abilities())==504 and len({(a['target'],json.dumps(a['effects'],sort_keys=True)) for a in abilities().values()})==504
    assert len(read('status_effects'))==48 and len(read('damage_types'))==9 and len(read('combat_resources')['definitions'])==3
    assert len(read('talents')['trees'])==40 and len(read('development')['evolution']['paths'])==7
    assert all(len(p)==3 for p in read('combat_resources')['classes'].values())
    assert len(read('summons')['templates'])==8
    for cl in classes():
        kit=[a for a in abilities().values() if a.get('classes')==[cl]]
        assert len(kit)==20 and len([a for a in kit if a.get('ability_type')=='ultimate'])==2
    de=get_module('microcosmos')['locales']['de']
    assert all(v['name'] in de for _,v in vs)
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())
    assert all(not t.get('species') and not t.get('subtypes') for t in read('individualization')['traits'])

def test_every_form_and_class_independent_sexless_designation():
    m=matrix();used=set();all_classes=set(classes());rank_rates={}
    for i,(group,v) in enumerate(variants()):
        allowed=set(v['allowed_classes']);assert allowed==set(m[group]['subtypes'][v['id']])
        for cl in all_classes:assert anatomy.allowed_class(group,v['id'],cl)==(cl in allowed),(group,v['id'],cl)
        cl=v['allowed_classes'][i%len(allowed)]
        b=foundation(5000+i,'custom',{'faction_id':group,'subtype':v['id'],'archetype':cl,'rank':(i%6)+1})
        nm=choose_name(b,used);assert nm['first_name'] and nm['last_name']==''
        assert b['rank']==(i%6)+1 and b['species']==group
        assert b['subtype']==v['id'] and b['taxon_id']==v['taxon_id'] and b['variant_kind']=='form'
        assert b['anatomy_id']==v['anatomy_id'] and b['size_id']==v['size_id']
        assert b['age_phase_name'] in ('Early Form','Stable Form','Developed Form')
        assert b['envelope_type']==v['envelope_type'] and b['energy_economy']==v['energy_economy']
        assert b['origin'] in v['habitat_ids']
        prompt=image_prompt(b);assert v['visual']['anatomy'].lower().rstrip('.') in prompt.lower(),v['id']
        assert v['name'].lower() not in prompt.lower(),v['id']
        assert 'fictional' in prompt.lower(),v['id']
        assert choose_alias(b)==''
    assert len(used)==256
    # Inert particle-style fictional forms cannot acquire any reproduction,
    # biological harvesting or actual living-cell expertise by construction.
    for g in ('viruses','bacteriophages'):
        for v in read('species')[g]['subtypes']:
            assert not set(v['allowed_classes']) & {'replicator','colony_architect','phototroph','chemotroph','phagocyte','regenerator'}
    pairs=[('bacteria','bacteria_azure_rod'),('viruses','viruses_prism_token'),('microfauna','microfauna_moss_wanderer'),('colonial_organisms','colonial_organisms_obsidian_colony')]
    for g,v in pairs:
        rank_rates[g]=[foundation(seed,'standard',{'faction_id':g,'subtype':v})['rank'] for seed in range(100)]
        assert recruit(7,g,v,'adaptive_survivor',1,1)['state']['rank']==1
        assert recruit(7,g,v,'adaptive_survivor',6,135)['state']['rank']==6
    assert len({tuple(v) for v in rank_rates.values()})==1

def test_all_504_abilities_actual_combat():
    vs=variants();defs=abilities()
    ally=recruit(101,'microalgae','microalgae_virid_lens','energy_harvester')
    enemy=recruit(102,'diatoms','diatoms_silica_sentinel','structural_defender')
    cache={}
    for i,d in enumerate(defs.values()):
        possible=[]
        for g,v in vs:
            if d.get('species') and g not in d['species']:continue
            if d.get('subtypes') and v['id'] not in d['subtypes']:continue
            if not anatomy.matches(v,d):continue
            for cl in v['allowed_classes']:
                if d.get('classes') and cl not in d['classes']:continue
                possible.append((g,v['id'],cl));break
        assert possible,d['id']
        g,v,cl=possible[i%len(possible)];key=(g,v,cl)
        if key not in cache:cache[key]=recruit(300+i,g,v,cl)
        c=copy.deepcopy(cache[key]);st=c['state']
        assert ability_compatible(st,d),d['id']
        st['abilities'][d['id']]=5;passive=d['category']=='passive'
        st['loadout']=[] if passive else [d['id']];st['passives']=[d['id']] if passive else []
        s=make_battle([c,ally],[enemy],773,difficulty='hard')
        s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0';u['ap']=5
        for pool in u.get('resources',{}).values():pool['current']=pool['max']
        assert set(u['resources'])=={'cellular_energy','nutrients','structural_integrity'}
        for x in s['units']:
            if x['id']!='A0':
                for p in x.get('resources',{}).values():p['current']=p['max']//2
        if passive:
            assert len(u['passive_effects'])>=len(d['effects'])
            simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s['abilities'][d['id']]);assert legal,d['id']
            assert d['id'] in {x['id'] for x in available(s,u)},d['id']
            action(s,d['id'],legal[0]['id'])
            if any(e['op']=='summon' for e in d['effects']):assert any(v.get('summon') for v in s['units']),d['id']
        assert all(0<=x['hp']<=x['max_hp'] and 0<=x['ap']<=5 and all(0<=p['current']<=p['max'] for p in x.get('resources',{}).values()) for x in s['units'])
