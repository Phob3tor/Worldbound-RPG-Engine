"""Optional Awakening gates, actual talent combat effects and factual chronicle."""
import asyncio, copy, collections
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from ud.content import module_scope,read
from ud.module_registry import discover
from ud.rpg import foundation,finalize,local_bio,stats
from ud import awakening,chronicle,talents

def recruit(cls='pyrokinetic',rank=6,level=110,seed=8):
    b=foundation(seed,'custom',{'rank':rank,'archetype':cls})
    b['level']=level
    return finalize(b,local_bio(b))

def test_all_awakenings_actual_talent_paths_and_caps():
    assert all(v['valid'] for v in discover().values())
    with module_scope('ascendant'):
        raw=awakening.cfg(); counts=collections.Counter(p['class_id'] for p in raw['paths'])
        assert len(counts)==24 and sum(counts.values())==52 and counts['telepath']==counts['speedster']==4
        for cls in counts:
            b=recruit(cls);baseline=stats(b);traits=copy.deepcopy(b['traits']);potential=copy.deepcopy(b['attribute_potential'])
            v=awakening.view(b);assert len(v['paths'])==counts[cls] and v['currency']=='talent_points'
            chosen=v['paths'][0];other=v['paths'][1]
            for node in chosen['nodes']:assert talents.spend(b,node['id'])==1
            v=awakening.view(b)
            assert v['selected_path']==chosen['id'] and v['stage']['id']==raw['stages'][-1]['id'] and v['remaining']==v['points']-4
            with pytest.raises(ValueError):talents.spend(b,other['nodes'][0]['id'])
            assert b['traits']==traits and b['attribute_potential']==potential
            talents.validate_state(b)
            after=stats(b)
            for k in ('hp','attack','defense','initiative'):
                assert .99*baseline[k]<=after[k]<=1.2*baseline[k]
            assert talents.bonuses(b)
        for cls in ('speedster','telepath','pyrokinetic'):
            b=recruit(cls,rank=1,level=1);v=awakening.view(b)
            assert v['stage']['id']==raw['stages'][0]['id'] and not v['paths'][0]['nodes'][0]['can_allocate']
            with pytest.raises(ValueError):talents.spend(b,v['paths'][0]['nodes'][0]['id'])

def test_talent_combat_unlock_and_bound():
    from ud.combat import make_unit,make_battle,simulate
    with module_scope('ascendant'):
        defs={a['id']:a for a in read('abilities')}
        for index,cls in enumerate(('pyrokinetic','speedster','telepath','shieldbearer')):
            b=recruit(cls,seed=index+42);enemy=recruit('titan',seed=index+7)
            initial=copy.deepcopy(b)
            selected=awakening.view(b)['paths'][0]
            for n in selected['nodes']:talents.spend(b,n['id'])
            unit=make_unit({'name':'Awakened','state':b},'A',0,'mid',defs)
            for k,v in talents.bonuses(b).items():
                if k.startswith('unlock_ability:'):
                    id=k.split(':',1)[1]
                    if defs[id]['category']!='passive':assert id in unit['abilities']
            for state in (initial,b):
                battle=make_battle([{'name':'A','state':state}],[{'name':'B','state':enemy}],index+27)
                simulate(battle)
                assert battle['winner'] in ('A','B','draw')

def test_chronicle_dedup_validation_and_legacy_noop():
    with module_scope('ascendant'):
        b=recruit();old=copy.deepcopy(b)
        event=chronicle.record(b,'awakening',key='test',details={'path':'Flame','not_valid':[]})
        assert event['details']=={'path':'Flame'} and chronicle.record(b,'awakening',key='test')==event
        chronicle.validate_state(b)
        invalid=copy.deepcopy(b);invalid['history'][-1]['lore']={'text':'x'*1300}
        with pytest.raises(ValueError):chronicle.validate_state(invalid)
        b['combat']['wins']=1
        chronicle.record_settled_battle(b,{'mode':'training'},'1',True)
        assert not any(e.get('event')=='first_victory' for e in b['history'])
        chronicle.record_settled_battle(b,{'mode':'campaign','mission':'m'},'2',False)
        assert not any(e.get('event')=='first_victory' for e in b['history'])
        chronicle.record_settled_battle(b,{'mode':'campaign','mission':'m'},'2',True,{'id':'one','name':'Chapter One'})
        assert {'first_victory','chapter_completed'}<=set(x.get('event') for x in b['history'])
        assert chronicle.record(b,'crisis_completed',key='district')['event']=='crisis_resolved'
        assert stats(b)==stats(old)
    for world in discover():
        with module_scope(world):
            b=foundation(42,'custom');before=copy.deepcopy(b)
            # Select opt-in worlds from their declarations, never a stale release list.
            assert bool(awakening.view(b)['enabled']) == bool(read('awakening',{}).get('enabled',False)),world
            cfg=read('chronicle',{})
            permits_victory=bool(cfg.get('enabled',False) and 'first_victory' in cfg.get('events',list(chronicle.KINDS)))
            event=chronicle.record(b,'first_victory',key='chronicle-regression',at=123)
            if permits_victory:
                assert event and event['event']=='first_victory',world
                chronicle.validate_state(b)
            else:
                assert event is None and b==before,world

