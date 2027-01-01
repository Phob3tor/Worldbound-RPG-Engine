"""Original fictional campaign, actual environment and existing vehicle/base interfaces."""
import pytest
from ud.content import module_scope
from pathlib import Path
from ud import module_registry
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def expedition():
    # Focused tests validate the installed manifest and isolate unrelated registry scans.
    m=module_registry.manifest_record((Path(__file__).resolve().parents[1]/'modules/great_expedition').resolve());assert m and m['valid'],m.get('errors') if m else None
    old=module_registry._catalog;module_registry._catalog={**(old or {}),'great_expedition':m}
    try:
        with module_scope('great_expedition',m['data']):yield m['data']
    finally:module_registry._catalog=old

def missions(data):return [m for c in data['campaign'] for m in c['missions']]

def test_catalog_fictional_world(expedition):
    rows=missions(expedition)
    assert len(expedition['campaign'])==10 and len(rows)==50
    assert len({x['id'] for x in rows})==len({x['name'] for x in rows})==len({x['story'] for x in rows})==50
    assert len({x['background'] for x in rows})>=25
    assert validate_world(expedition)==dict(bosses=16,raids=8,authored_enemies=166,expeditions=12)
    assert {e['faction_id'] for x in rows for e in x['encounter']}==set(expedition['species'])
    goals={o['kind'] for m in rows for o in m.get('conditions',{}).get('operations',{}).get('objectives',[])}
    assert {'link_information','solve_technical','convince','intel_at_least','survive','protect','reveal_information'}<=goals
    strict=[m for m in rows if not m.get('conditions',{}).get('operations',{}).get('allow_defeat',True)]
    assert len(strict)>=20 and all(m['conditions']['operations']['negotiation'] for m in strict)
    assert len(expedition['world_rules']['crises']['templates'])==12
    assert len(expedition['settlement']['buildings'])==14
    assert len(expedition['hazards']['definitions'])==10 and len(expedition['hazards']['scenes'])==23
    assert len(expedition['world_rules']['expedition_vehicles']['types'])==7
    assert rows[-1]['id']=='a_catalogue_without_end'

def test_every_authored_identity_constructs(expedition):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for m in missions(expedition):
        rows=opponents(m)
        for authored,row in zip(m['encounter'],rows):
            s=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],authored['subtype'],data=expedition,groups=authored.get('groups'),only_class=authored['archetype'])
            assert s['archetype']==authored['archetype'] and s['faction_id']==authored['faction_id'] and s['subtype']==authored['subtype']
            assert all(s['groups'][k]==v for k,v in authored.get('groups',{}).items())
            seen.add(authored['faction_id'])
    assert seen==set(expedition['species'])
    for b in expedition['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['faction_id']==b['faction_id'] and b2['state']['faction_id']==b['minion_faction_id']
        assert a['state']['archetype']==b['archetype'] and b2['state']['archetype']==b['minion_archetype']

def test_tower_legendary_routes_and_environment(expedition):
    from ud import raids,tower,bounties,challenges,environment_hazards,expedition_vehicles,settlement
    from ud.rivalries import validate as rivals_validate
    from ud.temporal import validate as temporal_validate
    from ud.encounter_rules import validate as layer_validate
    rivals_validate(expedition);temporal_validate(expedition);layer_validate(expedition);expedition_vehicles.validate(expedition);settlement.validate(expedition)
    assert environment_hazards.validate(expedition)=={'environment_hazards':10,'environment_scenes':23}
    for scene,hazard in expedition['hazards']['scenes'].items():assert environment_hazards.condition(scene)['id']==hazard
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        b,_=raids.boss_setup(raids.selection(r,2,867));sig=tuple(p['mechanic'] for p in b['phases']);assert len(sig)==4;signatures.add(sig)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in expedition['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='research_trials_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in expedition['bosses']}

def setup_account(db,username):
    from ud.db import Account,Character
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    a=Account(username=username,display='World test',password='test',module_id='great_expedition',game_mode='progression',recruit_tokens=starter_tokens());db.add(a);db.flush();ids=[]
    for i,cl in enumerate(['archaeologist','expedition_medic','ancient_guardian','linguist','cartographer']):
        b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
        st=finalize(b,local_bio(b));r=Character(owner=a.id,name=f'Explorer tester {i}',rank=6,level=150,archetype=st['archetype'],state=st);db.add(r);db.flush();ids.append(r.id)
    db.commit();return a,ids

def test_real_campaign_nonviolent_and_environment(expedition):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Battle
    from ud import arena
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a,ids=setup_account(db,'great-expedition-world-test')
        for m in missions(expedition)[:7]:
            s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=m['id'],control='auto'));hp={u['id']:u['hp'] for u in s['units']}
            assert s['background']==m['background']
            if m['background'] in expedition['hazards']['scenes']:
                assert s['scene_condition']['id']==expedition['hazards']['scenes'][m['background']]
            simulate(s);assert s['status']=='complete' and s['winner']=='A',(m['id'],s.get('operation'))
            if m.get('conditions',{}).get('operations',{}).get('negotiation'):
                assert s['operation']['negotiation'] and s['operation']['reason']=='negotiated_objective'
                assert {u['id']:u['hp'] for u in s['units']}==hp
                assert all(x['complete'] for x in s['operation']['objectives'])
            row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit();assert m['id'] in arena.campaign(db,a)['completed']
            assert s['rewards']['first_clear']

