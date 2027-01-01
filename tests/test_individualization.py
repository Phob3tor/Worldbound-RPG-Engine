"""Seeded traits, bounded growth, user-confirmed legacy opt-in and combat effects."""
from copy import deepcopy
from collections import Counter
import math
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ud.content import module_scope,ATTRS,DAMAGE,read,ranks
from ud.module_registry import discover,get_module
from ud.rpg import foundation,finalize,local_bio,stats,primary,promote,add_xp,_fiction_facts,parse_bio
from ud import individualization as ind
from ud.combat import make_battle,make_unit,simulate,mods,estimate,heal_raw


def recruit(seed=5,rank=3,level=1,**overrides):
    b=foundation(seed,'custom',{'rank':rank,**overrides});b['level']=level;return finalize(b,local_bio(b))
def legacy(b):return {k:deepcopy(v) for k,v in b.items() if k not in ('individualization_version','traits','attribute_potential','individualized_at')}

def with_traits(state,*traits):
    return {**deepcopy(state),'individualization_version':1,'traits':list(traits),'attribute_potential':{a:'C' for a in ATTRS}}

def test_generic_catalog_unambiguous_effects_and_localized_names():
    rows=ind.generic_definitions();assert len(rows)>=100
    assert set(r['kind'] for r in rows.values())==set(ind.KINDS)
    with module_scope('underworld-dynasty'):
        for id,row in rows.items():
            assert all(row.get(k) for k in ('name','name_de','description','description_de'))
            assert set(row.get('excludes',[]))<=rows.keys()
            ind._validate_effects(row['effects'],row['kind'],list(ATTRS),list(DAMAGE),id)
        content=ind.catalog();assert len(content['traits'])>=100 and content['max_traits']==3
        assert [x['id'] for x in content['potential_grades']]==list(ind.GRADES)
        assert all(x['color'].startswith('#') for x in content['potential_grades'])
        assert all(k in content['effect_labels'] for r in content['traits'] for k in r['effects'])


def test_seeded_choices_are_reproducible_independent_of_rarity_and_identity_all_modules():
    mods=[id for id,r in discover().items() if r['valid']]
    assert {'underworld-dynasty','modern-horror','arena-of-empires','arcane-realms','legends-of-olympus','galactic-dominion','tides-of-fortune'}<=set(mods)
    for module in mods:
        with module_scope(module):
            ids=ind.definitions();counts=Counter();grades=Counter()
            for i in range(24):
                b=foundation(i,'custom',{'rank':1,'gender':'female'})
                high=foundation(i,'custom',{'rank':6,'gender':'male'})
                assert b['traits']==high['traits'] and b['attribute_potential']==high['attribute_potential']
                assert 'trait_effects' not in b  # effects are derived, never persisted as editable numeric data
                ind.validate_state(b)
                assert set(b['attribute_potential'])==set(ATTRS)
                assert len(b['traits'])<=ind.MAX_TRAITS and len(set(b['traits']))==len(b['traits'])
                for id in b['traits']:
                    assert ids[id]['kind'] in ind.KINDS
                    assert ind._eligible(ids[id],b,list(ATTRS),list(DAMAGE))
                    assert not set(ids[id].get('excludes',[])).intersection(b['traits'])
                counts.update(ids[id]['kind'] for id in b['traits']);grades.update(b['attribute_potential'].values())
                again=foundation(i,'custom',{'rank':1,'gender':'female'})
                assert (again['traits'],again['attribute_potential'])==(b['traits'],b['attribute_potential'])
            assert len(counts)==3 and len(grades)>=6,(module,counts,grades)


def test_existing_state_neutral_no_mutation_and_module_opt_out():
    with module_scope('underworld-dynasty'):
        old=legacy(recruit(8,3,14));saved=deepcopy(old)
        derived=stats(old);shown=ind.overview(old);assert not shown['initialized'] and shown['eligible']
        assert set(shown['potential'].values())=={'C'} and shown['average_grade']=='C' and shown['traits']==[]
        assert ind.aggregate_effects(old)=={} and ind.growth_multipliers(old)=={} and ind.xp_amount(old,91)==91
        ind.validate_state(old);assert old==saved
        with module_scope('underworld-dynasty',{'individualization':{'traits_enabled':False,'potential_enabled':False}}):
            assert stats(old)==derived
            assert not ind.overview(old)['eligible']
            b=foundation(42,'custom');assert 'individualization_version' not in b
            assert not ind.assign(old);assert old==saved
        assert ind.assign(old);assert not ind.assign(old)
        assert all(old[k]==v for k,v in saved.items())


