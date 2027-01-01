"""Actual Celestial module: work orders, process routes, handbook and profile safety."""
import copy,json
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Job
from ud.content import module_scope,ranks
from ud.module_registry import discover
from ud.rpg import foundation,finalize,local_bio
from ud import department_bureau as bureau,settlement,operation_paths as ops,arena
from ud.portable import safe_settings,_export,Export,unpack
from ud.relationships import validate_relation

@pytest.fixture(scope='module')
def content():
    m=discover(force=True)['celestial-bureaucracy'];assert m['valid'],m['errors'];return m['data']

@pytest.fixture
def world(content,monkeypatch):
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    import ud.enemy_portraits as ep
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    with module_scope('celestial-bureaucracy'),sessions() as db:
        a=Account(username='bureau-test-a',password='fake',display='Employee A',module_id='celestial-bureaucracy',settings={},game_mode='progression',points=1000,training=1000,recruit_tokens={'standard':10})
        other=Account(username='bureau-test-b',password='fake',display='Employee B',module_id='celestial-bureaucracy',settings={},game_mode='progression',points=0,training=0,recruit_tokens={'standard':9});db.add_all([a,other]);db.flush();ids=[]
        for i,cl in enumerate(('forms_specialist','stamp_master','reaper','auditor','clerk')):
            b=foundation(42+i,'custom',{'rank':6,'archetype':cl});b['level']=ranks()[6]['max_level'];st=finalize(b,local_bio(b));ch=Character(owner=a.id,name=f'Employee {i}',rank=6,level=b['level'],archetype=cl,state=st);db.add(ch);db.flush();ids.append(ch.id)
        b=foundation(55,'custom',{'rank':1,'archetype':'clerk'});st=finalize(b,local_bio(b));ch=Character(owner=other.id,name='Other recruit',rank=1,level=1,archetype='clerk',state=st);db.add(ch);db.flush();other_id=ch.id;db.commit()
        yield db,a,other,ids,other_id
    eng.dispose()

def test_catalog(content):
    bureau.validate(content);settlement.validate(content);ops.validate(content)
    assert len(content['settlement']['buildings'])==12
    assert len(content['department_bureau']['work_orders'])==36
    assert len(content['operations']['modes'])==6
    bad=copy.deepcopy(content);bad['department_bureau']['work_orders'][0]['workers']=4
    with pytest.raises(ValueError):bureau.validate(bad)
    bad=copy.deepcopy(content);bad['operations']['operations'][0]['process_initial']={'workload':1000,'karma':0,'approval':2}
    with pytest.raises(ValueError):ops.validate(bad)

def test_work_order_portability_and_relationships(world):
    db,a,other,ids,other_id=world
    assert len(bureau.overview(db,a)['orders'])==36
    with pytest.raises(HTTPException):bureau.complete('reception_intro',db,a)
    with pytest.raises(HTTPException):settlement.assign(settlement.Assign(building='reception',members=[other_id]),db,a)
    settlement.assign(settlement.Assign(building='reception',members=[ids[0]]),db,a)
    assert ids[0] in ops.catalog(db,a)['unavailable_members']
    before=(a.points,a.training);bureau.complete('reception_intro',db,a);after=(a.points,a.training)
    assert after==(before[0]+1,before[1]+3)
    bureau.complete('reception_intro',db,a);assert after==(a.points,a.training)
    assert not bureau.state(other)['completed']
    from ud.gear import _change_materials
    _change_materials(db,a,{'parchment_sheets':100,'celestial_ink':100});db.commit()
    settlement.upgrade(settlement.Upgrade(building='reception'),db,a)
    settlement.upgrade(settlement.Upgrade(building='reception'),db,a)
    settlement.assign(settlement.Assign(building='reception',members=ids[:2]),db,a)
    bureau.complete('reception_advanced',db,a)
    rels=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='relationship')))
    assert len(rels)==1 and validate_relation(rels[0].data)['together']==1
    assert bureau.overview(db,a)['departments'][0]['reputation']==7
    h=bureau.handbook(db,a);assert len(h['sections']['forms'])>=10 and len(h['sections']['classes'])==30 and h['work_orders']==2
    raw=_export(Export(),db,a).body;_,files=unpack(raw);saved=json.loads(files['data.json'])['profile']['settings']
    assert len(saved[bureau.KEY]['completed'])==2 and bureau.merge_record(saved[bureau.KEY],saved[bureau.KEY])==saved[bureau.KEY]
    job=Job(owner=a.id,payload={'settings':a.settings},result={});db.add(job);db.commit();assert bureau.KEY not in job.payload['settings']

