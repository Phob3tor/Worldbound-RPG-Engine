"""Actual installed Wild Dominion generation/anatomy balance invariants."""
from __future__ import annotations
import copy,itertools
from collections import Counter
import pytest
from ud.content import module_scope,read,ranks,classes,abilities
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_available,promote,stats
from ud import anatomy,combat,gear_rules,individualization
from ud.compatibility import candidates
from ud.world_rules import scene_condition

WORLD='wild-dominion'
@pytest.fixture(scope='module')
def wild():
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    return copy.deepcopy(rec['data'])

def rows(data):
    return [(fid,sub) for fid,p in data['species'].items() for sub in p['subtypes']]
def find(data,term):
    return next((fid,s) for fid,s in rows(data) if term in s['id'])
def recruit(data,term=None,*,rank=4,level=40,seed=54,cls=None,movement=None):
    if term:fid,s=find(data,term)
    elif movement:fid,s=next((fid,s) for fid,s in rows(data) if movement in s['movement_ids'])
    else:fid,s=rows(data)[0]
    allowed=candidates(fid,s['id'],data=data)
    chosen=cls if cls else next(iter(allowed))
    assert chosen in allowed
    b=foundation(seed,'custom',{'faction_id':fid,'subtype':s['id'],'archetype':chosen,'rank':rank})
    b['level']=min(level,ranks()[rank]['max_level'])
    return finalize(b,local_bio(b))

def test_all_taxa_generate_and_actual_loadouts_compatible(wild):
    with module_scope(WORLD,wild):
        all_=rows(wild);groups=set();classes_used=set();abilities_used=set()
        assert len(all_)>=250 and len(wild['classes'])>=20 and len(wild['abilities'])>=400
        assert len({s['taxon_id'] for _,s in all_})>=250
        for i,(fid,sub) in enumerate(all_):
            allowed=candidates(fid,sub['id'],data=wild)
            assert allowed,(fid,sub['id'])
            rank=1+i%6;level=min(35,ranks()[rank]['max_level'])
            cls=sorted(allowed)[i%len(allowed)]
            st=foundation(20700+i,'custom',{'rank':rank,'faction_id':fid,'subtype':sub['id'],'archetype':cls})
            st['level']=level;st=finalize(st,local_bio(st))
            assert st['rank']==rank and st['subtype']==sub['id'] and st['archetype']==cls
            f=anatomy.facts(st)
            for k in anatomy.FIELDS:assert f[k]==sub[k],(fid,sub['id'],k)
            anatomy.validate_state(st);individualization.validate_state(st)
            assert st['loadout'],(fid,sub['id'],cls,rank)
            for id in st['loadout']+st['passives']:
                ab=abilities()[id]
                assert ability_available(st,ab,False),(fid,sub['id'],cls,id)
                abilities_used.add(id)
            groups.add(fid);classes_used.add(cls)
        assert groups==set(wild['species'])
        for cls in set(classes())-classes_used:
            fid,sub=next((fid,s) for fid,s in all_ if cls in candidates(fid,s['id'],data=wild))
            st=recruit(wild,sub['id'],cls=cls,rank=3,level=22)
            assert st['archetype']==cls and st['loadout']
            classes_used.add(cls)
        assert classes_used==set(classes())
        # Anatomical class restrictions are real and breed-specific.
        for term,illegal in (('beagle','constrictor'),('african_bush_elephant','aerial_hunter'),('eagle','burrower')):
            fid,sub=find(wild,term)
            assert illegal not in candidates(fid,sub['id'],data=wild)

def test_rarity_independent_for_actual_same_seed_and_promotion(wild):
    with module_scope(WORLD,wild):
        beagle=find(wild,'beagle');lion=find(wild,'felids_lion')
        def pull(seed,row):
            fid,s=row;return foundation(seed,'standard',{'faction_id':fid,'subtype':s['id']})
        distribution=Counter();rare=None;common=None
        # Same seed's actual standard token rank must agree, not just mean.
        for seed in range(256):
            a=pull(seed,beagle);b=pull(seed,lion)
            assert a['rank']==b['rank']
            distribution[a['rank']]+=1
            if a['rank']==1:common=seed
            if a['rank']==3:rare=seed
        # Standard token has an absolute 3-star cap, independent of taxa.
        if rare is None:
            for seed in range(256,4096):
                if pull(seed,beagle)['rank']==3:rare=seed;break
        assert common is not None and rare is not None
        assert set(distribution)<=set((1,2,3))
        assert pull(rare,beagle)['rank']==3 and pull(rare,lion)['rank']==3
        assert pull(common,lion)['rank']==1
        st=recruit(wild,'beagle',rank=1,level=1);original=copy.deepcopy(st)
        for rank in range(1,6):
            st['level']=ranks()[rank]['max_level'];promote(st);assert st['rank']==rank+1
            assert st['taxon_id']==original['taxon_id'] and st['size_id']==original['size_id']
            assert st['movement_ids']==original['movement_ids'] and st['traits']==original['traits']
            assert st['attribute_potential']==original['attribute_potential']
            anatomy.validate_state(st)
        assert st['original_rank']==1 and st['rank']==6
        assert stats(st)['hp']>stats(original)['hp']

