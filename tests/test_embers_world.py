"""Authored fictional world, strict humanitarian resolution and real progression."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def embers():
    m=get_module('embers_of_resistance')
    assert m and m['valid'],m.get('errors') if m else None
    with module_scope('embers_of_resistance',m['data']):yield m['data']

def missions(data):return [m for c in data['campaign'] for m in c['missions']]

def test_catalog_and_humanitarian_bounds(embers):
    rows=missions(embers)
    assert len(embers['campaign'])==10 and len(rows)==50
    assert len({x['id'] for x in rows})==len({x['name'] for x in rows})==len({x['story'] for x in rows})==50
    assert len({x['background'] for x in rows})>=18
    assert validate_world(embers)==dict(bosses=16,raids=8,authored_enemies=166,expeditions=12)
    assert len({e['name'] for x in rows for e in x['encounter']})==166
    hum=[m for m in rows if m['conditions'].get('humanitarian')]
    assert len(hum)==35
    assert all(m['conditions']['operations']['negotiation'] and not m['conditions']['operations']['allow_defeat'] for m in hum)
    assert any(len(m['conditions']['operations']['objectives'])==2 for m in hum)
    goals={o['kind'] for m in rows for o in m['conditions']['operations']['objectives']}
    assert {'aid_delivered','evacuation_completed','withdrawal_completed','protection_completed','relay_completed','morale_at_least','supplies_at_least','coordination_at_least','survive','convince'}==goals
    assert len(embers['world_rules']['crises']['templates'])==8
    assert len(embers['encounter_layers'])==26
    assert all('no actual historical figure' in e['appearance'].lower() or 'no actual historical person' in e['appearance'].lower() for m in rows for e in m['encounter'])
    assert all('no weapon display' in b['portrait_hint'].lower() for b in embers['bosses'])
    assert all('historical' not in e['name'].lower() for m in rows for e in m['encounter'])
    for group in embers['world_rules']['quests']['daily_groups']+embers['world_rules']['quests']['weekly_groups']:
        assert all(x['metric'] not in ('kills','damage','campaign','healing') for x in group)
    assert rows[-1]['id']=='a_future_together'

def test_every_authored_identity_constructs(embers):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for m in missions(embers):
        rows=opponents(m)
        for authored,row in zip(m['encounter'],rows):
            s=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],data=embers,groups=authored.get('groups'),only_class=authored['archetype'])
            assert s['archetype']==authored['archetype'] and s['faction_id']==authored['faction_id']
            assert all(s['groups'][k]==v for k,v in authored.get('groups',{}).items())
            seen.add(authored['faction_id'])
    assert seen==set(embers['factions']['factions'])
    for b in embers['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['faction_id']==b['faction_id'] and b2['state']['faction_id']==b['minion_faction_id']
        assert a['state']['archetype']==b['archetype'] and b2['state']['archetype']==b['minion_archetype']

def test_tower_exercise_and_repeatable_catalog(embers):
    from ud import raids,tower,bounties,challenges
    from ud.rivalries import validate as rivals_validate
    from ud.temporal import validate as temporal_validate
    from ud.encounter_rules import validate as layer_validate
    rivals_validate(embers);temporal_validate(embers);layer_validate(embers)
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        b,_=raids.boss_setup(raids.selection(r,2,867));sig=tuple(p['mechanic'] for p in b['phases']);assert len(sig)==4;signatures.add(sig)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in embers['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='resistance_exercise_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in embers['bosses']}

def setup_account(db,username):
    from ud.db import Account,Character
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    a=Account(username=username,display='World test',password='test',module_id='embers_of_resistance',game_mode='progression',recruit_tokens=starter_tokens());db.add(a);db.flush();ids=[]
    for i,cl in enumerate(['field_medic','doctor','guardian','diplomat','network_coordinator']):
        b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
        st=finalize(b,local_bio(b));r=Character(owner=a.id,name=f'Volunteer tester {i}',rank=6,level=150,archetype=st['archetype'],state=st);db.add(r);db.flush();ids.append(r.id)
    db.commit();return a,ids

def test_actual_first_clear_nonviolent_and_no_repeat(embers):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from fastapi import HTTPException
    from ud.db import Base,Battle
    from ud import arena
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a,ids=setup_account(db,'embers-world-test')
        for m in missions(embers)[:5]:
            s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=m['id'],control='auto'))
            assert s['encounter']['scene']==m['background'];before={u['id']:u['hp'] for u in s['units']}
            simulate(s);assert s['status']=='complete' and s['winner']=='A',(m['id'],s.get('operation'),s.get('team_support'))
            if m['conditions'].get('humanitarian'):
                assert s['operation']['negotiation'] and s['operation']['reason']=='negotiated_objective'
                assert {u['id']:u['hp'] for u in s['units']}==before
                assert all(x['complete'] for x in s['operation']['objectives'])
            row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit();assert m['id'] in arena.campaign(db,a)['completed']
            assert s['rewards']['first_clear']
            if m['conditions'].get('humanitarian'):
                with pytest.raises(HTTPException) as exc:arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=m['id'],control='auto'))
                assert exc.value.status_code==409
                # Reject stale duplicate settlement; no XP, tokens, loot or reward.
                stale=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(stale);db.flush();arena.settle(db,a,stale,s);db.commit()
                assert s['rewards']['promotion']==s['rewards']['training']==s['rewards']['xp']==0 and not s['rewards']['tokens'] and not s['rewards']['loot']

def test_actual_joint_exercise_final_reward(embers):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Battle
    from ud import arena,raids
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a,ids=setup_account(db,'embers-joint-test');r=raids.available(db,a)[0]
        s=arena.build(db,a,arena.Start(mode='raid',members=ids,raid_id=r['id'],control='auto'))
        assert s['raid_total']==3
        for stage in range(1,4):
            assert s['raid_stage']==stage;simulate(s);assert s['status']=='complete' and s['winner']=='A'
            if stage<3:assert not s.get('rewards');s=arena.wave(s,db,a)
        assert s['boss']['defeated'];row=Battle(owner=a.id,mode='raid',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit();assert r['id'] in raids.progress(db,a.id)[1]
        assert s['rewards']['first_clear'] and s['rewards']['loot'][0]['set_id']==r['set_id']
