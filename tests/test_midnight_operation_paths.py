"""Actual Midnight content: profile-scoped operations/network/portable history."""
import copy,json
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Battle,Entry,Job
from ud.content import module_scope,ranks
from ud.module_registry import discover
from ud.rpg import foundation,finalize,local_bio
from ud import agent_network as network,operation_paths as ops,arena
from ud.portable import safe_settings,_export,Export,unpack
from ud.relationships import validate_relation

@pytest.fixture(scope='module')
def content():
    m=discover(force=True)['midnight-society'];assert m['valid'],m['errors'];return m['data']

@pytest.fixture
def world(content,monkeypatch):
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    import ud.enemy_portraits as ep
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    with module_scope('midnight-society'),sessions() as db:
        a=Account(username='midnight-a',password='fake',display='Agent A',module_id='midnight-society',settings={},game_mode='progression',points=11,training=22,recruit_tokens={'standard':10})
        other=Account(username='midnight-b',password='fake',display='Agent B',module_id='midnight-society',settings={},game_mode='progression',points=33,training=44,recruit_tokens={'standard':9});db.add_all([a,other]);db.flush();ids=[]
        for i,cl in enumerate(('intelligence_analyst','diplomat','scientist','negotiator','bodyguard')):
            b=foundation(42+i,'custom',{'rank':6,'archetype':cl});b['level']=ranks()[6]['max_level'];st=finalize(b,local_bio(b));ch=Character(owner=a.id,name=f'Agent {i}',rank=6,level=b['level'],archetype=cl,state=st);db.add(ch);db.flush();ids.append(ch.id)
        b=foundation(55,'custom',{'rank':1,'archetype':'field_agent'});st=finalize(b,local_bio(b));ch=Character(owner=other.id,name='Other recruit',rank=1,level=1,archetype='field_agent',state=st);db.add(ch);db.flush();other_id=ch.id;db.commit()
        yield db,a,other,ids,other_id
    eng.dispose()


def test_catalog_validation(content):
    network.validate(content);ops.validate(content)
    assert len(content['operations']['operations'])==12
    assert {x['mode'] for x in content['operations']['operations']}==set(ops.MODES)
    assert len(content['agent_network']['contacts'])==18 and len(content['agent_network']['departments'])==9
    for mutate in [lambda d:d['operations']['operations'][0].update(reward={'promotion':100000,'training':0}),lambda d:d['operations']['operations'][0]['stages'][0].update(type='real_world_instruction'),lambda d:d['operations']['operations'][0].update(unlock=d['operations']['operations'][0]['id'])]:
        bad=copy.deepcopy(content);mutate(bad)
        with pytest.raises(ValueError):ops.validate(bad)
    bad=copy.deepcopy(content);bad['agent_network']['bank_cap']=10**9
    with pytest.raises(ValueError):network.validate(bad)


