"""Optional identity lore, distinct symbols, mixed names and capped pair synergy."""
import copy,json
import pytest
from ud.content import module_scope,read
from ud.names import choose_name,name_text,validate_identity_name
from ud.narrative_identity import validate_config,validate_state,assign,view,bio_facts
from ud.groupings import groups_for,assign_groups,validate_state as validate_groups,valid_pairs
from ud.rpg import foundation,finalize,local_bio,parse_bio,_fiction_facts
from ud.synergies import definitions,resolve
from ud.compatibility import state_class_allowed
from ud.portable import check_state

def test_module_authored_mixed_name_schemas():
    names={'pool_policy':'strict','first':['Adrian'],'last':['Vale'],'alias':['Echo'],
           'pools':{'title':{'name_mode':'mononym','first':['The Woman Behind the Door','The Last Passenger','Echo-17'],'last':['Not used']},
                    'ordinary':{'name_mode':'pair','first':['Evelyn'],'last':['Nevermore']}}}
    with module_scope('underworld-dynasty',{'names':names}):
        used=set();base={'seed':31,'name_pool':'title'}
        titles=[choose_name(base,used) for _ in range(3)]
        assert {name_text(p) for p in titles}==set(names['pools']['title']['first'])
        assert all(p['last_name']=='' for p in titles)
        with pytest.raises(ValueError):choose_name(base,used)
        fake={'first_name':'Renamed','last_name':'Surname','personality':'alert','biography':'Renamed Surname rests.','motivation':'Shelter'}
        bio=parse_bio(json.dumps(fake),titles[0]);validate_identity_name(base,bio)
        assert bio['first_name']==titles[0]['first_name'] and bio['last_name']==''
        ordinary=choose_name({**base,'name_pool':'ordinary'})
        validate_identity_name({**base,'name_pool':'ordinary'},ordinary)
        with pytest.raises(ValueError):validate_identity_name({**base,'name_pool':'ordinary'},bio)
        with pytest.raises(ValueError):validate_identity_name(base,ordinary)

def _test_dims():
    symbols=[{'id':k,'name':k.title()} for k in ('door','key','mirror')]
    return [{'id':'primary_symbol','name':'Primary symbol','members':symbols},
            {'id':'secondary_symbol','name':'Secondary symbol','distinct_from':['primary_symbol'],'members':symbols}]

def test_distinct_group_assignments_and_membership_import():
    with module_scope('underworld-dynasty',{'groupings':_test_dims()}):
        for i in range(25):
            st=foundation(500+i);assert st['groups']['primary_symbol']!=st['groups']['secondary_symbol']
            validate_groups(st);assert state_class_allowed(st)
        st=foundation(9,overrides={'groups':{'secondary_symbol':'key'}})
        assert st['groups']['secondary_symbol']=='key' and st['groups']['primary_symbol']!='key'
        with pytest.raises(ValueError):foundation(9,overrides={'groups':{'primary_symbol':'door','secondary_symbol':'door'}})
        st['groups']['secondary_symbol']=st['groups']['primary_symbol']
        with pytest.raises(ValueError):validate_groups(st)

def test_resonance_needs_two_members_and_modifier_is_capped():
    pairs=[{'dimensions':['primary_symbol','secondary_symbol'],'members':['door','key']}]
    rule={'id':'pair','name':'Door and Key','description':'Open an impossible passage','group_pairs':pairs,
          'effects':[{'type':'stat','stat':'initiative','power':.3}]}
    with module_scope('underworld-dynasty',{'groupings':_test_dims(),'synergies':[rule]}):
        a={'id':'a','archetype':'brawler','groups':{'primary_symbol':'door','secondary_symbol':'key'}}
        b={'id':'b','archetype':'medic','groups':{'primary_symbol':'key','secondary_symbol':'mirror'}}
        assert not resolve([a])['active']
        r=resolve([a,b])
        assert r['active'][0]['id']=='pair'
        assert r['modifiers']['a']['initiative']==pytest.approx(.12)
        assert not valid_pairs([{'dimensions':['unknown'],'members':['door','key']}],{'primary_symbol':{'door','key'}})
        assert not valid_pairs([{'dimensions':['primary_symbol'],'members':['door','door']}],{'primary_symbol':{'door','key'}})

