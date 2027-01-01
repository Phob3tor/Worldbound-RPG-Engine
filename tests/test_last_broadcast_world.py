"""Last Broadcast authored campaign, compatible props, optional channel progress."""
import copy
from pathlib import Path
import pytest
from ud import module_registry
from ud.content import module_scope

@pytest.fixture(scope='module')
def broadcast():
    root=Path(__file__).resolve().parents[1]/'modules/last_broadcast'
    m=module_registry.manifest_record(root);assert m['valid'],m['errors']
    old=module_registry._catalog;module_registry._catalog={**(old or {}),'last_broadcast':m}
    try:
        with module_scope('last_broadcast',m['data']):yield m['data']
    finally:module_registry._catalog=old

def missions(d):return [m for c in d['campaign'] for m in c['missions']]
def actor(i,cl,rank=1,level=1):
    from ud.rpg import foundation,finalize,local_bio
    b=foundation(i,'custom',{'rank':rank,'archetype':cl});b['level']=level
    return dict(id=str(i),name='Fixture performer '+str(i),state=finalize(b,local_bio(b)))
def test_catalog_and_all_validators(broadcast):
    from ud.world_validation import validate_world
    from ud.module_economy import validate_economy
    from ud.crafting_validation import validate_crafting
    from ud import settlement,regional_campaign,scenario_paths
    ds=broadcast
    assert len(ds['campaign'])==10 and len(missions(ds))==50
    assert len({m['story'] for m in missions(ds)})==50
    assert len({m['id'] for m in missions(ds)})==50
    assert len({m['background'] for m in missions(ds)})==24
    assert len({e['name'] for m in missions(ds) for e in m['encounter']})==160
    assert {e['faction_id'] for m in missions(ds) for e in m['encounter']}==set(ds['species'])
    assert {e['groups']['network'] for m in missions(ds) for e in m['encounter']}==set(ds['factions']['reputation_factions'])
    assert validate_world(ds)==dict(bosses=16,raids=8,authored_enemies=160,expeditions=12)
    assert validate_economy(ds) and validate_crafting(ds)
    settlement.validate(ds);regional_campaign.validate(ds);scenario_paths.validate(ds)
    assert len(ds['equipment'])==96 and len(ds['gear_rules']['slots'])==12
    assert len(ds['settlement']['buildings'])==15
    assert len(ds['regional_campaign']['regions'])==12
    assert len(ds['scenario_paths']['paths'])==7

