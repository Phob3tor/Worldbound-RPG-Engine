"""Actual Embers regional economy: bounded community progress and persistence."""
import copy,json
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Job,Battle
from ud.content import module_scope,ranks
from ud.module_registry import discover
from ud.rpg import foundation,finalize,local_bio
from ud import regional_campaign as region,settlement,arena,factions
from ud.portable import safe_settings,_export,Export,unpack
from ud.progression import balances

MODULE='embers_of_resistance'
@pytest.fixture(scope='module')
def content():
    m=discover(force=True)[MODULE];assert m['valid'],m['errors'];return m['data']

@pytest.fixture
def world(content,monkeypatch):
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    import ud.enemy_portraits as ep
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    with module_scope(MODULE),sessions() as db:
        a=Account(username='region-a',password='fake',display='Regional A',module_id=MODULE,settings={},game_mode='progression',points=1000,training=1000,recruit_tokens={'standard':10})
        other=Account(username='region-b',password='fake',display='Regional B',module_id=MODULE,settings={},game_mode='progression',points=0,training=0,recruit_tokens={'standard':9});db.add_all([a,other]);db.flush();ids=[]
        for i,cl in enumerate(('doctor','humanitarian','mechanic','diplomat','teacher','network_coordinator','field_medic')):
            b=foundation(42+i,'custom',{'rank':6,'archetype':cl});b['level']=1;st=finalize(b,local_bio(b));ch=Character(owner=a.id,name=f'Volunteer {i}',rank=6,level=b['level'],archetype=cl,state=st);db.add(ch);db.flush();ids.append(ch.id)
        b=foundation(55,'custom',{'rank':1,'archetype':'teacher'});st=finalize(b,local_bio(b));ch=Character(owner=other.id,name='Other recruit',rank=1,level=1,archetype='teacher',state=st);db.add(ch);db.flush();other_id=ch.id;db.commit()
        yield db,a,other,ids,other_id
    eng.dispose()

def test_catalog(content):
    region.validate(content);settlement.validate(content)
    assert len(content['settlement']['buildings'])==12
    assert len(content['regional_campaign']['regions'])==12
    assert sum(len(x['tasks']) for x in content['regional_campaign']['regions'])==72
    bad=copy.deepcopy(content);bad['regional_campaign']['regions'][0]['tasks'][0]['effect']['pressure']=-100
    with pytest.raises(ValueError):region.validate(bad)
    bad=copy.deepcopy(content);bad['regional_campaign']['regions'][0]['prerequisites']=['river_quarter']
    with pytest.raises(ValueError):region.validate(bad)

def test_noncombat_unlock_and_portability(world,monkeypatch):
    db,a,other,ids,other_id=world
    assert len(region.overview(db,a)['regions'])==12 and not region.state(other)['tasks']
    with pytest.raises(HTTPException):region.complete('river_quarter_medical',db,a)
    with pytest.raises(HTTPException):region.complete('western_meadow_medical',db,a)
    with pytest.raises(HTTPException):settlement.assign(settlement.Assign(building='field_hospital',members=[other_id]),db,a)
    from ud.gear import _change_materials,materials_balance
    _change_materials(db,a,{x['id']:100 for x in __import__('ud.gear_rules',fromlist=['material_definitions']).material_definitions()});db.commit()
    for room in ('archive','coordination_centre'):settlement.upgrade(settlement.Upgrade(building=room),db,a)
    for room,id in zip(('field_hospital','relief_centre','workshop','meeting_room','archive','coordination_centre'),ids):
        settlement.assign(settlement.Assign(building=room,members=[id]),db,a)
    t0=(a.points,a.training);region.complete('western_meadow_medical',db,a);after=(a.points,a.training)
    assert after[0]>t0[0] and after[1]>t0[1]
    region.complete('western_meadow_medical',db,a);assert after==(a.points,a.training)
    for suffix in ('relief','renewal','dialogue','learning','cooperation'):region.complete('western_meadow_'+suffix,db,a)
    s=region.state(a);assert len(s['tasks'])==6 and not s['missions']
    view=region.overview(db,a);r=next(x for x in view['regions'] if x['id']=='western_meadow')
    assert r['metrics']['liberation']>=85 and r['metrics']['pressure']<20 and r['income_ready'] and r['recruit_ready']
    assert next(x for x in view['regions'] if x['id']=='river_quarter')['unlocked']
    assert not region.state(other)['tasks']
    f=next(x for x in factions.catalog(db,a)['factions'] if x['id']==r['network'])
    assert f['regional_awards']==6 and f['wins']==0 and f['reputation']==24
    assert db.get(Character,ids[0]).state['combat']['wins']==0
    assert db.get(Character,ids[0]).state['xp']>0 or db.get(Character,ids[0]).level>1
    bal=materials_balance(db,a.id);region.collect(r['id'],db,a);assert materials_balance(db,a.id)['cloth']==bal['cloth']+2
    with pytest.raises(HTTPException):region.collect(r['id'],db,a)
    b=balances(a);region.recruit(r['id'],db,a);assert sum(balances(a).values())==sum(b.values())+1
    b=balances(a);region.recruit(r['id'],db,a);assert balances(a)==b
    raw=_export(Export(),db,a).body;_,files=unpack(raw);saved=json.loads(files['data.json'])['profile']['settings']
    r=saved[region.KEY];assert region.merge_record(r,r)==r
    job=Job(owner=a.id,payload={'settings':a.settings},result={});db.add(job);db.commit();assert region.KEY not in job.payload['settings']

