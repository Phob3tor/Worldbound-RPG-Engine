"""Authored Dreaming content, deterministic identities, activities and safety bounds."""
import json
from itertools import chain
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def dreaming():
    m=get_module('the-dreaming')
    assert m and m['valid'],m.get('errors') if m else None
    with module_scope('the-dreaming',m['data']):
        yield m['data']

def _missions(data):
    return [m for c in data['campaign'] for m in c['missions']]

def test_story_and_encounter_catalog(dreaming):
    m=_missions(dreaming)
    assert len(dreaming['campaign'])==10 and len(m)==50
    assert len({x['id'] for x in m})==50
    assert len({x['name'] for x in m})==50
    assert len({x['story'] for x in m})==50
    assert len({x['background'] for x in m})>=16
    assert all(len(x['encounter'])==x['size'] for x in m)
    assert sum('duel' in x for x in m)>=3
    assert sum('protect_index' in x.get('conditions',{}) for x in m)>=5
    assert sum('survive_rounds' in x.get('conditions',{}) for x in m)>=3
    assert validate_world(dreaming)==dict(bosses=16,raids=8,authored_enemies=sum(x['size'] for x in m),expeditions=12)
    assert all('boss' in ch['missions'][-1] for ch in dreaming['campaign'])

def test_every_authored_identity_constructs(dreaming):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for mission in _missions(dreaming):
        rows=opponents(mission)
        for authored,row in zip(mission['encounter'],rows):
            state=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],authored['subtype'],groups=authored['groups'],data=dreaming)
            assert state['archetype']==authored['archetype']
            assert state['subtype']==authored['subtype']
            assert state['groups']['affiliation']==authored['groups']['affiliation']
            seen.add(authored['faction_id'])
    assert seen==set(dreaming['species'])
    for b in dreaming['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['subtype']==b['subtype']
        assert b2['state']['subtype']==b['minion_subtype']
        assert a['state']['groups']['affiliation']==b['groups']['affiliation']
        assert b2['state']['groups']['affiliation']==b['minion_groups']['affiliation']

def test_raid_and_tower_routes(dreaming):
    from ud import raids,tower,bounties,challenges
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        sel=raids.selection(r,len(r['stages'])-1,867)
        boss,_=raids.boss_setup(sel)
        signature=tuple(p['mechanic'] for p in boss['phases'])
        assert len(signature)==4
        signatures.add(signature)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in dreaming['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='dream_bounty_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in dreaming['bosses']}

def test_scene_layers_and_persistent_modes(dreaming):
    from ud.encounter_rules import validate
    from ud.rivalries import validate as rivalries
    from ud.temporal import validate as temporal
    from ud.duels import validate as duels
    validate(dreaming); rivalries(dreaming); temporal(dreaming); duels(dreaming)
    layers=dreaming['encounter_layers']
    assert len(layers)==24
    assert sum(bool(l.get('false_awakening')) for row in layers.values() for l in row)==4
    for row in layers.values():
        assert 1<len(row)<=6
        if any(l.get('false_awakening') for l in row):
            assert row[1].get('false_awakening')
    assert len(dreaming['world_rules']['crises']['templates'])==16
    paths=dreaming['scenario_paths']
    assert len(paths['regions'])==16 and len(paths['paths'])==9
    assert all(len(set(p['scenes']))>=3 for p in paths['paths'])

def test_campaign_settlement_and_false_awakening(dreaming):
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
        a=Account(username='dreaming-world-test',display='World test',password='test',module_id='the-dreaming',game_mode='progression',recruit_tokens=starter_tokens())
        db.add(a);db.flush();ids=[]
        for i,cl in enumerate(['reality_anchor','dreamwalker','lucid_healer','shadow_hunter','dream_composer']):
            b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
            st=finalize(b,local_bio(b))
            row=Character(owner=a.id,name=f'World tester {i}',rank=6,level=150,archetype=st['archetype'],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        first=_missions(dreaming)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=first['id'],control='auto'))
        assert s['encounter']['scene']==first['background']
        simulate(s);assert s['status']=='complete' and s['winner']=='A'
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,a,row,s);db.commit()
        assert first['id'] in arena.campaign(db,a)['completed']
        assert s['rewards']['first_clear']
        # A true early-clear return must occur in a fixed false-awakening scene;
        # use the existing training mode with the same overpowered team to exercise it.
        state=arena.build(db,a,arena.Start(mode='training',members=ids,rank=1,level=1,size=1,control='auto',seed=923,background='false_awakening_house'))
        simulate(state)
        assert state['status']=='complete' and state['winner']=='A'
        assert sum(x['kind']=='false_awakening' for x in state['encounter']['history'])==1
        assert state['encounter']['layer']==1
