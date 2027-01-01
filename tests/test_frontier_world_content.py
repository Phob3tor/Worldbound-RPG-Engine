"""Installed Frontier world, exact authored identities and canonical relics."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.module_economy import validate_economy
from ud.crafting_validation import validate_crafting
from ud.compatibility import candidates
from ud.gear_rules import roll_gear,compatible_gear,validate_gear
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture(scope='module')
def frontier_data():
    m=get_module('dead-mans-frontier')
    assert m and m['valid'],m.get('errors')
    return m['data']

@pytest.fixture
def frontier(frontier_data):
    with module_scope('dead-mans-frontier',frontier_data):
        yield frontier_data

def test_full_world_definitions(frontier):
    assert validate_world(frontier)=={'bosses':20,'raids':10,'authored_enemies':164,'expeditions':12}
    assert len(frontier['campaign'])==10
    missions=[m for c in frontier['campaign'] for m in c['missions']]
    assert len(missions)==50 and sum(bool(m.get('duel')) for m in missions)==8
    assert sum(m.get('conditions',{}).get('waves',1)>1 for m in missions)==4
    assert sum('protect_index' in m.get('conditions',{}) for m in missions)==3
    assert sum('survive_rounds' in m.get('conditions',{}) for m in missions)==2
    assert sum(bool(m.get('conditions',{}).get('required_classes')) for m in missions)==1
    assert all(m.get('time_state') for m in missions)
    for m in missions:
        if m.get('duel'):assert m['size']==1
        for e in m.get('encounter',[]):
            assert e['archetype'] in candidates(e['faction_id'],e['subtype'],data=frontier,groups=e['groups'])
    for b in frontier['bosses']:
        assert b['subtype'] and b['minion_subtype'] and b.get('time_state')
        assert len(b['phases'])==3
        assert b['archetype'] in candidates(b['faction_id'],b['subtype'],data=frontier,groups=b['groups'])
        assert b['minion_archetype'] in candidates(b['minion_faction_id'],b['minion_subtype'],data=frontier,groups=b['minion_groups'])
    assert len(frontier['world_rules']['time_states']['states'])==8
    assert frontier['world_rules']['tower']['total']==40
    assert len(frontier['world_rules']['crises']['templates'])==10
    assert frontier['world_rules']['nemesis']['enabled']
    assert len(frontier['world_rules']['expedition_vehicles']['types'])==6
    from ud.expedition_vehicles import validate as v
    from ud.rivalries import validate as r
    from ud.duels import validate as d
    from ud.temporal import validate as t
    v(frontier);r(frontier);d(frontier);t(frontier)
    assert len(frontier['frontier_systems']['regions'])>=10
    assert len(frontier['prompts']['catalog'].get('scene_variants',{}))==320

def test_all_gear_and_canonical_cursed_records(frontier):
    assert validate_economy(frontier) and validate_crafting(frontier)
    gear=frontier['gear_rules']
    assert len(gear['slots'])==12 and len(gear['sets'])==74
    assert len(frontier['equipment'])==133
    assert len(frontier['crafting']['recipes'])==43
    from ud.frontier_systems import curse_view
    curse_slots={'mourning_lantern':'off_hand','coffin_nail_pendant':'amulet','borrowed_hour':'ring_right','widows_ring':'ring_left','midnight_pocket_watch':'ring_right','hollow_coin':'ring_left','ashen_spurs':'footwear'}
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f'{slot}:{b["id"]}',force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            if b['id'] in curse_slots:
                assert curse_slots[b['id']]==slot
                assert curse_view(item)['id']==b['id']
                cat=next(x for x in frontier['equipment'] if x['id']==b['id'])
                assert curse_view(cat)['id']==b['id']
                c=curse_view(item)
                vals=[*c['modifiers'].values(),*(v for d in c.get('phase_modifiers',{}).values() for v in d.values()),*(v for d in c.get('phase_regen',{}).values() for v in d.values())]
                assert any(v<0 for v in vals) and any(v>0 for v in vals)

def _state(frontier,f,needle=None,p=None):
    sub=next(s for s in frontier['species'][f]['subtypes'] if needle is None or s['id'].endswith(needle))
    ps=[m['id'] for x in frontier['groupings'] if x['id']=='affiliation' for m in x['members']]
    for pol in [p] if p else ps:
        cls=sorted(candidates(f,sub['id'],data=frontier,groups={'affiliation':pol}))
        if not cls:continue
        b=foundation(42,'custom',{'rank':6,'faction_id':f,'archetype':cls[0],'subtype':sub['id'],'groups':{'affiliation':pol}})
        st=finalize(b,local_bio(b));st['level']=100;return st
    raise AssertionError((f,needle,p))

def test_anatomical_affiliation_restrictions(frontier):
    ghost=_state(frontier,'specters')
    human=_state(frontier,'humans')
    bone=_state(frontier,'bonebound')
    avian=_state(frontier,'skinshifters','avian_form')
    def item(slot,bid):
        return roll_gear(123,force_slot=slot,force_base=f'{slot}:{bid}',force_rarity=6,allow_set=False)
    assert compatible_gear(item('main_hand','frontier_revolver'),human)
    assert not compatible_gear(item('main_hand','frontier_revolver'),ghost)
    assert compatible_gear(item('main_hand','echo_focus'),ghost)
    assert not compatible_gear(item('main_hand','echo_focus'),human)
    assert not compatible_gear(item('head','frontier_hat'),avian)
    assert compatible_gear(item('head','moon_halo'),avian)
    assert not compatible_gear(item('footwear','dusty_boots'),bone)
    assert compatible_gear(item('footwear','ivory_trail'),bone)
    assert not compatible_gear(item('footwear','ashen_spurs'),ghost)
    assert compatible_gear(item('amulet','coffin_nail_pendant'),ghost)
    for p,m in frontier['factions']['reputation_factions'].items():
        sid=m['set_id'];assert sid in frontier['gear_rules']['sets']
        for f in frontier['species']:
            try:st=_state(frontier,f,p=p)
            except AssertionError:continue
            break
        item_=roll_gear(123,force_slot='amulet',force_rarity=6,boss_set=sid)
        assert compatible_gear(item_,st)
        assert item_['set_id']==sid

def test_actual_authored_encounters(frontier):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    count=0
    for ch in frontier['campaign']:
        for m in ch['missions']:
            if not m.get('encounter'):continue
            generated=opponents(m)
            for e,u in zip(m['encounter'],generated):
                assert u['state']['subtype']==e['subtype']
                assert u['state']['groups']['affiliation']==e['groups']['affiliation']
                assert u['state']['archetype']==e['archetype']
                count+=1
    assert count==164
    for b in frontier['bosses']:
        generated=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert generated[0]['state']['subtype']==b['subtype']
        assert generated[0]['state']['groups']['affiliation']==b['groups']['affiliation']
        assert generated[1]['state']['subtype']==b['minion_subtype']
        assert generated[1]['state']['groups']['affiliation']==b['minion_groups']['affiliation']

def test_core_mode_settlement_and_transport(frontier,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,bosses,raids,bounties,challenges,expeditions,expedition_vehicles,quests
    from ud.progression import starter_tokens
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username='frontier-local-test',display='Frontier test',password='test',module_id='dead-mans-frontier',game_mode='progression',recruit_tokens=starter_tokens())
        sandbox=Account(username='frontier-local-sandbox',display='Frontier test sandbox',password='test',module_id='dead-mans-frontier',game_mode='sandbox',recruit_tokens={})
        db.add_all([a,sandbox]);db.flush()
        top=[];low=[];practice=[]
        roles=['duelist','marshal','frontier_doctor','spirit_medium','exorcist']
        for owner,container,rank in [(a,top,6),(a,low,4),(sandbox,practice,6)]:
            maxlevel=next(r['max_level'] for r in frontier['rarity'] if r['rank']==rank)
            for i,cl in enumerate(roles):
                bee=foundation(5000+i+rank*10,'custom',{'rank':rank,'archetype':cl})
                bee['level']=maxlevel
                state=finalize(bee,local_bio(bee));c=Character(owner=owner.id,name=f'Frontier-{rank}-{i}',rank=rank,level=maxlevel,archetype=state['archetype'],state=state)
                db.add(c);db.flush();container.append(c.id)
        db.commit()
        day='2026-12-30'
        monkeypatch.setattr(challenges,'day_key',lambda ts=None:day)
        monkeypatch.setattr(bounties,'day_key',lambda ts=None:day)
        def run(mode,ids=top,owner=a,**kw):
            st=arena.build(db,owner,arena.Start(mode=mode,members=ids,control='auto',**kw))
            for i in range(st['waves']):
                simulate(st);assert st['status']=='complete',(mode,st['round'])
                if st['winner']!='A' or i==st['waves']-1:break
                st=arena.wave(st,db,owner)
            row=Battle(owner=owner.id,mode=st['mode'],state=st,status='active')
            db.add(row);db.flush();arena.settle(db,owner,row,st);db.commit()
            assert row.status=='complete' and 'rewards' in st
            print('mode',mode,st['winner'],st['round'],flush=True)
            return st
        first=frontier['campaign'][0]['missions'][0]['id']
        s=run('campaign',mission=first)
        assert s['winner']=='A' and s['rewards']['first_clear'] and first in arena.campaign(db,a)['completed']
        s=run('arena',rank=1,level=1,size=2);assert s['winner']=='A'
        s=run('survival',rank=1,level=1,size=2,waves=3);assert s['winner']=='A' and s['wave']==3
        b=frontier['bosses'][0];s=run('boss',boss_id=b['id'],boss_tier='street')
        assert s['winner']=='A' and s['rewards']['loot'][0]['set_id']==b['set_id']
        r=frontier['raids'][0];s=run('raid',raid_id=r['id'])
        assert s['winner']=='A' and s['rewards']['loot'][0]['set_id']==r['set_id']
        s=run('tower',tower_floor=1);assert s['winner']=='A' and s['rewards']['first_clear']
        s=run('bounty',ids=top[:1],bounty_id=day+':street');assert s['duel']['enabled']
        s=run('daily_boss',challenge_id='daily_boss:'+day+':boss');assert s['status']=='complete'
        info=challenges.spec('weekly_challenge',challenges.week(day),'limited')
        party=low if info['restriction'].get('max_rank') else top
        s=run('weekly_challenge',ids=party[:1],challenge_id=info['id']);assert s['duel']['enabled']
        s=run('training',rank=1,level=1,size=2);assert s['rewards']['practice'] and not s['rewards']['loot']
        s=run('roster',ids=top[:2],opponents=top[2:4]);assert all(s['rewards'].get(k,0)==0 for k in ('promotion','training','xp'))
        s=run('sandbox',ids=practice,owner=sandbox,rank=1,level=1,size=2);assert not s['rewards'].get('tokens')
        s=run('duel',ids=top[:1],rank=1,level=1,size=1);assert s['duel']['enabled'] and s['status']=='complete'
        clock=[1760000000.]
        monkeypatch.setattr(expeditions,'now',lambda:clock[0])
        route=frontier['world_rules']['expeditions'][0]
        e=expeditions.start(expeditions.Start(route=route['id'],members=top[:route['size']]),db,a)
        clock[0]+=route['seconds']+1
        result=expeditions.claim(e['id'],db,a);assert result['status']=='claimed'
        transport=expedition_vehicles.create(expedition_vehicles.Create(name='Travel'),db,a)
        route=frontier['world_rules']['expeditions'][1]
        for role,character in zip(route['vehicle']['required_roles'],top):expedition_vehicles.assign(transport['id'],expedition_vehicles.Crew(role=role,character=character),db,a)
        e=expeditions.start(expeditions.Start(route=route['id'],vehicle_id=transport['id']),db,a)
        clock[0]+=e['remaining']+2
        result=expeditions.claim(e['id'],db,a);assert result['status']=='claimed' and 'vehicle_outcome' in result
        login=quests.get_login(db,a)
        assert quests.claim_login(quests.LoginClaim(day=login['key']),db,a)['reward']
        print('foot/transport expedition and daily reward PASS',flush=True)
    engine.dispose()