def test_potential_is_growth_only_bounded_and_survives_promotions():
    with module_scope('underworld-dynasty'):
        b=with_traits(legacy(recruit(7,1)))
        hi=deepcopy(b);lo=deepcopy(b)
        hi['attribute_potential']={a:'SS' for a in ATTRS};lo['attribute_potential']={a:'F' for a in ATTRS}
        assert primary(hi,level=1)==primary(lo,level=1)==primary(b,level=1)
        for a in ATTRS:
            h=primary(hi,level=80,rank=6)[a];l=primary(lo,level=80,rank=6)[a];c=primary(b,level=80,rank=6)[a]
            assert l<c<h and .8<c/h<1 and .8<l/c<1
        identity=deepcopy(hi['identity']);pot=deepcopy(hi['attribute_potential'])
        hi['traits']=['quick_learner','tough'];hi['level']=ranks()[1]['max_level'];promote(hi)
        assert (hi['rank'],hi['original_rank'])==(2,1) and hi['traits']==['quick_learner','tough'] and hi['attribute_potential']==pot and hi['identity']==identity
        assert add_xp(hi,10)==11 and ind.xp_amount(hi,100)==110
        assert ind.xp_amount(with_traits(b,'slow_learner'),100)==90
        assert not ind.assign(hi);ind.validate_state(hi)


def test_module_constraints_cap_mutual_exclusions_and_dynamic_custom_curve():
    with module_scope('underworld-dynasty'):
        attrs=list(ATTRS)
        def special(i):return dict(id='module_'+str(i),name='Special',name_de='Spezial',description='Specific',description_de='Speziell',kind='positive',effects={'hp':.09},weight=1)
        custom={'traits':[special(i) for i in range(4)],'trait_count_weights':{'4':1},'kind_weights':{'positive':1,'negative':0,'mixed':0},'caps':{'hp':.07},'potential_weights':{g:int(g=='SS') for g in ind.GRADES},'potential_multipliers':{'SS':1.23}}
        data=deepcopy(get_module('underworld-dynasty')['data']);data['individualization']=custom;ind.validate(data)
        for invalid in ({**custom,'potential_multipliers':{'SS':1.40}},{**custom,'trait_count_weights':{'8':1}},{**custom,'traits':[{**special(0),'effects':{'hp':.5}}]},{**custom,'traits':[{**special(0),'classes':['absent']}]},{**custom,'caps':{'hp':1}}):
            data['individualization']=invalid
            with pytest.raises(ValueError):ind.validate(data)
        with module_scope('underworld-dynasty',{'individualization':custom}):
            b=foundation(1,'custom');assert len(b['traits'])==4 and set(b['attribute_potential'].values())=={'SS'}
            b['traits']=['module_'+str(i) for i in range(4)]
            assert ind.aggregate_effects(b)['hp']==.07 and set(ind.growth_multipliers(b).values())=={1.23}
            bad=deepcopy(b);bad['traits']=['tough','fragile']
            with pytest.raises(ValueError,match='Conflicting'):ind.validate_state(bad)
            bad=deepcopy(b);bad['attribute_potential'][attrs[0]]='ZZ'
            with pytest.raises(ValueError):ind.validate_state(bad)


def test_llm_facts_are_immutable_no_effect_values_and_may_be_disabled():
    with module_scope('underworld-dynasty'):
        b=with_traits(recruit(22),'quick_learner','tough')
        facts=_fiction_facts(b)
        assert [x['id'] for x in facts['character_traits']]==b['traits']
        assert all('effects' not in x for x in facts['character_traits']) and 'attribute_potential' not in facts
        import json
        bio=parse_bio(json.dumps({**b['identity'],'traits':['tough'],'attribute_potential':{'strength':'SS'}}))
        assert 'traits' not in bio and 'attribute_potential' not in bio
        changed=finalize(b,bio);assert changed['traits']==b['traits'] and changed['attribute_potential']==b['attribute_potential']
        from ud.jobs import settings_params
        from ud.generation_settings import default_generation_settings
        defaults=default_generation_settings()
        assert 'character_traits' in settings_params(defaults,b,'bio')['user_prompt']
        assert 'character_traits' not in settings_params({**defaults,'bio_include_traits':False},b,'bio')['user_prompt']
        with module_scope('underworld-dynasty',{'individualization':{'include_biography':False}}):assert 'character_traits' not in _fiction_facts(b)