def test_network_finite_clock_owner_and_contacts(world,monkeypatch):
    db,a,other,ids,other_id=world;t=[1000000];monkeypatch.setattr(network,'now',lambda:t[0])
    assert network.catalog(db,a)['bank']=={'intel':0,'influence':0,'support':0}
    network.assign('intelligence_desk',network.Assignment(member=ids[0]),db,a)
    with pytest.raises(HTTPException):network.assign('diplomatic_office',network.Assignment(member=ids[0]),db,a)
    with pytest.raises(HTTPException):network.assign('diplomatic_office',network.Assignment(member=other_id),db,a)
    network.assign('diplomatic_office',network.Assignment(member=ids[1]),db,a)
    network.assign('medical_division',network.Assignment(member=ids[4]),db,a)
    t[0]+=3600;view=network.catalog(db,a);assert view['bank']['intel']==2 and view['bank']['influence']==2
    assert network.catalog(db,a)['bank']==view['bank']
    t[0]+=3600*300;view=network.catalog(db,a);assert view['bank']['intel']==view['bank_cap'] and view['bank']['influence']==view['bank_cap']
    network.spend_preparation(db,a,'intel',2);db.commit();assert network.catalog(db,a)['bank']['intel']==view['bank_cap']-2
    assert network.catalog(db,other)['bank']=={'intel':0,'influence':0,'support':0}
    c='isabelle_vale';gate=next(x for x in ops.catalog(db,a)['operations'] if x['id']=='blackwater_accord');assert not gate['unlocked']
    with pytest.raises(HTTPException):network.brief(c,network.Brief(member=other_id,offer='intro'),db,a)
    network.brief(c,network.Brief(member=ids[0],offer='intro'),db,a);assert network.trust(a,c)==1 and network.trust(other,c)==0
    with pytest.raises(HTTPException):network.brief(c,network.Brief(member=ids[0],offer='intro'),db,a)
    t[0]+=network.cfg()['contact_cooldown'];network.brief(c,network.Brief(member=ids[0],offer='intro'),db,a)
    assert network.trust(a,c)==2 and next(x for x in ops.catalog(db,a)['operations'] if x['id']=='blackwater_accord')['unlocked']
    assert network.agent_links(ids[0],db,a)['contacts'][0]['id']==c
    with pytest.raises(HTTPException):network.agent_links(ids[0],db,other)
    before=copy.deepcopy(db.get(Character,ids[0]).state);network.loyalty(ids[0],network.Loyalty(choice='autonomy'),db,a)
    assert db.get(Character,ids[0]).state==before and network.agent_links(ids[0],db,a)['loyalty_decision']['id']=='autonomy'
    assert network.loyalty_bonus(a,[db.get(Character,ids[0])],'intel')==1
    assert network.loyalty_bonus(a,[db.get(Character,ids[0])],'influence')==0
    ops.start('meridian_initial',ops.Start(members=ids),db,a);run=ops.state(a)['records']['meridian_initial']['active']
    ops.choose('meridian_initial',ops.Choice(revision=run['revision'],choice='analyse'),db,a)
    run=ops.state(a)['records']['meridian_initial']['active'];assert run['pools']['intel']==7 # 2 start + 2 base + 2 expertise + 1 voluntary focus
    support_before=network.state(a)['bank']['support'];ops.choose('meridian_initial',ops.Choice(revision=run['revision'],choice='protect',network=2),db,a)
    assert network.state(a)['bank']['support']==support_before-2 and ops.state(a)['records']['meridian_initial']['active']['pools']['support']<=6


def operation(db,a,ids,id,*,use_network=False):
    view=ops.start(id,ops.Start(members=ids,control='auto'),db,a)
    first=True;completed_rows=[]
    for _ in range(10):
        p=ops.state(a)['records'][id];run=p['active']
        if not run:return p,completed_rows
        stage=ops.definitions()[id]['stages'][run['index']]
        if stage['type'] in ops.BATTLE_TYPES:
            body=ops.Phase(revision=run['revision']);s=ops.begin_battle(id,body,db,a);same=ops.begin_battle(id,body,db,a);assert same['id']==s['id']
            assert s['operation_path']['stage']==run['index'] and s['operation']['sides']['A']['intel']<=20
            for _ in range(10):
                if s['status']!='active':break
                s=arena.move(s['id'],arena.Move(auto=True,steps=1000),db,a)
            assert s['status']=='complete',(id,s['status'],s['round'])
            completed_rows.append(s)
        else:
            choice=(stage.get('choices') or ops.FALLBACK)[0];body=ops.Choice(revision=run['revision'],choice=choice['id'],network=1 if use_network and stage['type']=='preparation' else 0)
            ops.choose(id,body,db,a)
            if first:
                with pytest.raises(HTTPException):ops.choose(id,body,db,a)
                first=False
    raise AssertionError('Operation failed finite phase cap')


def test_actual_multi_phase_and_first_clear_no_duplicate(world):
    db,a,other,ids,other_id=world
    with pytest.raises(HTTPException):ops.start('meridian_initial',ops.Start(members=[other_id]),db,a)
    with pytest.raises(HTTPException):ops.start('blackwater_accord',ops.Start(members=ids),db,a)
    with pytest.raises(HTTPException):ops.start('observatory_file',ops.Start(members=ids),db,a)
    p,battles=operation(db,a,ids,'train_dossier')
    assert p['wins']==1 and p['last']['won'] and p['best_stage']==7 and len(battles)==2
    assert p['last']['reward']==ops.definitions()['train_dossier']['reward']
    before=(a.points,a.training,copy.deepcopy(a.recruit_tokens));rels=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='relationship')))
    assert len(rels)==10 and all(validate_relation(x.data)['together']==1 for x in rels)
    assert all(x['rewards']['xp']==0 and x['rewards']['loot']==[] for x in battles)
    p,replay=operation(db,a,ids,'train_dossier');assert p['wins']==2 and p['last']['reward']=={'training':0,'promotion':0}
    assert (a.points,a.training,a.recruit_tokens)==before and all(x.data['together']==1 for x in rels)
    assert ops.catalog(db,other)['operations'][0]['progress']['wins']==0
    assert network.archive(db,a)['operations'][3]['progress']['wins']==2


