"""Dead Man's Frontier core: fictional morphology, independent allegiances,
rank independence, bounded game counters and real combat ability execution."""
import copy,json
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,choose_alias
from ud.compatibility import matrix
from ud.combat import make_battle,simulate,action,valid_targets,available,active
from ud.faction_rules import reputation_for,reputation_factions
from ud.groupings import member_eligible

@pytest.fixture(scope='module',autouse=True)
def frontier():
    r=get_module('dead-mans-frontier');assert r and r['valid'],r.get('errors')
    with module_scope('dead-mans-frontier',copy.deepcopy(r['data'])):yield

def variants():
    return [(g,v) for g,p in read('species').items() for v in p['subtypes']]

def recruit(i,g,v,cl,power=None,rank=6,level=135):
    ov={'archetype':cl,'faction_id':g,'subtype':v,'rank':rank}
    if power:ov['groups']={'affiliation':power}
    b=foundation(i,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_core_declarations_distinct_skills_and_traits():
    vs=variants();assert len(vs)==72 and sum(len(v['forms']) for _,v in vs)==144
    assert len({v['id'] for _,v in vs})==72 and len({v['taxon_id'] for _,v in vs})==12
    assert len(classes())==26 and len(read('species'))==12 and len(reputation_factions())==12
    assert len(abilities())==550 and len({(a['target'],json.dumps(a['effects'],sort_keys=True)) for a in abilities().values()})==550
    assert len(read('status_effects'))==50 and len(read('damage_types'))==13 and len(read('combat_resources')['definitions'])==5
    assert len(read('talents')['trees'])==38 and len(read('compendium')['achievements'])==14
    assert all(len(p)==5 for p in read('combat_resources')['classes'].values())
    assert len(read('summons')['templates'])==6
    for cl in classes():
        kit=[a for a in abilities().values() if a.get('classes')==[cl]]
        assert len(kit)==20 and len([a for a in kit if a.get('ability_type')=='ultimate'])==2
    de=get_module('dead-mans-frontier')['locales']['de']
    assert all(v['name'] in de for _,v in vs)
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())
    assert all(not t.get('species') and not t.get('subtypes') for t in read('individualization')['traits'])
    assert any(e.get('time_states') for a in abilities().values() for e in a['effects'])
    assert any(e.get('op')=='resource' and e.get('resource')=='dread' for a in abilities().values() for e in a['effects'])
    assert any(e.get('op')=='drain_resource' and e.get('resource')=='dread' for a in abilities().values() for e in a['effects'])

def test_independent_species_allegiances_canonical_forms_and_ranks():
    m=matrix();used=set();count=0;seen=set();pools=read('names')['pools'];powers=read('groupings')[0]['members']
    for group,p in read('species').items():
        assert sorted(m[group]['classes'])==sorted(p['allowed_classes'])
        for cl in classes():
            if cl not in p['allowed_classes']:
                with pytest.raises(ValueError):foundation(84,'custom',{'archetype':cl,'faction_id':group})
        # Probe every valid species/allegiance pair with a legal actual class.
        for f in powers:
            legal=[cl for cl in p['allowed_classes'] if member_eligible(f,cl,group,group)]
            if not legal:
                with pytest.raises(ValueError):foundation(85,'custom',{'archetype':p['allowed_classes'][0],'faction_id':group,'groups':{'affiliation':f['id']}})
                continue
            cl=legal[count%len(legal)]
            b=foundation(5000+count,'custom',{'faction_id':group,'archetype':cl,'groups':{'affiliation':f['id']}})
            assert b['species']==group and reputation_for(b)==f['id']
            assert b['name_pool']==group;count+=1;seen.add(cl)
        for sub in p['subtypes']:
            for f in sub['forms']:
                b=foundation(1900+count,'custom',{'faction_id':group,'subtype':sub['id'],'form':f['value']})
                b['assigned_name']=choose_name(b,used);count+=1
                nm=b['assigned_name'];pool=pools[group]
                assert nm['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert nm['last_name'] in pool['last']
                assert b['subtype']==sub['id'];assert b['archetype'] in p['allowed_classes']
                prompt=image_prompt(b)
                assert p['visual']['anatomy'] in prompt or sub['visual']['anatomy'] in prompt,sub['id']
                assert sub['name'].lower() in biography_prompt(b,'de').lower() or sub['id'] in biography_prompt(b,'de')
                assert choose_alias(b)==choose_alias(b)
    assert count>240 and len(used)==144
    # Canonical living human and revenant deputies and a human court member.
    for g,sub,cl,pow in [('humans','humans_frontier_native','marshal','iron_deputies'),('revenants','revenants_grave_returned','marshal','iron_deputies'),('humans','humans_town_resident','drifter','pale_court')]:
        assert reputation_for(recruit(8,g,sub,cl,pow)['state'])==pow
    # Specters cannot become gunslingers, even in compatible political groups.
    with pytest.raises(ValueError):foundation(77,'custom',{'faction_id':'specters','archetype':'gunslinger'})
    pairs=[('humans','humans_frontier_native'),('specters','specters_mist_apparition'),('bonebound','bonebound_ivory_frame'),('riftborn','riftborn_prism_rift')]
    rates=[]
    for g,v in pairs:
        rates.append([foundation(seed,'standard',{'faction_id':g,'subtype':v})['rank'] for seed in range(100)])
    assert len({tuple(v) for v in rates})==1

def test_all_550_abilities_actual_combat():
    vs=variants();defs=abilities();powers=read('groupings')[0]['members'];profiles=read('species')
    ally=recruit(101,'humans','humans_town_resident','frontier_doctor','wandering_lanterns')
    enemy=recruit(102,'revenants','revenants_grave_returned','revenant_knight','iron_deputies')
    cache={}
    for i,d in enumerate(defs.values()):
        possible=[]
        for g,v in vs:
            if d.get('species') and g not in d['species']:continue
            if d.get('subtypes') and v['id'] not in d['subtypes']:continue
            for cl in profiles[g]['allowed_classes']:
                if d.get('classes') and cl not in d['classes']:continue
                for power in powers:
                    if d.get('groups',{}).get('affiliation') and power['id'] not in d['groups']['affiliation']:continue
                    if member_eligible(power,cl,g,g):
                        possible.append((g,v['id'],cl,power['id']));break
                else:continue
                break
        assert possible,d['id'];g,v,cl,power=possible[i%len(possible)];key=(g,v,cl,power)
        if key not in cache:cache[key]=recruit(300+i,g,v,cl,power)
        c=copy.deepcopy(cache[key]);st=c['state'];assert ability_compatible(st,d),d['id']
        st['abilities'][d['id']]=5;passive=d['category']=='passive'
        st['loadout']=[] if passive else [d['id']];st['passives']=[d['id']] if passive else []
        s=make_battle([c,ally],[enemy],773,difficulty='hard')
        s['order']=['A0',*[u['id'] for u in s['units'] if u['id']!='A0']];s['turn']=0;u=active(s);assert u['id']=='A0';u['ap']=5
        for pool in u.get('resources',{}).values():pool['current']=pool['max']
        assert set(u['resources'])=={'resolve','dread','stamina','focus','spirit'}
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
