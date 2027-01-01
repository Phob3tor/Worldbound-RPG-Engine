"""Grand Debate authored nonviolent world and real persistent campaign progress."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def grand():
    m=get_module('the-grand-debate')
    assert m and m['valid'],m.get('errors') if m else None
    with module_scope('the-grand-debate',m['data']):
        yield m['data']

def missions(data):return [m for c in data['campaign'] for m in c['missions']]

def test_story_and_world_catalog(grand):
    rows=missions(grand)
    assert len(grand['campaign'])==10 and len(rows)==50
    assert len({x['id'] for x in rows})==len({x['name'] for x in rows})==len({x['story'] for x in rows})==50
    assert len({x['background'] for x in rows})>=16
    assert validate_world(grand)==dict(bosses=16,raids=8,authored_enemies=161,expeditions=12)
    assert len({e['name'] for x in rows for e in x['encounter']})==161
    assert len({x['conditions']['debate']['topic'] for x in rows})==20
    assert len(grand['combat_rules']['debate']['topics'])>=20
    goals={o['kind'] for m in rows for o in m.get('conditions',{}).get('operations',{}).get('objectives',[])}
    assert {'arguments_completed','evidence_at_least','coherence_at_least','insight_at_least','fallacies_identified','corrections_made','audience_at_least','shared_understanding','position_held'}<=goals
    assert sum(bool(x['conditions']['debate'].get('cooperative')) for x in rows)==9
    assert sum(not x['conditions'].get('operations',{}).get('allow_defeat',True) for x in rows)==14
    assert sum(bool(x.get('duel')) for x in rows)==2
    assert len(grand['world_rules']['crises']['templates'])==16
    assert len(grand['encounter_layers'])==24
    assert all(1<len(rows)<=6 for rows in grand['encounter_layers'].values())
    assert all('no weapons' in e['appearance'].lower() for m in rows for e in m['encounter'])
    assert all('no weapons' in b['portrait_hint'].lower() for b in grand['bosses'])

def test_every_authored_identity_constructs(grand):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for mission in missions(grand):
        rows=opponents(mission)
        for authored,row in zip(mission['encounter'],rows):
            state=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],data=grand,groups=authored.get('groups'),only_class=authored['archetype'])
            assert state['archetype']==authored['archetype']
            assert state['faction_id']==authored['faction_id']
            assert all(state['groups'][k]==v for k,v in authored.get('groups',{}).items())
            seen.add(authored['faction_id'])
    assert seen==set(grand['factions']['factions'])
    for b in grand['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['faction_id']==b['faction_id']
        assert b2['state']['faction_id']==b['minion_faction_id']
        assert a['state']['archetype']==b['archetype']
        assert b2['state']['archetype']==b['minion_archetype']

def test_symposia_tower_and_repeatable_routes(grand):
    from ud import raids,tower,bounties,challenges
    from ud.rivalries import validate as rivals_validate
    from ud.temporal import validate as temporal_validate
    from ud.encounter_rules import validate as layer_validate
    from ud.debate import validate as debate_validate
    rivals_validate(grand);temporal_validate(grand);layer_validate(grand);debate_validate(grand)
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        sel=raids.selection(r,len(r['stages'])-1,867)
        boss,_=raids.boss_setup(sel)
        sig=tuple(p['mechanic'] for p in boss['phases']);assert len(sig)==4;signatures.add(sig)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in grand['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='debate_challenge_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in grand['bosses']}

def test_real_campaign_chain_shared_and_first_clears(grand):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    from ud.combat import simulate
    db_engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(db_engine)
    with sessionmaker(db_engine,expire_on_commit=False)() as db:
        a=Account(username='grand-debate-world-test',display='World test',password='test',module_id='the-grand-debate',game_mode='progression',recruit_tokens=starter_tokens())
        db.add(a);db.flush();ids=[]
        # Support-rich reference team: high-level values isolate gameplay and
        # settlement integration rather than claiming low-rank balance.
        for i,cl in enumerate(['logician','teacher','mentor','skeptic','mediator']):
            b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
            st=finalize(b,local_bio(b))
            row=Character(owner=a.id,name=f'Circle tester {i}',rank=6,level=150,archetype=st['archetype'],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        for mission in missions(grand)[:5]:
            members=ids[:1] if mission.get('duel') else ids
            s=arena.build(db,a,arena.Start(mode='campaign',members=members,mission=mission['id'],control='auto'))
            assert s['encounter']['scene']==mission['background']
            assert s['debate']['topic']['id']==mission['conditions']['debate']['topic']
            simulate(s);assert s['status']=='complete' and s['winner']=='A',(mission['id'],s['winner'],s['debate'],s.get('operation'))
            if mission['id']=='the_shared_definition':
                assert s['debate']['sides']['A']['completed']>=1
            if mission['id']=='learning_to_listen':
                assert all(s['debate']['contributions'].values()) and s['debate']['resolution']=='shared_understanding'
            row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
            arena.settle(db,a,row,s);db.commit()
            assert mission['id'] in arena.campaign(db,a)['completed']
            assert s['rewards']['first_clear']
        replay=missions(grand)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=replay['id'],control='auto'))
        simulate(s);assert s['winner']=='A'
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,a,row,s);db.commit()
        assert not s['rewards'].get('first_clear',False)

def test_actual_three_stage_symposium_and_reward(grand):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,raids
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    from ud.combat import simulate
    db_engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(db_engine)
    with sessionmaker(db_engine,expire_on_commit=False)() as db:
        owner=Account(username='grand-symposium-test',display='Symposium test',password='test',module_id='the-grand-debate',game_mode='progression',recruit_tokens=starter_tokens())
        db.add(owner);db.flush();ids=[]
        for i,cl in enumerate(['logician','teacher','mentor','skeptic','mediator']):
            b=foundation(5200+i,'custom',{'rank':6,'archetype':cl});b['level']=150
            st=finalize(b,local_bio(b))
            row=Character(owner=owner.id,name=f'Symposium participant {i}',rank=6,level=150,archetype=st['archetype'],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        first=raids.available(db,owner)[0]
        s=arena.build(db,owner,arena.Start(mode='raid',members=ids,raid_id=first['id'],control='auto'))
        assert s['raid_total']==3
        topics=set()
        for stage in range(1,4):
            assert s['raid_stage']==stage and s['debate']
            assert s['debate']['format']=='symposium' and not s['debate']['cooperative']
            assert s['debate']['topic']['id']==grand['combat_rules']['debate']['scene_defaults'][s['background']]['topic']
            topics.add(s['debate']['topic']['id'])
            simulate(s);assert s['status']=='complete' and s['winner']=='A'
            if stage<3:
                assert not s.get('rewards') # intermediate stages do not pay twice
                s=arena.wave(s,db,owner)
        assert s['boss']['defeated'] and len(topics)>=2
        row=Battle(owner=owner.id,mode='raid',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,owner,row,s);db.commit()
        assert first['id'] in raids.progress(db,owner.id)[1]
        assert s['rewards']['first_clear'] and s['rewards']['loot'][0]['set_id']==first['set_id']
