"""Installed fictional Dead Man's Frontier RPG: actual optional mechanics.
No physical weapon techniques or realistic dueling advice.
"""
from __future__ import annotations
import copy,json
import pytest
from ud.content import module_scope,classes,abilities,ranks
from ud.module_registry import get_module
from ud.compatibility import candidates,state_class_allowed
from ud.rpg import foundation,finalize,local_bio,ability_available,stats,promote
from ud import frontier_systems as fs,combat,combat_resources as resources,duels,temporal,gear_rules,groupings
from balance_frontier import WORLD,PHASES,PACT_IDS,CURSE_IDS
@pytest.fixture(scope='module')
def frontier():
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    return copy.deepcopy(rec['data'])
def rows(data):return [(f,s) for f,p in data['species'].items() for s in p['subtypes']]
def make(data,f=None,s=None,cl=None,rank=4,level=43,seed=851,groups=None):
    if f is None:f,s=rows(data)[0]
    if isinstance(s,dict):s=s['id']
    allowed=candidates(f,s,data=data,groups=groups);assert allowed
    cl=cl or sorted(allowed)[0];assert cl in allowed
    st=foundation(seed,'custom',{'faction_id':f,'subtype':s,'archetype':cl,'rank':rank,**({'groups':groups} if groups else {})})
    st['level']=min(level,ranks()[rank]['max_level']);return finalize(st,local_bio(st))
def member(st,id):return {'id':id,'name':'RPG unit '+id,'state':st}
def battle(st,t=None,phase='midnight',duel=False,seed=17):return combat.make_battle([member(st,'one')],[member(copy.deepcopy(t if t is not None else st),'two')],seed,control='ai',difficulty='hard',duel=duel,time_state=phase)

def test_all_species_variants_professions_and_allegiances_are_legal(frontier):
    with module_scope(WORLD,frontier):
        all_=rows(frontier);assert len(all_)>=60 and len(frontier['classes'])>=26 and len(frontier['abilities'])>=500
        checked=set();found=set();groups=set()
        for i,(f,sub) in enumerate(all_):
            c=sorted(candidates(f,sub['id'],data=frontier))[i%len(candidates(f,sub['id'],data=frontier))];st=make(frontier,f,sub,c,rank=1+i%6,level=35,seed=1200+i)
            assert st['subtype']==sub['id'] and st['archetype']==c and state_class_allowed(st)
            assert st['loadout'] and all(ability_available(st,abilities()[x],False) for x in st['loadout']+st['passives'])
            checked.add(st['species']);found.add(c);groups.add(st.get('groups',{}).get('affiliation'))
        assert len(checked)==12
        for c in set(classes())-found:
            f,sub=next((f,s) for f,s in all_ if c in candidates(f,s['id'],data=frontier));st=make(frontier,f,sub,c)
            assert st['archetype']==c and st['loadout'];found.add(c)
        assert found==set(classes())
        affiliation=next(x for x in frontier['groupings'] if x['id']=='affiliation');assert len(affiliation['members'])==12
        for group in affiliation['members']:
            id=group['id'];f,sub=next((f,s) for f,s in all_ if candidates(f,s['id'],data=frontier,groups={'affiliation':id}));st=make(frontier,f,sub,groups={'affiliation':id})
            assert st['groups']['affiliation']==id and state_class_allowed(st);groups.add(id)
        assert set(x['id'] for x in affiliation['members'])<=groups

def test_rank_is_independent_of_species_and_affiliation(frontier):
    with module_scope(WORLD,frontier):
        a,z=rows(frontier)[0],rows(frontier)[-1]
        for seed in range(64):
            p=foundation(seed,'standard',{'faction_id':a[0],'subtype':a[1]['id']});q=foundation(seed,'standard',{'faction_id':z[0],'subtype':z[1]['id']});assert p['rank']==q['rank']
        st=make(frontier,rank=1,level=1);original=copy.deepcopy(st)
        for r in range(1,6):st['level']=ranks()[r]['max_level'];promote(st);assert st['rank']==r+1 and state_class_allowed(st)
        for k in ('species','subtype','groups','traits','attribute_potential'):assert st[k]==original[k]

