"""Midnight Society: authored content, cultural/class invariants, activity and progression."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def midnight():
    m=get_module('midnight-society')
    assert m and m['valid'],m.get('errors') if m else None
    with module_scope('midnight-society',m['data']):
        yield m['data']

def missions(data):return [m for c in data['campaign'] for m in c['missions']]

def test_world_and_objective_catalog(midnight):
    rows=missions(midnight)
    assert len(midnight['campaign'])==10 and len(rows)==50
    assert len({x['id'] for x in rows})==len({x['name'] for x in rows})==len({x['story'] for x in rows})==50
    assert len({x['background'] for x in rows})>=16
    assert validate_world(midnight)==dict(bosses=16,raids=8,authored_enemies=161,expeditions=12)
    assert all(len(x['encounter'])==x['size'] for x in rows)
    goals={o['kind'] for m in rows for o in m.get('conditions',{}).get('operations',{}).get('objectives',[])}
    assert len(goals)>=12
    assert len([m for m in rows if m.get('conditions',{}).get('operations',{}).get('negotiation')])>=7
    assert len([m for m in rows if m.get('duel')])>=2
    assert all(m['conditions']['operations']['allow_defeat'] is False for m in rows if m.get('conditions',{}).get('operations',{}).get('negotiation'))
    assert len(midnight['operations']['locations'])==16
    assert len(midnight['operations']['operations'])==12
    assert all(3<=len(x['stages'])<=8 for x in midnight['operations']['operations'])
    assert len(midnight['world_rules']['crises']['templates'])==16

def test_authored_identity_and_boss_construction(midnight):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for mission in missions(midnight):
        rows=opponents(mission)
        for authored,row in zip(mission['encounter'],rows):
            state=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],data=midnight,groups=authored.get('groups'),only_class=authored['archetype'])
            assert state['archetype']==authored['archetype']
            assert state['faction_id']==authored['faction_id']
            assert all(state['groups'][k]==v for k,v in authored.get('groups',{}).items())
            seen.add(authored['faction_id'])
    assert seen==set(midnight['factions']['factions'])
    for b in midnight['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['archetype']==b['archetype']
        assert b2['state']['archetype']==b['minion_archetype']
        assert a['state']['faction_id']==b['faction_id']
        assert b2['state']['faction_id']==b['minion_faction_id']

def test_raid_tower_bounty_and_vehicle_routes(midnight):
    from ud import raids,tower,bounties,challenges
    from ud.expedition_vehicles import validate as vehicle_validate
    from ud.rivalries import validate as rivals_validate
    from ud.encounter_rules import validate as layer_validate
    vehicle_validate(midnight);rivals_validate(midnight);layer_validate(midnight)
    assert len(midnight['world_rules']['expedition_vehicles']['types'])==10
    assert len(midnight['world_rules']['expedition_vehicles']['roles'])==7
    assert len(midnight['world_rules']['expedition_vehicles']['equipment'])==15
    assert sum(bool(x.get('vehicle')) for x in midnight['world_rules']['expeditions'])==8
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        sel=raids.selection(r,len(r['stages'])-1,867)
        boss,_=raids.boss_setup(sel)
        sig=tuple(p['mechanic'] for p in boss['phases']);assert len(sig)==4;signatures.add(sig)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in midnight['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='society_bounty_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in midnight['bosses']}

def test_real_campaign_progress_and_vehicle(midnight,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,expedition_vehicles
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    from ud.combat import simulate
    db_engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(db_engine)
    with sessionmaker(db_engine,expire_on_commit=False)() as db:
        a=Account(username='midnight-world-test',display='World test',password='test',module_id='midnight-society',game_mode='progression',recruit_tokens=starter_tokens())
        db.add(a);db.flush();ids=[]
        # Deliberately support-heavy. A high-level reference team proves
        # campaign/settlement plumbing independently of rank-1 balancing.
        for i,cl in enumerate(['bodyguard','diplomat','medical_officer','intelligence_analyst','scientist']):
            b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
            st=finalize(b,local_bio(b))
            row=Character(owner=a.id,name=f'World tester {i}',rank=6,level=150,archetype=st['archetype'],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        first=missions(midnight)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=first['id'],control='auto'))
        assert s['encounter']['scene']==first['background']
        simulate(s);assert s['status']=='complete' and s['winner']=='A'
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,a,row,s);db.commit()
        assert first['id'] in arena.campaign(db,a)['completed']
        assert s['rewards']['first_clear']
        # A following information objective must settle only via normal
        # campaign ownership + reward validation.
        second=missions(midnight)[1]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=second['id'],control='auto'))
        simulate(s);assert s['status']=='complete' and s['winner']=='A'
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,a,row,s);db.commit()
        assert second['id'] in arena.campaign(db,a)['completed']
        assert s['rewards']['first_clear']
        # Create actual free starter fleet record and verify persistent game stats.
        v=expedition_vehicles.create(expedition_vehicles.Create(name='Reference Tourer'),db,a)
        assert v['type']=='classical_sportscar'
        assert len(expedition_vehicles.catalog(db,a)['vehicles'])==1
        expedition_vehicles.assign(v['id'],expedition_vehicles.Crew(role='coordinator',character=ids[1]),db,a)
        expedition_vehicles.assign(v['id'],expedition_vehicles.Crew(role='liaison',character=ids[3]),db,a)
        from ud import expeditions
        from fastapi import HTTPException
        clock=[1760000000.]
        monkeypatch.setattr(expeditions,'now',lambda:clock[0])
        trip=expeditions.start(expeditions.Start(route='silver_coast_trip',vehicle_id=v['id'],risk='cautious'),db,a)
        assert trip['vehicle_id']==v['id'] and len(trip['members'])==2
        clock[0]=trip['ends']+1
        result=expeditions.claim(trip['id'],db,a)
        assert result['status']=='claimed' and result['vehicle_outcome']['vehicle_xp']>0
        with pytest.raises(HTTPException):expeditions.claim(trip['id'],db,a)


def test_rival_evolution_is_repeatable_and_keeps_original_identity(midnight):
    import copy
    from ud import rivalries
    from ud.agent_identity import cover_view
    from ud.rpg import ability_available
    cfg=midnight['world_rules']['nemesis']
    original=rivalries.base_rival(246,cfg);snapshot=copy.deepcopy(original)
    first=rivalries.rival_state({'base':original,'stage':1,'adaptations':{}},cfg)
    after=rivalries.rival_state({'base':original,'stage':2,'adaptations':{}},cfg)
    latest=rivalries.rival_state({'base':original,'stage':5,'adaptations':{}},cfg)
    again=rivalries.rival_state({'base':original,'stage':5,'adaptations':{}},cfg)
    assert original==snapshot
    assert first['faction_id']!=after['faction_id']
    assert latest==again
    assert all(x['identity']==first['identity'] for x in [after,latest])
    assert latest['groups']['cultural_origin']==first['groups']['cultural_origin']
    assert latest['groups']['professional_background']==first['groups']['professional_background']
    assert latest['archetype'] in candidates(latest['faction_id'],data=midnight,groups={k:v for k,v in latest['groups'].items() if k!='faction'},only_class=latest['archetype'])
    cover=cover_view(latest);assert cover is not None
    assert cover['id']!=midnight['agent_identity']['starting_cover']
    defs={a['id']:a for a in midnight['abilities']}
    assert all(ability_available(latest,defs[id]) for id in latest['loadout']+latest['passives'])
    changes={'rival_faction_change':{'from':first['faction_id'],'to':after['faction_id']},'rival_cover_change':{'from':cover_view(first)['id'],'to':cover_view(after)['id']}}
    data={'seed':246,'origin':'test-rival-origin','story':'','history':[{'event':'victory','stage':1,'at':1760000000.,**changes}],'current_battle':None,'stage':2,'wins':1,'losses':0,'draws':0,'status':'active','adaptations':{},'image':None}
    records=rivalries.portable_records([{'kind':'nemesis','id':'rival-test','data':data}],set(),set(),set(),fresh=True)
    restored=records['rival-test']
    assert all(restored['history'][0][k]==v for k,v in changes.items())
    assert rivalries.rival_state(restored,cfg)['faction_id']==after['faction_id']
