"""Installed Microcosmos: abstract RPG counters, compatibility and bounds only."""
from __future__ import annotations
import copy,itertools
import pytest
from ud.content import module_scope,read,ranks,classes,abilities
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_available,promote,stats
from ud import anatomy,combat,combat_resources as resources,combat_summons as summons,individualization,development,gear_rules
from ud.compatibility import candidates
from ud.world_rules import scene_condition

WORLD='microcosmos'
@pytest.fixture(scope='module')
def micro():
    record=get_module(WORLD);assert record and record['valid'],record.get('errors') if record else WORLD
    return copy.deepcopy(record['data'])
def rows(data):return [(f,s) for f,p in data['species'].items() for s in p['subtypes']]
def make(data,f,s,cls=None,rank=4,level=43,seed=851):
    allowed=candidates(f,s['id'],data=data)
    chosen=cls if cls else sorted(allowed)[0];assert chosen in allowed
    b=foundation(seed,'custom',{'faction_id':f,'subtype':s['id'],'archetype':chosen,'rank':rank})
    b['level']=min(level,ranks()[rank]['max_level'])
    return finalize(b,local_bio(b))
def find_profile(data,ab,rank=6,level=None):
    """Actual compatible fictional character for an authored game skill."""
    level=level or ranks()[rank]['max_level']
    for fid,sub in rows(data):
        if ab.get('species') and data['species'][fid]['species'] not in ab['species']:continue
        if ab.get('subtypes') and sub['id'] not in ab['subtypes']:continue
        if not anatomy.ability_allowed({'faction_id':fid,'subtype':sub['id']},ab,data):continue
        for cls in candidates(fid,sub['id'],data=data):
            if ab.get('classes') and cls not in ab['classes']:continue
            st=make(data,fid,sub,cls,rank,level)
            if ability_available(st,ab):return st
    raise AssertionError('No legal game skill profile: '+ab['id'])
def member(st,id):return {'id':id,'name':'RPG unit '+id,'state':st}

def test_all_abstract_morphologies_classes_and_legal_skills(micro):
    with module_scope(WORLD,micro):
        all_=rows(micro);groups=set();seen_classes=set()
        assert len(all_)>=240 and len(micro['classes'])>=24 and len(micro['abilities'])>=450
        for i,(f,sub) in enumerate(all_):
            allowed=candidates(f,sub['id'],data=micro);assert allowed
            c=sorted(allowed)[i%len(allowed)];rank=1+i%6
            st=make(micro,f,sub,c,rank,min(35,ranks()[rank]['max_level']),seed=12700+i)
            assert st['rank']==rank and st['subtype']==sub['id'] and st['archetype']==c
            anatomy.validate_state(st);individualization.validate_state(st)
            for k in anatomy.FIELDS:assert anatomy.facts(st)[k]==sub[k]
            assert st['loadout'],(f,sub['id'],c)
            for aid in st['loadout']+st['passives']:
                assert ability_available(st,abilities()[aid],False),(f,sub['id'],c,aid)
            groups.add(f);seen_classes.add(c)
        assert groups==set(micro['species'])
        for c in set(classes())-seen_classes:
            f,sub=next((f,s) for f,s in all_ if c in candidates(f,s['id'],data=micro))
            st=make(micro,f,sub,c,rank=3,level=22)
            assert st['archetype']==c and st['loadout'];seen_classes.add(c)
        assert seen_classes==set(classes())

def test_abstract_rarity_evolution_and_promotion(micro):
    with module_scope(WORLD,micro):
        a,b=rows(micro)[0],rows(micro)[-1]
        for seed in range(128):
            # Paired RNG seeds: RPG rarity does not depend on morphology/group.
            x=foundation(seed,'standard',{'faction_id':a[0],'subtype':a[1]['id']})
            y=foundation(seed,'standard',{'faction_id':b[0],'subtype':b[1]['id']})
            assert x['rank']==y['rank']
        st=make(micro,a[0],a[1],rank=1,level=1);original=copy.deepcopy(st)
        for r in range(1,6):
            st['level']=ranks()[r]['max_level'];promote(st);anatomy.validate_state(st);assert st['rank']==r+1
        for k in ('taxon_id','subtype','anatomy_id','traits','attribute_potential'):
            assert st[k]==original[k]
        st['level']=ranks()[6]['max_level']
        paths=development.evolution_view(st,10000)['paths'];assert len(micro['development']['evolution']['paths'])>=7 and len(paths)>=2
        first,other=paths[:2];before=stats(st)
        point_total=0
        for n in first['nodes']:
            point_total+=development.unlock_state(st,n['id'])
        development.validate_state(st)
        assert st['evolution']['path']==first['id'] and point_total==sum(n['cost'] for n in first['nodes'])
        for k,v in development.bonuses(st).items():assert 0<=v<=development.MAX_BONUS and stats(st)[k]>=before[k]
        with pytest.raises(ValueError):development.unlock_state(st,other['nodes'][0]['id'])
        invalid=copy.deepcopy(original)
        with pytest.raises(ValueError):development.unlock_state(invalid,first['nodes'][-1]['id'])
        assert st['taxon_id']==original['taxon_id'] # virtual development is not real morphology alteration