def test_engine_constructs_every_authored_opponent(broadcast):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for m in missions(broadcast):
        rows=opponents(m)
        for authored,row in zip(m['encounter'],rows):
            st=row['state']
            assert st['archetype']==authored['archetype']
            assert st['faction_id']==authored['faction_id'] and st['subtype']==authored['subtype']
            assert st['groups']['network']==authored['groups']['network']
            seen.add(st['faction_id'])
    assert seen==set(broadcast['species'])
    for b in broadcast['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['faction_id']==b['faction_id'] and b2['state']['faction_id']==b['minion_faction_id']
        assert a['state']['archetype']==b['archetype'] and b2['state']['archetype']==b['minion_archetype']

def test_gear_generated_all_rarities_and_targeted_form_slots(broadcast):
    from ud.gear_rules import roll_gear,compatible_gear
    from ud.rpg import foundation,finalize,local_bio
    g=broadcast['gear_rules'];allowed={}
    for sp,profile in broadcast['species'].items():
        cl=profile['allowed_classes'][0]
        b=foundation(5001+len(allowed),'custom',{'rank':6,'faction_id':sp,'archetype':cl})
        b['level']=80;s=finalize(b,local_bio(b));allowed[sp]=s
        for rarity in range(1,7):
            item=roll_gear(9500+rarity,6,40,'hard',force_rarity=rarity,wearers=[s]);assert item['rarity']==rarity and compatible_gear(item,s)
            item=roll_gear(9440+rarity,6,40,'hard',boss_set='form_'+sp,force_rarity=rarity,wearers=[s])
            assert item['set_id']=='form_'+sp and compatible_gear(item,s)
    static=allowed['static_entity']
    item=roll_gear(2,5,20,force_slot='main_hand',force_rarity=2);assert item['slot']=='main_hand' and not compatible_gear(item,static)

def test_all_authored_noncombat_objectives_low_rank(broadcast):
    from ud.combat import make_battle,simulate
    from ud.world_rules import scene_condition
    cl=['news_anchor','cartoon_inventor','broadcast_technician','talk_show_host','music_performer']
    left=[actor(i+90,c) for i,c in enumerate(cl)];right=[actor(i+150,c) for i,c in enumerate(cl)]
    rows=[m for m in missions(broadcast) if m.get('conditions',{}).get('operations',{}).get('negotiation')]
    assert len(rows)==25
    for m in rows:
        s=make_battle(copy.deepcopy(left),copy.deepcopy(right[:m['size']]),sum(map(ord,m['id'])),'campaign',m['difficulty'],control='auto',max_rounds=m['round_limit'],mission_conditions=m['conditions'],scene_condition=scene_condition(m['background']))
        before=[u['hp'] for u in s['units']];simulate(s)
        assert s['winner']=='A' and all(o['complete'] for o in s['operation']['objectives']),m['id']
        assert before==[u['hp'] for u in s['units']] and s['round']<=12

def test_all_rating_goals_low_rank(broadcast):
    from ud.combat import make_battle,simulate
    from ud.world_rules import scene_condition
    cl=['news_anchor','cartoon_hero','broadcast_technician','sports_champion','music_performer']
    left=[actor(i+190,c) for i,c in enumerate(cl)];right=[actor(i+250,c) for i,c in enumerate(cl)]
    rows=[m for m in missions(broadcast) if any(o['kind']=='rating_at_least' for o in m.get('conditions',{}).get('operations',{}).get('objectives',[]))]
    assert len(rows)==5
    for m in rows:
        s=make_battle(copy.deepcopy(left),copy.deepcopy(right[:m['size']]),sum(map(ord,m['id'])),'campaign',m['difficulty'],control='auto',max_rounds=m['round_limit'],mission_conditions=m['conditions'],scene_condition=scene_condition(m['background']))
        simulate(s)
        assert s['winner']=='A' and all(o['complete'] for o in s['operation']['objectives']),(m['id'],s['operation']['objectives'],s.get('broadcast'))

def test_actual_region_http_and_cast_assignment(broadcast,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud import packs
    from ud.db import Base,get_db,Account
    from ud.main import app
    eng=create_engine(f'sqlite:///{tmp_path/"broadcast-world-http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    def override():
        with session() as db:yield db
    monkeypatch.setattr(packs,'Session',session);app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        r=client.post('/api/auth/register',json={'username':'broadcast-world-http-test','password':'test-password-123','module_id':'last_broadcast','game_mode':'sandbox'});assert r.status_code==200,r.text
        owner=r.json()['id'];client.headers.update({'X-UD-Profile':owner})
        def req(method,path,b=None):
            x=client.request(method,'/api'+path,json=b);assert x.status_code<400,x.text;return x.json()
        member=req('POST','/characters',{'seed':73,'overrides':{'rank':6,'archetype':'news_anchor'}})['id']
        other=req('POST','/characters',{'seed':83,'overrides':{'rank':6,'archetype':'talk_show_host'}})['id']
        req('POST','/settlement/assign',{'building':'production_office','members':[member]})
        req('POST','/settlement/assign',{'building':'news_studio','members':[other]})
        from ud.gear import _change_materials
        with session() as db,module_scope('last_broadcast',broadcast):
            _change_materials(db,db.get(Account,owner),{'film_stock':8,'tape_reels':8});db.commit()
        first=req('POST','/regional-campaign/tasks/channel_one_restore/complete',{});assert first['completed_tasks']==1
        second=req('POST','/regional-campaign/tasks/channel_one_join/complete',{});assert second['completed_tasks']==2
        assert req('POST','/regional-campaign/tasks/channel_one_join/complete',{})['completed_tasks']==2
        next_=next(x for x in req('GET','/regional-campaign')['regions'] if x['id']=='cartoon_dimension')
        assert next_['unlocked']
        assert len(req('GET','/settlement')['buildings'])==15
        req('POST','/auth/logout');assert client.get('/api/regional-campaign').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()

def test_real_campaign_region_reward_and_three_stage_raid(broadcast):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,raids,regional_campaign,tower
    from ud.combat import simulate
    eng=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(eng)
    with sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username='broadcast-direct-world-test',display='World Fixture',password='test',module_id='last_broadcast',game_mode='progression',recruit_tokens={'standard':10})
        db.add(a);db.flush();ids=[]
        for i,cl in enumerate(('news_anchor','cartoon_inventor','action_hero','broadcast_technician','music_performer')):
            st=actor(4400+i,cl,6,150)['state']
            row=Character(owner=a.id,name=f'Test performer {i}',rank=6,level=150,archetype=cl,state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        first=missions(broadcast)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=first['id'],control='auto'))
        before=[x['hp'] for x in s['units']]
        simulate(s);assert s['status']=='complete' and s['winner']=='A'
        assert [x['hp'] for x in s['units']]==before and s['operation']['negotiation']
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit()
        assert first['id'] in arena.campaign(db,a)['completed'] and s['rewards']['first_clear']
        assert first['id'] in regional_campaign.state(a)['missions']
        for floor in range(1,41):
            spec=tower.floor_spec(floor)
            assert all(x['state']['archetype'] in {c['id'] for c in broadcast['classes']} for x in tower.opponents(spec))
        r=raids.available(db,a)[0];s=arena.build(db,a,arena.Start(mode='raid',members=ids,raid_id=r['id'],control='auto'))
        assert s['raid_total']==3
        for stage in range(1,4):
            assert s['raid_stage']==stage;simulate(s)
            assert s['status']=='complete' and s['winner']=='A',(stage,s.get('operation'))
            if stage<3:assert not s.get('rewards');s=arena.wave(s,db,a)
        assert s['boss']['defeated'];row=Battle(owner=a.id,mode='raid',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit()
        assert r['id'] in raids.progress(db,a.id)[1]
        assert s['rewards']['first_clear'] and s['rewards']['loot'][0]['set_id']==r['set_id']