def test_actual_nonoffensive_negotiation_and_portable(world):
    db,a,other,ids,other_id=world
    p,battles=operation(db,a,ids[:4],'ivory_guest')
    assert p['last']['won'] and len(battles)==1 and battles[0]['operation']['negotiation']
    assert p['last']['history'][2]['success'];network.assign('intelligence_desk',network.Assignment(member=ids[0]),db,a)
    network.brief('isabelle_vale',network.Brief(member=ids[0],offer='intro'),db,a)
    raw=_export(Export(),db,a).body;_,files=unpack(raw);saved=json.loads(files['data.json'])['profile']['settings']
    assert saved[ops.KEY]['records']['ivory_guest']['wins']==1 and saved[network.KEY]['contacts']['isabelle_vale']['trust']==1
    assert ops.merge_record(None,saved[ops.KEY])['records']['ivory_guest']['wins']==1
    assert network.merge_record(saved[network.KEY],saved[network.KEY])==saved[network.KEY]
    # Active portable handles omitted on merge; no copied private state in jobs.
    ops.start('meridian_initial',ops.Start(members=ids),db,a);new=safe_settings(a.settings)
    assert ops.merge_record(None,new[ops.KEY])['records']['meridian_initial']['active'] is None
    job=Job(owner=a.id,payload={'settings':a.settings},result={});entry=Entry(owner=a.id,kind='art_generation_plan',name='mock',data={'settings':a.settings});db.add_all([job,entry]);db.commit()
    assert ops.KEY not in job.payload['settings'] and network.KEY not in entry.data['settings'] and ops.KEY in a.settings


def test_http_entrypoints(content,tmp_path,monkeypatch):
    """Real FastAPI request middleware, cookies, profile headers and JSON routes."""
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud import packs,enemy_portraits as ep
    from ud.db import get_db
    eng=create_engine(f'sqlite:///{tmp_path/"http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    def override():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions);monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows);monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None);monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        reg=client.post('/api/auth/register',json={'username':'midnight-http-routes','password':'test-password-123','module_id':'midnight-society','game_mode':'sandbox'});assert reg.status_code==200,reg.text
        client.headers.update({'X-UD-Profile':reg.json()['id']})
        def req(method,path,body=None):
            x=client.request(method,'/api'+path,json=body);assert x.status_code<400,x.text;return x.json()
        ids=[]
        for i,cl in enumerate(('intelligence_analyst','diplomat','scientist')):
            ids.append(req('POST','/characters',{'seed':142+i,'overrides':{'rank':6,'archetype':cl}})['id'])
        net=req('PUT','/network/departments/intelligence_desk',{'member':ids[0]});assert net['departments'][0]['agent']['id']==ids[0]
        net=req('POST','/network/contacts/isabelle_vale/brief',{'member':ids[0],'offer':'intro'});assert next(x for x in net['contacts'] if x['id']=='isabelle_vale')['trust']==1
        assert client.post('/api/network/contacts/isabelle_vale/brief',json={'member':ids[0],'offer':'intro'}).status_code==409
        data=req('POST','/operation-paths/meridian_initial/start',{'members':ids,'control':'auto'});op=next(x for x in data['operations'] if x['id']=='meridian_initial')
        for _ in range(8):
            run=op['progress']['active']
            if not run:break
            stage=op['stages'][run['index']]
            if stage['type'] in ops.BATTLE_TYPES:
                s=req('POST','/operation-paths/meridian_initial/battle',{'revision':run['revision']})
                s=req('POST','/battles/'+s['id']+'/move',{'auto':True,'steps':1000});assert s['status']=='complete' and s['winner']=='A'
                data=req('GET','/operation-paths')
            else:
                data=req('POST','/operation-paths/meridian_initial/choose',{'revision':run['revision'],'choice':(stage.get('choices') or ops.FALLBACK)[0]['id']})
            op=next(x for x in data['operations'] if x['id']=='meridian_initial')
        assert op['progress']['wins']==1 and op['progress']['active'] is None
        arc=req('GET','/network/archive');assert arc['contacts'][0]['id']=='isabelle_vale' and arc['operations'][0]['progress']['wins']==1
        client.post('/api/auth/logout');assert client.get('/api/network').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()