def test_conditional_support_damage_and_fractional_regen():
    with module_scope('underworld-dynasty'):
        b=legacy(recruit(9,3,12));a=with_traits(b,'survivor','lone_wolf','berserker','renewed_vigor')
        # For this test manually construct independent snapshots; the catalog
        # does not assign mutually-exclusive variants together automatically.
        unit=make_unit({'name':'A','state':a},'A',0,'mid',{})
        assert unit['trait_effects']['low_hp_damage']>.0 and unit['trait_effects']['last_ally_damage']>.0
        unit['hp']=unit['max_hp']//4
        assert ind.damage_multiplier(unit,[unit])==pytest.approx(1.15)
        ally=make_unit({'name':'B','state':with_traits(b,'optimistic')},'A',1,'mid',{})
        assert ind.damage_multiplier(unit,[unit,ally])==pytest.approx(1.105)
        assert ind.healing_multiplier(None,unit)==pytest.approx(1.10)
        assert sum(ind.regeneration_amount(unit,'test',2) for _ in range(25))==56
        support=make_unit({'name':'Support','state':with_traits(b,'peer_mentor')},'A',2,'mid',{})
        s={'units':[unit,ally,support], 'statuses':{}}
        assert mods(s,unit)['attack']>=.04
        support['hp']=0
        assert mods(s,unit)['attack']<.04
        assert ind.expedition_bonus([with_traits(b,'resourceful'),with_traits(b,'resourceful')])==.15
        original={'training':12,'promotion':8,'materials':{'components':8,'alloy':1},'tokens':{'standard':1}}
        adjusted=ind.apply_expedition_bonus(original,.15)
        assert adjusted['training']==14 and adjusted['promotion']==9 and adjusted['materials']['components']==9 and adjusted['tokens']==original['tokens']


def test_typed_resistance_and_old_snapshot_stay_neutral():
    with module_scope('modern-horror'):
        b=legacy(recruit(9,3,12));a=deepcopy(b);a['traits']=['mh_silver_sensitivity'];a['individualization_version']=1;a['attribute_potential']={}
        # Root's authored trait may restrict this species, so choose an allowed
        # species/class to exercise the actual conditional eligibility.
        row=ind.definitions().get('mh_silver_sensitivity')
        if row and 'resistance:silver' in row['effects']:
            for i in range(100):
                a=with_traits(legacy(recruit(i,3,12)),row['id'])
                if ind.aggregate_effects(a):break
            else:pytest.fail('No eligible character for typed resistance trait')
            source=make_unit({'name':'A','state':legacy(a)},'A',0,'mid',{})
            target=make_unit({'name':'A','state':a},'A',0,'mid',{})
            assert target['resistances']['silver']<source['resistances']['silver']
        unit=make_unit({'name':'Old','state':b},'A',0,'mid',{})
        assert 'trait_effects' not in unit and ind.damage_multiplier(unit,[unit])==1
        assert ind.healing_multiplier(None,unit)==1 and ind.regeneration_amount(unit,'ap',2)==2


def test_bounded_battle_outcomes_across_modules():
    mods=[id for id,r in discover().items() if r['valid']]
    recorded=[]
    for module in mods:
        with module_scope(module):
            for i in range(4):
                a=recruit(i+55,3,18);b=recruit(i+71,3,18);old=legacy(a)
                # With at most four traits and bounded potential, generated
                # recruits never need specific traits simply to compete.
                ratio=stats(a)['power']/stats(old)['power'];assert .78<=ratio<=1.24,(module,ratio)
                # Paired simulation on the same RNG domain, exact characters
                # and caps, changing only individualization. This distinguishes
                # its variation from the existing combat randomness.
                x=simulate(make_battle([{'name':'A','state':a}],[{'name':'B','state':b}],123+i,max_rounds=20))
                y=simulate(make_battle([{'name':'A','state':old}],[{'name':'B','state':legacy(b)}],123+i,max_rounds=20))
                for battle in (x,y):
                    assert battle['status']=='complete' and battle['round']<=20
                    assert all(0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 for u in battle['units'])
                recorded.append((module,x['winner'],y['winner'],ratio))
    assert len(recorded)>=28
    print({'paired':len(recorded),'simulations':len(recorded)*2,'changed_outcomes':sum(x!=y for _,x,y,_ in recorded),
           'min_power_ratio':round(min(r for *_,r in recorded),4),'max_power_ratio':round(max(r for *_,r in recorded),4)})


