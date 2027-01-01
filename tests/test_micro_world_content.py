"""Microcosmos abstract world, exact fictional morphology and adaptation tests."""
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
def micro_data():
    m=get_module('microcosmos')
    assert m and m['valid'],m.get('errors')
    return m['data']

@pytest.fixture
def micro(micro_data):
    with module_scope('microcosmos',micro_data):
        yield micro_data

def test_all_world_content_and_authored_morphologies(micro):
    counts=validate_world(micro)
    assert counts=={'bosses':16,'raids':8,'authored_enemies':158,'expeditions':12}
    assert len(micro['campaign'])==8
    assert sum(len(c['missions']) for c in micro['campaign'])==40
    assert len(micro['prompts']['catalog']['scenes'])==36
    assert len(micro['prompts']['catalog']['habitat_art'])==12
    assert micro['world_rules']['tower']['total']==40
    all_groups={b['faction_id'] for b in micro['bosses']}
    assert all_groups==set(micro['species'])
    variants={v['id']:v for profile in micro['species'].values() for v in profile['subtypes']}
    scene_habitat={scene:h for h,x in micro['anatomy']['habitats'].items() for scene in x['scene_ids']}
    for c in micro['campaign']:
        for m in c['missions']:
            for e in m['encounter']:
                assert e['portrait_subject_override']
                assert e['archetype'] in candidates(e['faction_id'],e['subtype'],data=micro)
                assert 'fictional' in e['appearance'].lower()
                assert e['form']
                assert scene_habitat[m['background']] in variants[e['subtype']]['habitat_ids']
    for b in micro['bosses']:
        assert b['subtype'] and b['minion_subtype'] and b['portrait_subject_override']
        assert len(b['phases'])==3
        assert scene_habitat[b['background']] in variants[b['subtype']]['habitat_ids']
        assert scene_habitat[b['background']] in variants[b['minion_subtype']]['habitat_ids']
        assert 'fictional' in b['portrait_hint'].lower()
        assert b['archetype'] in candidates(b['faction_id'],b['subtype'],data=micro)
        assert b['minion_archetype'] in candidates(b['minion_faction_id'],b['minion_subtype'],data=micro)

def test_cellular_adaptations_economy_and_symbolic_art(micro):
    assert validate_economy(micro) and validate_crafting(micro)
    gear=micro['gear_rules']
    assert len(gear['slots'])==11 and len(gear['sets'])==58
    assert len(micro['equipment'])==66
    assert len(micro['crafting']['recipes'])==33
    assert len(gear['material_definitions'])==12
    assert all('abstract' in x['description'].lower() for x in gear['material_definitions'])
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f'{slot}:{b["id"]}',force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert 'symbolic' in b['visual'].lower() and 'not a physical structure' in b['visual'].lower()

def test_every_variant_slot_and_targeted_roll(micro):
    slots=micro['gear_rules']['slots']
    items={slot:roll_gear(123,force_slot=slot,force_base=f'{slot}:{micro["gear_rules"]["bases"][slot][0]["id"]}',force_rarity=6,allow_set=False) for slot in slots}
    checked=0
    for group,profile in micro['species'].items():
        for sub in profile['subtypes']:
            state={'faction_id':group,'species':profile['species'],'subtype':sub['id'],'archetype':sorted(candidates(group,sub['id'],data=micro))[0],'rank':6,'level':100,'seed':123}
            for slot,item in items.items():
                assert compatible_gear(item,state)==(slot in sub['natural_slots']),(sub['id'],slot)
                checked+=1
            for seed in range(2):
                generated=roll_gear(seed,force_rarity=6,wearers=[state])
                assert compatible_gear(generated,state),sub['id']
    assert checked==256*11

def test_exact_generated_morphology_and_particle_slot_integrity(micro):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    for chapter in micro['campaign']:
        mission=chapter['missions'][-1]
        generated=opponents(mission)
        for authored,actual in zip(mission['encounter'],generated):
            assert actual['state']['subtype']==authored['subtype']
            assert actual['state']['gender']=='unspecified'
    for b in micro['bosses']:
        generated=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert generated[0]['state']['subtype']==b['subtype']
        assert generated[1]['state']['subtype']==b['minion_subtype']
    profile=micro['species']['viruses'];s=profile['subtypes'][0]
    cls=next(iter(candidates('viruses',s['id'],data=micro)))
    f=foundation(42,'custom',{'rank':6,'faction_id':'viruses','archetype':cls,'subtype':s['id']})
    state=finalize(f,local_bio(f));state['level']=100
    def item(slot):
        b=micro['gear_rules']['bases'][slot][0]
        return roll_gear(123,force_slot=slot,force_base=f'{slot}:{b["id"]}',force_rarity=6,allow_set=False)
    assert compatible_gear(item('structural_envelope'),state)
    assert compatible_gear(item('protective_layer'),state)
    assert not compatible_gear(item('energy_system'),state)
    assert not compatible_gear(item('repair_system'),state)
    assert not compatible_gear(item('mobility_apparatus'),state)