def test_narrative_deterministic_local_and_safe_import():
    cfg={'enabled':True,'origin_dreams':['A distant dawn','A lock without a door'],'memory_fragments':['A missing photograph','Forgotten tea']}
    validate_config({'dream_identity':cfg})
    with pytest.raises(ValueError):validate_config({'dream_identity':{**cfg,'origin_dreams':['x']*2}})
    with module_scope('underworld-dynasty',{'dream_identity':cfg,'groupings':_test_dims()}):
        b=foundation(9);assert b['narrative_identity']==foundation(9)['narrative_identity']
        assert not assign(b);assert b['narrative_identity']['origin_dream'] in cfg['origin_dreams']
        assert 'fiction_rule' in bio_facts(b)['narrative_identity']
        from ud.mock import bio as mock_bio
        facts=_fiction_facts(b)
        m=mock_bio(9,json.dumps(facts))
        assert '[MOCK]' in m['biography'] and b['narrative_identity']['origin_dream'] in m['biography']
        state=finalize(b,local_bio(b));check_state(state)
        assert view(state)['origin_dream']==b['narrative_identity']['origin_dream']
        changed=copy.deepcopy(state);changed['narrative_identity']['alternative_form']='arbitrary'
        with pytest.raises(ValueError):check_state(changed)
        changed=copy.deepcopy(state);changed['narrative_identity']['memory_fragment']='unapproved'
        with pytest.raises(ValueError):check_state(changed)
    legacy=foundation(9)
    assert 'narrative_identity' not in legacy and view(legacy) is None

def test_group_origin_is_canonical_not_an_llm_or_editor_choice():
    cfg={'enabled':True,'origin_dreams':['Dawn'],'memory_fragments':['Photo'],'origin_dimension':'origin_region'}
    dims=[{'id':'origin_region','name':'Origin Region','members':[{'id':'corridor','name':'The Corridor'}]}]
    appearance=read('appearance');appearance['origin']=[{'value':'corridor','weight':1}]
    validate_config({'dream_identity':cfg,'groupings':dims,'appearance':appearance})
    with pytest.raises(ValueError):
        validate_config({'dream_identity':cfg,'groupings':dims,'appearance':appearance,'anatomy':{'origin_from_habitat':True}})
    with module_scope('underworld-dynasty',{'dream_identity':cfg,'groupings':dims,'appearance':appearance}):
        st=foundation(42);assert st['origin']==st['groups']['origin_region']=='corridor'
        assert _fiction_facts(st)['origin']=='The Corridor'
        invalid=copy.deepcopy(st);invalid['origin']='different'
        with pytest.raises(ValueError):validate_state(invalid)

def test_dreaming_species_class_names_and_facts():
    from ud.module_registry import get_module
    module=get_module('the-dreaming');assert module and module['valid'],module.get('errors') if module else 'module missing'
    with module_scope('the-dreaming'):
        species=read('species');assert len(species)>=16
        groups=read('groupings');assert len(next(g for g in groups if g['id']=='primary_symbol')['members'])>=40
        named=set();classes=set();form_count=0
        for i,(species_id,p) in enumerate(species.items()):
            from ud.compatibility import candidates
            for index,subtype in enumerate(p['subtypes']):
                allowed=list(candidates(species_id,subtype['id']))
                for f in subtype['forms']:
                    chosen=allowed[form_count%len(allowed)]
                    b=foundation(i*100000+form_count+19,overrides={'faction_id':species_id,'subtype':subtype['id'],'form':f['value'],'rank':3,'archetype':chosen})
                    assert b['species']==p['species'];assert state_class_allowed(b);validate_state(b)
                    assert b['groups']['primary_symbol']!=b['groups']['secondary_symbol']
                    assert b['origin']==b['groups']['origin_region']
                    pair=choose_name(b,named);b['assigned_name']=pair
                    lore=local_bio(b);validate_identity_name(b,lore);validate_groups(b);classes.add(b['archetype'])
                    assert _fiction_facts(b)['narrative_identity']['memory_fragment']==b['narrative_identity']['memory_fragment']
                    # One completed loadout and backup-valid character per
                    # species; every form above still receives a full identity.
                    if index==0 and f is subtype['forms'][0]:
                        st=finalize(b,lore);check_state(st)
                    form_count+=1
            print("Identity forms verified:",species_id,form_count,flush=True)
        assert form_count>=100 and len(named)==form_count