def test_real_http_roster_filters_explicit_owner_migration_no_progress_loss(tmp_path,monkeypatch):
    # Use the actual FastAPI app, auth/cookie/profile header, middleware's
    # module selection and route serialization with an isolated SQLite file.
    from ud.db import Account,Character,Login,Base,get_db,now
    from ud.auth import digest
    from ud.main import app
    from ud import packs
    engine=create_engine(f'sqlite:///{tmp_path/"ind.db"}',connect_args={'check_same_thread':False});Base.metadata.create_all(engine)
    sessions=sessionmaker(engine,expire_on_commit=False)
    def dbdep():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions)
    with module_scope('underworld-dynasty'),sessions() as db:
        a=Account(username='trait-a',password='x',display='A',settings={});b=Account(username='trait-b',password='x',display='B',settings={});db.add_all([a,b]);db.flush()
        aid,bid=a.id,b.id
        db.add_all([Login(token=digest('test-a'),owner=aid,expires=now()+3600),Login(token=digest('test-b'),owner=bid,expires=now()+3600)])
        old=legacy(recruit(101,3,18));old['training']['strength']=4;old['xp']=31;old['history'].append({'type':'old-event'})
        profile=Character(owner=aid,name='Legacy',rank=old['rank'],level=old['level'],archetype=old['archetype'],state=old)
        selected=with_traits(recruit(200,3,16),'quick_learner');selected['attribute_potential']={k:'S' for k in ATTRS}
        new=Character(owner=aid,name='New',rank=selected['rank'],level=selected['level'],archetype=selected['archetype'],state=selected)
        no=Character(owner=bid,name='Other',rank=old['rank'],level=old['level'],archetype=old['archetype'],state=deepcopy(old))
        db.add_all([profile,new,no]);db.flush();pid,nid,other=profile.id,new.id,no.id;db.commit()
    app.dependency_overrides[get_db]=dbdep
    try:
        client=TestClient(app);client.cookies.set('ud_session','test-a');headers={'x-ud-profile':aid}
        res=client.get('/api/content');assert res.status_code==200 and len(res.json()['individualization']['traits'])>=100
        pref=client.patch('/api/settings',json={'bio_include_traits':False},headers=headers);assert pref.status_code==200 and pref.json()['bio_include_traits'] is False
        assert client.patch('/api/settings',json={'bio_include_traits':'false'},headers=headers).status_code==422
        r=client.get('/api/characters',params={'trait':'quick_learner'});assert r.status_code==200 and [x['id'] for x in r.json()['characters']]==[nid]
        r=client.get('/api/characters',params={'potential_min':'S','sort':'potential'});assert r.status_code==200 and [x['id'] for x in r.json()['characters']]==[nid]
        r=client.get('/api/characters',params={'sort':'potential'});assert r.status_code==200 and r.json()['characters'][0]['id']==nid
        r=client.get('/api/characters/'+pid);assert r.status_code==200 and r.json()['individualization']['eligible']
        assert client.post('/api/characters/'+pid+'/individualize',json={'confirm':False},headers=headers).status_code==409
        assert client.post('/api/characters/'+other+'/individualize',json={'confirm':True},headers=headers).status_code==404
        assert client.post('/api/characters/'+pid+'/individualize',json={'confirm':True},headers={'x-ud-profile':bid}).status_code==403
        with sessions() as db:assert db.get(Character,pid).state==old
        r=client.post('/api/characters/'+pid+'/individualize',json={'confirm':True},headers=headers);assert r.status_code==200,r.text
        data=r.json();assert data['individualization']['initialized'] and not data['individualization']['eligible']
        assert client.post('/api/characters/'+pid+'/individualize',json={'confirm':True},headers=headers).status_code==409
        with sessions() as db:
            after=db.get(Character,pid).state
            assert {k:v for k,v in legacy(after).items() if k!='history'}=={k:v for k,v in old.items() if k!='history'}
            assert after['history'][:-1]==old['history'] and after['history'][-1]['type']=='individualization'
            ind.validate_state(after)
    finally:app.dependency_overrides.pop(get_db,None)