def test_actual_legendary_three_stage_reward(expedition):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Battle
    from ud import arena,raids
    from ud.combat import simulate
    engine=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a,ids=setup_account(db,'great-expedition-raid-test');r=raids.available(db,a)[0]
        s=arena.build(db,a,arena.Start(mode='raid',members=ids,raid_id=r['id'],control='auto'))
        assert s['raid_total']==3
        for stage in range(1,4):
            assert s['raid_stage']==stage;simulate(s);assert s['status']=='complete' and s['winner']=='A'
            if stage<3:assert not s.get('rewards');s=arena.wave(s,db,a)
        assert s['boss']['defeated'];row=Battle(owner=a.id,mode='raid',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit();assert r['id'] in raids.progress(db,a.id)[1]
        assert s['rewards']['first_clear'] and s['rewards']['loot'][0]['set_id']==r['set_id']

def test_actual_civilian_fleet_route_and_facility(expedition,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from fastapi import HTTPException
    from ud.db import Base
    from ud import expedition_vehicles,expeditions,settlement
    engine=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(engine)
    with sessionmaker(engine,expire_on_commit=False)() as db:
        a,ids=setup_account(db,'great-expedition-route-test')
        base=settlement.overview(db,a);assert len(base['buildings'])==14
        settlement.assign(settlement.Assign(building='expedition_office',members=[ids[0]]),db,a)
        assert ids[0] in settlement.busy_members(db,a)
        v=expedition_vehicles.create(expedition_vehicles.Create(name='Reference Expedition Automobile'),db,a)
        assert v['type']=='expedition_automobile' and len(expedition_vehicles.catalog(db,a)['vehicles'])==1
        expedition_vehicles.assign(v['id'],expedition_vehicles.Crew(role='navigator',character=ids[4]),db,a)
        clock=[1760000000.];monkeypatch.setattr(expeditions,'now',lambda:clock[0])
        trip=expeditions.start(expeditions.Start(route='permitted_desert_visit',vehicle_id=v['id'],risk='cautious'),db,a)
        assert trip['vehicle_id']==v['id'] and trip['members']==[ids[4]]
        with pytest.raises(HTTPException):expeditions.start(expeditions.Start(route='permitted_desert_visit',vehicle_id=v['id'],risk='cautious'),db,a)
        clock[0]=trip['ends']+1;result=expeditions.claim(trip['id'],db,a)
        assert result['status']=='claimed' and result['vehicle_outcome']['vehicle_xp']>0
        with pytest.raises(HTTPException):expeditions.claim(trip['id'],db,a)

def test_signature_guardian_summon_and_temporary_form(expedition):
    from ud import bosses
    from ud.combat import make_battle,damage_raw as damage,heal_raw as heal,log
    from ud.rpg import foundation,finalize,local_bio
    from ud.world_rules import scene_condition
    from ud.combat_summons import advance_round
    b=next(x for x in expedition['bosses'] if x['id']=='boss_sandstone_gate')
    a=foundation(8021,'custom',{'rank':5,'archetype':'archaeologist'});a['level']=60
    left=[{'id':'synthetic-researcher','name':'Research tester','state':finalize(a,local_bio(a))}]
    tier={'id':'street','label':'Test','size':2,'rank':b['rank'],'level':b['level']}
    right=bosses.opponents(b,tier,984)
    s=make_battle(left,right,812,'boss','normal',boss_setup=(b,tier),scene_condition=scene_condition(b['background']))
    target=next(u for u in s['units'] if u['id']=='B0');source=next(u for u in s['units'] if u['id']=='A0')
    # Use the public damage resolver to enter the named phase at its actual threshold.
    damage(s,source,target,10*target['max_hp'],'physical');assert s['boss']['phase']==2 and s['boss']['mechanic']=='summon'
    # Invoke announced signature turn: actual summon engine, no fabricated record.
    s['boss']['countdown']=1;bosses.boss_turn(s,target,damage,heal)
    summons=[u for u in s['units'] if u.get('summon') and u['side']=='B']
    assert len(summons)==1 and summons[0]['hp']>0
    assert any(e.get('kind')=='boss_phase' and e.get('phase')==2 for e in s['log'])
    from ud.encounter_rules import checkpoint
    s['round']=7;checkpoint(s,log);checkpoint(s,log)
    assert s['encounter']['layer']==2
    assert target['temporary_form']['id']=='awakened_guardian' and any(e.get('kind')=='shapeshift' and e.get('form')=='awakened_guardian' for e in s['log'])
    for _ in range(5):s['round']+=1;advance_round(s,log)
    assert not any(u.get('summon') and u['side']=='B' and u['hp']>0 for u in s['units'])

def test_all_25_strict_nonviolent_missions_low_rank(expedition):
    from ud.rpg import foundation,finalize,local_bio
    from ud.combat import make_battle,simulate
    from ud.world_rules import scene_condition
    def unit(i,cl):
        x=foundation(5000+i,'custom',{'rank':1,'archetype':cl});return {'id':i,'name':f'Explorer {i}','state':finalize(x,local_bio(x))}
    cls=['archaeologist','expedition_medic','ancient_guardian','linguist','cartographer']
    left=[unit(i,c) for i,c in enumerate(cls)];right=[unit(i+50,c) for i,c in enumerate(cls)]
    rows=[m for m in missions(expedition) if m.get('conditions',{}).get('operations',{}).get('negotiation')];assert len(rows)==25
    for m in rows:
        s=make_battle(left,right[:m['size']],sum(map(ord,m['id'])),'campaign',m['difficulty'],control='auto',max_rounds=m['round_limit'],mission_conditions=m['conditions'],scene_condition=scene_condition(m['background']))
        before=[u['hp'] for u in s['units']];simulate(s)
        assert s['winner']=='A' and all(o['complete'] for o in s['operation']['objectives']),m['id']
        assert before==[u['hp'] for u in s['units']] and s['round']<=12