def test_binding_switch_signed_stats_and_regen_have_real_gates(frontier):
    with module_scope(WORLD,frontier):
        st=make(frontier);orig=copy.deepcopy(st);base=stats(st);assert not fs.static_modifiers(st)
        for id in PACT_IDS:
            own=copy.deepcopy(orig);d=next(x for x in fs.cfg()['bindings'] if x['id']==id)
            for i,cost in enumerate(d['costs']):assert fs.change_binding(own,id)==cost and own['binding']['level']==i+1
            before=copy.deepcopy(own)
            with pytest.raises(ValueError):fs.change_binding(own,id)
            assert own==before;fs.validate_state(own)
            mods=fs.static_modifiers(own);assert mods and all(abs(v)<=.14 for v in mods.values());assert stats(own)!=base
            assert all(p['power']>0 for p in fs.binding_passives(own))
            for phase in PHASES:
                assert all(abs(n)<=.10 for n in fs.combat_modifiers(own,phase).values());assert all(abs(n)<=1 for n in fs.resource_adjustments(own,phase).values())
                b=battle(own,orig,phase);assert b['time_state']['id']==phase and all(abs(x)<=.15 for x in b['units'][0].get('time_mods',{}).values())
            other=next(x for x in PACT_IDS if x!=id);assert fs.change_binding(own,other)==next(x for x in fs.cfg()['bindings'] if x['id']==other)['costs'][0]+5
            assert own['binding']=={'id':other,'level':1};assert fs.change_binding(own,None)==5 and 'binding' not in own;assert stats(own)==base
        immature=make(frontier,rank=1,level=1)
        with pytest.raises(ValueError):fs.change_binding(immature,PACT_IDS[0])
        assert 'binding' not in immature
        forged=copy.deepcopy(orig);forged['binding']={'id':PACT_IDS[0],'level':99}
        with pytest.raises(ValueError):fs.validate_state(forged)

def test_all_generated_cursed_relics_are_real_compatible_and_signed(frontier):
    with module_scope(WORLD,frontier):
        bases=frontier['gear_rules']['bases'];st=make(frontier,rank=6,level=80)
        checked=[]
        for id in CURSE_IDS:
            slot=next(k for k,rs in bases.items() if any(x['id']==id for x in rs));canonical=slot+':'+id
            item=gear_rules.roll_gear(824+len(checked),6,80,'hard',force_base=canonical,force_slot=slot,force_rarity=4,allow_set=False)
            assert fs.curse_for(item),canonical
            own=None
            for f,sub in rows(frontier):
                for cls in candidates(f,sub['id'],data=frontier):
                    trial=make(frontier,f,sub,cls,rank=6,level=80)
                    if gear_rules.compatible_gear(item,trial,slot):own=trial;break
                if own:break
            assert own and item['base_id']==canonical
            item['id']='test-'+id;own['equipment'][slot]=gear_rules.equipment_snapshot(item,slot)
            assert fs.curse_for(own['equipment'][slot]);assert len(gear_rules.eligible_equipment(own))==1
            c=fs.curse_for(item);assert any(x>0 for x in c['modifiers'].values()) or c.get('phase_modifiers')
            assert any(x<0 for x in c['modifiers'].values()) or any(x<0 for y in c.get('phase_modifiers',{}).values() for x in y.values()) or any(x<0 for y in c.get('phase_regen',{}).values() for x in y.values())
            assert fs.static_modifiers(own) or any(fs.combat_modifiers(own,p) for p in PHASES);assert all(abs(x)<=.14 for x in fs.static_modifiers(own).values())
            for phase in PHASES:
                assert all(abs(x)<=.10 for x in fs.combat_modifiers(own,phase).values())
            checked.append(id)
        assert len(checked)==len(CURSE_IDS)

def test_time_state_dread_resolve_bounded_and_reproducible(frontier):
    with module_scope(WORLD,frontier):
        a=make(frontier);phase_results=[]
        for phase in PHASES:
            b=battle(a,phase=phase);c=battle(a,phase=phase)
            assert b['time_state']==c['time_state'] and b['time_state']['id']==phase
            u=b['units'][0];p=b['resource_pressure'];d=p['dread'];r=p['resolve'];assert {d,r}<=set(u['resources'])
            resources.change(u,d,999);resources.change(u,r,-999)
            x=temporal.pressure_mods(b,u);assert -.15<=x['accuracy']<=0 and -.15<=x['initiative']<=0 and -.15<=x['status_resistance']<=.15
            resources.change(u,d,-999);resources.change(u,r,999)
            y=temporal.pressure_mods(b,u);assert y['accuracy']>=x['accuracy'] and y['status_resistance']>=x['status_resistance']
            assert all(0<=v['current']<=v['max']<=20 for v in u['resources'].values());phase_results.append((phase,copy.deepcopy(u.get('time_mods',{}))))
            combat.simulate(b);assert b['status']=='complete' and b['round']<=b['round_limit']
        assert len({x[0] for x in phase_results})==8