def test_actual_game_resource_transfer_and_round_bounds(micro):
    with module_scope(WORLD,micro):
        ab=next(a for a in micro['abilities'] if a['target'] in ('ally','all_allies') and any(e['op']=='transfer_resource' and e.get('direction')=='give' for e in a['effects']))
        st=find_profile(micro,ab);other=copy.deepcopy(st)
        s=combat.make_battle([member(st,'source'),member(other,'receiver')],[member(other,'opponent')],71,control='ai',difficulty='hard')
        u,to,_=s['units'];e=next(e for e in ab['effects'] if e['op']=='transfer_resource')
        key=e['resource'];assert key in u['resources'] and key in to['resources']
        u['resources'][key]['current']=u['resources'][key]['max'];to['resources'][key]['current']=to['resources'][key]['max']-1
        before=u['resources'][key]['current']+to['resources'][key]['current'];resources.apply(s,u,to,e,combat.log)
        assert to['resources'][key]['current']==to['resources'][key]['max']
        assert u['resources'][key]['current']+to['resources'][key]['current']==before
        # A full recipient accepts nothing; these are finite fictional counters.
        prior=u['resources'][key]['current'];resources.apply(s,u,to,e,combat.log);assert u['resources'][key]['current']==prior
        resources.change(u,key,-999);assert u['resources'][key]['current']==0
        resources.change(u,key,999);assert u['resources'][key]['current']==u['resources'][key]['max']<=20
        s['round']=2;resources.round_start(s,combat.log)
        after=copy.deepcopy([x.get('resources') for x in s['units']]);resources.round_start(s,combat.log)
        assert after==[x.get('resources') for x in s['units']]
        # The same abstract engine battle terminates even with active resource
        # users. The normal simulation executes authored rules.
        combat.simulate(s);assert s['status']=='complete' and s['round']<=s['round_limit']
        assert all(0<=p['current']<=p['max']<=20 for x in s['units'] for p in x.get('resources',{}).values())

def test_actual_temporary_support_caps_no_recursive_support(micro):
    with module_scope(WORLD,micro):
        ab=next(a for a in micro['abilities'] if any(e['op']=='summon' for e in a['effects']))
        st=find_profile(micro,ab);e=next(e for e in ab['effects'] if e['op']=='summon')
        s=combat.make_battle([member(st,'creator')],[member(copy.deepcopy(st),'opponent')],89,control='ai',difficulty='hard')
        u=s['units'][0];tid=e['summon'];rule=s['summon_rules'];created=[]
        # Exercise only the actual game's support-unit allocator and limits:
        # integer RPG counts, not real organism replication.
        for j in range(rule.get('max_total_per_owner',rule['max_total_per_team'])+3):
            new=summons.summon_units(s,u,tid,3,combat.log)
            created+=new
            active=[x for x in s['units'] if x.get('summon') and x['side']==u['side'] and x['hp']>0]
            assert len(active)<=rule['max_per_team'] and len(active)<=rule['max_per_owner']
            for unit in active:
                assert unit.get('character') is None
                assert not summons.summon_units(s,unit,tid,3,combat.log)
            # Retire via the authored lifetime handler. The next wave
            # must still obey the battle-lifetime cap, not reset it.
            round_units=[x for x in active if x.get('lifetime')=='rounds']
            if round_units:
                s['round']=max(s['round'],max(unit.get('summon_spawn_round',s['round'])+unit['duration_remaining']+1 for unit in round_units))
                summons.advance_round(s,combat.log)
            for unit in active:
                if unit.get('lifetime')!='rounds':
                    for _ in range(unit['duration_remaining']):summons.finish_turn(s,unit,combat.log)
        assert created and len(created)==s['summon_totals'][u['side']]
        assert len(created)<=rule.get('max_total_per_owner',rule['max_total_per_team'])<=rule['max_total_per_team']
        assert all(x['hp']==0 and x['summon_departed'] for x in s['units'] if x.get('summon'))
        assert not summons.summon_units(s,u,tid,3,combat.log)

