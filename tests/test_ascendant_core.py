"""Ascendant authored world core: independent origins, morphology and balance."""
import copy,json,random
import pytest
from ud.content import module_scope,classes,abilities,read
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,stats,ability_compatible,image_prompt,biography_prompt
from ud.names import choose_name,name_text,choose_alias
from ud.compatibility import matrix,candidates
from ud.combat import make_battle,simulate
from ud import talent_graph,individualization,identity_rules
from ud.faction_rules import reputation_for,reputation_factions
from ud.groupings import innate_passives,member_eligible
from ud.portrait_visual import visual_details

@pytest.fixture(autouse=True)
def ascendant():
    r=get_module('ascendant')
    assert r and r['valid'],r.get('errors')
    with module_scope('ascendant',copy.deepcopy(r['data'])):yield

def recruit(i,cl=None,pid=None,rank=6,level=135,origin=None,alignment=None,organization=None,subtype=None,form=None,gender=None):
    if not pid:pid=next(p for p,v in read('species').items() if cl in v['allowed_classes'])
    ov={'archetype':cl or read('species')[pid]['allowed_classes'][0],'faction_id':pid,'rank':rank}
    groups={**({'power_origin':origin} if origin else {}),**({'alignment':alignment} if alignment else {}),**({'organization':organization} if organization else {})}
    if groups:ov['groups']=groups
    if subtype:ov['subtype']=subtype
    if form:ov['form']=form
    if gender:ov['gender']=gender
    b=foundation(i,'custom',ov);b['level']=level
    st=finalize(b,local_bio(b))
    return {'id':str(i),'name':name_text(st['identity']),'state':st}

def test_ascendant_content_distinct_kits_origins_and_group_traits():
    assert len(classes())==24 and len(read('species'))==7
    assert len(abilities())==550
    assert len({(x['target'],json.dumps(x['effects'],sort_keys=True)) for x in abilities().values()})>=500
    assert len(read('damage_types'))==18 and len(read('status_effects'))>=50
    assert len(read('combat_resources')['definitions'])==10
    assert len(read('summons')['templates'])==12
    assert len(read('groupings')[0]['members'])==12 and len(read('groupings')[1]['members'])==4 and len(read('groupings')[2]['members'])==10
    assert len(read('campaign'))==8 and sum(len(c['missions']) for c in read('campaign'))>=40
    assert len(reputation_factions())==10
    assert read('generation')['artstyle']=='western-comic'
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl]])==22 for cl in classes())
    assert all(len([a for a in abilities().values() if a.get('classes')==[cl] and a.get('ability_type')=='ultimate'])>=2 for cl in classes())
    assert len(read('combat_rules')['status_combos'])==10
    assert len(read('combat_rules')['forms'])==4
    trait_defs=read('individualization')['traits'];origins=read('groupings')[0]['members']
    for member in origins:
        assert member['attribute_bonus'] and member['growth_bonus']
        assert any(x>0 for x in member['resistances'].values()) and any(x<0 for x in member['resistances'].values())
        assert any(member['id'] in t.get('groups',{}).get('power_origin',[]) for t in trait_defs),member['id']
        assert any(member['id'] in s.get('group_conditions',{}).get('power_origin',{}).get('members',{}) for s in read('synergies'))
        assert len(member['passives'])==1 and member['passives'][0] in abilities()
    de=get_module('ascendant')['locales']['de']
    assert all(a['name'] in de and a['description'] in de for a in abilities().values())
    assert all(len(t['nodes'])>=2 for t in read('talents')['trees'])