def test_real_duel_tactics_and_round_end(frontier):
    with module_scope(WORLD,frontier):
        st=make(frontier);b=battle(st,duel=True);assert b['duel']['enabled'] and b['duel']['phase']=='decision' and b['duel']['stages']==duels.STAGES
        u,t=b['units'];assert set(duels.ACTIONS)<=set(b['abilities'])
        # Authoritative tactic operations, with game-state stances strictly bounded.
        duels.resolve(b,u,u,'duel_focus',combat.log);assert duels.stance(b,u)['focus']==1 and not duels.legal(b,u,b['abilities']['duel_focus'])
        duels.resolve(b,t,t,'duel_guard',combat.log);assert duels.stance(b,t)['guard']==1
        duels.resolve(b,u,t,'duel_feint',combat.log);assert duels.stance(b,t)['guard']==0 and duels.stance(b,u)['feint']==1
        duels.resolve(b,t,u,'duel_dispel',combat.log);assert all(x==0 for x in duels.stance(b,u).values())
        resources.change(u,'resolve',-999);resources.change(u,'dread',999);before=copy.deepcopy(u['resources'])
        duels.resolve(b,u,u,'duel_recover',combat.log);assert u['resources']['resolve']['current']>before['resolve']['current'] and u['resources']['dread']['current']<before['dread']['current']
        for a in b['abilities'].values():
            if any(e.get('op') in ('summon','revive','extra_action') for e in a.get('effects',[])):assert not duels.legal(b,u,a)
        # Persisted battle state can be JSON-serialized exactly, then resumed by
        # the same server combat engine, not a second simplified model.
        c=json.loads(json.dumps(b));combat.simulate(c);assert c['status']=='complete' and c['round']<=c['round_limit'] and len(c['units'])==2
        assert all(not x.get('summon') and not x.get('revive_count',0) for x in c['units'])
        assert all(v in (0,1) for st in c['duel']['stances'].values() for v in st.values())
        with pytest.raises(ValueError):combat.make_battle([member(st,'one'),member(st,'extra')],[member(st,'two')],17,duel=True)

def test_identical_duel_seeded_initiative_tie_has_both_sides(frontier):
    with module_scope(WORLD,frontier):
        st=make(frontier);first=[]
        for seed in range(32):
            s=battle(st,duel=True,seed=seed);t=battle(st,duel=True,seed=seed)
            assert s['order']==t['order'];first.append(s['order'][0])
        assert 6<=first.count('A0')<=26 and 6<=first.count('B0')<=26,first

def test_actual_revive_ability_obeys_once_per_target_and_duel_exclusion(frontier):
    with module_scope(WORLD,frontier):
        ab=next(x for x in frontier['abilities'] if any(e.get('op')=='revive' for e in x['effects']));cl=ab['classes'][0]
        f,sub=next((f,s) for f,s in rows(frontier) if cl in candidates(f,s['id'],data=frontier));st=make(frontier,f,sub,cl,rank=6,level=ranks()[6]['max_level'])
        assert ability_available(st,ab);st['abilities'][ab['id']]=1;st['loadout']=[ab['id']]
        ally=make(frontier,rank=5,level=80);s=combat.make_battle([member(st,'reviver'),member(copy.deepcopy(ally),'fallen')],[member(ally,'opponent')],71,control='ai',difficulty='hard',time_state='dusk')
        u,to,_=s['units'];to['hp']=0;s['order']=[u['id'],s['units'][2]['id']];s['turn']=0;u['ap']=5
        for p in u['resources'].values():p['current']=p['max']
        assert any(a['id']==ab['id'] for a in combat.available(s,u)) and combat.can_revive(s,to)
        combat.action(s,ab['id'],to['id']);assert to['hp']>0 and to.get('revive_count')==1
        to['hp']=0;assert not combat.can_revive(s,to)
        assert to['id'] not in [x['id'] for x in combat.valid_targets(s,u,ab)]
        d=battle(st,duel=True);assert ab['id'] not in [a['id'] for a in combat.available(d,d['units'][0])]

def test_authored_stun_status_cannot_repeat_after_skipped_turn(frontier):
    with module_scope(WORLD,frontier):
        st=make(frontier);s=battle(st,phase='blood_moon');u,to=s['units'];assert s['statuses']['stunned']['stun']
        # The installed authored status is tested directly through the real
        # status application and natural-turn processing, independently of
        # whether a currently authored active skill chooses it.
        effect={'status':'stunned','duration':1,'chance':1.}
        for _ in range(100):
            combat.apply_status(s,u,to,effect)
            if combat.has(to,'stunned',s):break
        assert combat.has(to,'stunned',s);s['order']=[to['id'],u['id']];s['turn']=0;combat.start_turn(s)
        assert not combat.has(to,'stunned',s) and to['stun_guard']>0 and combat.active(s)['id']==u['id']
        for _ in range(10):combat.apply_status(s,u,to,effect);assert not combat.has(to,'stunned',s)
        assert any(e.get('kind')=='skip' for e in s.get('log',[])) or to['stun_guard']>0

def test_regional_progress_validation_and_independent_axes(frontier):
    with module_scope(WORLD,frontier):
        p=fs.blank();axes=list(fs._index('standing'));assert len(axes)>1
        p['standing'][axes[0]]=95;p['standing'][axes[1]]=5
        fs._inc(p['standing'],axes[0],999);assert p['standing'][axes[0]]==100 and p['standing'][axes[1]]==5
        fs._inc(p['standing'],axes[0],-999);assert p['standing'][axes[0]]==0 and p['standing'][axes[1]]==5
        assert fs.validate_progress(p)==p and fs.merge_progress(fs.blank(),p)==p
        bad=copy.deepcopy(p);bad['standing'][axes[0]]=101
        with pytest.raises(ValueError):fs.validate_progress(bad)
