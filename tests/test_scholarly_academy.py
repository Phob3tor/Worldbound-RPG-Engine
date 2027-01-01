"""Actual Grand Debate academy, scholarly sources, bounded nonviolent routes."""
import copy,json
import pytest
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from ud.db import Base,Account,Character,Entry,Job,Battle
from ud.content import module_scope,ranks
from ud.module_registry import discover
from ud.rpg import foundation,finalize,local_bio
from ud import scholarly_academy as academy,settlement,operation_paths as ops,arena
from ud.portable import safe_settings,_export,Export,unpack
from ud.relationships import validate_relation

@pytest.fixture(scope='module')
def content():
    m=discover(force=True)['the-grand-debate'];assert m['valid'],m['errors'];return m['data']

@pytest.fixture
def world(content,monkeypatch):
    eng=create_engine('sqlite://');Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    import ud.enemy_portraits as ep
    monkeypatch.setattr(arena,'_enemy_portraits',lambda db,a,rows,fixed_key=None:rows)
    monkeypatch.setattr(arena,'scene_media',lambda *a,**kw:None)
    monkeypatch.setattr(ep,'apply_snapshot_portraits',lambda db,a,s:s)
    with module_scope('the-grand-debate'),sessions() as db:
        a=Account(username='scholars-a',password='fake',display='Academy A',module_id='the-grand-debate',settings={},game_mode='progression',points=1000,training=1000,recruit_tokens={'standard':10})
        other=Account(username='scholars-b',password='fake',display='Academy B',module_id='the-grand-debate',settings={},game_mode='progression',points=0,training=0,recruit_tokens={'standard':9});db.add_all([a,other]);db.flush();ids=[]
        for i,cl in enumerate(('logician','mentor','rhetorician','mediator','scholar')):
            b=foundation(42+i,'custom',{'rank':6,'archetype':cl});b['level']=ranks()[6]['max_level']- (i*5);st=finalize(b,local_bio(b));ch=Character(owner=a.id,name=f'Scholar {i}',rank=6,level=b['level'],archetype=cl,state=st);db.add(ch);db.flush();ids.append(ch.id)
        b=foundation(55,'custom',{'rank':1,'archetype':'teacher'});st=finalize(b,local_bio(b));ch=Character(owner=other.id,name='Other recruit',rank=1,level=1,archetype='teacher',state=st);db.add(ch);db.flush();other_id=ch.id;db.commit()
        yield db,a,other,ids,other_id
    eng.dispose()

def test_catalog(content):
    academy.validate(content);settlement.validate(content);ops.validate(content)
    assert len(content['settlement']['buildings'])==10
    assert len(content['scholarly_academy']['works'])==20
    assert len(content['operations']['modes'])==7
    assert len(content['wisdom_reference']['entries'])>=60
    assert len([x for x in content['wisdom_reference']['entries'] if x['category']=='schools'])==12
    bad=copy.deepcopy(content);bad['wisdom_reference']['sources'][0]['url']='https://example.com/fake'
    with pytest.raises(ValueError):academy.validate(bad)

def test_mentoring_publication_portability(world):
    db,a,other,ids,other_id=world
    with pytest.raises(HTTPException):academy.mentor(ids[0],academy.Mentorship(mentor=ids[1]),db,a)
    with pytest.raises(HTTPException):academy.mentor(ids[2],academy.Mentorship(mentor=other_id),db,a)
    academy.mentor(ids[2],academy.Mentorship(mentor=ids[0]),db,a);academy.mentor(ids[3],academy.Mentorship(mentor=ids[0]),db,a)
    with pytest.raises(HTTPException):academy.mentor(ids[4],academy.Mentorship(mentor=ids[0]),db,a)
    assert academy.public_view(db,a,ids[2])['mentors'][0]['id']==ids[0] and not academy.state(other)['mentorships']
    from ud.gear import _change_materials,materials_balance
    _change_materials(db,a,{'papyrus_sheets':100,'writing_ink':100});db.commit()
    work='treatise_good_life'
    with pytest.raises(HTTPException):academy.begin(work,academy.Manuscript(authors=[other_id]),db,a)
    academy.begin(work,academy.Manuscript(authors=ids[:2]),db,a)
    with pytest.raises(HTTPException):academy.develop(work,academy.Develop(revision=0),db,a)
    settlement.upgrade(settlement.Upgrade(building='library'),db,a)
    settlement.upgrade(settlement.Upgrade(building='library'),db,a)
    settlement.assign(settlement.Assign(building='library',members=ids[:2]),db,a)
    for i in range(4):
        r=academy.state(a)['works'][work]
        if r['progress']==100:break
        academy.develop(work,academy.Develop(revision=r['revisions']),db,a)
        if i==0:
            with pytest.raises(HTTPException):academy.develop(work,academy.Develop(revision=0),db,a)
    r=academy.state(a)['works'][work];assert r['progress']==100 and r['published_day']>=1
    bal=materials_balance(db,a.id);academy.develop(work,academy.Develop(revision=4),db,a);assert materials_balance(db,a.id)==bal
    rels=list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind=='relationship')));assert any(validate_relation(x.data)['context']=='co_authors' and x.data['together']==1 for x in rels)
    from ud.roster import display
    snapshot=display(db.get(Character,ids[0]));assert snapshot['academy_effects']['mods'] and sum(snapshot['academy_effects']['mods'].values())<=academy.cfg()['publish_cap']
    from ud.roster import roster
    for row in roster(db=db,a=a,page=1,limit=20)['characters']:
        assert row['academy_effects']==display(db.get(Character,row['id']),False)['academy_effects']
    assert academy.public_view(db,a,ids[0])['publications'][0]['id']==work
    w=academy.compendium(db,a);assert w['progress']['publications']==1 and w['reference']['entries'][0]['type']=='reference'
    raw=_export(Export(),db,a).body;_,files=unpack(raw);saved=json.loads(files['data.json'])['profile']['settings']
    r=saved[academy.KEY];assert academy.merge_record(r,r)==r
    job=Job(owner=a.id,payload={'settings':a.settings},result={});db.add(job);db.commit();assert academy.KEY not in job.payload['settings']