def test_actual_symbiosis_is_compatible_and_bounded(micro):
    with module_scope(WORLD,micro):
        data=micro['development']['symbiosis']['rules'];assert data
        rule=data[0]
        def profile(selector):
            for f,sub in rows(micro):
                if selector.get('groups') and f not in selector['groups']:continue
                for c in candidates(f,sub['id'],data=micro):
                    if selector.get('classes') and c not in selector['classes']:continue
                    return make(micro,f,sub,c,rank=4,level=43)
        a=profile(rule['left']);b=profile(rule['right']);assert a and b
        assert development.symbiosis_rule(a,b)
        left=[member(a,'a'),member(b,'b')];right=[member(copy.deepcopy(a),'c'),member(copy.deepcopy(b),'d')]
        plain=combat.make_battle(left,right,19,control='ai',difficulty='hard')
        paired=combat.make_battle(left,right,19,control='ai',difficulty='hard',relationship_pairs=[{'members':['a','b'],'together':15,'affinity':75}])
        assert paired['synergies']['A'].get('relationships')
        assert plain['synergies']['B']['modifiers']==paired['synergies']['B']['modifiers']
        p=plain['synergies']['A']['modifiers'];q=paired['synergies']['A']['modifiers']
        gains={k:q[id].get(k,0)-p[id].get(k,0) for id in q for k in q[id]}
        assert any(v>0 for v in gains.values()) and max(gains.values())<=.060001
        for s in (plain,paired):
            combat.simulate(s);assert s['status']=='complete' and s['round']<=s['round_limit']

def test_every_authored_resource_skill_has_game_pool_and_adaptation_slots(micro):
    with module_scope(WORLD,micro):
        raw=micro['combat_resources'];defined={x['id'] for x in raw['definitions']}
        assert len(defined)>=3
        for c in classes():assert set(raw['classes'].get(c,raw['default']))==defined
        for ab in micro['abilities']:
            for c in ab.get('classes',list(classes())):
                pool=set(raw['classes'].get(c,raw['default']))
                assert set(ab.get('resource_costs',{}))<=pool
                for e in ab['effects']:
                    if e['op']=='transfer_resource' or e['op']=='resource' and (ab['target']=='self' or e.get('to')=='self'):
                        assert e['resource'] in pool,ab['id']
        f,sub=rows(micro)[0];st=make(micro,f,sub,rank=6,level=80)
        slots_={x['id'] for x in gear_rules.slot_catalog()}
        allowed=slots_.intersection(st['natural_slots']);forbidden=slots_-allowed
        assert allowed and forbidden
        chosen=sorted(allowed)[0];bad=sorted(forbidden)[0]
        legal=None
        for i in range(32):
            item=gear_rules.roll_gear(1001+i,6,80,force_slot=chosen)
            if gear_rules.compatible_gear(item,st,chosen):legal=item;break
        assert legal and anatomy.gear_slot_allowed(st,[chosen])
        item=gear_rules.roll_gear(1054,6,80,force_slot=bad)
        assert not anatomy.gear_slot_allowed(st,[bad]) and not gear_rules.compatible_gear(item,st,bad)

def test_hp_symbiosis_modifies_real_initial_health(micro):
    with module_scope(WORLD,micro):
        rule=next(r for r in micro['development']['symbiosis']['rules'] if r['bonuses'].get('hp'))
        def pick(selector):
            for f,sub in rows(micro):
                if selector.get('groups') and f not in selector['groups']:continue
                for c in candidates(f,sub['id'],data=micro):
                    if not selector.get('classes') or c in selector['classes']:return make(micro,f,sub,c,rank=4,level=43)
        a,b=pick(rule['left']),pick(rule['right'])
        assert a and b and development.symbiosis_rule(a,b)['id']==rule['id']
        L=[member(a,'a'),member(b,'b')];R=[member(copy.deepcopy(a),'r')]
        base=combat.make_battle(L,R,195,control='ai',difficulty='hard')
        bonded=combat.make_battle(L,R,195,control='ai',difficulty='hard',relationship_pairs=[{'members':['a','b'],'together':15,'affinity':75}])
        for x,y in zip(base['units'][:2],bonded['units'][:2]):
            assert y['max_hp']>x['max_hp'] and y['hp']==y['max_hp']
            assert y['max_hp']<=round(x['max_hp']*1.061)+2
        assert base['units'][-1]['max_hp']==bonded['units'][-1]['max_hp']