def test_authoritative_campaign_first_receipt(world):
    db,a,other,ids,_=world
    # Actual canonical mission identity required; synthetic completion forms
    # cannot come from an API. The hook is invoked only by arena settlement.
    m=next(x for x in region.missions().values() if region.region_for_scene(x.get('background') or x.get('scene')))
    s={'mode':'campaign','winner':'A','status':'complete','mission':m['id'],'original_a':[{'id':ids[0]}],'rewards':{}}
    r=region.on_campaign_result(db,a,s,'test-first');assert r and r['after']['liberation']>r['before']['liberation']
    assert region.on_campaign_result(db,a,s,'test-replay') is None
    assert region.on_campaign_result(db,a,{**s,'mission':'untrusted_custom_scene'},'test-invalid') is None
    assert region.on_campaign_result(db,a,{**s,'winner':'B'},'test-fail') is None
    assert not region.state(other)['missions']

def test_legacy_noop():
    with module_scope('the-grand-debate'):
        assert not region.enabled() and not factions.regional_enabled()
        assert 'regional_awards' not in next(iter(factions.blank_progress()['factions'].values()))

def test_http_paths(content,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud import packs
    from ud.db import get_db
    eng=create_engine(f'sqlite:///{tmp_path/"regional-http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    def override():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions)
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        r=client.post('/api/auth/register',json={'username':'regional-http-test','password':'test-password-123','module_id':MODULE,'game_mode':'sandbox'});assert r.status_code==200,r.text
        owner=r.json()['id'];client.headers.update({'X-UD-Profile':owner})
        def req(method,path,b=None):
            x=client.request(method,'/api'+path,json=b);assert x.status_code<400,x.text;return x.json()
        member=req('POST','/characters',{'seed':73,'overrides':{'rank':6,'archetype':'doctor'}})['id']
        req('POST','/settlement/assign',{'building':'field_hospital','members':[member]})
        from ud.gear import _change_materials
        with sessions() as db,module_scope(MODULE):_change_materials(db,db.get(Account,owner),{'medical_fabric':5});db.commit()
        v=req('POST','/regional-campaign/tasks/western_meadow_medical/complete',{});assert v['completed_tasks']==1
        assert req('POST','/regional-campaign/tasks/western_meadow_medical/complete',{})['completed_tasks']==1
        assert req('GET','/regional-campaign')['regions'][0]['metrics']['support']==18
        req('POST','/auth/logout');assert client.get('/api/regional-campaign').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()

def test_real_campaign_settlement_updates_region(world):
    db,a,_,ids,_=world
    # The first authored mission is unlocked. Upgrade the fixture's roster
    # to maximum rank level for a deterministic UI-independent simulation.
    from ud.rpg import learn_abilities
    for id in ids:
        c=db.get(Character,id);st=copy.deepcopy(c.state);st['level']=ranks()[c.rank]['max_level'];learn_abilities(st);c.state=st;c.level=st['level']
    db.commit()
    chapters=arena.campaign(db,a)['chapters'];m=chapters[0]['missions'][0]
    required=m.get('conditions',{}).get('required_classes',[])
    rows={db.get(Character,k).archetype:k for k in ids}
    chosen=[rows[k] for k in required if k in rows]
    if len(chosen)<len(required):pytest.skip('First mission fixture requires other class')
    chosen=(chosen+[x for x in ids if x not in chosen])[:m.get('conditions',{}).get('max_team',5)]
    s=arena.start(arena.Start(members=chosen,mode='campaign',mission=m['id'],control='A'),db,a)
    for _ in range(10):
        if s['status']!='active':break
        s=arena.move(s['id'],arena.Move(auto=True,steps=1000),db,a)
    assert s['status']=='complete' and s['winner']=='A',s.get('mission_conditions')
    assert m['id'] in region.state(a)['missions']
    assert s['rewards']['regional_campaign']['mission']==m['id']