def test_actual_debate_route(world):
    db,a,other,ids,other_id=world
    id='public_freedom';ops.start(id,ops.Start(members=ids,control='auto'),db,a)
    r=ops.state(a)['records'][id]['active'];ops.choose(id,ops.Choice(revision=r['revision'],choice='present'),db,a)
    r=ops.state(a)['records'][id]['active'];s=ops.begin_battle(id,ops.Phase(revision=r['revision']),db,a)
    assert s['debate']['format']=='public' and s['debate']['topic']['id']=='freedom'
    for _ in range(10):
        if s['status']!='active':break
        s=arena.move(s['id'],arena.Move(auto=True,steps=1000),db,a)
    assert s['status']=='complete' and s['winner']=='A',s['debate']
    r=ops.state(a)['records'][id]['active'];ops.choose(id,ops.Choice(revision=r['revision'],choice='study'),db,a)
    assert ops.state(a)['records'][id]['wins']==1
    assert academy.compendium(db,a)['progress']['topics']==1
    assert ops.state(other)['records']=={}

def test_legacy_noop():
    with module_scope('celestial-bureaucracy'):
        assert not academy.enabled() and not ops.debate_enabled()

def test_http_paths(content,tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from ud.main import app
    from ud import packs
    from ud.db import get_db
    eng=create_engine(f'sqlite:///{tmp_path/"academy-http.sqlite"}',connect_args={'check_same_thread':False});Base.metadata.create_all(eng);sessions=sessionmaker(eng,expire_on_commit=False)
    def override():
        with sessions() as db:yield db
    monkeypatch.setattr(packs,'Session',sessions)
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        r=client.post('/api/auth/register',json={'username':'academy-http-test','password':'test-password-123','module_id':'the-grand-debate','game_mode':'sandbox'});assert r.status_code==200,r.text
        client.headers.update({'X-UD-Profile':r.json()['id']})
        def req(method,path,b=None):
            x=client.request(method,'/api'+path,json=b);assert x.status_code<400,x.text;return x.json()
        member=req('POST','/characters',{'seed':73,'overrides':{'rank':6,'archetype':'scholar'}})['id']
        req('POST','/settlement/assign',{'building':'library','members':[member]})
        assert req('POST','/academy/works/treatise_good_life/begin',{'authors':[member]})['works'][0]['record']['progress']==0
        assert req('GET','/academy/character/'+member)['assigned_room']=='library'
        assert len(req('GET','/academy/wisdom')['reference']['entries'])>=60
        req('POST','/auth/logout')
        assert client.get('/api/academy').status_code==401
    finally:
        app.dependency_overrides.pop(get_db,None);eng.dispose()

def test_cooperative_symposium_and_actual_mentor(world):
    db,a,_,ids,_=world
    academy.mentor(ids[2],academy.Mentorship(mentor=ids[0]),db,a)
    id='symposium_common_ground';ops.start(id,ops.Start(members=[ids[0],ids[2],ids[3]],control='auto'),db,a)
    r=ops.state(a)['records'][id]['active'];ops.choose(id,ops.Choice(revision=r['revision'],choice='listen'),db,a)
    r=ops.state(a)['records'][id]['active'];s=ops.begin_battle(id,ops.Phase(revision=r['revision']),db,a)
    assert s['debate']['cooperative'] and s['debate']['format']=='symposium'
    # Snapshot explicitly identifies the owned active mentor on team.
    assert any(u.get('debate_mentor')==ids[0] for u in s['units'] if u['side']=='A')
    for _ in range(10):
        if s['status']!='active':break
        s=arena.move(s['id'],arena.Move(auto=True,steps=1000),db,a)
    assert s['status']=='complete' and s['winner']=='A',s['debate']
    assert all(v>0 for v in s['debate']['contributions'].values())
    assert s['debate']['resolution']
    run=ops.state(a)['records'][id]['active'];ops.choose(id,ops.Choice(revision=run['revision'],choice='study'),db,a)
    assert ops.state(a)['records'][id]['wins']==1
