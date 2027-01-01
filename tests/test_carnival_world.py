"""Carnival of Shadows authored campaign, compatible props, optional channel progress."""
import copy
from pathlib import Path
import pytest
from ud import module_registry
from ud.content import module_scope

@pytest.fixture(scope='module')
def carnival():
    root=Path(__file__).resolve().parents[1]/'modules/carnival_of_shadows'
    m=module_registry.manifest_record(root);assert m['valid'],m['errors']
    old=module_registry._catalog;module_registry._catalog={**(old or {}),'carnival_of_shadows':m}
    try:
        with module_scope('carnival_of_shadows',m['data']):yield m['data']
    finally:module_registry._catalog=old

def missions(d):return [m for c in d['campaign'] for m in c['missions']]
def actor(i,cl,rank=1,level=1):
    from ud.rpg import foundation,finalize,local_bio
    b=foundation(i,'custom',{'rank':rank,'archetype':cl});b['level']=level
    return dict(id=str(i),name='Fixture performer '+str(i),state=finalize(b,local_bio(b)))
def test_catalog_and_all_validators(carnival):
    from ud.world_validation import validate_world
    from ud.module_economy import validate_economy
    from ud.crafting_validation import validate_crafting
    from ud import settlement,regional_campaign,scenario_paths
    ds=carnival
    assert len(ds['campaign'])==10 and len(missions(ds))==50
    assert len({m['story'] for m in missions(ds)})==50
    assert len({m['id'] for m in missions(ds)})==50
    assert len({m['background'] for m in missions(ds)})>=20
    assert len({e['name'] for m in missions(ds) for e in m['encounter']})==166
    assert {e['faction_id'] for m in missions(ds) for e in m['encounter']}==set(ds['species'])
    assert {e['groups']['troupe'] for m in missions(ds) for e in m['encounter']}==set(ds['factions']['reputation_factions'])
    assert validate_world(ds)==dict(bosses=16,raids=8,authored_enemies=166,expeditions=12)
    assert validate_economy(ds) and validate_crafting(ds)
    settlement.validate(ds);regional_campaign.validate(ds);scenario_paths.validate(ds)
    assert len(ds['equipment'])==164 and len(ds['gear_rules']['slots'])==29
    assert len(ds['settlement']['buildings'])==16
    assert len(ds['regional_campaign']['regions'])==12
    assert len(ds['scenario_paths']['paths'])==7