def test_collective_boss_signatures_emit_bounded_game_tokens(micro):
    from ud import bosses
    from ud.combat import make_battle,damage_raw,heal_raw
    for name in ('micro_helix_chorus','micro_lumina_network'):
        definition=next(x for x in micro['bosses'] if x['id']==name)
        tier={'id':'street','label':'Test','size':2,'rank':definition['rank'],'level':definition['level']}
        right=bosses.opponents(definition,tier,1234)
        own=foundation(42,'custom',{'rank':6})
        own['level']=100
        left=[{'id':None,'name':'Test Specimen','state':finalize(own,local_bio(own)),'portrait':None}]
        state=make_battle(left,right,99,'boss','normal',control='auto',boss_setup=(definition,tier))
        boss=next(u for u in state['units'] if u['id']=='B0')
        expected=next(p['summon'] for p in definition['phases'] if p['mechanic']=='summon')
        target=next(i+1 for i,p in enumerate(definition['phases']) if p['mechanic']=='summon')
        for _ in range(3):
            if state['boss']['phase']>=target:break
            damage_raw(state,state['units'][0],boss,100000000,'impact')
        assert state['boss']['phase']==target,(state['boss']['phase'],boss['hp'],boss['max_hp'])
        for _ in range(10):
            state['boss']['countdown']=1
            bosses.boss_turn(state,boss,damage_raw,heal_raw)
        summons=[u for u in state['units'] if u.get('summon') and u['owner_unit']=='B0']
        assert len(summons)==1 and summons[0]['summon_id']==expected
        assert summons[0]['duration_remaining']==2 and summons[0]['lifetime']=='rounds'
        assert state['summon_totals']['B']==1

def test_core_combat_mode_progression_and_exploration(micro,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,bosses,raids,bounties,challenges,expeditions,quests
    from ud.progression import starter_tokens
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a=Account(username='micro-local-test',display='Micro test',password='test',module_id='microcosmos',game_mode='progression',recruit_tokens=starter_tokens())
        sandbox=Account(username='micro-local-sandbox',display='Micro test sandbox',password='test',module_id='microcosmos',game_mode='sandbox',recruit_tokens={})
        db.add_all([a,sandbox]);db.flush()
        top=[];low=[];practice=[]
        roles=['membrane_guardian','cellular_scout','micro_predator','symbiont','regenerator']
        for owner,container,rank in [(a,top,6),(a,low,4),(sandbox,practice,6)]:
            maxlevel=next(r['max_level'] for r in micro['rarity'] if r['rank']==rank)
            for i,cl in enumerate(roles):
                bee=foundation(5000+i+rank*10,'custom',{'rank':rank,'archetype':cl})
                bee['level']=maxlevel
                state=finalize(bee,local_bio(bee));c=Character(owner=owner.id,name=f'Specimen-{rank}-{i}',rank=rank,level=maxlevel,archetype=state['archetype'],state=state)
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
        first=micro['campaign'][0]['missions'][0]['id']
        s=run('campaign',mission=first)
        assert s['winner']=='A' and s['rewards']['first_clear'] and first in arena.campaign(db,a)['completed']
        s=run('arena',rank=1,level=1,size=2);assert s['winner']=='A'
        s=run('survival',rank=1,level=1,size=2,waves=3);assert s['winner']=='A' and s['wave']==3
        b=micro['bosses'][0];s=run('boss',boss_id=b['id'],boss_tier='street')
        assert s['winner']=='A' and s['rewards']['loot'][0]['set_id']==b['set_id']
        r=micro['raids'][0];s=run('raid',raid_id=r['id'])
        assert s['winner']=='A' and s['rewards']['loot'][0]['set_id']==r['set_id']
        s=run('tower',tower_floor=1);assert s['winner']=='A' and s['rewards']['first_clear']
        s=run('bounty',bounty_id=day+':street');assert s['winner']=='A'
        s=run('daily_boss',challenge_id='daily_boss:'+day+':boss');assert s['winner']=='A' and s['rewards']['first_clear']
        info=challenges.spec('weekly_challenge',challenges.week(day),'limited')
        party=low if info['restriction'].get('max_rank') else top
        s=run('weekly_challenge',ids=party,challenge_id=info['id']);assert s['winner']=='A'
        s=run('training',rank=1,level=1,size=2);assert s['rewards']['practice'] and not s['rewards']['loot']
        s=run('roster',ids=top[:2],opponents=top[2:4]);assert all(s['rewards'].get(k,0)==0 for k in ('promotion','training','xp')) and not s['rewards'].get('loot')
        s=run('sandbox',ids=practice,owner=sandbox,rank=1,level=1,size=2);assert not s['rewards'].get('tokens')
        clock=[1760000000.]
        monkeypatch.setattr(expeditions,'now',lambda:clock[0])
        route=micro['world_rules']['expeditions'][0]
        e=expeditions.start(expeditions.Start(route=route['id'],members=top[:route['size']]),db,a)
        clock[0]+=route['seconds']+1
        result=expeditions.claim(e['id'],db,a)
        assert result['status']=='claimed' and all(v>=0 for v in result['reward']['materials'].values())
        login=quests.get_login(db,a)
        assert quests.claim_login(quests.LoginClaim(day=login['key']),db,a)['reward']
        print('exploration and login reward PASS',flush=True)
    engine.dispose()