def test_route_actual_battle(world):
    db,a,other,ids,other_id=world
    with pytest.raises(HTTPException):ops.start('duel_first_stamp',ops.Start(members=ids),db,a)
    with pytest.raises(HTTPException):ops.start('war_boardroom',ops.Start(members=[other_id]),db,a)
    id='war_boardroom';ops.start(id,ops.Start(members=ids,control='auto'),db,a)
    battles=[]
    for _ in range(8):
        p=ops.state(a)['records'][id];run=p['active']
        if not run:break
        stage=ops.definitions()[id]['stages'][run['index']]
        if stage['type'] in ops.BATTLE_TYPES:
            body=ops.Phase(revision=run['revision']);s=ops.begin_battle(id,body,db,a);assert ops.begin_battle(id,body,db,a)['id']==s['id']
            assert 'processes' in s
            for _ in range(10):
                if s['status']!='active':break
                s=arena.move(s['id'],arena.Move(auto=True,steps=1000),db,a)
            assert s['status']=='complete' and s['winner']=='A'
            battles.append(s)
        else:
            ops.choose(id,ops.Choice(revision=run['revision'],choice='approve'),db,a)
    p=ops.state(a)['records'][id]
    assert p['wins']==1 and p['last']['won'] and len(battles)==2
    assert p['last']['reward']==ops.definitions()[id]['reward']
    assert 'process' in p['last']['history'][1]['pools']
    assert bureau.handbook(db,a)['completed_challenges']==1
    assert not ops.state(other)['records']
    assert ops.merge_record(None,safe_settings(a.settings)[ops.KEY])['records'][id]['wins']==1

def test_legacy_noop():
    with module_scope('midnight-society'):
        assert not bureau.enabled()
        assert ops.mode_defs()[0]['id']=='classified'
        assert 'process' not in ops.start_pools()

def test_http_paths(content,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud import packs,enemy_portraits as ep
    from ud.db import get_db
    eng=create_engine(f'sqlite:///{tmp_path/"bureau-http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    def override():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions)
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows);monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None);monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        r=client.post('/api/auth/register',json={'username':'bureau-http-routes','password':'test-password-123','module_id':'celestial-bureaucracy','game_mode':'sandbox'});assert r.status_code==200,r.text
        client.headers.update({'X-UD-Profile':r.json()['id']})
        def req(method,path,b=None):
            x=client.request(method,'/api'+path,json=b);assert x.status_code<400,x.text;return x.json()
        member=req('POST','/characters',{'seed':73,'overrides':{'rank':6,'archetype':'clerk'}})['id']
        req('POST','/settlement/assign',{'building':'reception','members':[member]})
        assert req('POST','/department-bureau/orders/reception_intro/complete',{})['orders'][0]['complete']
        assert req('GET','/department-bureau/handbook')['work_orders']==1
        req('POST','/settlement/assign',{'building':'reception','members':[]})
        v=req('POST','/operation-paths/duel_first_stamp/start',{'members':[member],'control':'A'});run=v['operations'][0]['progress']['active']
        v=req('POST','/operation-paths/duel_first_stamp/choose',{'revision':run['revision'],'choice':'approve'});run=v['operations'][0]['progress']['active']
        battle=req('POST','/operation-paths/duel_first_stamp/battle',{'revision':run['revision']})
        assert battle['operation']['negotiation'] and battle['processes'] and len([u for u in battle['units'] if u['side']=='A'])==1
        for _ in range(10):
            if battle['status']!='active':break
            battle=req('POST','/battles/'+battle['id']+'/move',{'auto':True,'steps':1000})
        assert battle['status']=='complete' and battle['winner']=='A', battle['operation']
        v=req('GET','/operation-paths')
        run=v['operations'][0]['progress']['active']
        if run:req('POST','/operation-paths/duel_first_stamp/choose',{'revision':run['revision'],'choice':'approve'})
        req('POST','/auth/logout')
        assert client.get('/api/department-bureau').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()

def test_abandon_cancels_pending_forms(world):
    from ud.db import Battle
    from ud import processes
    db,a,_,ids,_=world;id='duel_first_stamp'
    ops.start(id,ops.Start(members=[ids[0]],control='A'),db,a)
    run=ops.state(a)['records'][id]['active']
    ops.choose(id,ops.Choice(revision=run['revision'],choice='approve'),db,a)
    run=ops.state(a)['records'][id]['active']
    battle=ops.begin_battle(id,ops.Phase(revision=run['revision']),db,a)
    s=arena.move(battle['id'],arena.Move(ability='negotiation_process_file'),db,a)
    row=db.get(Battle,battle['id']);assert processes.pending(row.state), row.state['processes']
    ops.abandon(id,db,a);db.refresh(row)
    assert row.status=='abandoned' and not processes.pending(row.state)
    assert ops.state(a)['records'][id]['last']['won'] is False