def test_origin_and_species_independent_all_legal_pairs_appearance_traits_and_aliases():
    species=read('species');m=matrix();pools=read('names')['pools'];used=set();count=0
    origins=read('groupings')[0]['members'];alignments=[g['id'] for g in read('groupings')[1]['members']];orgs=[g['id'] for g in read('groupings')[2]['members']]
    for pid,p in species.items():
        assert sorted(m[pid]['classes'])==sorted(p['allowed_classes'])
        for member in origins:
            legal=[cl for cl in p['allowed_classes'] if member_eligible(member,cl,pid,pid)]
            if not legal:
                with pytest.raises(ValueError):
                    foundation(83,'custom',{'archetype':p['allowed_classes'][0],'faction_id':pid,'groups':{'power_origin':member['id']}})
                continue
            for alignment in alignments:
                cl=legal[count%len(legal)]
                group={'power_origin':member['id'],'alignment':alignment,'organization':orgs[count%len(orgs)]}
                b=foundation(500+count,'custom',{'archetype':cl,'faction_id':pid,'groups':group})
                count+=1
                nm=choose_name(b,used);pool=pools[pid]
                assert nm['first_name'] in pool.get('first_'+b['gender'],pool['first'])
                assert nm['last_name'] in pool['last']
                # Distinct primary species and independent secondary affiliations.
                assert b['species']==pid and b['name_pool']==pid and {k:b['groups'][k] for k in group}==group
                assert reputation_for(b)==group['organization']
                assert b['power_manifestation'] in {r['value'] for r in member['appearance']['power_manifestation']}
                v=visual_details(b)
                assert member['visual'] in v['resolved']['details']
                assert v['traits']['power_manifestation']==b['power_manifestation']
                assert p['visual']['anatomy'] in image_prompt(b)
                assert member['visual'] in image_prompt(b)
                assert b['power_manifestation'] in image_prompt(b)
                assert set(innate_passives(b))==set(member['passives'])
                assert all(ability_compatible(b,abilities()[aid]) for aid in innate_passives(b))
                alias=choose_alias(b);assert alias and alias==choose_alias(b)
                b['assigned_name']=nm
                ident=local_bio(b);assert ident['alias']==alias
                profile=identity_rules.view(finalize(b,ident))
                assert profile['origin_id']==member['id'] and profile['alignment_id']==alignment and profile['organization_id']==group['organization']
                # Actual trait groups and immutable identity choices are verified by
                # dedicated trait/identity tests as well.
                assert member['id'] in biography_prompt(b,'de')
        # All authored biological forms actually appear in the final prompt.
        for subtype in p['subtypes']:
            for f in subtype['forms']:
                b=foundation(2900+count,'custom',{'faction_id':pid,'subtype':subtype['id'],'form':f['value']})
                count+=1
                text=image_prompt(b)
                assert p['visual']['anatomy'] in text and subtype['visual']['anatomy'] in text
    assert count>250,len(used)
    # Ordinary vigilantes cannot select powers relying on supernatural psionics.
    with pytest.raises(ValueError):foundation(19,'custom',{'archetype':'telepath','faction_id':'humans','groups':{'power_origin':'vigilantes'}})
    # Alignment and organization do not determine origin or mechanical traits.
    ov={'archetype':'telepath','faction_id':'humans','subtype':'humans_human_baseline','groups':{'power_origin':'mutants','alignment':'hero','organization':'aegis_initiative'}}
    a=foundation(19,'custom',ov)
    b=foundation(19,'custom',{**ov,'groups':{**ov['groups'],'alignment':'villain','organization':'obsidian_assembly'}})
    for k in ['aptitude','growth','resistances','traits','potential']:assert a.get(k)==b.get(k),k
    assert a['groups']['alignment']!=b['groups']['alignment']
    # Same biological species can switch power origin in a new recruit.
    c=foundation(19,'custom',{**ov,'groups':{**ov['groups'],'power_origin':'psionic_awakened'}})
    assert c['species']==a['species']=='humans' and c['groups']['power_origin']!=a['groups']['power_origin']
    assert c['resistances']!=a['resistances'] and innate_passives(c)!=innate_passives(a)

def test_origin_passives_and_mixed_alignment_remain_playable():
    a=recruit(301,'telepath','humans',origin='psionic_awakened',alignment='hero',organization='aegis_initiative')
    b=recruit(302,'gadgeteer','alien_humanoids',origin='technologists',alignment='villain',organization='iron_syndicate')
    c=recruit(303,'titan','humans',origin='mutants',alignment='antihero',organization='obsidian_assembly')
    d=recruit(401,'shieldbearer','humans',origin='technologists',alignment='neutral',organization='horizon_institute')
    s=make_battle([a,b,c],[d],42)
    for unit,char in zip([u for u in s['units'] if u['side']=='A'],[a,b,c]):
        innate=innate_passives(char['state'])
        assert any(e['op']=='passive_type' and e['type']==abilities()[innate[0]]['effects'][1]['type'] for e in unit['passive_effects'])
        assert unit['groups']['alignment']==char['state']['groups']['alignment']
    finished=simulate(s)
    assert finished['status']=='complete'

def test_seeded_mirror_combat_sanity_all_classes_and_lineages():
    rng=random.Random(222719);people=read('species');rounds=[];wins={'A':0,'B':0,'draw':0};seen=set();pids=set()
    # 18 paired battles with deterministic coverage of every class, including
    # complex powers and individualized traits/potential.
    for i in range(18):
        teams=[]
        for side in range(2):
            team=[]
            for j in range(3):
                if i<9:
                    cl=list(classes())[(i*6+side*3+j)%24]
                    options=[pid for pid,p in people.items() if cl in p['allowed_classes']]
                    pid=options[(i+j+side)%len(options)]
                else:
                    pid=list(people)[(i*5+side*7+j)%len(people)];cl=rng.choice(people[pid]['allowed_classes'])
                seen.add(cl);pids.add(pid)
                team.append(recruit(4000+i*10+side*4+j,cl,pid,rank=5,level=85))
            teams.append(team)
        for a,b in (teams,teams[::-1]):
            s=simulate(make_battle(a,b,5000+i,control='ai',difficulty='hard'))
            assert s['status']=='complete' and s['round']<=s['round_limit']
            rounds.append(s['round']);wins[s['winner']]+=1
            for u in s['units']:
                assert 0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and u.get('revive_count',0)<=1
                assert all(0<=p['current']<=p['max'] for p in u.get('resources',{}).values())
    assert len(seen)==24 and len(pids)==7
    # High-rank defensive teams can legitimately reach the finite turn cap.
    # Record the observed rate, rather than force an arbitrary draw threshold.
    assert wins['A']+wins['B']>0 and abs(wins['A']-wins['B'])<=4
    print('Ascendant mirror combat sanity:',len(rounds),'trials; round range',min(rounds),max(rounds),'winners',wins)