def test_real_http_awakening_chronicle_durable_mock(tmp_path,monkeypatch):
    from ud.db import Account,Character,Login,Job,Base,get_db,now
    from ud.auth import digest
    from ud.main import app
    from ud import packs,jobs,mock
    from ud.generation_settings import default_generation_settings
    engine=create_engine(f'sqlite:///{tmp_path/"awak.db"}',connect_args={'check_same_thread':False})
    Base.metadata.create_all(engine);sessions=sessionmaker(engine,expire_on_commit=False)
    def dbdep():
        with sessions() as db:yield db
    for mod in (packs,jobs,chronicle):monkeypatch.setattr(mod,'Session',sessions)
    class FakeComfy:
        timeout=30
        async def objects(self):return mock.schema()
        async def submit(self,g):
            await mock.execute('awak-test','test',g);return 'awak-test'
        async def wait(self,pid,callback):return mock.history[pid]['outputs']
    monkeypatch.setattr(jobs,'client',lambda s:FakeComfy())
    with module_scope('ascendant'),sessions() as db:
        pref=default_generation_settings();pref['comfy_mode']='mock'
        a=Account(username='aw-a',password='x',display='A',settings=pref,module_id='ascendant')
        other=Account(username='aw-b',password='x',display='B',settings=pref,module_id='ascendant')
        db.add_all([a,other]);db.flush();aid=a.id
        db.add(Login(token=digest('aw-token'),owner=aid,expires=now()+3600))
        state=recruit();c=Character(owner=aid,name='Hero',rank=state['rank'],level=state['level'],archetype=state['archetype'],state=state)
        outsider=Character(owner=other.id,name='Other',rank=state['rank'],level=state['level'],archetype=state['archetype'],state=copy.deepcopy(state))
        db.add_all([c,outsider]);db.flush();cid=c.id;oid=outsider.id;db.commit()
    app.dependency_overrides[get_db]=dbdep
    try:
        client=TestClient(app);client.cookies.set('ud_session','aw-token');headers={'x-ud-profile':aid}
        base='/api/characters/'+cid
        res=client.get(base+'/awakening',headers=headers);assert res.status_code==200,res.text
        node=res.json()['paths'][0]['nodes'][0]['id']
        res=client.get(base+'/chronicle',headers=headers);assert res.status_code==200,res.text
        assert [x['event'] for x in res.json()['events']]==['recruited']
        with sessions() as db:assert db.get(Character,cid).state==state
        assert client.get('/api/characters/'+oid+'/chronicle',headers=headers).status_code==404
        res=client.post(base+'/talents/allocate',headers=headers,json={'id':node});assert res.status_code==200,res.text
        res=client.get(base+'/chronicle',headers=headers);event=next(x for x in res.json()['events'] if x['event']=='awakening')
        url=base+'/chronicle/'+event['id']+'/lore'
        res=client.post(url,headers=headers,json={'language':'de'});assert res.status_code==200,res.text
        assert client.post(url,headers=headers,json={'language':'de'}).status_code==409
        with sessions() as db:
            job=db.query(Job).filter_by(owner=aid).one();id=job.id;payload=job.payload
            assert payload['queue_hidden'] and payload['chronicle_lore']
        with module_scope('ascendant'):
            asyncio.run(chronicle.execute_job(id,aid,payload,{}))
        res=client.get(base+'/chronicle',headers=headers);entry=next(x for x in res.json()['events'] if x['id']==event['id'])
        assert entry['lore']['mode']=='mock' and entry['lore']['text'].startswith('[MOCK]') and entry['lore']['language']=='de'
        assert entry['generation']['status']=='complete'
        with sessions() as db:
            after=db.get(Character,cid).state
            assert after['traits']==state['traits'] and after['attribute_potential']==state['attribute_potential']
            chronicle.validate_state(after)
    finally:app.dependency_overrides.pop(get_db,None)
