"""Wild Dominion core registry, every variant/class, ranks and actual abilities."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,choose_alias
from ud.compatibility import matrix,candidates
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud import anatomy

@pytest.fixture(scope='module',autouse=True)
def wild():
    r=get_module('wild-dominion')
    assert r and r['valid'],r.get('errors')
    with module_scope('wild-dominion',copy.deepcopy(r['data'])):yield

def recruit(i,pid,sub,cl,rank=6,level=135):
    b=foundation(i,'custom',{'archetype':cl,'faction_id':pid,'subtype':sub,'rank':rank})
    b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def variants():
    return [(g,v) for g,p in read('species').items() for v in p['subtypes']]

def test_unique_library_and_animal_taxonomy():
    vs=variants();assert len(vs)==311 and len({v['taxon_id'] for _,v in vs})==273
    assert len({v['id'] for _,v in vs})==311 and len(classes())==20 and len(read('species'))==16
    assert len(abilities())==442 and len({(a['target'],json.dumps(a['effects'],sort_keys=True)) for a in abilities().values()})==442
    assert len(read('status_effects'))==48 and len(read('damage_types'))==9 and len(read('combat_resources')['definitions'])==8
    for cl in classes():
        kit=[a for a in abilities().values() if a.get('classes')==[cl]]
        assert len(kit)==20 and len([a for a in kit if a.get('ability_type')=='ultimate'])==2
    assert set(v['variant_kind'] for _,v in vs)=={'species','breed','subspecies'}
    assert len([v for g,v in vs if g=='canids' and v['variant_kind']=='breed'])>=19
    assert len([v for g,v in vs if g=='felids' and v['variant_kind']=='breed'])>=10
    assert len(read('talents')['trees'])==36
    de=get_module('wild-dominion')['locales']['de']
    assert all(v['name'] in de for _,v in vs)
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())
    assert 'subject_kind' in read('prompts')
    # No breed determines trait type or rarity weight.
    assert all(not t.get('species') and not t.get('subtypes') for t in read('individualization')['traits'])

def test_every_variant_and_class_matrix_actual_generation():
    m=matrix();seen=set();used=set();all_classes=set(classes());rank_rates={}
    for i,(group,v) in enumerate(variants()):
        allowed=set(v['allowed_classes']);assert allowed==set(m[group]['subtypes'][v['id']])
        for cl in all_classes:assert anatomy.allowed_class(group,v['id'],cl)==(cl in allowed),(group,v['id'],cl)
        cl=v['allowed_classes'][i%len(allowed)];seen.add(cl)
        b=foundation(5000+i,'custom',{'faction_id':group,'subtype':v['id'],'archetype':cl,'rank':(i%6)+1})
        nm=choose_name(b,used);assert nm['first_name'] and nm['last_name']=='' and ' ' not in name_text(nm)
        assert b['rank']==(i%6)+1 and b['species']==group
        assert b['subtype']==v['id'] and b['taxon_id']==v['taxon_id'] and b['scientific_name']==v['scientific_name']
        assert b['anatomy_id']==v['anatomy_id'] and b['size_id']==v['size_id']
        assert b['age_phase'] in ('young_adult','adult','mature')
        prompt=image_prompt(b);assert v['name'].lower() in prompt.lower(),v['id']
        assert v['scientific_name'].lower() in prompt.lower(),v['id']
        assert 'non-anthropomorphic' in prompt.lower() or 'natural animal' in prompt.lower(),v['id']
        assert v['scientific_name'] in biography_prompt(b,'de')
        assert choose_alias(b)==''
    assert len(used)==311
    for group,sub,cl in [('canids','canids_beagle','constrictor'),('giants','giants_african_bush_elephant','aerial_hunter'),('birds_of_prey','birds_of_prey_golden_eagle','burrower')]:
        with pytest.raises(ValueError):foundation(7,'custom',{'faction_id':group,'subtype':sub,'archetype':cl})
    # The same sequence of random rarity draws is independent of selected
    # lineage/size. Common lions and Mythic Beagles can explicitly be created.
    pairs=[('canids','canids_beagle'),('felids','felids_lion'),('giants','giants_african_bush_elephant'),('small_mammals','small_mammals_european_hedgehog')]
    for g,v in pairs:
        rank_rates[g]=[foundation(seed,'standard',{'faction_id':g,'subtype':v})['rank'] for seed in range(120)]
        assert recruit(7,g,v,'survivor',rank=1,level=1)['state']['rank']==1
        assert recruit(7,g,v,'survivor',rank=6,level=135)['state']['rank']==6
    assert len({tuple(v) for v in rank_rates.values()})==1

def test_all_442_abilities_have_eligible_variant_and_execute():
    profiles=read('species');defs=abilities();vs=variants()
    ally=recruit(101,'canids','canids_beagle','scavenger')
    enemy=recruit(102,'giants','giants_african_bush_elephant','guardian')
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
        g,v,cl=possible[i%len(possible)]
        key=(g,v,cl)
        if key not in cache:cache[key]=recruit(300+i,g,v,cl)
        c=copy.deepcopy(cache[key]);st=c['state']
        assert ability_compatible(st,d),d['id']
        st['abilities'][d['id']]=5
        passive=d['category']=='passive';st['loadout']=[] if passive else [d['id']];st['passives']=[d['id']] if passive else []
        s=make_battle([c,ally],[enemy],773,difficulty='hard')
        s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0';u['ap']=5
        for pool in u.get('resources',{}).values():pool['current']=pool['max']
        if passive:
            assert len(u['passive_effects'])>=len(d['effects'])
            simulate(s,steps=4)
        else:
            legal=valid_targets(s,u,s['abilities'][d['id']]);assert legal,d['id']
            assert d['id'] in {x['id'] for x in available(s,u)},d['id']
            action(s,d['id'],legal[0]['id'])
        assert all(0<=x['hp']<=x['max_hp'] and 0<=x['ap']<=5 and all(0<=p['current']<=p['max'] for p in x.get('resources',{}).values()) for x in s['units'])