def test_flying_ground_mitigation_habitat_and_burrow_have_counters(wild):
    with module_scope(WORLD,wild):
        f=recruit(wild,movement='fly',rank=4,level=40,seed=2)
        g=recruit(wild,'beagle',rank=4,level=40,seed=3)
        bur=recruit(wild,movement='burrow',rank=4,level=40,seed=5)
        scene=wild['anatomy']['habitats'][f['habitat_ids'][0]]['scene_ids'][0]
        cond=scene_condition(scene);assert cond and cond['habitat_id'] in f['habitat_ids']
        s=combat.make_battle([{'id':'g','name':'Ground','state':g}],[{'id':'f','name':'Fly','state':f},{'id':'b','name':'Burrow','state':bur}],64,scene_condition=cond)
        src,fly,burrow=s['units'];assert fly['ground_mitigation']>0 and fly['ground_mitigation']<=.25
        assert fly['habitat_matched'] and s['habitat']['id'] in f['habitat_ids']
        assert all(abs(v)<=anatomy.MOD_CAP[k]/2+1e-8 for k,v in fly['habitat_mods'].items())
        # Exact engine damage estimation with only the grounded flag changed
        # in a copied battle; all other effects, armor and stats are identical.
        ability=next(a for a in wild['abilities'] if a.get('grounded') and any(e['op']=='damage' for e in a['effects']))
        damage=next(e for e in ability['effects'] if e['op']=='damage')
        s['abilities'][ability['id']]=copy.deepcopy(ability)
        grounded=combat.estimate(s,src,fly,damage,1,ability['id'])
        s['abilities'][ability['id']]['grounded']=False
        airborne=combat.estimate(s,src,fly,damage,1,ability['id'])
        assert airborne>grounded>0
        # A real withdrawal status cannot confer permanent invulnerability:
        # direct attacks prefer a visible target, AoE/counters still reach it,
        # and a lone withdrawn target remains attackable.
        wid=burrow['withdraw_statuses'][0];assert wid in s['statuses']
        burrow['effects']=[{'id':wid,'turns':2,'stacks':1,'source':burrow['id']}]
        targets=combat.valid_targets(s,src,s['abilities']['basic'])
        assert fly in targets and burrow not in targets
        aoe=next(a for a in wild['abilities'] if a['target']=='all_enemies')
        assert burrow in combat.valid_targets(s,src,aoe)
        fly['hp']=0
        assert burrow in combat.valid_targets(s,src,s['abilities']['basic'])

def test_anatomical_equipment_and_unreachable_ability_are_denied(wild):
    with module_scope(WORLD,wild):
        st=recruit(wild,'beagle',rank=6,level=100)
        assert anatomy.gear_slot_allowed(st,['muscles'])
        assert not anatomy.gear_slot_allowed(st,['beak'])
        slots_={x["id"] for x in gear_rules.slot_catalog()}
        for slot in ('muscles','senses','resilience'):
            assert slot in slots_
        available=None
        for seed in range(30):
            item=gear_rules.roll_gear(42000+seed,6,95,force_slot='muscles')
            if gear_rules.compatible_gear(item,st,'muscles'):available=item;break
        assert available
        impossible=next(a for a in wild['abilities'] if a.get('movements') and 'fly' in a['movements'] and not set(a['movements']).intersection(st['movement_ids']))
        assert not anatomy.ability_allowed(st,impossible) and not ability_available(st,impossible)
        beak=gear_rules.roll_gear(12345,6,95,force_slot='beak')
        assert not gear_rules.compatible_gear(beak,st,'beak') and not anatomy.gear_slot_allowed(st,['beak'])

def test_post_snapshot_origin_and_natural_slot_corrections_noncombat(wild):
    """The long audit froze the initial stable combat snapshot before these two
    metadata-only refinements. Verify that tested combat inputs are identical."""
    assert wild['anatomy'].get('origin_from_habitat') is True
    before=copy.deepcopy(wild);before['anatomy'].pop('origin_from_habitat',None)
    affected=[]
    for fid,sub in rows(before):
        if fid in ('suids','primates'):
            assert 'claws' not in sub['natural_slots']
            # Old claw classification replaced by skin; all audit gear used
            # only muscles/senses/resilience, which are unchanged.
            if 'skin' in sub['natural_slots']:sub['natural_slots'].remove('skin')
            sub['natural_slots'].append('claws');affected.append(sub['id'])
    assert len(affected)==26
    affected += [find(wild,k)[1]['id'] for k in ('beagle','eagle','mole','african_bush_elephant')]
    fields=('rank','archetype','subtype','taxon_id','movement_ids','habitat_ids','traits','attribute_potential','abilities','loadout','passives','resistances','training')
    def fingerprint(data,term):
        with module_scope(WORLD,data):
            st=recruit(data,term,rank=4,level=43,seed=851)
            unit=combat.make_unit({'id':'test','name':'Test','state':st},'A',0,'mid',abilities())
            # These are descriptive/compatibility fields only; no combat
            # stat, passive, damage modifier, active ability or state ignored.
            unit.pop('natural_slots',None)
            unit.pop('origin_habitat_id',None)
            return ({k:st.get(k) for k in fields},stats(st),unit,
                    tuple(anatomy.gear_slot_allowed(st,[slot]) for slot in ('muscles','senses','resilience')))
    for term in affected:
        assert fingerprint(before,term)==fingerprint(wild,term),term