def test_engine_constructs_every_authored_opponent(carnival):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for m in missions(carnival):
        rows=opponents(m)
        for authored,row in zip(m['encounter'],rows):
            st=row['state']
            assert st['archetype']==authored['archetype']
            assert st['faction_id']==authored['faction_id'] and st['subtype']==authored['subtype']
            assert st['groups']['troupe']==authored['groups']['troupe']
            seen.add(st['faction_id'])
    assert seen==set(carnival['species'])
    for b in carnival['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['faction_id']==b['faction_id'] and b2['state']['faction_id']==b['minion_faction_id']
        assert a['state']['archetype']==b['archetype'] and b2['state']['archetype']==b['minion_archetype']

def test_gear_generated_all_rarities_and_targeted_form_slots(carnival):
    from ud.gear_rules import roll_gear,compatible_gear
    from ud.rpg import foundation,finalize,local_bio
    g=carnival['gear_rules'];allowed={}
    for sp,profile in carnival['species'].items():
        cl=profile['allowed_classes'][0]
        b=foundation(5001+len(allowed),'custom',{'rank':6,'faction_id':sp,'archetype':cl})
        b['level']=80;s=finalize(b,local_bio(b));allowed[sp]=s
        for rarity in range(1,7):
            item=roll_gear(9500+rarity,6,40,'hard',force_rarity=rarity,wearers=[s]);assert item['rarity']==rarity and compatible_gear(item,s)
            item=roll_gear(9440+rarity,6,40,'hard',boss_set='form_'+sp,force_rarity=rarity,wearers=[s])
            assert item['set_id']=='form_'+sp and compatible_gear(item,s)
    static=allowed['shadowborn']
    item=roll_gear(2,5,20,force_slot='main_hand',force_rarity=2);assert item['slot']=='main_hand' and not compatible_gear(item,static)
    for sp,slot in [('living_marionettes','puppet_body'),('automata','mechanical_core'),('mirrorborn','reflective_core')]:
        item=roll_gear(411,6,40,force_slot=slot,force_rarity=5,wearers=[allowed[sp]])
        assert item['slot']==slot and compatible_gear(item,allowed[sp]) and not compatible_gear(item,allowed['humans'])

def test_all_authored_noncombat_objectives_low_rank(carnival):
    from ud.combat import make_battle,simulate
    from ud.world_rules import scene_condition
    cl=['ringmaster','illusionist','stage_technician','storyteller','spirit_medium']
    left=[actor(i+90,c) for i,c in enumerate(cl)];right=[actor(i+150,c) for i,c in enumerate(cl)]
    rows=[m for m in missions(carnival) if m.get('conditions',{}).get('operations',{}).get('negotiation')]
    assert len(rows)==26
    for m in rows:
        s=make_battle(copy.deepcopy(left),copy.deepcopy(right[:m['size']]),sum(map(ord,m['id'])),'campaign',m['difficulty'],control='auto',max_rounds=m['round_limit'],mission_conditions=m['conditions'],scene_condition=scene_condition(m['background']))
        before=[u['hp'] for u in s['units']];simulate(s)
        assert s['winner']=='A' and all(o['complete'] for o in s['operation']['objectives']),m['id']
        assert before==[u['hp'] for u in s['units']] and s['round']<=12

def test_all_rating_goals_low_rank(carnival):
    from ud.combat import make_battle,simulate
    from ud.world_rules import scene_condition
    cl=['ringmaster','jester','stage_technician','acrobat','spirit_medium']
    left=[actor(i+190,c) for i,c in enumerate(cl)];right=[actor(i+250,c) for i,c in enumerate(cl)]
    rows=[m for m in missions(carnival) if any(o['kind']=='rating_at_least' for o in m.get('conditions',{}).get('operations',{}).get('objectives',[]))]
    assert len(rows)==5
    for m in rows:
        s=make_battle(copy.deepcopy(left),copy.deepcopy(right[:m['size']]),sum(map(ord,m['id'])),'campaign',m['difficulty'],control='auto',max_rounds=m['round_limit'],mission_conditions=m['conditions'],scene_condition=scene_condition(m['background']))
        simulate(s)
        assert s['winner']=='A' and all(o['complete'] for o in s['operation']['objectives']),(m['id'],s['operation']['objectives'],s.get('carnival'))

def test_actual_region_http_and_cast_assignment(carnival,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud import packs
    from ud.db import Base,get_db,Account
    from ud.main import app
    eng=create_engine(f'sqlite:///{tmp_path/"carnival-world-http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);session=sessionmaker(eng,expire_on_commit=False)
    def override():
        with session() as db:yield db
    monkeypatch.setattr(packs,'Session',session);app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        r=client.post('/api/auth/register',json={'username':'carnival-world-http-test','password':'test-password-123','module_id':'carnival_of_shadows','game_mode':'sandbox'});assert r.status_code==200,r.text
        owner=r.json()['id'];client.headers.update({'X-UD-Profile':owner})
        def req(method,path,b=None):
            x=client.request(method,'/api'+path,json=b);assert x.status_code<400,x.text;return x.json()
        member=req('POST','/characters',{'seed':73,'overrides':{'rank':6,'archetype':'ringmaster'}})['id']
        other=req('POST','/characters',{'seed':83,'overrides':{'rank':6,'archetype':'storyteller'}})['id']
        req('POST','/settlement/assign',{'building':'administration_office','members':[member]})
        req('POST','/settlement/assign',{'building':'grand_circus_tent','members':[other]})
        from ud.gear import _change_materials
        with session() as db,module_scope('carnival_of_shadows',carnival):
            _change_materials(db,db.get(Account,owner),{'velvet':8,'silk':8});db.commit()
        first=req('POST','/regional-campaign/tasks/paris_restore/complete',{});assert first['completed_tasks']==1
        second=req('POST','/regional-campaign/tasks/paris_join/complete',{});assert second['completed_tasks']==2
        assert req('POST','/regional-campaign/tasks/paris_join/complete',{})['completed_tasks']==2
        next_=next(x for x in req('GET','/regional-campaign')['regions'] if x['id']=='london')
        assert next_['unlocked']
        assert len(req('GET','/settlement')['buildings'])==16
        req('POST','/auth/logout');assert client.get('/api/regional-campaign').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()

def test_real_campaign_region_reward_and_three_stage_raid(carnival):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena,raids,regional_campaign,tower
    from ud.combat import simulate
    eng=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(eng)
    with sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username='carnival-direct-world-test',display='World Fixture',password='test',module_id='carnival_of_shadows',game_mode='progression',recruit_tokens={'standard':10})
        db.add(a);db.flush();ids=[]
        for i,cl in enumerate(('ringmaster','illusionist','strongman','stage_technician','spirit_medium')):
            st=actor(4400+i,cl,6,150)['state']
            row=Character(owner=a.id,name=f'Test performer {i}',rank=6,level=150,archetype=cl,state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        first=missions(carnival)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=first['id'],control='auto'))
        before=[x['hp'] for x in s['units']]
        simulate(s);assert s['status']=='complete' and s['winner']=='A'
        assert [x['hp'] for x in s['units']]==before and s['operation']['negotiation']
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit()
        assert first['id'] in arena.campaign(db,a)['completed'] and s['rewards']['first_clear']
        assert first['id'] in regional_campaign.state(a)['missions']
        for floor in range(1,41):
            spec=tower.floor_spec(floor)
            assert all(x['state']['archetype'] in {c['id'] for c in carnival['classes']} for x in tower.opponents(spec))
        r=raids.available(db,a)[0];s=arena.build(db,a,arena.Start(mode='raid',members=ids,raid_id=r['id'],control='auto'))
        assert s['raid_total']==3
        for stage in range(1,4):
            assert s['raid_stage']==stage;simulate(s)
            assert s['status']=='complete' and s['winner']=='A',(stage,s.get('operation'))
            if stage<3:assert not s.get('rewards');s=arena.wave(s,db,a)
        assert s['boss']['defeated'];row=Battle(owner=a.id,mode='raid',state=s,status='active');db.add(row);db.flush();arena.settle(db,a,row,s);db.commit()
        assert r['id'] in raids.progress(db,a.id)[1]
        assert s['rewards']['first_clear'] and s['rewards']['loot'][0]['set_id']==r['set_id']

def test_special_and_ordinary_mask_mutual_exclusion(carnival):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Entry
    from ud import gear,inventory,equipment_presets as presets,discovery_museum as museum
    from ud.gear_rules import roll_gear
    from ud.rpg import foundation,finalize,local_bio
    from fastapi import HTTPException
    eng=create_engine('sqlite+pysqlite:///:memory:');Base.metadata.create_all(eng)
    with sessionmaker(eng,expire_on_commit=False)() as db:
        a=Account(username='carnival-mask-fixture',display='Mask Test',password='test',module_id='carnival_of_shadows',game_mode='sandbox',training=1000)
        db.add(a);db.flush();st=foundation(5581,'custom',{'rank':6,'archetype':'ringmaster','faction_id':'humans'});st['level']=50;st=finalize(st,local_bio(st))
        c=Character(owner=a.id,name='Test ringmaster',rank=6,level=50,archetype='ringmaster',state=st);db.add(c);db.flush()
        normal=[]
        for i in range(2):
            d=roll_gear(772+i,4,10,force_base='mask:wooden_stage_visage',force_rarity=2,wearers=[st])
            row=Entry(owner=a.id,kind='gear',name=d['name'],data=d);db.add(row);db.flush();row.data={**row.data,'id':row.id};normal.append(row)
        db.commit()
        gear.equip(gear.GearEquip(character=c.id,item=normal[0].id,slot='mask'),db,a)
        preset=presets.create(presets.PresetCreate(character=c.id,name='Ordinary veil'),db,a)
        config=carnival['carnival_curiosities']['masks']
        category=next(k for k,v in config.items() if 'humans' in v['species'])
        special=museum.discover(db,a,origin='test-mask-slot',region='paris',participants=[c.id],quality=3,category=category,seed=431)
        # Fixture reaches the required fully-researched state; binding is the actual endpoint function.
        special.data={**special.data,'research':100,'documented':True};db.commit()
        with pytest.raises(HTTPException) as exc:museum.action(special.id,museum.Action(action='bind',revision=0,member=c.id),db,a)
        assert exc.value.status_code==409
        gear.unequip(gear.GearEquip(character=c.id,item=normal[0].id),db,a)
        museum.action(special.id,museum.Action(action='bind',revision=0,member=c.id),db,a)
        with pytest.raises(HTTPException) as exc:gear.equip(gear.GearEquip(character=c.id,item=normal[0].id,slot='mask'),db,a)
        assert exc.value.status_code==409
        legacy=next(x for x in carnival['equipment'] if x['slot']=='mask' and not x.get('requirements'))
        inventory.buy(inventory.Purchase(item=legacy['id']),db,a)
        with pytest.raises(HTTPException) as exc:inventory.equip(inventory.Equip(character=c.id,item=legacy['id'],slot='mask'),db,a)
        assert exc.value.status_code==409
        pv=presets.preview(preset['id'],db,a);assert not pv['can_apply'] and any(x['slot']=='mask' for x in pv['blockers'])
        cmp=gear.compare(gear.GearCompare(ids=[x.id for x in normal],character=c.id,slot='mask'),db,a)
        assert all(not x['can_equip'] and x['reason']=='Mask slot already occupied' for x in cmp['items'])
        plan=gear.auto_equip(gear.AutoEquip(character=c.id),db,a);assert all(x['slot']!='mask' for x in plan['changes'])
        museum.action(special.id,museum.Action(action='unbind',revision=1,member=c.id),db,a)
        assert presets.preview(preset['id'],db,a)['can_apply']
        gear.equip(gear.GearEquip(character=c.id,item=normal[0].id,slot='mask'),db,a)
        assert c.state['equipment']['mask']['id']==normal[0].id

def test_signature_boss_summons_and_phase_caps(carnival):
    from ud import bosses
    from ud.combat import make_battle,damage_raw,heal_raw,log
    from ud.combat_summons import advance_round
    for boss_id,summon_id,phase in [('boss_mirror_maestro','carnival_reflection',2),('boss_mistress_strings','carnival_marionette',1)]:
        b=next(x for x in carnival['bosses'] if x['id']==boss_id)
        left=[actor(2401,'strongman',6,80)];tier={'id':'street','label':'Test','size':2,'rank':b['rank'],'level':b['level']}
        right=bosses.opponents(b,tier,984)
        s=make_battle(left,right,812,'boss','normal',boss_setup=(b,tier),scene_condition={'scene':b['background']})
        target=next(u for u in s['units'] if u['id']=='B0');source=next(u for u in s['units'] if u['id']=='A0')
        if phase==2:damage_raw(s,source,target,10*target['max_hp'],'physical')
        assert s['boss']['phase']==phase and s['boss']['mechanic']=='summon'
        s['boss']['countdown']=1;bosses.boss_turn(s,target,damage_raw,heal_raw)
        summons=[u for u in s['units'] if u.get('summon') and u['side']=='B' and u['hp']>0]
        assert len(summons)==1 and summons[0]['summon_id']==summon_id
        for _ in range(4):s['round']+=1;advance_round(s,log)
        assert not any(u.get('summon') and u['side']=='B' and u['hp']>0 for u in s['units'])
        # Exact threshold floor prevents one blow from skipping the remaining phases.
        before=s['boss']['phase'];damage_raw(s,source,target,10*target['max_hp'],'physical')
        assert s['boss']['phase']==before+1
